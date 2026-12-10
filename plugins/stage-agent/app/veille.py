#!/usr/bin/env python3
"""Veille : entreprises dont les stages d'été 2027 ne sont pas encore publiés (donnees/veille.json).

Commandes (pour l'agent) :
    python3 agent/veille.py liste                     toute la veille
    python3 agent/veille.py a-verifier                pistes actives non vérifiées depuis 7 jours
    python3 agent/veille.py ajouter <fichier.json>    ajoute une piste (refuse les doublons)
    python3 agent/veille.py noter <id> <statut> "<constat>" [--lien URL]
        statut : "Rien de neuf" | "Offre publiée" | "À surveiller"

Fichier à ajouter : {"entreprise": "…", "pays": "Finlande", "ville": "…", "lien": "page carrières",
                     "pourquoi": "…", "attendu": "janvier–février 2027"}
"""
import datetime as dt
import json
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registre as R  # noqa: E402

import chemins as C  # noqa: E402

FICHIER = os.path.join(C.DONNEES, "veille.json")
STATUTS = ["À surveiller", "Rien de neuf", "Offre publiée", "Archivée"]


def charger():
    try:
        with open(FICHIER, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return []


def sauver(v):
    tmp = FICHIER + f".{os.getpid()}.{threading.get_ident()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=2)
    os.replace(tmp, FICHIER)


def _propre(d, cle, n):
    return str(d.get(cle, "") or "").strip()[:n]


def ajouter(d):
    ent = _propre(d, "entreprise", 120)
    if not ent:
        raise ValueError("Nom d'entreprise manquant")
    lien = _propre(d, "lien", 500)
    if lien and not lien.startswith(("http://", "https://")):
        raise ValueError("Le lien doit commencer par https://")
    with R.verrou():
        v = charger()
        if any(x["entreprise"].lower() == ent.lower() and x["statut"] != "Archivée" for x in v):
            raise ValueError(f"{ent} est déjà dans la veille")
        item = {"id": f"{dt.date.today().isoformat()}-{R.slug(ent)}", "entreprise": ent,
                "pays": _propre(d, "pays", 60), "ville": _propre(d, "ville", 80), "lien": lien,
                "pourquoi": _propre(d, "pourquoi", 500), "attendu": _propre(d, "attendu", 80),
                "ajoute_le": dt.date.today().isoformat(), "derniere_verif": None, "statut": "À surveiller",
                "constat": "", "historique": []}
        v.append(item)
        sauver(v)
    return item


def noter(ident, statut, constat, lien=None):
    if statut not in STATUTS:
        raise ValueError(f"Statut : {STATUTS}")
    with R.verrou():
        v = charger()
        x = next((i for i in v if i["id"] == ident), None)
        if not x:
            raise ValueError("Piste introuvable")
        x["statut"], x["constat"] = statut, str(constat)[:600]
        x["derniere_verif"] = dt.date.today().isoformat()
        if lien and lien.startswith(("http://", "https://")):
            x["lien"] = lien[:500]
        x["historique"] = (x.get("historique", []) + [{"date": x["derniere_verif"], "statut": statut, "constat": x["constat"]}])[-10:]
        sauver(v)
    return x


def changer_statut(ident, statut):
    """Archiver / réactiver depuis l'app (ne compte pas comme une vérification)."""
    if statut not in ("Archivée", "À surveiller"):
        raise ValueError("Statut inconnu")
    with R.verrou():
        v = charger()
        x = next((i for i in v if i["id"] == ident), None)
        if not x:
            raise ValueError("Piste introuvable")
        x["statut"] = statut
        if statut == "À surveiller":
            x["derniere_verif"] = None  # à revoir dès la prochaine session
        sauver(v)
    return x


def a_verifier():
    limite = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    return [x for x in charger() if x["statut"] != "Archivée" and (x.get("derniere_verif") or "") <= limite]


if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[:1] == ["liste"]:
            for x in charger():
                print(f"{x['id']} | {x['entreprise']} ({x['pays']}) | {x['statut']} | vérifiée : {x['derniere_verif'] or 'jamais'} | {x['lien'] or 'lien à trouver'}")
        elif a[:1] == ["a-verifier"]:
            l = a_verifier()
            if not l:
                print("Rien à vérifier (tout a été vu il y a moins de 7 jours).")
            for x in l:
                print(f"- {x['id']} | {x['entreprise']} ({x['pays']} {x['ville']}) | attendu : {x['attendu'] or '?'} | "
                      f"{x['lien'] or 'page carrières à trouver'}\n  pourquoi : {x['pourquoi']}\n  dernier constat : {x['constat'] or '—'}")
        elif a[:1] == ["ajouter"] and len(a) == 2:
            with open(a[1], encoding="utf-8") as f:
                print("Ajoutée :", ajouter(json.load(f))["id"])
        elif a[:1] == ["noter"] and len(a) >= 4:
            lien = a[a.index("--lien") + 1] if "--lien" in a else None
            x = noter(a[1], a[2], a[3], lien)
            print(f"Noté : {x['entreprise']} → {x['statut']}")
        else:
            print(__doc__)
    except ValueError as e:
        sys.exit(f"Refusé : {e}")
