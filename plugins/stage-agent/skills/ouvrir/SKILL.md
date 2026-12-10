---
name: ouvrir
description: Démarre l'application Stage Agent (tableau de bord des candidatures) et l'ouvre dans le navigateur. Utilise-la quand l'élève veut voir ses candidatures, ses réponses ou ses réglages.
---

## Lancer les outils de Stage Agent

1. **Python** : sur Mac ou Linux, `python3` ; sur Windows, `py -3` (sinon `python`). Garde celui dont
   `--version` répond 3.9 ou plus.
2. **Commande `stage`** : `<python> "${CLAUDE_PLUGIN_ROOT}/app/stage.py" <outil> …`
   (exemple Mac : `python3 "${CLAUDE_PLUGIN_ROOT}/app/stage.py" dossier`). Les consignes complètes sont
   dans `${CLAUDE_PLUGIN_ROOT}/app/INSTRUCTIONS_AGENT.md` : quand elles écrivent `stage …`, utilise
   cette commande.
3. **Dossier de travail** : `stage dossier` l'affiche ; place-toi dedans avant toute autre commande.
   S'il n'existe pas encore, propose `/stage-agent:installer`.
4. **Jamais d'envoi** : tu n'envoies aucun mail, ne remplis aucun formulaire et ne contactes personne.
   L'élève valide et envoie lui-même depuis l'application.

Lance `stage ouvrir`. Si le démarrage échoue, lance `stage lancer --verifier` et explique ce qui
manque (ou propose `/stage-agent:installer`). Pour l'arrêter : `stage lancer --arreter`.
L'application reste ouverte en arrière-plan à l'adresse affichée (par défaut http://127.0.0.1:8765) ;
on peut l'installer comme application depuis le navigateur.
