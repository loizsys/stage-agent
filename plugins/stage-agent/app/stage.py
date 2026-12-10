#!/usr/bin/env python3
"""Point d'entrée unique de Stage Agent (Mac, Windows, Linux) : `python stage.py <outil> [arguments]`.

Outils de l'agent :
    registre …        candidatures (deja-vus, ajouter, preparations, plans, lettre, retoucher, export, resume)
    profil            critères de recherche de l'élève
    profil definir <fichier.json>   enregistre identité et/ou critères (fusion + validation)
    veille …          entreprises surveillées (liste, a-verifier, ajouter, noter)
    coutvie …         fiches coût de la vie (manquants, voir, ajouter)
    candidat          identité de l'élève + sa fiche candidat (donnees/candidat.md)
    cv                texte du CV de l'élève
    modele            texte du modèle de lettre (la forme à reproduire)
    dossier           dossier de travail de l'élève

Outils d'installation et d'usage :
    installer <dossier>   crée l'espace de travail et le mémorise (~/.stage-agent/dossier.txt)
    ouvrir                démarre l'application et l'ouvre dans le navigateur (= lancer)
    lancer …              démarrer / --statut / --arreter / --verifier
    sauvegarde …          sauvegarde du jour / restaurer <zip>
    commande              affiche la commande `stage` exacte à donner à l'agent
"""
import json
import os
import runpy
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import chemins as C  # noqa: E402

SCRIPTS = {"registre": "registre.py", "veille": "veille.py", "coutvie": "coutvie.py",
           "sauvegarde": "sauvegarde.py", "lancer": "lancer.py", "boite": "boite.py"}


def commande():
    return f'"{sys.executable}" "{os.path.join(ICI, "stage.py")}"'


def _candidat():
    import profil as P
    cand = P.charger()["candidat"]
    print(json.dumps(cand, ensure_ascii=False, indent=1))
    fiche = os.path.join(C.DONNEES, "candidat.md")
    if os.path.isfile(fiche):
        print("\n" + open(fiche, encoding="utf-8").read())
    else:
        print("\n(Pas encore de fiche candidat : donnees/candidat.md est à écrire à partir du CV.)")


def _cv():
    import profil as P
    import registre as R
    cand = P.charger()["candidat"]
    chemin = C.absolu(cand.get("cv_docx") or "documents/CV.docx")
    if not os.path.isfile(chemin):
        sys.exit(f"CV introuvable : {chemin}. Mets le CV Word de l'élève à cet endroit (page Réglages).")
    print(R.texte_docx(chemin))


def _modele():
    import lettre as L
    import registre as R
    chemin, perso = L.gabarit()
    print(f"(Modèle {'personnel' if perso else 'générique'} : {chemin})\n")
    print(R.texte_docx(chemin))
    if os.path.isfile(L.MA_LETTRE):
        print("\n----- Lettre écrite par l'élève (documents/ma-lettre.docx) -----")
        print("Sa police et ses marges sont reprises automatiquement. Inspire-toi de son ton et des faits qu'elle")
        print("contient (s'ils sont aussi dans le CV) ; ne recopie jamais ses phrases d'une entreprise à l'autre.\n")
        print(R.texte_docx(L.MA_LETTRE))


def _profil(args):
    import profil as P
    if args[:1] == ["definir"] and len(args) == 2:
        with open(args[1], encoding="utf-8") as f:
            d = json.load(f)
        actuel = P.charger()
        fusion = json.loads(json.dumps(actuel))
        for k, v in d.items():
            if isinstance(v, dict) and isinstance(fusion.get(k), dict):
                fusion[k].update(v)
            else:
                fusion[k] = v
        try:
            p = P.valider(fusion)
        except ValueError as e:
            sys.exit(f"Refusé : {e}")
        P.sauver(p)
        print("Profil enregistré.")
    else:
        print(json.dumps(P.charger(), ensure_ascii=False, indent=2))


def _installer(args):
    dossier = os.path.abspath(os.path.expanduser(args[0])) if args else C.ESPACE
    os.makedirs(os.path.dirname(C.POINTEUR), exist_ok=True)
    with open(C.POINTEUR, "w", encoding="utf-8") as f:
        f.write(dossier)
    os.environ["STAGE_AGENT_DOSSIER"] = dossier
    import importlib
    importlib.reload(C)
    C.preparer_espace()
    print(f"Espace de travail prêt : {dossier}")
    print(f"Commande de l'agent : {commande()}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "aide"):
        print(__doc__)
        sys.exit(0)
    outil, reste = sys.argv[1], sys.argv[2:]
    if outil in SCRIPTS:
        sys.argv = [SCRIPTS[outil]] + reste
        runpy.run_path(os.path.join(ICI, SCRIPTS[outil]), run_name="__main__")
    elif outil == "ouvrir":
        sys.argv = ["lancer.py"] + reste
        runpy.run_path(os.path.join(ICI, "lancer.py"), run_name="__main__")
    elif outil == "profil":
        _profil(reste)
    elif outil == "candidat":
        _candidat()
    elif outil == "cv":
        _cv()
    elif outil == "modele":
        _modele()
    elif outil == "dossier":
        print(C.PRIVE if "--prive" in reste else C.ESPACE)
    elif outil == "installer":
        _installer(reste)
    elif outil == "commande":
        print(commande())
    else:
        print(__doc__)
        sys.exit(f"Outil inconnu : {outil}")
