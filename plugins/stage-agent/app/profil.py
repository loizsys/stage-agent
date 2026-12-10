"""Profil de recherche de l'élève (donnees/profil.json) : identité, dates, domaines, pays, langues…

Modifié depuis l'application (page « Profil »), lu par l'agent de recherche.
"""
import copy
import datetime as dt
import json
import os

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins as C  # noqa: E402

RACINE = C.ESPACE
FICHIER = os.path.join(C.DONNEES, "profil.json")

DEFAUT = {
    "version": 1,
    "verifie": False,
    "stage": {"debut": "2027-06-14", "fin": "2027-09-05", "souplesse_jours": 7},
    "domaines": [
        "Automatisme & contrôle-commande (PLC, SCADA, IHM)",
        "Industrie 4.0, MES & IIoT",
        "Robotique & cobotique",
        "Aéronautique & drones",
        "Eau & environnement",
        "Énergie & renouvelables",
        "Génie industriel & Lean",
    ],
    "intitules": [
        "Automation Engineering Intern",
        "Controls Engineering Intern",
        "PLC / SCADA Intern",
        "Commissioning Intern",
        "Industrial Engineering Intern",
        "Stagiaire automaticien",
    ],
    "pays": [
        "Belgique", "Suisse", "Luxembourg", "Irlande", "Royaume-Uni", "Allemagne", "Pays-Bas",
        "Espagne", "Portugal", "Italie", "Danemark", "Suède", "Finlande", "Norvège", "Canada",
    ],
    "langues": ["Anglais", "Français"],
    "pistes": {"offres": True, "spontanees": True, "portails": True},
    "tailles": ["Startup", "PME", "Grand groupe"],
    "exclusions": "Postes purement commerciaux. Offres qui demandent de l'argent ou des données bancaires.",
    "consignes": "",
    "par_session": 5,
    "plafond_jour": 15,
    # Qui est le candidat : en-tête des lettres, signature des mails, textes de l'application.
    "candidat": {
        "prenom": "", "nom": "", "email": "", "telephone": "", "adresse": ["", ""],
        "ville_depart": "", "linkedin": "", "ecole": "", "formation": "", "alternance": "",
        "intro_fr": "", "intro_en": "", "phrase_fr": "", "phrase_en": "",
        "cv_docx": "documents/CV.docx", "cv_pdf": "documents/CV.pdf",
    },
}

CHAMPS_CANDIDAT = {"prenom": 60, "nom": 60, "email": 120, "telephone": 40, "ville_depart": 80, "linkedin": 160,
                   "ecole": 120, "formation": 160, "alternance": 160, "cv_docx": 200, "cv_pdf": 200,
                   "intro_fr": 200, "intro_en": 200, "phrase_fr": 400, "phrase_en": 400}

LIMITES_LISTES = {"domaines": 40, "intitules": 30, "pays": 80, "langues": 10, "tailles": 5}


def charger():
    p = copy.deepcopy(DEFAUT)
    if os.path.exists(FICHIER):
        with open(FICHIER, encoding="utf-8") as f:
            lu = json.load(f)
        for k, v in lu.items():
            if isinstance(v, dict) and isinstance(p.get(k), dict):
                p[k].update(v)
            else:
                p[k] = v
    return p


def _texte(v, maxi):
    if not isinstance(v, str):
        raise ValueError("Texte attendu")
    return v.strip()[:maxi]


def valider(d):
    """Nettoie un profil envoyé par l'application. Lève ValueError si invalide."""
    p = charger()
    s = d.get("stage", {})
    debut = dt.date.fromisoformat(s.get("debut", p["stage"]["debut"]))
    fin = dt.date.fromisoformat(s.get("fin", p["stage"]["fin"]))
    if fin <= debut:
        raise ValueError("La date de fin doit être après la date de début")
    p["stage"] = {"debut": debut.isoformat(), "fin": fin.isoformat(),
                  "souplesse_jours": max(0, min(60, int(s.get("souplesse_jours", 7))))}
    for cle, maxi in LIMITES_LISTES.items():
        if cle in d:
            vals = [_texte(x, 120) for x in d[cle] if isinstance(x, str) and x.strip()]
            p[cle] = list(dict.fromkeys(vals))[:maxi]
    if not p["domaines"]:
        raise ValueError("Choisis au moins un domaine")
    if not p["pays"]:
        raise ValueError("Choisis au moins un pays")
    if "pistes" in d:
        p["pistes"] = {k: bool(d["pistes"].get(k, False)) for k in ("offres", "spontanees", "portails")}
        if not any(p["pistes"].values()):
            raise ValueError("Active au moins un type de piste")
    for cle, maxi in (("exclusions", 1500), ("consignes", 3000)):
        if cle in d:
            p[cle] = _texte(d[cle], maxi)
    if isinstance(d.get("candidat"), dict):
        cd = d["candidat"]
        for cle, maxi in CHAMPS_CANDIDAT.items():
            if cle in cd:
                p["candidat"][cle] = _texte(cd[cle], maxi)
        if isinstance(cd.get("adresse"), list):
            p["candidat"]["adresse"] = [_texte(x, 120) for x in cd["adresse"][:3] if isinstance(x, str)]
        for cle in ("cv_docx", "cv_pdf"):
            if ".." in p["candidat"][cle].replace("\\", "/").split("/"):
                raise ValueError("Chemin de CV invalide")
    p["par_session"] = max(1, min(20, int(d.get("par_session", p["par_session"]))))
    p["plafond_jour"] = max(1, min(50, int(d.get("plafond_jour", p["plafond_jour"]))))
    p["verifie"] = True
    return p


def sauver(p):
    os.makedirs(os.path.dirname(FICHIER), exist_ok=True)
    tmp = FICHIER + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
    os.replace(tmp, FICHIER)


if __name__ == "__main__":  # pour l'agent : affiche le profil courant
    print(json.dumps(charger(), ensure_ascii=False, indent=2))
