#!/usr/bin/env python3
"""Version de Stage Agent et vérification des mises à jour publiées.

La version installée est dans VERSION (écrit à la construction du plugin ; « dev » sinon).
Le dépôt GitHub du catalogue est dans modeles/publication.json. La dernière version publiée est lue
dans version.json à la racine du dépôt (fichier public, aucune donnée envoyée), au plus toutes les 6 h.
"""
import json
import os
import time
import urllib.request

import chemins as C

CACHE = os.path.join(C.dossier_application(), "mise-a-jour.json")
DELAI = 6 * 3600


def actuelle():
    try:
        with open(os.path.join(C.CODE, "VERSION"), encoding="utf-8") as f:
            return f.read().strip() or "dev"
    except OSError:
        return "dev"


def mode():
    """« plugin » (installé par Claude), « simple » (copie dans ~/.stage-agent/app) ou « dev »."""
    if actuelle() == "dev":
        return "dev"
    code = C.CODE.replace("\\", "/")
    if "/.claude/plugins/" in code:
        return "plugin"
    return "simple"


def publication():
    try:
        with open(os.path.join(C.MODELES, "publication.json"), encoding="utf-8") as f:
            p = json.load(f)
    except (OSError, ValueError):
        p = {}
    return {"depot": p.get("depot", ""), "branche": p.get("branche", "main"), "catalogue": p.get("catalogue", "stage-agent")}


def _tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return ()


def plus_recente(a, b):
    """Vrai si la version a est strictement plus récente que b."""
    ta, tb = _tuple(a), _tuple(b)
    return bool(ta and tb and ta > tb)


def derniere(forcer=False):
    pub = publication()
    if not pub["depot"]:
        return None
    try:
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
        if not forcer and cache.get("depot") == pub["depot"] and time.time() - cache.get("le", 0) < DELAI:
            return cache.get("info")
    except (OSError, ValueError):
        pass
    url = f"https://raw.githubusercontent.com/{pub['depot']}/{pub['branche']}/version.json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "stage-agent", "Cache-Control": "no-cache"})
        with urllib.request.urlopen(req, timeout=6) as r:
            info = json.loads(r.read().decode("utf-8"))
        info = {"version": str(info.get("version", "")), "date": str(info.get("date", ""))[:10],
                "nouveautes": [str(x)[:200] for x in info.get("nouveautes", [])][:8]}
    except Exception:
        return None
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump({"depot": pub["depot"], "le": time.time(), "info": info}, f)
    except OSError:
        pass
    return info


def etat(forcer=False):
    v = actuelle()
    pub = publication()
    d = derniere(forcer) if v != "dev" else None
    return {
        "actuelle": v,
        "derniere": d["version"] if d else None,
        "date": d["date"] if d else None,
        "nouveautes": d["nouveautes"] if d else [],
        "disponible": bool(d and plus_recente(d["version"], v)),
        "catalogue": pub["catalogue"],
        "mode": mode(),
        "lien": f"https://github.com/{pub['depot']}" if pub["depot"] else "",
        "commande": f"claude plugin update stage-agent@{pub['catalogue']}",
    }


if __name__ == "__main__":
    print(json.dumps(etat(forcer=True), ensure_ascii=False, indent=2))
