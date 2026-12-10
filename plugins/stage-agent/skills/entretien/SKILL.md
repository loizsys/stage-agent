---
name: entretien
description: Prépare le dossier d'un entretien ou d'un test (fiche entreprise, questions probables, réponses tirées du CV, questions à poser), ou lance un entraînement oral avec l'élève. Argument : identifiant de la candidature, et « simulation » pour s'entraîner.
argument-hint: <id-candidature> [simulation]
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

Candidature : $ARGUMENTS (sans identifiant : `stage registre preparations` liste ceux qui attendent).

- **Dossier** : suis la section « Préparation d'entretien » de `${CLAUDE_PLUGIN_ROOT}/app/INSTRUCTIONS_AGENT.md`,
  en commençant par `stage registre preparations <id>`.
- **Simulation** (si l'argument contient « simulation ») : lis le dossier de préparation, `stage cv` et
  `stage candidat`, puis joue le recruteur en anglais simple, une question à la fois, 8 questions, et
  termine par un retour en français (points forts, phrases corrigées, réponses à améliorer).
