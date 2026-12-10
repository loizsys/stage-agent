"""Tout ce qui dépend du système (Mac, Windows, Linux), au même endroit.

Presse-papiers, ouverture de fichiers ou de liens, notifications, verrou de fichier, ouverture de Claude.
Chaque fonction échoue sans bruit : l'application continue même si le système ne permet pas l'action.
"""
import os
import subprocess
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins as C  # noqa: E402

SANS_FENETRE = 0x08000000 if C.WINDOWS else 0   # CREATE_NO_WINDOW : pas de console qui clignote sous Windows


def _run(cmd, **k):
    try:
        return subprocess.run(cmd, capture_output=True, timeout=k.pop("timeout", 20), creationflags=SANS_FENETRE, **k)
    except Exception:
        return None


def copier(texte):
    """Copie le texte dans le presse-papiers. Renvoie True si ça a marché."""
    if C.MAC:
        r = _run(["pbcopy"], input=texte.encode("utf-8"))
    elif C.WINDOWS:
        # Set-Clipboard gère l'Unicode (clip.exe abîme les accents).
        r = _run(["powershell", "-NoProfile", "-Command", "$input | Set-Clipboard"], input=texte.encode("utf-8"))
    else:
        r = _run(["xclip", "-selection", "clipboard"], input=texte.encode("utf-8")) or \
            _run(["wl-copy"], input=texte.encode("utf-8"))
    return bool(r) and r.returncode == 0


def ouvrir(cible):
    """Ouvre un fichier, un dossier ou un lien avec l'application par défaut."""
    try:
        if C.WINDOWS:
            os.startfile(cible)  # noqa: S606 - ouverture locale voulue
            return True
        r = _run(["open" if C.MAC else "xdg-open", cible])
        return bool(r) and r.returncode == 0
    except Exception:
        return False


def ouvrir_claude():
    """Met l'application Claude au premier plan, si elle est installée."""
    if C.MAC:
        r = _run(["open", "-a", "Claude"])
        return bool(r) and r.returncode == 0
    if C.WINDOWS:
        try:
            os.startfile("claude://")  # protocole enregistré par l'application Claude
            return True
        except Exception:
            return False
    return False


def notifier(titre, texte):
    """Notification système discrète (ne bloque jamais)."""
    texte = texte[:200]
    if C.MAC:
        _run(["osascript", "-e", "on run argv", "-e",
              "display notification (item 2 of argv) with title (item 1 of argv) sound name \"Glass\"",
              "-e", "end run", titre, texte], timeout=10)
    elif C.WINDOWS:
        script = (
            "Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
            "$n.Icon = [System.Drawing.SystemIcons]::Information; $n.Visible = $true; "
            "$n.ShowBalloonTip(8000, $args[0], $args[1], 'Info'); Start-Sleep -Seconds 9; $n.Dispose()"
        )
        try:
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", script, titre, texte],
                             creationflags=SANS_FENETRE)
        except Exception:
            pass
    else:
        _run(["notify-send", titre, texte], timeout=10)


@contextmanager
def verrou_fichier(chemin):
    """Verrou exclusif entre processus (l'agent et le serveur écrivent les mêmes fichiers)."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "a+") as f:
        if C.WINDOWS:
            import msvcrt
            import time
            f.seek(0)
            for _ in range(600):           # jusqu'à 60 s
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.1)
            try:
                yield
            finally:
                f.seek(0)
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                except OSError:
                    pass
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
