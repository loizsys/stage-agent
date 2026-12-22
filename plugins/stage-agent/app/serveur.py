#!/usr/bin/env python3
"""Stage Agent — application locale (http://127.0.0.1:8765)

C'est le SEUL composant qui envoie des mails, et uniquement quand l'élève clique
« Confirmer l'envoi » sur une candidature. Envoi via Gmail (SMTP) avec un mot de
passe d'application enregistré dans le dossier privé de l'app (depuis la page Réglages).
Le même mot de passe sert à relever les réponses (IMAP, lecture seule, voir boite.py)
toutes les 15 minutes, dans un thread de fond.

Lancer :  python stage.py ouvrir   (ou python lancer.py)
"""
import datetime as dt
import glob
import re
import json
import mimetypes
import os
import secrets
import smtplib
import ssl
import subprocess
import sys
import threading
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boite as B  # noqa: E402
import chemins as C  # noqa: E402
import messagerie as M  # noqa: E402
import systeme as SY  # noqa: E402
import coutvie as CV  # noqa: E402
import sauvegarde as S  # noqa: E402
import veille as V  # noqa: E402
import version as VER  # noqa: E402
import profil as P  # noqa: E402
import registre as R  # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ICI, "web")
RACINE = os.path.realpath(C.ESPACE)
C.preparer_espace()
CONFIG = C.CONFIG
JETON = secrets.token_urlsafe(24)
DOSSIERS_AUTORISES = ("candidatures", "documents")

STAGE = f'"{sys.executable}" "{os.path.join(ICI, "stage.py")}"'
INSTRUCTIONS = os.path.join(ICI, "INSTRUCTIONS_AGENT.md")


def contexte():
    return (f"Stage Agent. Dossier de travail : {RACINE}. Commande `stage` : {STAGE}. "
            f"Consignes : {INSTRUCTIONS}.")


PROMPT_RECHERCHE_SUITE = ("Lis les consignes, `stage profil`, `stage candidat` et `stage cv`, puis fais une session de "
                          "recherche de stages complète. N'envoie rien : ajoute seulement les candidatures au registre.")
NOM_PREPARATION = "preparation-entretien.md"
NOM_PLAN = "plan-depart.md"
PROMPT_AIDES_SUITE = ("Lis la section « Aides à la mobilité » des consignes et `stage candidat`, puis recherche les aides "
                      "auxquelles j'ai droit pour mon stage à l'étranger et écris donnees/aides-mobilite.md. "
                      "N'envoie rien et ne remplis aucun formulaire.")
def prompt_planifier():
    """Demande à Claude de créer la recherche quotidienne. Avec le plugin, la consigne passe par la skill
    (son chemin change à chaque mise à jour) ; sinon par la commande stage, dont le chemin est stable."""
    if VER.mode() == "plugin":
        consigne = "Utilise la skill stage-agent:recherche (session de recherche Stage Agent complète, n'envoie rien)."
    else:
        consigne = f"{contexte()} {PROMPT_RECHERCHE_SUITE}"
    return ("Crée une tâche planifiée Claude nommée « Recherche Stage Agent », tous les jours à 8 h (heure locale), "
            f"dont la consigne est exactement : « {consigne} » "
            "Demande-moi d'abord de confirmer l'heure. Si tu ne peux pas créer de tâche planifiée ici, explique-moi "
            "comment la créer moi-même dans l'application Claude, avec cette consigne.")


PROMPT_VEILLE_SUITE = ("Lis la section « Veille » des consignes, puis vérifie maintenant toutes les pistes actives de la "
                       "veille (`stage veille liste`). N'envoie rien.")


# ---------------------------------------------------------------- configuration Gmail

def lire_config():
    return M.lire_config()


def smtp_pret(conf=None):
    """Vrai si l'app peut envoyer elle-même (Microsoft 365 de l'école ou Gmail connecté)."""
    return M.prete(conf)


def envoyes_aujourdhui(reg):
    j = dt.date.today().isoformat()
    n = sum(1 for c in reg if (c.get("date_envoi") or "").startswith(j) and c.get("mode") == "mail")
    n += sum(1 for c in reg if (c.get("date_relance") or "").startswith(j))
    return n


# ---------------------------------------------------------------- créneaux d'envoi (heure du destinataire)

TZ_PAYS = {"Royaume-Uni": "Europe/London", "Irlande": "Europe/Dublin", "Portugal": "Europe/Lisbon", "Islande": "Atlantic/Reykjavik",
           "Finlande": "Europe/Helsinki", "Estonie": "Europe/Tallinn", "Lettonie": "Europe/Riga", "Lituanie": "Europe/Vilnius",
           "Grèce": "Europe/Athens", "Roumanie": "Europe/Bucharest", "Bulgarie": "Europe/Sofia", "États-Unis": "America/New_York",
           "Canada": "America/Toronto", "Mexique": "America/Mexico_City", "Brésil": "America/Sao_Paulo", "Chili": "America/Santiago",
           "Argentine": "America/Argentina/Buenos_Aires", "Colombie": "America/Bogota", "Thaïlande": "Asia/Bangkok",
           "Vietnam": "Asia/Ho_Chi_Minh", "Malaisie": "Asia/Kuala_Lumpur", "Singapour": "Asia/Singapore", "Japon": "Asia/Tokyo",
           "Corée du Sud": "Asia/Seoul", "Chine": "Asia/Shanghai", "Hong Kong": "Asia/Hong_Kong", "Inde": "Asia/Kolkata",
           "Australie": "Australia/Sydney", "Nouvelle-Zélande": "Pacific/Auckland", "Émirats arabes unis": "Asia/Dubai",
           "Qatar": "Asia/Qatar", "Maroc": "Africa/Casablanca", "Tunisie": "Africa/Tunis", "Sénégal": "Africa/Dakar",
           "Afrique du Sud": "Africa/Johannesburg"}
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
RETARD_MAX = dt.timedelta(hours=6)   # au-delà (Mac en veille), on reporte au créneau suivant


def fuseau_pays(pays):
    return ZoneInfo(TZ_PAYS.get(CV.pays_fr(pays), "Europe/Paris"))


def fr_date(d):
    return f"{JOURS[d.weekday()]} {d.day} {MOIS_FR[d.month - 1]} à {d:%H:%M}"


def _heure_locale(tz, jour):
    """Heure d'envoi sur place : 9 h si possible, sinon la première heure de bureau (9 h–16 h)
    qui tombe entre 8 h et 22 h à Paris, pour que le Mac soit allumé."""
    paris = ZoneInfo("Europe/Paris")
    for h in range(9, 17):
        cand = dt.datetime.combine(jour, dt.time(h, 0), tzinfo=tz)
        if 8 <= cand.astimezone(paris).hour < 22:
            return cand
    return dt.datetime.combine(jour, dt.time(9, 0), tzinfo=tz)


def prochain_creneau(pays, apres=None):
    """Prochain mardi, mercredi ou jeudi en matinée (heure du destinataire), au moins 30 min plus tard."""
    tz = fuseau_pays(pays)
    apres = (apres or dt.datetime.now(dt.timezone.utc)).astimezone(tz) + dt.timedelta(minutes=30)
    j = apres.date()
    for _ in range(14):
        cand = _heure_locale(tz, j)
        if cand.weekday() in (1, 2, 3) and cand > apres:
            return cand
        j += dt.timedelta(days=1)
    return apres


def decrire_creneau(pays, quand):
    loc = quand.astimezone(fuseau_pays(pays))
    paris = quand.astimezone(ZoneInfo("Europe/Paris"))
    return {"utc": quand.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "local": fr_date(loc),
            "paris": fr_date(paris), "meme_heure": loc.utcoffset() == paris.utcoffset()}


def verifier_envoi(reg, c, conf, plafond):
    if not smtp_pret(conf):
        raise Erreur("Gmail n'est pas connecté (page Réglages).")
    if envoyes_aujourdhui(reg) >= plafond:
        raise Erreur(f"Plafond anti-spam atteint ({plafond} envois aujourd'hui). Réessaie demain.")
    dom = R.domaine(c["email"])
    for e in reg:
        if e is not c and e["statut"] in ("Envoyée", "Soumise (portail)") and (
                e["entreprise"].lower() == c["entreprise"].lower() or (dom and R.domaine(e.get("email")) == dom)):
            raise Erreur(f"{e['entreprise']} a déjà reçu une candidature le {e['date_envoi']}")
    for p in c["pieces_jointes"]:
        if not os.path.exists(os.path.join(RACINE, p)):
            raise Erreur(f"Pièce jointe manquante : {p}")
    if not R.adopter_pdf(c):
        raise Erreur("La lettre n'est pas encore en PDF : rien n'est parti. Ouvre l'onglet Lettre et clique « Créer le PDF ».")


def envoyer_candidature(reg, c, conf, objet, corps):
    """Envoie et met à jour l'entrée (appelé sous R.verrou)."""
    maintenant = dt.datetime.now().isoformat(timespec="minutes")
    try:
        ids = M.envoyer(nom_candidat(), c["email"], objet, corps, c["pieces_jointes"])
    except Exception as ex:
        c["statut"] = "Erreur"
        c["notes"] = (c.get("notes", "") + f"\n[{maintenant}] Erreur d'envoi : {ex}").strip()
        R.sauver(reg)
        raise Erreur(f"L'envoi a échoué : {ex}")
    c["mail"]["objet"], c["mail"]["corps"] = objet, corps
    c.pop("envoi_prevu", None)
    c.update(statut="Envoyée", date_envoi=maintenant, message_id=ids.get("message_id"),
             conversation_id=ids.get("conversation_id"),
             relance_due=(dt.date.today() + dt.timedelta(days=7)).isoformat())


def boucle_programmes():
    """Thread : envoie les candidatures programmées dont l'heure est arrivée (vérifié chaque minute)."""
    import time
    time.sleep(20)
    while True:
        try:
            traiter_programmes()
        except Exception as ex:
            sys.stderr.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] envoi programmé : {ex}\n")
        time.sleep(60)


def boucle_pdf():
    """Thread : récupère ou refait les PDF manquants (au plus 3 conversions par lettre, pour ne pas rouvrir Word sans fin)."""
    import time
    essais, tour = {}, 0
    time.sleep(15)
    while True:
        try:
            for c in R.charger():
                if c["statut"] in R.NON_ENVOYEES and not R.lettre_en_pdf(c):
                    convertir = tour % 10 == 0 and essais.get(c["id"], 0) < 3
                    if convertir:
                        essais[c["id"]] = essais.get(c["id"], 0) + 1
                    R.completer_pdf(c["id"], convertir=convertir)
        except Exception as ex:
            sys.stderr.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] PDF des lettres : {ex}\n")
        tour += 1
        time.sleep(60)


def traiter_programmes(maintenant=None):
    maintenant = maintenant or dt.datetime.now(dt.timezone.utc)
    conf = lire_config()
    plafond = P.charger()["plafond_jour"]
    avis = []
    with R.verrou():
        reg = R.charger()
        modifie = False
        for c in reg:
            if c.get("statut") != "Programmée" or not c.get("envoi_prevu"):
                continue
            prevu = dt.datetime.strptime(c["envoi_prevu"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
            if prevu > maintenant:
                continue
            modifie = True
            if maintenant - prevu > RETARD_MAX:
                q = prochain_creneau(c["pays"], maintenant)
                c["envoi_prevu"] = decrire_creneau(c["pays"], q)["utc"]
                avis.append(("Envoi reporté", f"{c['entreprise']} : le Mac était en veille, envoi reporté au {fr_date(q.astimezone(ZoneInfo('Europe/Paris')))}"))
                continue
            try:
                verifier_envoi(reg, c, conf, plafond)
                envoyer_candidature(reg, c, conf, c["mail"]["objet"], c["mail"]["corps"])
                avis.append(("Candidature envoyée", f"{c['entreprise']} : mail parti à l'heure prévue ✈️"))
            except Erreur as ex:
                if "Plafond" in str(ex):
                    q = prochain_creneau(c["pays"], maintenant + dt.timedelta(hours=12))
                    c["envoi_prevu"] = decrire_creneau(c["pays"], q)["utc"]
                    avis.append(("Envoi reporté", f"{c['entreprise']} : plafond du jour atteint, reporté"))
                else:
                    c["statut"] = "Erreur"
                    c.pop("envoi_prevu", None)
                    c["notes"] = (c.get("notes", "") + f"\nEnvoi programmé impossible : {ex}").strip()
                    avis.append(("Envoi programmé impossible", f"{c['entreprise']} : {ex}"))
        if modifie:
            R.sauver(reg)
    for titre, texte in avis:
        B.notifier("Stage Agent · " + titre, texte)
    return avis


# ---------------------------------------------------------------- actions sur les candidatures

class Erreur(Exception):
    pass


_envoi_refus = threading.Lock()


def repondre_refus(rid, corps):
    """Répond à un refus, sur clic de l'élève : valide le classement « Refus », puis envoie dans le même fil.

    Une seule réponse par candidature. Ne compte pas dans le plafond du jour : ce n'est pas une prospection."""
    corps = str(corps or "").strip()[:20000]
    if not corps:
        raise Erreur("Le message est vide")
    with _envoi_refus:                      # double clic : le second attend, puis est refusé
        r = next((x for x in B.charger() if x["id"] == rid), None)
        if not r or r.get("statut") == "ignorée":
            raise Erreur("Message introuvable ou mis de côté")
        dest = B.adresse_reponse(r)
        if not dest:
            raise Erreur("L'entreprise a écrit depuis une adresse qui n'accepte pas de réponse")
        if not smtp_pret():
            raise Erreur("Aucune messagerie connectée (page Réglages)")
        if trouver(R.charger(), r["candidature_id"]).get("refus_repondu_le"):
            raise Erreur("Tu as déjà répondu à ce refus")
        if r.get("classement") != "Refus":
            r, _ = B.classer_manuellement(rid, "Refus")
        with R.verrou():
            reg = R.charger()
            c = trouver(reg, r["candidature_id"])
            try:
                M.repondre(nom_candidat(), dest, r.get("objet"), corps, r.get("message_id"))
            except Exception as ex:
                raise Erreur(f"L'envoi a échoué, rien n'est parti : {ex}")
            c["refus_repondu_le"] = dt.datetime.now().isoformat(timespec="minutes")
            R.sauver(reg)
        B.noter(rid, repondu_le=c["refus_repondu_le"], reponse_envoyee=corps)
    return c


def trouver(reg, ident):
    for c in reg:
        if c["id"] == ident:
            return c
    raise Erreur("Candidature introuvable")


def action(ident, nom, donnees):
    conf = lire_config()
    plafond = P.charger()["plafond_jour"]
    with R.verrou():
        reg = R.charger()
        c = trouver(reg, ident)
        maintenant = dt.datetime.now().isoformat(timespec="minutes")

        if nom == "enregistrer":
            for k in ("objet", "corps"):
                if k in donnees:
                    c.setdefault("mail", {})[k] = str(donnees[k])[:20000]
            if "notes" in donnees:
                c["notes"] = str(donnees["notes"])[:5000]

        elif nom == "envoyer":
            if c["statut"] not in ("À valider", "Programmée") or c["mode"] != "mail":
                raise Erreur(f"Statut « {c['statut']} » : envoi impossible")
            verifier_envoi(reg, c, conf, plafond)
            objet = str(donnees.get("objet", c["mail"]["objet"])).strip()
            corps = str(donnees.get("corps", c["mail"]["corps"])).strip()
            envoyer_candidature(reg, c, conf, objet, corps)

        elif nom == "programmer":
            if c["statut"] != "À valider" or c["mode"] != "mail":
                raise Erreur(f"Statut « {c['statut']} » : programmation impossible")
            verifier_envoi(reg, c, conf, 10 ** 6)  # le plafond du jour est vérifié au moment de l'envoi
            q = prochain_creneau(c["pays"])
            c["mail"]["objet"] = str(donnees.get("objet", c["mail"]["objet"])).strip()
            c["mail"]["corps"] = str(donnees.get("corps", c["mail"]["corps"])).strip()
            c["statut"], c["envoi_prevu"] = "Programmée", decrire_creneau(c["pays"], q)["utc"]

        elif nom == "deprogrammer":
            if c["statut"] != "Programmée":
                raise Erreur("Cette candidature n'est pas programmée")
            c["statut"] = "À valider"
            c.pop("envoi_prevu", None)

        elif nom == "marquer_envoyee":  # envoyée à la main (Gmail) ou soumise sur portail
            if c["statut"] not in ("À valider", "À compléter (portail)", "Erreur"):
                raise Erreur("Déjà traitée")
            portail = c["mode"] == "portail"
            c.update(statut="Soumise (portail)" if portail else "Envoyée", date_envoi=maintenant,
                     relance_due=None if portail else (dt.date.today() + dt.timedelta(days=7)).isoformat())

        elif nom == "rejeter":
            if c["statut"] in ("Envoyée", "Soumise (portail)"):
                raise Erreur("Déjà envoyée")
            c["statut"] = "Rejetée"
            c.pop("envoi_prevu", None)
            if donnees.get("raison"):
                c["notes"] = (c.get("notes", "") + f"\nÉcartée : {str(donnees['raison'])[:500]}").strip()

        elif nom == "restaurer":
            if c["statut"] not in ("Rejetée", "Erreur"):
                raise Erreur("Seule une candidature écartée ou en erreur peut être restaurée")
            c["statut"] = "À valider" if c["mode"] == "mail" else "À compléter (portail)"

        elif nom == "reponse":
            if donnees.get("reponse") not in R.REPONSES:
                raise Erreur("Réponse inconnue")
            c["reponse"] = donnees["reponse"]
            c["date_reponse"] = None if c["reponse"] == "Aucune" else dt.date.today().isoformat()

        elif nom == "relancer":
            if c["statut"] != "Envoyée" or c["mode"] != "mail":
                raise Erreur("Relance possible seulement pour un mail envoyé")
            if c.get("reponse") not in ("Aucune", "Automatique"):
                raise Erreur("Une réponse a été reçue : pas de relance")
            if B.reponse_en_attente(c["id"]):
                raise Erreur("Un message de l'entreprise attend dans l'onglet Réponses : lis-le avant de relancer")
            if c.get("date_relance"):
                raise Erreur("Une relance a déjà été envoyée (une seule relance)")
            if not smtp_pret(conf):
                raise Erreur("Aucune messagerie connectée (page Réglages)")
            if envoyes_aujourdhui(reg) >= plafond:
                raise Erreur("Plafond anti-spam atteint aujourd'hui")
            try:
                M.relancer(nom_candidat(), c, str(donnees.get("corps", "")).strip())
            except Exception as ex:
                raise Erreur(f"La relance a échoué : {ex}")
            c["date_relance"] = maintenant

        elif nom == "entretien":
            if donnees.get("effacer"):
                c.pop("entretien", None)
            else:
                c["entretien"] = valider_entretien(donnees)

        elif nom == "checklist":
            item = str(donnees.get("item", ""))[:60]
            if not re.fullmatch(r"[a-z0-9_-]+", item):
                raise Erreur("Élément inconnu")
            c.setdefault("checklist", {})[item] = bool(donnees.get("fait"))
        else:
            raise Erreur("Action inconnue")

        R.sauver(reg)
        return c


def connecter_gmail(d):
    adresse = str(d.get("adresse", "")).strip()
    mdp = str(d.get("mot_de_passe", "")).replace(" ", "").strip()
    if "@" not in adresse or len(adresse) > 200:
        raise Erreur("Adresse e-mail invalide")
    if len(mdp) != 16 or not mdp.isalpha():
        raise Erreur("Le mot de passe d'application Gmail fait 16 lettres (sans les espaces)")
    try:
        M.smtp_gmail(adresse, mdp).quit()
    except smtplib.SMTPAuthenticationError:
        raise Erreur("Gmail refuse ces identifiants. Vérifie l'adresse et le mot de passe d'application.")
    except Exception as ex:
        raise Erreur(f"Connexion à Gmail impossible : {ex}")
    M.maj_config(GMAIL_ADRESSE=adresse, GMAIL_MOT_DE_PASSE_APPLICATION=mdp, FOURNISSEUR="gmail")


def valider_entretien(d):
    date, heure = str(d.get("date", "")), str(d.get("heure", ""))
    fuseau = str(d.get("fuseau", "Europe/Paris"))
    try:
        dt.date.fromisoformat(date)
        if not re.fullmatch(r"\d{2}:\d{2}", heure):
            raise ValueError
        tz = ZoneInfo(fuseau) if "/" in fuseau and len(fuseau) < 64 else None
        if not tz:
            raise ValueError
    except Exception:
        raise Erreur("Date, heure ou fuseau horaire invalide")
    debut = dt.datetime.fromisoformat(f"{date}T{heure}").replace(tzinfo=tz)
    paris = debut.astimezone(ZoneInfo("Europe/Paris"))
    lien = str(d.get("lien", "")).strip()[:500]
    if lien and not re.match(r"https?://", lien):
        raise Erreur("Le lien de la visio doit commencer par https://")
    try:
        duree = min(max(int(d.get("duree", 45)), 10), 240)
    except ValueError:
        duree = 45
    return {
        "date": date, "heure": heure, "fuseau": fuseau, "duree": duree,
        "format": str(d.get("format", "Visio"))[:40], "lien": lien,
        "interlocuteur": str(d.get("interlocuteur", "")).strip()[:200],
        "notes": str(d.get("notes", "")).strip()[:2000],
        "debut_utc": debut.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "paris": paris.strftime("%Y-%m-%dT%H:%M"),
    }


def _ics_txt(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fichier_ics(c):
    e = c.get("entretien")
    if not e:
        raise Erreur("Aucun rendez-vous enregistré")
    debut = dt.datetime.strptime(e["debut_utc"], "%Y-%m-%dT%H:%MZ")
    fin = debut + dt.timedelta(minutes=e["duree"])
    f = "%Y%m%dT%H%M%SZ"
    desc = "\n".join(x for x in [f"{c['intitule']} — {c['entreprise']}", e.get("interlocuteur") and f"Avec : {e['interlocuteur']}",
                                  e.get("lien"), e.get("notes"), "Préparation : Stage Agent › Entretiens"] if x)
    lignes = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Stage Agent//FR", "CALSCALE:GREGORIAN", "BEGIN:VEVENT",
              f"UID:{c['id']}-entretien@stage-agent", f"DTSTAMP:{dt.datetime.utcnow():{f}}",
              f"DTSTART:{debut:{f}}", f"DTEND:{fin:{f}}",
              f"SUMMARY:{_ics_txt(e.get('format', 'Entretien') + ' – ' + c['entreprise'])}",
              f"DESCRIPTION:{_ics_txt(desc)}"]
    if e.get("lien"):
        lignes += [f"URL:{e['lien']}", f"LOCATION:{_ics_txt(e['lien'])}"]
    lignes += ["BEGIN:VALARM", "TRIGGER:-PT30M", "ACTION:DISPLAY", f"DESCRIPTION:{_ics_txt('Entretien ' + c['entreprise'])}",
               "END:VALARM", "BEGIN:VALARM", "TRIGGER:-P1D", "ACTION:DISPLAY", "DESCRIPTION:Relis ta préparation", "END:VALARM",
               "END:VEVENT", "END:VCALENDAR"]
    return ("\r\n".join(lignes) + "\r\n").encode("utf-8")


def dossier_candidature(c):
    return os.path.dirname(c.get("lettre_docx") or "") or os.path.join("candidatures", c["id"])


def chemin_preparation(c, nom=NOM_PREPARATION):
    rel = os.path.join(dossier_candidature(c), nom)
    return rel if os.path.isfile(os.path.join(RACINE, rel)) else None


def nom_candidat():
    cand = P.charger()["candidat"]
    return f"{cand.get('prenom', '')} {cand.get('nom', '')}".strip() or "Candidat"


def prompt_retouche(c, consigne):
    consigne = " ".join(str(consigne).split())[:1500]
    if not consigne:
        raise Erreur("Écris ce que tu veux changer dans la lettre")
    return (f"{contexte()} Lis la section « Retouche de lettre » des consignes, puis retouche la lettre de la "
            f"candidature {c['id']} ({c['entreprise']}). Ce que je demande : « {consigne} ». N'envoie rien.")


def prompt_contacts(c):
    return (f"{contexte()} Lis la section « Trouver un interlocuteur » des consignes, puis trouve 1 à 3 interlocuteurs "
            f"pour la candidature {c['id']} ({c['entreprise']}, {c['ville']}, {c['pays']} — {c['intitule']}) et "
            f"enregistre-les avec `stage registre contacts {c['id']} donnees/a_ajouter/contacts-{c['id']}.json`. "
            "Uniquement des informations professionnelles publiques. N'envoie rien et ne contacte personne.")


def prompt_plan(c):
    return (f"{contexte()} Lis la section « Plan de départ » des consignes, puis prépare le plan de départ de l'offre "
            f"{c['id']} ({c['entreprise']}, {c['ville']}) : commence par `stage registre plans {c['id']}`. "
            "Ne réserve rien, ne paie rien, ne contacte personne.")


def prompt_cout_vie(pays):
    return (f"{contexte()} Lis la section « Coût de la vie » des consignes, puis ajoute ou mets à jour la fiche de "
            f"« {pays} » avec `stage coutvie ajouter`. N'envoie rien.")


def prompt_preparation(c):
    return (f"{contexte()} Lis la section « Préparation d'entretien » des consignes, puis prépare l'entretien de la "
            f"candidature {c['id']} ({c['entreprise']}) : commence par `stage registre preparations {c['id']}`. "
            "N'envoie rien et ne réponds à personne.")


def prompt_simulation(c):
    prep = chemin_preparation(c)
    lire = f"Lis d'abord {os.path.join(RACINE, prep)}, " if prep else "Lis d'abord "
    return (f"{contexte()} Fais-moi passer un entretien d'entraînement en anglais pour le stage « {c['intitule']} » chez "
            f"{c['entreprise']} ({c['ville']}, {c['pays']}). {lire}mon CV (`stage cv`) et ma fiche candidat "
            "(`stage candidat`). Joue le recruteur : pose une seule question à la fois, attends ma réponse, et adapte la "
            "question suivante. Parle simplement, au niveau d'anglais indiqué dans ma fiche. Après 8 questions, fais-moi "
            "un retour en français : points forts, phrases d'anglais corrigées, réponses à améliorer et une version modèle "
            "de la plus faible.")


def copier_et_ouvrir(prompt):
    """Copie la demande dans le presse-papiers et ouvre l'app Claude."""
    SY.copier(prompt)
    ouvert = SY.ouvrir_claude()
    return {"prompt": prompt, "claude_ouvert": ouvert}


def lire_aides():
    f = os.path.join(RACINE, "donnees", "aides-mobilite.md")
    if not os.path.isfile(f):
        return None
    return {"date": dt.date.fromtimestamp(os.path.getmtime(f)).isoformat(), "texte": open(f, encoding="utf-8").read()[:30000]}


def dernier_compte_rendu():
    fichiers = sorted(glob.glob(os.path.join(RACINE, "donnees", "comptes-rendus", "*.md")))
    if not fichiers:
        return None
    f = fichiers[-1]
    return {"date": os.path.basename(f)[:-3], "texte": open(f, encoding="utf-8").read()[:20000]}


# ---------------------------------------------------------------- HTTP

TYPES_STATIQUES = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                   ".svg": "image/svg+xml", ".png": "image/png",
                   ".webmanifest": "application/manifest+json; charset=utf-8"}


class Gestionnaire(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] " + (fmt % args) + "\n")

    def log_request(self, code="-", size="-"):
        # Le serveur tourne en continu : on ne journalise que les erreurs, pour garder un log minuscule.
        if str(code).isdigit() and int(code) >= 400:
            self.log_message('"%s" %s', self.requestline, code)

    def _hote_ok(self):
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _envoyer(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def _page_message(self, titre, texte, retour=False):
        import html as _h
        lien = "<p><a href='/#/reglages'>Retour à Stage Agent</a></p>" if retour else "<p><a href='/#/reglages'>Retour</a></p>"
        page = (f"<!doctype html><meta charset='utf-8'><title>{_h.escape(titre)}</title>"
                "<body style='font-family:-apple-system,Segoe UI,sans-serif;max-width:520px;margin:80px auto;padding:0 16px'>"
                f"<h2>{_h.escape(titre)}</h2><p>{_h.escape(texte)}</p>{lien}</body>")
        return self._envoyer(200, page.encode(), "text/html; charset=utf-8")

    def _json(self, code, obj):
        self._envoyer(code, json.dumps(obj, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        if not self._hote_ok():
            return self._json(403, {"erreur": "Hôte refusé"})
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            html = open(os.path.join(WEB, "index.html"), encoding="utf-8").read().replace("__JETON__", JETON)
            return self._envoyer(200, html.encode(), "text/html; charset=utf-8")
        if u.path == "/auth/microsoft/debut":
            try:
                cible = M.url_connexion(self.server.server_address[1], P.charger()["candidat"].get("email", ""))
            except M.ErreurMessagerie as e:
                return self._page_message("Connexion impossible", str(e))
            self.send_response(302)
            self.send_header("Location", cible)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if u.path == "/auth/microsoft":
            q = parse_qs(u.query)
            if q.get("error"):
                return self._page_message("Connexion annulée", (q.get("error_description") or q["error"])[0][:400])
            try:
                compte = M.terminer_connexion(self.server.server_address[1], q.get("code", [""])[0], q.get("state", [""])[0])
            except M.ErreurMessagerie as e:
                return self._page_message("Connexion impossible", str(e))
            return self._page_message("Compte connecté", f"{compte} est connecté à Stage Agent. Tu peux fermer cet onglet.",
                                      retour=True)
        if u.path == "/favicon.ico":
            return self._envoyer(200, open(os.path.join(WEB, "icone-192.png"), "rb").read(), "image/png")
        if u.path.startswith("/web/"):
            nom = os.path.basename(u.path)
            chemin = os.path.join(WEB, nom)
            ext = os.path.splitext(nom)[1]
            if ext in TYPES_STATIQUES and os.path.isfile(chemin):
                return self._envoyer(200, open(chemin, "rb").read(), TYPES_STATIQUES[ext])
            return self._json(404, {"erreur": "Introuvable"})
        if u.path == "/api/version":
            return self._json(200, {"version": VER.actuelle(), "code": C.CODE})
        if u.path == "/api/mise-a-jour":
            return self._json(200, VER.etat(forcer=parse_qs(u.query).get("forcer") == ["1"]))
        if u.path == "/api/etat":
            conf = lire_config()
            reg = R.charger()
            prof = P.charger()
            for c in reg:
                c["preparation"] = chemin_preparation(c)
                c["plan_depart"] = chemin_preparation(c, NOM_PLAN)
                if c["statut"] == "À valider" and c["mode"] == "mail":
                    c["creneau"] = decrire_creneau(c["pays"], prochain_creneau(c["pays"]))
                if c.get("envoi_prevu"):
                    q = dt.datetime.strptime(c["envoi_prevu"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
                    c["envoi_prevu_detail"] = decrire_creneau(c["pays"], q)
            return self._json(200, {
                "candidatures": reg,
                "reponses": [{**r, "repondre_a": B.adresse_reponse(r)} for r in B.charger()],
                "boite": B.etat_public(),
                "cout_vie": CV.charger(),
                "budgets": CV.budgets(),
                "veille": V.charger(),
                "aides": lire_aides(),
                "sauvegarde": S.etat(),
                "profil": prof,
                "smtp_pret": smtp_pret(conf),
                "adresse": M.adresse(conf),
                "messagerie": M.etat_public(),
                "plafond": prof["plafond_jour"],
                "envoyes_aujourdhui": envoyes_aujourdhui(reg),
                "aujourdhui": dt.date.today().isoformat(),
                "compte_rendu": dernier_compte_rendu(),
                "version": VER.actuelle(),
            })
        m = re.fullmatch(r"/api/([\w.-]+)/entretien\.ics", u.path)
        if m:
            try:
                c = trouver(R.charger(), m.group(1))
                data = fichier_ics(c)
            except Erreur as e:
                return self._json(404, {"erreur": str(e)})
            self.send_response(200)
            self.send_header("Content-Type", "text/calendar; charset=utf-8")
            self.send_header("Content-Disposition", f"attachment; filename=\"entretien-{R.slug(c['entreprise'])}.ics\"")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if u.path == "/fichier":
            rel = parse_qs(u.query).get("chemin", [""])[0]
            chemin = os.path.realpath(os.path.join(RACINE, rel))
            autorise = any(chemin.startswith(os.path.join(RACINE, d) + os.sep) for d in DOSSIERS_AUTORISES)
            if not autorise or not os.path.isfile(chemin):
                return self._json(404, {"erreur": "Fichier introuvable"})
            ctype = mimetypes.guess_type(chemin)[0] or "application/octet-stream"
            return self._envoyer(200, open(chemin, "rb").read(), ctype)
        self._json(404, {"erreur": "Introuvable"})

    def do_POST(self):
        if not self._hote_ok() or self.headers.get("X-Jeton") != JETON:
            return self._json(403, {"erreur": "Requête refusée"})
        n = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
        try:
            donnees = json.loads(self.rfile.read(n) or b"{}")
            parties = urlparse(self.path).path.strip("/").split("/")
            if parties == ["api", "profil"]:
                p = P.valider(donnees)
                P.sauver(p)
                return self._json(200, {"ok": True, "profil": p})
            if parties == ["api", "gmail", "connecter"]:
                connecter_gmail(donnees)
                return self._json(200, {"ok": True})
            if parties == ["api", "gmail", "deconnecter"]:
                M.maj_config(GMAIL_MOT_DE_PASSE_APPLICATION="",
                             FOURNISSEUR="" if M.lire_config().get("FOURNISSEUR") == "gmail" else M.lire_config().get("FOURNISSEUR"))
                return self._json(200, {"ok": True})
            if parties == ["api", "planifier"]:
                return self._json(200, {"ok": True, **copier_et_ouvrir(prompt_planifier())})
            if parties == ["api", "recherche"]:
                return self._json(200, {"ok": True, **copier_et_ouvrir(f"{contexte()} {PROMPT_RECHERCHE_SUITE}")})
            if parties == ["api", "boite", "relever"]:
                conf = lire_config()
                if not smtp_pret(conf):
                    raise Erreur("Aucune messagerie connectée (page Réglages)")
                n = B.relever(conf)
                return self._json(200, {"ok": True, "nouveaux": n, "boite": B.etat_public()})
            if len(parties) == 4 and parties[:2] == ["api", "reponses"] and parties[3] == "repondre":
                return self._json(200, {"ok": True, "candidature": repondre_refus(parties[2], donnees.get("corps"))})
            if len(parties) == 4 and parties[:2] == ["api", "reponses"]:
                rid, act = parties[2], parties[3]
                if act == "valider":
                    r, c = B.classer_manuellement(rid, donnees.get("classement"), donnees.get("candidature_id"))
                    return self._json(200, {"ok": True, "reponse": r, "candidature": c})
                if act in ("ignorer", "rouvrir"):
                    return self._json(200, {"ok": True, "reponse": B.changer_statut(rid, "ignorée" if act == "ignorer" else "nouvelle")})
                return self._json(404, {"erreur": "Introuvable"})
            if parties == ["api", "veille", "ajouter"]:
                return self._json(200, {"ok": True, "item": V.ajouter(donnees)})
            if parties == ["api", "messagerie", "choisir"]:
                f = str(donnees.get("fournisseur", ""))
                if f not in ("microsoft", "gmail", "manuel"):
                    raise Erreur("Mode de messagerie inconnu")
                M.maj_config(FOURNISSEUR=f)
                return self._json(200, {"ok": True, "messagerie": M.etat_public()})
            if parties == ["api", "messagerie", "microsoft", "deconnecter"]:
                M.deconnecter_microsoft()
                return self._json(200, {"ok": True, "messagerie": M.etat_public()})
            if len(parties) == 3 and parties[0] == "api" and parties[2] in ("brouillon", "pieces"):
                c = trouver(R.charger(), parties[1])
                if parties[2] == "pieces":
                    SY.ouvrir(os.path.dirname(C.absolu(c["pieces_jointes"][1])))
                    return self._json(200, {"ok": True})
                objet = str(donnees.get("objet") or c.get("mail", {}).get("objet", ""))
                corps = str(donnees.get("corps") or c.get("mail", {}).get("corps", ""))
                return self._json(200, {"ok": True, "url": M.lien_brouillon(c["email"], objet, corps)})
            if len(parties) == 3 and parties[0] == "api" and parties[2] == "pdf":
                c = trouver(R.charger(), parties[1])
                if not R.completer_pdf(c["id"]):
                    raise Erreur("PDF impossible pour l'instant (Word ne répond pas, ou la lettre dépasse une page). Ouvre la version "
                                 "Word, enregistre-la en PDF dans le même dossier avec le même nom, puis réessaie.")
                return self._json(200, {"ok": True})
            if parties == ["api", "aides", "chercher"]:
                return self._json(200, {"ok": True, **copier_et_ouvrir(f"{contexte()} {PROMPT_AIDES_SUITE}")})
            if parties == ["api", "veille", "verifier"]:
                return self._json(200, {"ok": True, **copier_et_ouvrir(f"{contexte()} {PROMPT_VEILLE_SUITE}")})
            if len(parties) == 4 and parties[:2] == ["api", "veille"] and parties[3] in ("archiver", "reactiver"):
                st = "Archivée" if parties[3] == "archiver" else "À surveiller"
                return self._json(200, {"ok": True, "item": V.changer_statut(parties[2], st)})
            if parties == ["api", "sauvegarde", "maintenant"]:
                S.creer(forcer=True)
                return self._json(200, {"ok": True, "sauvegarde": S.etat()})
            if parties == ["api", "sauvegarde", "ouvrir"]:
                os.makedirs(S.DOSSIER, exist_ok=True)
                SY.ouvrir(S.DOSSIER)
                return self._json(200, {"ok": True})
            if len(parties) == 3 and parties[0] == "api" and parties[2] == "retoucher":
                c = trouver(R.charger(), parties[1])
                if c["statut"] not in ("À valider", "À compléter (portail)", "Erreur"):
                    raise Erreur("La lettre d'une candidature déjà envoyée ne se retouche plus")
                return self._json(200, {"ok": True, **copier_et_ouvrir(prompt_retouche(c, donnees.get("consigne", "")))})
            if len(parties) == 3 and parties[:2] == ["api", "budget"]:
                pays = unquote(parties[2])
                return self._json(200, {"ok": True, "reglages": CV.sauver_budget(pays, donnees)})
            if len(parties) == 3 and parties[:2] == ["api", "coutvie"]:
                return self._json(200, {"ok": True, **copier_et_ouvrir(prompt_cout_vie(unquote(parties[2])[:60]))})
            if len(parties) == 3 and parties[0] == "api" and parties[2] in ("preparer", "simuler", "plan", "contacts"):
                c = trouver(R.charger(), parties[1])
                prompt = {"preparer": prompt_preparation, "simuler": prompt_simulation, "plan": prompt_plan,
                          "contacts": prompt_contacts}[parties[2]](c)
                return self._json(200, {"ok": True, **copier_et_ouvrir(prompt)})
            if len(parties) == 3 and parties[0] == "api":
                c = action(parties[1], parties[2], donnees)
                return self._json(200, {"ok": True, "candidature": c})
            return self._json(404, {"erreur": "Introuvable"})
        except (Erreur, ValueError) as e:
            self._json(400, {"erreur": str(e)})
        except Exception as e:  # pragma: no cover
            self._json(500, {"erreur": f"Erreur interne : {e}"})


if __name__ == "__main__":
    port = int(lire_config()["PORT"])
    url = f"http://127.0.0.1:{port}"
    try:
        serveur = ThreadingHTTPServer(("127.0.0.1", port), Gestionnaire)
    except OSError:
        print(f"Déjà lancée sur {url}")
        serveur = None
    if "--ouvrir" in sys.argv:
        import webbrowser
        webbrowser.open(url)
    if serveur:
        threading.Thread(target=B.boucle, args=(lire_config,), daemon=True, name="releve").start()
        threading.Thread(target=boucle_programmes, daemon=True, name="programmes").start()
        threading.Thread(target=S.boucle, daemon=True, name="sauvegarde").start()
        threading.Thread(target=boucle_pdf, daemon=True, name="pdf").start()
        print(f"Stage Agent : {url}  (Ctrl+C pour arrêter)")
        serveur.serve_forever()
