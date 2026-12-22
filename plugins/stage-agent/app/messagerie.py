"""Messagerie de Stage Agent : configuration, envoi et connexion, pour trois modes.

- « microsoft » : compte Microsoft 365 de l'école (Outlook). Connexion par la page Microsoft de l'école
  (OAuth 2.0 avec PKCE, application publique : aucun secret, aucun mot de passe stocké). Envoi et
  lecture par Microsoft Graph. Il faut un identifiant d'application (Client ID) enregistré par le
  service informatique de l'école : il est fourni dans modeles/ecole.json, ou dans la config.
- « gmail » : adresse Gmail + mot de passe d'application (SMTP pour l'envoi, IMAP pour la relève).
- « manuel » : rien n'est envoyé par l'app ; elle prépare le mail dans Outlook web ou la messagerie.

Rien ne part jamais sans un clic de l'élève : ce module ne fait qu'exécuter un envoi déjà confirmé.
"""
import base64
import datetime as dt
import hashlib
import json
import mimetypes
import os
import re
import secrets
import smtplib
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins as C  # noqa: E402

JETON_MS = C.JETON_MS
ECOLE = os.path.join(C.MODELES, "ecole.json")
GRAPH = "https://graph.microsoft.com/v1.0"
PORTEES = "offline_access User.Read Mail.Send Mail.Read"
_verrou = threading.Lock()
_attentes = {}   # state OAuth -> code_verifier (connexion en cours)


class ErreurMessagerie(Exception):
    pass


# ---------------------------------------------------------------- configuration (dossier privé, hors de Documents)

def lire_config():
    conf = {"FOURNISSEUR": "", "GMAIL_ADRESSE": "", "GMAIL_MOT_DE_PASSE_APPLICATION": "", "PORT": "8765",
            "MS_CLIENT_ID": "", "MS_TENANT": ""}
    if os.path.exists(C.CONFIG):
        with open(C.CONFIG, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if ligne and not ligne.startswith("#") and "=" in ligne:
                    k, v = ligne.split("=", 1)
                    conf[k.strip()] = v.strip().strip('"').strip("'")
    conf["GMAIL_MOT_DE_PASSE_APPLICATION"] = conf["GMAIL_MOT_DE_PASSE_APPLICATION"].replace(" ", "")
    return conf


def maj_config(**valeurs):
    """Met à jour quelques clés de la config sans effacer les autres."""
    with _verrou:
        conf = lire_config()
        conf.update({k: str(v) for k, v in valeurs.items()})
        lignes = ["# Configuration de Stage Agent (fichier privé : ne le partage pas).",
                  "# Modifiable depuis l'application, page Réglages."]
        lignes += [f"{k}={v}" for k, v in conf.items()]
        os.makedirs(os.path.dirname(C.CONFIG), exist_ok=True)
        tmp = C.CONFIG + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("\n".join(lignes) + "\n")
        os.replace(tmp, C.CONFIG)


def ecole():
    """Réglages communs à la classe (modeles/ecole.json), surchargés par la config de l'élève."""
    try:
        with open(ECOLE, encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        e = {}
    conf = lire_config()
    ms = dict(e.get("microsoft") or {})
    if conf.get("MS_CLIENT_ID"):
        ms["client_id"] = conf["MS_CLIENT_ID"]
    if conf.get("MS_TENANT"):
        ms["tenant"] = conf["MS_TENANT"]
    e["microsoft"] = ms
    return e


def microsoft_configure():
    return bool(ecole()["microsoft"].get("client_id"))


def gmail_pret(conf):
    return bool(conf.get("GMAIL_ADRESSE") and conf.get("GMAIL_MOT_DE_PASSE_APPLICATION"))


def microsoft_connecte():
    j = _lire_jeton()
    return bool(j.get("refresh_token") or j.get("access_token"))


def fournisseur(conf=None):
    conf = conf or lire_config()
    choix = conf.get("FOURNISSEUR", "")
    if choix in ("microsoft", "gmail", "manuel"):
        return choix
    if microsoft_connecte():
        return "microsoft"
    if gmail_pret(conf):
        return "gmail"
    return "manuel"


def prete(conf=None):
    """Vrai si l'app peut envoyer elle-même (après le clic de l'élève)."""
    conf = conf or lire_config()
    f = fournisseur(conf)
    return (f == "microsoft" and microsoft_connecte()) or (f == "gmail" and gmail_pret(conf))


def adresse(conf=None):
    conf = conf or lire_config()
    f = fournisseur(conf)
    if f == "microsoft":
        return _lire_jeton().get("compte", "")
    if f == "gmail":
        return conf.get("GMAIL_ADRESSE", "")
    return ""


def etat_public():
    conf = lire_config()
    e = ecole()
    return {"fournisseur": fournisseur(conf), "prete": prete(conf), "adresse": adresse(conf),
            "microsoft_configure": microsoft_configure(), "microsoft_connecte": microsoft_connecte(),
            "gmail_pret": gmail_pret(conf), "gmail_adresse": conf.get("GMAIL_ADRESSE", ""),
            "ecole": e.get("nom", ""), "domaine_ecole": e.get("domaine", ""),
            "erreur_microsoft": _lire_jeton().get("erreur")}


# ---------------------------------------------------------------- HTTP (une seule fonction : facile à simuler en test)

def _requete(methode, url, donnees=None, entetes=None, formulaire=False, timeout=60):
    entetes = dict(entetes or {})
    corps = None
    if donnees is not None:
        if formulaire:
            corps = urllib.parse.urlencode(donnees).encode()
            entetes["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            corps = json.dumps(donnees).encode()
            entetes["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=corps, headers=entetes, method=methode)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            brut = r.read()
            return r.status, (json.loads(brut) if brut else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}


# ---------------------------------------------------------------- Microsoft : connexion OAuth (PKCE)

def _lire_jeton():
    try:
        with open(JETON_MS, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _ecrire_jeton(j):
    os.makedirs(os.path.dirname(JETON_MS), exist_ok=True)
    tmp = JETON_MS + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(j, f)
    os.replace(tmp, JETON_MS)


def _autorite():
    ms = ecole()["microsoft"]
    if not ms.get("client_id"):
        raise ErreurMessagerie("La connexion Microsoft de l'école n'est pas encore configurée (identifiant "
                               "d'application à obtenir auprès du service informatique).")
    return ms["client_id"], f"https://login.microsoftonline.com/{ms.get('tenant') or 'organizations'}/oauth2/v2.0"


def redirection(port):
    return f"http://localhost:{port}/auth/microsoft"


def url_connexion(port, indice_compte=""):
    """Adresse de la page de connexion Microsoft (l'élève s'y connecte avec son compte de l'école)."""
    client_id, base = _autorite()
    verificateur = secrets.token_urlsafe(64)[:96]
    defi = base64.urlsafe_b64encode(hashlib.sha256(verificateur.encode()).digest()).rstrip(b"=").decode()
    etat = secrets.token_urlsafe(24)
    _attentes[etat] = (verificateur, time.time())
    params = {"client_id": client_id, "response_type": "code", "redirect_uri": redirection(port),
              "response_mode": "query", "scope": PORTEES, "state": etat,
              "code_challenge": defi, "code_challenge_method": "S256", "prompt": "select_account"}
    if indice_compte:
        params["login_hint"] = indice_compte
    return f"{base}/authorize?" + urllib.parse.urlencode(params)


def terminer_connexion(port, code, etat):
    attente = _attentes.pop(etat, None)
    if not attente or time.time() - attente[1] > 900:
        raise ErreurMessagerie("Connexion expirée ou inconnue : recommence depuis la page Réglages.")
    client_id, base = _autorite()
    statut, r = _requete("POST", f"{base}/token", {
        "client_id": client_id, "grant_type": "authorization_code", "code": code,
        "redirect_uri": redirection(port), "code_verifier": attente[0], "scope": PORTEES}, formulaire=True)
    if statut != 200 or "access_token" not in r:
        raise ErreurMessagerie("Microsoft a refusé la connexion : " + str(r.get("error_description") or r.get("error") or statut)[:300])
    j = {"access_token": r["access_token"], "refresh_token": r.get("refresh_token", ""),
         "expire": time.time() + int(r.get("expires_in", 3600)) - 120}
    _ecrire_jeton(j)
    statut, moi = _requete("GET", GRAPH + "/me?$select=mail,userPrincipalName,displayName",
                           entetes={"Authorization": "Bearer " + j["access_token"]})
    j["compte"] = (moi.get("mail") or moi.get("userPrincipalName") or "") if statut == 200 else ""
    j["nom"] = moi.get("displayName", "") if statut == 200 else ""
    _ecrire_jeton(j)
    maj_config(FOURNISSEUR="microsoft")
    return j["compte"]


def deconnecter_microsoft():
    if os.path.exists(JETON_MS):
        os.remove(JETON_MS)
    if lire_config().get("FOURNISSEUR") == "microsoft":
        maj_config(FOURNISSEUR="")


def _jeton_valide():
    with _verrou:
        j = _lire_jeton()
        if not j:
            raise ErreurMessagerie("Microsoft n'est pas connecté (page Réglages).")
        if j.get("access_token") and time.time() < j.get("expire", 0):
            return j["access_token"]
        if not j.get("refresh_token"):
            raise ErreurMessagerie("Connexion Microsoft expirée : reconnecte-toi (page Réglages).")
        client_id, base = _autorite()
        statut, r = _requete("POST", f"{base}/token", {
            "client_id": client_id, "grant_type": "refresh_token", "refresh_token": j["refresh_token"],
            "scope": PORTEES}, formulaire=True)
        if statut != 200 or "access_token" not in r:
            j["erreur"] = "Connexion Microsoft expirée ou révoquée : reconnecte-toi (page Réglages)."
            j["access_token"], j["expire"] = "", 0
            _ecrire_jeton(j)
            raise ErreurMessagerie(j["erreur"])
        j.update(access_token=r["access_token"], expire=time.time() + int(r.get("expires_in", 3600)) - 120,
                 erreur=None)
        if r.get("refresh_token"):
            j["refresh_token"] = r["refresh_token"]
        _ecrire_jeton(j)
        return j["access_token"]


def graph(methode, chemin, donnees=None, entetes=None):
    """Appel Microsoft Graph (renouvelle le jeton si besoin). Lève ErreurMessagerie en cas d'échec."""
    url = chemin if chemin.startswith("http") else GRAPH + chemin
    for essai in (1, 2):
        e = dict(entetes or {}, Authorization="Bearer " + _jeton_valide())
        statut, r = _requete(methode, url, donnees, e)
        if statut == 401 and essai == 1:
            j = _lire_jeton()
            j["expire"] = 0
            _ecrire_jeton(j)
            continue
        if statut >= 400:
            msg = (r.get("error") or {}).get("message") if isinstance(r.get("error"), dict) else r.get("error")
            raise ErreurMessagerie(f"Microsoft a refusé la demande ({statut}) : {msg or 'erreur inconnue'}")
        return r
    raise ErreurMessagerie("Microsoft a refusé l'accès : reconnecte-toi (page Réglages).")


# ---------------------------------------------------------------- envoi

def _pieces_graph(pieces):
    out = []
    for p in pieces:
        chemin = C.absolu(p)
        with open(chemin, "rb") as f:
            contenu = f.read()
        if len(contenu) > 3_000_000:
            raise ErreurMessagerie(f"Pièce jointe trop lourde pour l'envoi direct (> 3 Mo) : {os.path.basename(p)}")
        out.append({"@odata.type": "#microsoft.graph.fileAttachment", "name": os.path.basename(chemin),
                    "contentType": mimetypes.guess_type(chemin)[0] or "application/octet-stream",
                    "contentBytes": base64.b64encode(contenu).decode()})
    return out


def _envoyer_microsoft(dest, objet, corps, pieces):
    brouillon = graph("POST", "/me/messages", {
        "subject": objet, "body": {"contentType": "Text", "content": corps},
        "toRecipients": [{"emailAddress": {"address": dest}}], "attachments": _pieces_graph(pieces)})
    graph("POST", f"/me/messages/{brouillon['id']}/send")
    return {"message_id": brouillon.get("internetMessageId"), "conversation_id": brouillon.get("conversationId")}


def _envoyer_gmail(conf, nom, dest, objet, corps, pieces, en_reponse_a=None):
    msg = EmailMessage()
    msg["From"] = f"{nom} <{conf['GMAIL_ADRESSE']}>"
    msg["To"] = dest
    msg["Subject"] = objet
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=conf["GMAIL_ADRESSE"].split("@")[1])
    if en_reponse_a:
        msg["In-Reply-To"] = en_reponse_a
        msg["References"] = en_reponse_a
    msg.set_content(corps)
    for p in pieces:
        chemin = C.absolu(p)
        ctype, _ = mimetypes.guess_type(chemin)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        with open(chemin, "rb") as f:
            msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(chemin))
    with smtp_gmail(conf["GMAIL_ADRESSE"], conf["GMAIL_MOT_DE_PASSE_APPLICATION"]) as s:
        s.send_message(msg)
    return {"message_id": msg["Message-ID"], "conversation_id": None}


def smtp_gmail(adresse_gmail, mdp):
    s = smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30)
    s.login(adresse_gmail, mdp)
    return s


def envoyer(nom, dest, objet, corps, pieces):
    """Envoie une candidature (déjà confirmée par l'élève). Renvoie {message_id, conversation_id}."""
    conf = lire_config()
    f = fournisseur(conf)
    if f == "microsoft":
        return _envoyer_microsoft(dest, objet, corps, pieces)
    if f == "gmail" and gmail_pret(conf):
        return _envoyer_gmail(conf, nom, dest, objet, corps, pieces)
    raise ErreurMessagerie("Aucune messagerie connectée : connecte ton compte de l'école (page Réglages), "
                           "ou envoie le mail toi-même puis clique « Envoyée à la main ».")


def relancer(nom, candidature, corps):
    """Relance dans le même fil que le mail envoyé, sans pièce jointe."""
    conf = lire_config()
    f = fournisseur(conf)
    objet = candidature["mail"]["objet"]
    objet = objet if objet.lower().startswith(("re:", "re :")) else "Re: " + objet
    if f == "microsoft":
        cid = candidature.get("conversation_id")
        if cid:
            filtre = urllib.parse.quote(f"conversationId eq '{cid}'")
            r = graph("GET", f"/me/mailFolders/sentitems/messages?$filter={filtre}&$select=id&$top=1")
            if r.get("value"):
                graph("POST", f"/me/messages/{r['value'][0]['id']}/reply", {"comment": corps})
                return
        return _envoyer_microsoft(candidature["email"], objet, corps, [])
    if f == "gmail" and gmail_pret(conf):
        return _envoyer_gmail(conf, nom, candidature["email"], objet, corps, [], candidature.get("message_id"))
    raise ErreurMessagerie("Aucune messagerie connectée (page Réglages).")


def objet_reponse(objet):
    """« AW: RE: Application… » → « Re: Application… » (sur une seule ligne)."""
    o = " ".join(str(objet or "").split())
    while True:
        n = re.sub(r"^(?:re|aw|sv|vs|antw|odp|rif|r|fwd?|tr|wg)\s*:\s*", "", o, flags=re.I)
        if n == o:
            return "Re: " + (o or "Internship application")
        o = n


def repondre(nom, dest, objet, corps, message_id):
    """Répond à un message reçu, dans le même fil et sans pièce jointe (déjà confirmé par l'élève)."""
    conf = lire_config()
    f = fournisseur(conf)
    objet = objet_reponse(objet)
    vrai_id = message_id if message_id and not message_id.startswith(("<uid-", "<graph-")) else None
    if f == "microsoft":
        if vrai_id:
            filtre = urllib.parse.quote("internetMessageId eq '" + vrai_id.replace("'", "''") + "'")
            r = graph("GET", f"/me/messages?$filter={filtre}&$select=id&$top=1")
            if r.get("value"):
                graph("POST", f"/me/messages/{r['value'][0]['id']}/reply", {"message": {
                    "toRecipients": [{"emailAddress": {"address": dest}}],
                    "body": {"contentType": "Text", "content": corps}}})
                return
        _envoyer_microsoft(dest, objet, corps, [])
        return
    if f == "gmail" and gmail_pret(conf):
        _envoyer_gmail(conf, nom, dest, objet, corps, [], vrai_id)
        return
    raise ErreurMessagerie("Aucune messagerie connectée (page Réglages).")


def lien_brouillon(dest, objet, corps):
    """Lien qui ouvre le mail tout prêt dans la messagerie web (mode manuel)."""
    domaine = ecole().get("domaine", "")
    adresse_eleve = adresse() or ""
    if fournisseur() == "gmail" or adresse_eleve.endswith("@gmail.com"):
        return "https://mail.google.com/mail/?" + urllib.parse.urlencode(
            {"view": "cm", "fs": "1", "to": dest, "su": objet, "body": corps})
    base = "https://outlook.office.com/mail/deeplink/compose?" if domaine or fournisseur() == "microsoft" \
        else "https://outlook.live.com/mail/deeplink/compose?"
    return base + urllib.parse.urlencode({"to": dest, "subject": objet, "body": corps}, quote_via=urllib.parse.quote)


def lire_messages_microsoft(depuis_iso, max_pages=20):
    """Messages de la boîte de réception reçus depuis une date (format ISO), du plus ancien au plus récent."""
    filtre = urllib.parse.quote(f"receivedDateTime ge {depuis_iso}")
    url = (f"{GRAPH}/me/mailFolders/inbox/messages?$filter={filtre}&$orderby=receivedDateTime"
           "&$select=id,internetMessageId,conversationId,subject,from,replyTo,receivedDateTime,body,hasAttachments,webLink&$top=50")
    tous = []
    for _ in range(max_pages):
        r = graph("GET", url, entetes={"Prefer": 'outlook.body-content-type="text"'})
        tous += r.get("value", [])
        url = r.get("@odata.nextLink")
        if not url:
            break
    return tous


def maintenant_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
