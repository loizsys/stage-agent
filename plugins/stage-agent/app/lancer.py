#!/usr/bin/env python3
"""Démarre (ou arrête) l'application Stage Agent en arrière-plan, sur Mac, Windows et Linux.

    python lancer.py                  démarre si besoin, puis ouvre http://127.0.0.1:8765 dans le navigateur
    python lancer.py --sans-navigateur
    python lancer.py --statut         dit si l'application tourne
    python lancer.py --arreter        arrête l'application
    python lancer.py --verifier       vérifie l'installation (Python, fuseaux horaires, PDF)

Le serveur tourne détaché : il continue après la fermeture du terminal ou de Claude.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins as C  # noqa: E402

PID = os.path.join(C.dossier_application(), "serveur.pid")
JOURNAL = os.path.join(C.dossier_application(), "journal.log")


def port():
    try:
        with open(C.CONFIG, encoding="utf-8") as f:
            for ligne in f:
                if ligne.strip().startswith("PORT="):
                    return int(ligne.split("=", 1)[1].strip())
    except (OSError, ValueError):
        pass
    return 8765


def url():
    return f"http://127.0.0.1:{port()}"


def tourne():
    try:
        with urllib.request.urlopen(url() + "/web/manifest.webmanifest", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def version_en_cours():
    """Version du serveur qui tourne (None s'il est trop ancien pour la donner)."""
    try:
        with urllib.request.urlopen(url() + "/api/version", timeout=2) as r:
            return json.loads(r.read().decode("utf-8")).get("version")
    except Exception:
        return None


def verifier():
    """Liste les problèmes d'installation (vide = tout va bien)."""
    problemes = []
    if sys.version_info < (3, 9):
        problemes.append(f"Python 3.9 ou plus récent est nécessaire (tu as {sys.version.split()[0]}).")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo("Europe/Paris")
    except Exception:
        problemes.append("Fuseaux horaires absents : lance « python -m pip install --user tzdata » "
                         "(nécessaire sous Windows).")
    import lettre as L
    if not (L._soffice() or (C.MAC and os.path.isdir("/Applications/Microsoft Word.app")) or C.WINDOWS):
        problemes.append("Ni Word ni LibreOffice : les lettres resteront en .docx. Installe LibreOffice "
                         "(gratuit) pour avoir des PDF.")
    return problemes


def demarrer():
    if tourne():
        import version as VER
        locale = VER.actuelle()
        if locale == "dev" or version_en_cours() == locale:
            return True
        # Le plugin a été mis à jour : on relance l'application avec le nouveau code.
        print(f"Nouvelle version {locale} installée : redémarrage de l'application…")
        arreter()
        for _ in range(20):
            if not tourne():
                break
            time.sleep(0.5)
        if tourne():
            print("L'ancienne version tourne encore : arrête-la (stage lancer --arreter) puis relance.")
            return True
    C.preparer_espace()
    os.makedirs(C.dossier_application(), exist_ok=True)
    journal = open(JOURNAL, "a", encoding="utf-8")
    options = {"cwd": C.CODE, "stdout": journal, "stderr": journal, "stdin": subprocess.DEVNULL}
    if C.WINDOWS:
        # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW : pas de fenêtre, survit au terminal
        options["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000
        executable = sys.executable.replace("python.exe", "pythonw.exe")
        if not os.path.isfile(executable):
            executable = sys.executable
    else:
        options["start_new_session"] = True
        executable = sys.executable
    env = dict(os.environ, STAGE_AGENT_DOSSIER=C.ESPACE, PYTHONUTF8="1")
    proc = subprocess.Popen([executable, os.path.join(C.CODE, "serveur.py")], env=env, **options)
    with open(PID, "w") as f:
        f.write(str(proc.pid))
    for _ in range(60):
        if tourne():
            return True
        if proc.poll() is not None:
            break
        time.sleep(0.5)
    return tourne()


def arreter():
    try:
        with open(PID) as f:
            pid = int(f.read().strip())
    except (OSError, ValueError):
        return False
    try:
        if C.WINDOWS:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, creationflags=0x08000000)
        else:
            os.kill(pid, 15)
    except Exception:
        return False
    os.remove(PID)
    return True


if __name__ == "__main__":
    C.preparer_espace()
    args = sys.argv[1:]
    if "--verifier" in args:
        p = verifier()
        print("Installation OK." if not p else "\n".join("- " + x for x in p))
        print(f"Dossier de travail : {C.ESPACE}")
        sys.exit(1 if p else 0)
    if "--statut" in args:
        print(f"Stage Agent tourne : {url()}" if tourne() else "Stage Agent est arrêté.")
        sys.exit(0)
    if "--arreter" in args:
        print("Stage Agent arrêté." if arreter() else "Rien à arrêter (ou arrêté par un autre moyen).")
        sys.exit(0)
    if demarrer():
        print(f"Stage Agent tourne : {url()}  (dossier : {C.ESPACE})")
        if "--sans-navigateur" not in args:
            webbrowser.open(url())
    else:
        print(f"Le démarrage a échoué. Journal : {JOURNAL}")
        sys.exit(1)
