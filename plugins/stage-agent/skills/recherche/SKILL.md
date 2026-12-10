---
name: recherche
description: Session complète de recherche de stages à l'étranger pour l'élève (entretiens et offres en attente, veille, nouvelles pistes, lettres, compte rendu). Ajoute les candidatures « À valider » sans jamais rien envoyer.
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

1. Lis entièrement `${CLAUDE_PLUGIN_ROOT}/app/INSTRUCTIONS_AGENT.md` : ce sont tes consignes.
2. Lis `stage candidat`, `stage cv`, `stage profil` et le dernier compte rendu de `donnees/comptes-rendus/`.
3. Suis le « Déroulé d'une session » des consignes : entretiens et offres d'abord
   (`stage registre preparations`, `stage registre plans`), fiches pays (`stage coutvie manquants`),
   veille (`stage veille a-verifier`), puis une session de recherche et l'ajout des candidatures retenues.
4. Écris le compte rendu du jour et termine par un résumé court en français.

$ARGUMENTS
