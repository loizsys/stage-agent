"""Où vivent le code et les données de Stage Agent (Mac, Windows, Linux).

- Le CODE est ce dossier `agent/` : dans le plugin, il est remplacé à chaque mise à jour.
- L'ESPACE DE TRAVAIL de l'élève (ses données) est ailleurs et n'est jamais touché par une mise à jour :
    donnees/       profil, registre, réponses, veille, budget, config (identifiants de messagerie)
    candidatures/  lettres Word et PDF, dossiers d'entretien, plans de départ
    documents/     CV (Word + PDF), modèle de lettre, signature éventuelle

Choix de l'espace de travail, dans l'ordre :
1. la variable d'environnement STAGE_AGENT_DOSSIER ;
2. le dossier parent du code s'il contient déjà `donnees/` (installation d'origine, hors plugin) ;
3. le chemin écrit dans ~/.stage-agent/dossier.txt (créé à l'installation) ;
4. ~/Documents/StageAgent.
"""
import os
import platform
import shutil

CODE = os.path.dirname(os.path.abspath(__file__))
SYSTEME = platform.system()          # "Darwin", "Windows" ou "Linux"
MAC, WINDOWS = SYSTEME == "Darwin", SYSTEME == "Windows"
POINTEUR = os.path.join(os.path.expanduser("~"), ".stage-agent", "dossier.txt")


def _espace():
    env = os.environ.get("STAGE_AGENT_DOSSIER", "").strip()
    if env:
        return os.path.abspath(os.path.expanduser(env))
    parent = os.path.dirname(CODE)
    if os.path.isdir(os.path.join(parent, "donnees")):
        return parent
    if os.path.isfile(POINTEUR):
        with open(POINTEUR, encoding="utf-8") as f:
            chemin = f.read().strip()
        if chemin:
            return os.path.abspath(os.path.expanduser(chemin))
    return os.path.join(os.path.expanduser("~"), "Documents", "StageAgent")


ESPACE = _espace()
DONNEES = os.path.join(ESPACE, "donnees")
CANDIDATURES = os.path.join(ESPACE, "candidatures")
DOCUMENTS = os.path.join(ESPACE, "documents")
MODELES = os.path.join(CODE, "modeles")   # fichiers fournis avec le plugin (modèle de lettre générique…)


def dossier_application():
    """Dossier système de l'app (sauvegardes, journaux), hors de l'espace de travail."""
    if MAC:
        base = os.path.expanduser("~/Library/Application Support")
    elif WINDOWS:
        base = os.environ.get("APPDATA") or os.path.expanduser("~\\AppData\\Roaming")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "StageAgent")


def dossier_prive():
    """Dossier des secrets (config de messagerie, jeton Microsoft) : jamais dans Documents (souvent
    synchronisé avec OneDrive ou iCloud), jamais sauvegardé ni partagé."""
    if WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~\\AppData\\Local")
        return os.path.join(base, "StageAgent", "prive")
    return os.path.join(dossier_application(), "prive")


PRIVE = dossier_prive()
CONFIG = os.path.join(PRIVE, "config.env")
JETON_MS = os.path.join(PRIVE, "microsoft.json")


def preparer_espace():
    """Crée les dossiers de l'espace de travail et range les secrets dans le dossier privé
    (migration des anciennes versions : agent/config.env, donnees/config.env, donnees/microsoft.json)."""
    for d in (DONNEES, CANDIDATURES, DOCUMENTS, os.path.join(DONNEES, "a_ajouter"),
              os.path.join(DONNEES, "comptes-rendus")):
        os.makedirs(d, exist_ok=True)
    os.makedirs(PRIVE, exist_ok=True)
    if not WINDOWS:
        os.chmod(PRIVE, 0o700)
    for ancien, nouveau in ((os.path.join(CODE, "config.env"), CONFIG),
                            (os.path.join(DONNEES, "config.env"), CONFIG),
                            (os.path.join(DONNEES, "microsoft.json"), JETON_MS)):
        if os.path.isfile(ancien):
            if os.path.isfile(nouveau):
                os.remove(ancien)          # le dossier privé fait foi
            else:
                shutil.move(ancien, nouveau)
                if not WINDOWS:
                    os.chmod(nouveau, 0o600)


def relatif(chemin):
    """Chemin relatif à l'espace de travail, toujours avec des « / » (stocké dans le registre)."""
    return os.path.relpath(chemin, ESPACE).replace(os.sep, "/")


def absolu(rel):
    return os.path.join(ESPACE, *rel.split("/"))
