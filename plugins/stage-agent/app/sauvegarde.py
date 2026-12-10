#!/usr/bin/env python3
"""Sauvegarde quotidienne de Stage Agent (données, lettres, documents) dans un zip.

Dossier : ~/Library/Application Support/StageAgent/sauvegardes/ (les 14 dernières sont gardées).
Les secrets (config de messagerie, jeton Microsoft) sont dans un dossier privé et ne sont JAMAIS sauvegardés.

    python3 agent/sauvegarde.py            crée la sauvegarde du jour si elle n'existe pas
    python3 agent/sauvegarde.py restaurer <fichier.zip>   restaure (l'état actuel est d'abord sauvegardé)
"""
import datetime as dt
import glob
import os
import sys
import threading
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import registre as R  # noqa: E402

import chemins as C  # noqa: E402

DOSSIER = os.path.join(C.dossier_application(), "sauvegardes")
CONTENU = ("donnees", "candidatures", "documents")
GARDER = 14
_verrou = threading.Lock()


def liste():
    return sorted(glob.glob(os.path.join(DOSSIER, "stage-agent-*.zip")))


def creer(forcer=False, suffixe=""):
    with _verrou:
        os.makedirs(DOSSIER, exist_ok=True)
        jour = dt.date.today().isoformat()
        nom = os.path.join(DOSSIER, f"stage-agent-{jour}{suffixe}.zip")
        if os.path.exists(nom) and not forcer:
            return nom
        tmp = nom + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for d in CONTENU:
                for racine, _, fichiers in os.walk(os.path.join(R.RACINE, d)):
                    for f in fichiers:
                        if f.endswith((".lock", ".tmp")) or f.startswith(".") or f in ("config.env", "microsoft.json"):
                            continue
                        chemin = os.path.join(racine, f)
                        z.write(chemin, os.path.relpath(chemin, R.RACINE))
        os.replace(tmp, nom)
        for ancien in liste()[:-GARDER]:
            os.remove(ancien)
        return nom


def etat():
    l = liste()
    return {"dossier": DOSSIER, "nombre": len(l),
            "derniere": os.path.basename(l[-1])[12:22] if l else None,
            "taille_mo": round(os.path.getsize(l[-1]) / 1e6, 1) if l else 0}


def restaurer(zip_chemin):
    creer(forcer=True, suffixe="-avant-restauration")  # filet de sécurité avant d'écraser
    with zipfile.ZipFile(zip_chemin) as z:
        for n in z.namelist():
            if n.startswith(CONTENU) and ".." not in n.split("/"):
                z.extract(n, R.RACINE)
    print("Restauré depuis", zip_chemin)


def boucle():
    """Thread du serveur : vérifie toutes les 6 h que la sauvegarde du jour existe."""
    import time
    time.sleep(60)
    while True:
        try:
            creer()
        except Exception as ex:
            sys.stderr.write(f"[{dt.datetime.now():%Y-%m-%d %H:%M}] sauvegarde : {ex}\n")
        time.sleep(6 * 3600)


if __name__ == "__main__":
    if sys.argv[1:2] == ["restaurer"] and len(sys.argv) == 3:
        restaurer(sys.argv[2])
    else:
        print(creer())
