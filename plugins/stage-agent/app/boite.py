#!/usr/bin/env python3
"""Relève des réponses aux candidatures dans Gmail (IMAP, LECTURE SEULE).

- Utilise le même mot de passe d'application que l'envoi (dossier privé de l'app).
- Ne lit que les messages arrivés depuis le premier envoi, et ne garde QUE ceux qui se rattachent
  à une candidature (fil de discussion, domaine de l'adresse, nom de l'entreprise). Le reste de la
  boîte n'est jamais enregistré.
- N'écrit rien dans Gmail : la boîte est ouverte en lecture seule (les messages restent non lus).
- Un tri automatique propose un classement (entretien, refus…) ; l'élève le valide dans l'app.
  Seuls les accusés de réception automatiques sûrs sont classés sans clic.

Fichiers : donnees/reponses.json (messages rattachés), donnees/boite.json (état de la relève).
"""
import datetime as dt
import email
import hashlib
import html
import imaplib
import json
import os
import re
import ssl
import subprocess
import sys
import threading
from email.header import decode_header, make_header
from email.utils import parseaddr, parsedate_to_datetime
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registre as R  # noqa: E402

import chemins as C  # noqa: E402

FICHIER = os.path.join(C.DONNEES, "reponses.json")
ETAT = os.path.join(C.DONNEES, "boite.json")
INTERVALLE = 15 * 60          # une relève toutes les 15 minutes
MAX_CORPS = 15000
_fichiers = threading.Lock()  # protège reponses.json / boite.json dans le processus
_releve = threading.Lock()    # une seule relève à la fois
reveil = threading.Event()    # « relever maintenant »

SUIVIES = ("Envoyée", "Soumise (portail)")
MOIS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ENTETES = ("FROM TO SUBJECT DATE MESSAGE-ID IN-REPLY-TO REFERENCES AUTO-SUBMITTED "
           "X-AUTOREPLY X-AUTORESPOND PRECEDENCE")

# Mots trop courants pour identifier une entreprise par son nom.
GENERIQUES = {
    "gmbh", "group", "groupe", "automation", "automatisation", "engineering", "systems", "system",
    "solutions", "solution", "industrie", "industries", "industrial", "international", "technologies",
    "technology", "tech", "company", "corp", "corporation", "limited", "services", "service", "consulting",
    "control", "controls", "electric", "electrical", "energy", "software", "defined", "global", "france",
    "europe", "asia", "malaysia", "thailand", "deutschland", "sweden", "norway", "finland", "denmark",
    "austria", "slovenia", "slovakia", "netherlands", "nederland", "america", "usa", "sdn", "bhd", "ltd",
    "inc", "s-a", "and", "the", "mail", "gmail", "outlook", "hotmail", "yahoo", "info", "jobs", "career",
    "careers", "recruiting", "recruitment", "noreply", "reply", "notification", "notifications",
}
# Plateformes de recrutement : leur domaine ne désigne pas l'entreprise.
ATS = ("workday", "myworkday", "greenhouse", "lever", "smartrecruiters", "linkedin", "indeed", "teamtailor",
       "recruitee", "personio", "successfactors", "taleo", "icims", "jobvite", "softgarden", "stepstone",
       "welcometothejungle", "glassdoor", "bamboohr", "workable", "jobylon", "varbi", "reachmee", "talentlink",
       "oraclecloud", "brassring", "avature", "join", "erasmusintern", "europa", "jobs", "career")


# ---------------------------------------------------------------- fichiers

def _lire(chemin, defaut):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return defaut


def _ecrire(chemin, donnees):
    tmp = chemin + f".{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=2)
    os.replace(tmp, chemin)


def charger():
    return _lire(FICHIER, [])


def etat():
    return _lire(ETAT, {"uidvalidity": None, "dernier_uid": 0, "derniere_releve": None, "erreur": None})


def _maj_etat(**k):
    e = etat()
    e.update(k)
    _ecrire(ETAT, e)
    return e


def etat_public():
    e = etat()
    return {"derniere_releve": e.get("derniere_releve"), "erreur": e.get("erreur"), "intervalle_min": INTERVALLE // 60}


# ---------------------------------------------------------------- lecture d'un message

def _dec(v):
    if not v:
        return ""
    try:
        return str(make_header(decode_header(v))).strip()
    except Exception:
        return str(v).strip()


def _html_en_texte(s):
    s = re.sub(r"(?is)<(script|style|head).*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\xa0]+", " ", s)
    return re.sub(r"\n\s*\n\s*\n+", "\n\n", s).strip()


def texte_et_pieces(msg):
    texte, html_txt, pieces = None, None, []
    for part in msg.walk():
        if part.is_multipart():
            continue
        nom = part.get_filename()
        if nom or (part.get_content_disposition() == "attachment"):
            pieces.append(_dec(nom) or "pièce jointe")
            continue
        ct = part.get_content_type()
        if ct not in ("text/plain", "text/html"):
            continue
        try:
            charge = part.get_payload(decode=True) or b""
            contenu = charge.decode(part.get_content_charset() or "utf-8", errors="replace")
        except Exception:
            continue
        if ct == "text/plain" and texte is None:
            texte = contenu
        elif ct == "text/html" and html_txt is None:
            html_txt = contenu
    if texte is None and html_txt is not None:
        texte = _html_en_texte(html_txt)
    return (texte or "").replace("\r\n", "\n"), pieces[:20]


CITATION = re.compile(
    r"^\s*(?:>|On .{3,200}wrote:|Le .{3,200}a écrit\s?:|Am .{3,200}schrieb.{0,100}:|"
    r"-{2,}\s*(?:Original Message|Message d'origine|Ursprüngliche Nachricht)|_{10,}|"
    r"(?:From|De|Von|Från|Fra|Van|Lähettäjä)\s?:\s.+@)", re.I)


def sans_citation(texte):
    """Garde la partie écrite par l'expéditeur (coupe au début du message cité)."""
    lignes = texte.split("\n")
    for i, l in enumerate(lignes):
        if i > 0 and CITATION.match(l):
            lignes = lignes[:i]
            break
    return "\n".join(lignes).strip()


# ---------------------------------------------------------------- rattachement à une candidature

def _etiquette(hote):
    p = [x for x in (hote or "").lower().split(".") if x and x != "www"]
    if len(p) >= 3 and p[-2] in ("co", "com", "org", "net", "ac", "gov", "edu", "or"):
        return p[-3]
    return p[-2] if len(p) >= 2 else ""


def jetons_entreprise(c):
    toks = {t for t in R.slug(c["entreprise"]).split("-") if len(t) >= 4 and t not in GENERIQUES}
    hote = urlparse(c.get("lien") or "").hostname or ""
    lab = _etiquette(hote)
    if len(lab) >= 4 and lab not in GENERIQUES and not any(a in hote for a in ATS):
        toks.add(lab)
    lab = _etiquette(R.domaine(c.get("email")))
    if len(lab) >= 4 and lab not in GENERIQUES:
        toks.add(lab)
    return toks


def rattacher(entetes, reg, conversation_id=None):
    """→ (candidature, comment) ou (None, None)."""
    refs = set(re.findall(r"<[^<>\s]+>", f"{entetes.get('In-Reply-To', '')} {entetes.get('References', '')}"))
    nom, adresse = parseaddr(_dec(entetes.get("From", "")))
    adresse = adresse.lower()
    dom = adresse.rsplit("@", 1)[-1] if "@" in adresse else ""
    try:
        date_msg = parsedate_to_datetime(entetes.get("Date")).date()
    except Exception:
        date_msg = dt.date.today()
    suivies = [c for c in reg if c.get("statut") in SUIVIES and c.get("date_envoi")]

    for c in suivies:  # 1. réponse dans le fil du mail envoyé
        if (c.get("message_id") and c["message_id"] in refs) or \
                (conversation_id and c.get("conversation_id") == conversation_id):
            return c, "fil"

    def apres_envoi(c):
        return date_msg >= dt.date.fromisoformat(c["date_envoi"][:10]) - dt.timedelta(days=1)

    for c in suivies:  # 2. même domaine que l'adresse de candidature
        d = R.domaine(c.get("email"))
        if d and dom and (dom == d or dom.endswith("." + d)) and apres_envoi(c):
            return c, "domaine"

    cible = R.slug(f"{dom} {nom}")
    for c in suivies:  # 3. nom de l'entreprise dans le domaine ou le nom de l'expéditeur
        if apres_envoi(c) and any(re.search(rf"(?:^|-){re.escape(t)}", cible) for t in jetons_entreprise(c)):
            return c, "nom"
    return None, None


# ---------------------------------------------------------------- tri automatique

def _cherche(motifs, texte):
    return any(re.search(m, texte, re.I) for m in motifs)


OFFRE = [r"pleased to offer", r"(?:like|happy|delighted) to offer you", r"offer (?:you )?(?:the|an|this) internship",
         r"internship offer", r"offer letter", r"heureux de vous proposer", r"vous proposer (?:le|ce) stage",
         r"freuen uns,? ihnen .{0,40}anbieten", r"\bwelcome (?:you )?(?:to|aboard) (?:the|our) team"]
REFUS = [r"\bunfortunately\b", r"\bregret to\b", r"not been successful", r"\bunsuccessful\b", r"not (?:be )?able to offer",
         r"(?:decided|chosen) to (?:move forward|proceed|continue) with (?:other|another)", r"other candidates",
         r"not (?:be )?moving forward", r"no (?:internship )?(?:positions?|openings?|vacanc\w+) (?:available|at the moment)",
         r"will not be (?:able|proceeding)", r"\bmalheureusement\b", r"ne (?:pas|pouvons pas) donner (?:une )?suite",
         r"pas (?:été )?retenue?", r"\bleider\b", r"\babsage\b", r"\btyvärr\b", r"\bdessverre\b", r"\bdesværre\b",
         r"\bvalitettavasti\b", r"\bhelaas\b", r"\bžal\b", r"\bbohužiaľ\b"]
TEST = [r"\bassessment\b", r"online test", r"coding (?:challenge|test)", r"technical (?:test|exercise|assignment|task)",
        r"case study", r"\bhackerrank\b", r"\bcodility\b", r"test technique", r"\bquestionnaire\b"]
INVITATION = [r"invite you", r"like to (?:invite|meet|talk|speak|have a (?:call|chat))", r"schedule (?:an? )?(?:interview|call|meeting)",
              r"(?:interview|call|meeting) with (?:you|us|me)", r"would you be available", r"your availabilit",
              r"set up (?:an? )?(?:call|interview|meeting)", r"\bavailable for (?:an? )?(?:interview|call|chat)",
              r"vous rencontrer", r"convier", r"vos disponibilités", r"un entretien", r"\beinladen\b", r"vorstellungsgespräch",
              r"kennenlernen", r"\bintervju\b", r"\bhaastattelu\b", r"\bsollicitatiegesprek\b"]
ACCUSE = [r"thank(?:s| you) for (?:your )?(?:application|applying|your interest)", r"(?:we have|we've) received your",
          r"application (?:has been )?received", r"automatic reply", r"auto(?:matic)?[- ]?reply", r"out of (?:the )?office",
          r"réponse automatique", r"accusé de réception", r"nous avons bien reçu", r"\babsent\w*\b", r"abwesenheit",
          r"automatische antwort", r"vielen dank für ihre bewerbung", r"eingangsbestätigung", r"tack för din ansökan"]
ENTRETIEN_FAIBLE = [r"\binterview\b", r"\bcall\b", r"\bmeeting\b", r"\bteams\b", r"\bzoom\b", r"google meet", r"\bentretien\b",
                    r"\bvisio\b", r"\bgespräch\b"]


def classer(objet, texte, entetes):
    """→ (classement proposé ou None, sûr: bool, raison)."""
    t = f"{objet}\n{texte}"
    auto = (entetes.get("Auto-Submitted", "no").strip().lower() not in ("", "no")
            or entetes.get("X-Autoreply") or entetes.get("X-Autorespond")
            or entetes.get("Precedence", "").strip().lower() in ("auto_reply", "auto-reply"))
    if _cherche(OFFRE, t):
        return "Offre", False, "parle d'une offre de stage"
    if _cherche(REFUS, t):
        return "Refus", False, "formule de refus"
    if _cherche(TEST, t):
        return "Test", False, "parle d'un test ou d'une évaluation"
    if _cherche(INVITATION, t):
        return "Entretien", False, "propose un échange ou un entretien"
    if auto:
        return "Automatique", True, "réponse automatique (en-tête du message)"
    if _cherche(ACCUSE, t):
        return "Automatique", False, "ressemble à un accusé de réception"
    if _cherche(ENTRETIEN_FAIBLE, t):
        return "Entretien", False, "évoque un entretien ou un appel"
    return None, False, "à lire"


# ---------------------------------------------------------------- relève IMAP

def _boite_tous(M):
    """Dossier « Tous les messages » de Gmail (\\All), sinon INBOX."""
    try:
        typ, lignes = M.list()
        for l in lignes or []:
            s = l.decode("utf-8", "replace") if isinstance(l, bytes) else str(l)
            if "\\All" in s:
                m = re.search(r'"([^"]+)"\s*$', s) or re.search(r"(\S+)\s*$", s)
                if m:
                    return m.group(1)
    except Exception:
        pass
    return "INBOX"


def _reponses_fetch(data):
    """Paires (uid, octets) d'une réponse FETCH d'imaplib."""
    for item in data or []:
        if isinstance(item, tuple) and len(item) >= 2:
            m = re.search(rb"UID (\d+)", item[0])
            if m:
                yield int(m.group(1)), item[1]


def notifier(titre, texte):
    import systeme as S
    S.notifier(titre, texte)


def relever(conf, avertir=True, imap=None):
    """Une relève. Renvoie le nombre de nouveaux messages rattachés. `imap` sert aux tests."""
    import messagerie as MS
    if imap is None and MS.fournisseur(conf) == "microsoft":
        return relever_microsoft(avertir)
    adresse, mdp = conf.get("GMAIL_ADRESSE", ""), conf.get("GMAIL_MOT_DE_PASSE_APPLICATION", "")
    if not (adresse and mdp):
        return 0
    if not _releve.acquire(timeout=90):
        return 0
    try:
        reg = R.charger()
        envois = [c["date_envoi"][:10] for c in reg if c.get("statut") in SUIVIES and c.get("date_envoi")]
        if not envois:
            with _fichiers:
                _maj_etat(derniere_releve=dt.datetime.now().isoformat(timespec="seconds"), erreur=None)
            return 0
        depuis = dt.date.fromisoformat(min(envois)) - dt.timedelta(days=1)
        e = etat()
        try:
            M = imap or imaplib.IMAP4_SSL("imap.gmail.com", 993, ssl_context=ssl.create_default_context(), timeout=40)
            try:
                M.login(adresse, mdp)
                boite = _boite_tous(M)
                M.select('"%s"' % boite.replace('"', ""), readonly=True)
                uv = (M.response("UIDVALIDITY")[1] or [None])[0]
                uv = uv.decode() if isinstance(uv, bytes) else uv
                dernier = e.get("dernier_uid", 0) if e.get("uidvalidity") == uv else 0
                critere = f"UID {dernier + 1}:*" if dernier else f"SINCE {depuis.day:02d}-{MOIS[depuis.month - 1]}-{depuis.year}"
                typ, d = M.uid("SEARCH", None, critere)
                uids = sorted(int(x) for x in (d[0] or b"").split() if int(x) > dernier)
                nouveaux = _traiter(M, uids, reg, adresse)
                with _fichiers:
                    _maj_etat(uidvalidity=uv, dernier_uid=max([dernier] + uids),
                              derniere_releve=dt.datetime.now().isoformat(timespec="seconds"), erreur=None)
            finally:
                try:
                    M.logout()
                except Exception:
                    pass
        except imaplib.IMAP4.error as ex:
            msg = str(ex)
            if "AUTHENTICATIONFAILED" in msg.upper() or "Invalid credentials" in msg:
                msg = "Gmail refuse la connexion : le mot de passe d'application a peut-être été révoqué (page Réglages)."
            with _fichiers:
                _maj_etat(erreur=msg[:300], derniere_releve=dt.datetime.now().isoformat(timespec="seconds"))
            return 0
        except Exception as ex:
            with _fichiers:
                _maj_etat(erreur=f"Relève impossible : {ex}"[:300], derniere_releve=dt.datetime.now().isoformat(timespec="seconds"))
            return 0
    finally:
        _releve.release()

    if avertir:
        _avertir(nouveaux)
    return len(nouveaux)


def _avertir(nouveaux):
    a_lire = [n for n in nouveaux if n["statut"] == "nouvelle"]
    if len(a_lire) == 1:
        n = a_lire[0]
        notifier("Stage Agent", f"{n['entreprise']} a répondu" + (f" ({n['classement_auto']})" if n["classement_auto"] else ""))
    elif a_lire:
        notifier("Stage Agent", f"{len(a_lire)} nouvelles réponses : " + ", ".join(sorted({n['entreprise'] for n in a_lire})))


def relever_microsoft(avertir=True):
    """Relève dans la boîte Microsoft 365 (Outlook) de l'école, par Microsoft Graph, en lecture seule."""
    import messagerie as MS
    from email.utils import format_datetime
    if not _releve.acquire(timeout=90):
        return 0
    try:
        reg = R.charger()
        envois = [c["date_envoi"][:10] for c in reg if c.get("statut") in SUIVIES and c.get("date_envoi")]
        horodatage = dt.datetime.now().isoformat(timespec="seconds")
        if not envois:
            with _fichiers:
                _maj_etat(derniere_releve=horodatage, erreur=None)
            return 0
        e = etat()
        depuis = e.get("ms_depuis") or (dt.date.fromisoformat(min(envois)) - dt.timedelta(days=1)).isoformat() + "T00:00:00Z"
        try:
            messages = MS.lire_messages_microsoft(depuis)
        except MS.ErreurMessagerie as ex:
            with _fichiers:
                _maj_etat(erreur=str(ex)[:300], derniere_releve=horodatage)
            return 0
        moi = (MS.adresse() or "").lower()
        connus = {r["message_id"] for r in charger()}
        nouveaux, plus_recent = [], depuis
        for m in messages:
            plus_recent = max(plus_recent, m.get("receivedDateTime") or plus_recent)
            exp = ((m.get("from") or {}).get("emailAddress") or {})
            adr, nom = (exp.get("address") or "").lower(), exp.get("name") or ""
            mid = m.get("internetMessageId") or f"<graph-{m.get('id', '')[:40]}@outlook>"
            if adr == moi or mid in connus:
                continue
            try:
                quand = dt.datetime.fromisoformat((m.get("receivedDateTime") or "").replace("Z", "+00:00"))
            except ValueError:
                quand = dt.datetime.now(dt.timezone.utc)
            entetes = {"From": f"{nom} <{adr}>", "Date": format_datetime(quand), "Subject": m.get("subject") or ""}
            c, comment = rattacher(entetes, reg, conversation_id=m.get("conversationId"))
            if not c:
                continue
            corps = sans_citation(((m.get("body") or {}).get("content") or "").replace("\r\n", "\n"))[:MAX_CORPS]
            objet = m.get("subject") or ""
            classement, sur, raison = classer(objet, corps, {})
            nouveaux.append({
                "id": hashlib.sha1(mid.encode()).hexdigest()[:12], "message_id": mid,
                "candidature_id": c["id"], "entreprise": c["entreprise"], "rattachement": comment,
                "de": adr, "de_nom": nom, "objet": objet[:300], "date": quand.astimezone().isoformat(timespec="minutes"),
                "repondre_a": next((x["emailAddress"]["address"] for x in m.get("replyTo") or []
                                    if (x.get("emailAddress") or {}).get("address")), adr),
                "recu_le": dt.datetime.now().isoformat(timespec="minutes"), "corps": corps,
                "pieces": ["pièce jointe"] if m.get("hasAttachments") else [], "lien": m.get("webLink"),
                "classement_auto": classement, "raison": raison, "statut": "nouvelle", "classement": None, "auto": False})
        nouveaux = _enregistrer(nouveaux)
        with _fichiers:
            _maj_etat(ms_depuis=plus_recent, derniere_releve=horodatage, erreur=None)
    finally:
        _releve.release()
    if avertir:
        _avertir(nouveaux)
    return len(nouveaux)


def _traiter(M, uids, reg, moi):
    connus = {r["message_id"] for r in charger()}
    candidats = []
    for i in range(0, len(uids), 200):
        lot = ",".join(str(u) for u in uids[i:i + 200])
        typ, data = M.uid("FETCH", lot, f"(UID BODY.PEEK[HEADER.FIELDS ({ENTETES})])")
        for uid, brut in _reponses_fetch(data):
            ent = email.message_from_bytes(brut)
            if parseaddr(_dec(ent.get("From", "")))[1].lower() == moi.lower():
                continue  # mes propres messages (envoyés)
            mid = (ent.get("Message-ID") or "").strip() or f"<uid-{uid}@gmail>"
            if mid in connus:
                continue
            c, comment = rattacher(ent, reg)
            if c:
                candidats.append((uid, mid, c, comment))

    nouveaux = []
    for uid, mid, c, comment in candidats:
        typ, data = M.uid("FETCH", str(uid), "(UID BODY.PEEK[]<0.3000000>)")
        brut = next((b for _, b in _reponses_fetch(data)), None)
        if not brut:
            continue
        msg = email.message_from_bytes(brut)
        texte, pieces = texte_et_pieces(msg)
        corps = sans_citation(texte)[:MAX_CORPS]
        objet = _dec(msg.get("Subject", ""))
        classement, sur, raison = classer(objet, corps, msg)
        nom, adr = parseaddr(_dec(msg.get("From", "")))
        try:
            date = parsedate_to_datetime(msg.get("Date")).astimezone().isoformat(timespec="minutes")
        except Exception:
            date = dt.datetime.now().isoformat(timespec="minutes")
        nouveaux.append({
            "id": hashlib.sha1(mid.encode()).hexdigest()[:12],
            "message_id": mid,
            "candidature_id": c["id"], "entreprise": c["entreprise"], "rattachement": comment,
            "de": adr, "de_nom": nom, "objet": objet[:300], "date": date,
            "repondre_a": parseaddr(_dec(msg.get("Reply-To", "")))[1] or adr,
            "recu_le": dt.datetime.now().isoformat(timespec="minutes"),
            "corps": corps, "pieces": pieces,
            "classement_auto": classement, "raison": raison,
            "statut": "traitée" if (sur and classement == "Automatique") else "nouvelle",
            "classement": "Automatique" if (sur and classement == "Automatique") else None,
            "auto": bool(sur and classement == "Automatique"),
        })
    return _enregistrer(nouveaux)


def _enregistrer(nouveaux):
    """Ajoute les nouveaux messages rattachés et note les accusés de réception sûrs."""
    if not nouveaux:
        return []
    with _fichiers:
        tout = charger()
        ids = {r["message_id"] for r in tout}
        nouveaux = [n for n in nouveaux if n["message_id"] not in ids]
        tout.extend(nouveaux)
        _ecrire(FICHIER, tout)
    # Accusés de réception sûrs : on note la réponse « Automatique » si rien n'était noté.
    autos = {n["candidature_id"]: n for n in nouveaux if n["auto"]}
    if autos:
        with R.verrou():
            reg2 = R.charger()
            for c in reg2:
                if c["id"] in autos and c.get("reponse", "Aucune") == "Aucune":
                    c["reponse"], c["date_reponse"] = "Automatique", autos[c["id"]]["date"][:10]
            R.sauver(reg2)
    return nouveaux


# ---------------------------------------------------------------- actions depuis l'app

def classer_manuellement(rid, classement, candidature_id=None):
    """L'élève valide (ou corrige) le classement d'un message. Met à jour la candidature."""
    if classement not in R.REPONSES[1:]:
        raise ValueError("Classement inconnu")
    with _fichiers:
        tout = charger()
        r = next((x for x in tout if x["id"] == rid), None)
        if not r:
            raise ValueError("Message introuvable")
        cid = candidature_id or r["candidature_id"]
        with R.verrou():
            reg = R.charger()
            c = next((x for x in reg if x["id"] == cid), None)
            if not c:
                raise ValueError("Candidature introuvable")
            actuelle = c.get("reponse", "Aucune")
            if not (classement == "Automatique" and actuelle not in ("Aucune", "Automatique")):
                c["reponse"] = classement
                c["date_reponse"] = (r.get("date") or dt.date.today().isoformat())[:10]
            R.sauver(reg)
        r.update(statut="traitée", classement=classement, candidature_id=cid, entreprise=c["entreprise"],
                 traite_le=dt.datetime.now().isoformat(timespec="minutes"))
        _ecrire(FICHIER, tout)
    return r, c


def changer_statut(rid, statut):
    if statut not in ("ignorée", "nouvelle"):
        raise ValueError("Statut inconnu")
    with _fichiers:
        tout = charger()
        r = next((x for x in tout if x["id"] == rid), None)
        if not r:
            raise ValueError("Message introuvable")
        r["statut"] = statut
        if statut == "nouvelle":
            r["classement"] = None
        _ecrire(FICHIER, tout)
    return r


SANS_REPONSE = re.compile(r"(?:no|ne|not|do[-_.]?not|donot)[-_.]?(?:reply|respond|repondre|pas[-_.]?repondre)|noreply|mailer-daemon|postmaster", re.I)


def adresse_reponse(r):
    """Adresse à laquelle répondre, ou « » si l'expéditeur n'accepte pas de réponse (no-reply…)."""
    a = (r.get("repondre_a") or r.get("de") or "").strip()
    return "" if "@" not in a or SANS_REPONSE.search(a.split("@")[0]) else a


def noter(rid, **valeurs):
    """Ajoute des informations à un message (ex. la réponse envoyée)."""
    with _fichiers:
        tout = charger()
        for r in tout:
            if r["id"] == rid:
                r.update(valeurs)
        _ecrire(FICHIER, tout)


def reponse_en_attente(cid):
    """Vrai si un vrai message (pas un accusé automatique) attend pour cette candidature."""
    return any(r["candidature_id"] == cid and r["statut"] == "nouvelle" and r.get("classement_auto") != "Automatique"
               for r in charger())


def boucle(lire_config):
    """Thread de fond du serveur : une relève au démarrage puis toutes les 15 minutes."""
    reveil.wait(30)
    while True:
        reveil.clear()
        try:
            relever(lire_config())
        except Exception as ex:  # ne jamais tuer le serveur
            sys.stderr.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] relève : {ex}\n")
        reveil.wait(INTERVALLE)


if __name__ == "__main__":
    for r in charger():
        print(f"{r['date'][:16]} | {r['entreprise']} | {r['statut']} | {r.get('classement') or r.get('classement_auto')} | {r['objet']}")
