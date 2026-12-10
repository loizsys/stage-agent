---
name: depart
description: Prépare le plan de départ d'une offre acceptée (budget, logement pour les dates du stage, trajet, calendrier) sans rien réserver ni payer. Argument : identifiant de la candidature.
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

Suis la section « Plan de départ » de `${CLAUDE_PLUGIN_ROOT}/app/INSTRUCTIONS_AGENT.md` pour la
candidature $ARGUMENTS, en commençant par `stage registre plans $ARGUMENTS`. Ne réserve rien, ne paie
rien, ne contacte personne.
