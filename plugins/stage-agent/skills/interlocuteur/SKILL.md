---
name: interlocuteur
description: Trouve 1 à 3 interlocuteurs LinkedIn (recrutement ou équipe visée) pour une candidature, à partir d'informations professionnelles publiques, et les enregistre dans l'application. L'élève envoie lui-même la demande de connexion. Argument : identifiant de la candidature.
argument-hint: <id-candidature>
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

Suis la section « Trouver un interlocuteur (LinkedIn) » de `${CLAUDE_PLUGIN_ROOT}/app/INSTRUCTIONS_AGENT.md`
pour la candidature $ARGUMENTS. Ne te connecte pas à LinkedIn et n'envoie rien : l'élève ouvrira le
profil depuis l'application, avec la note déjà copiée.
