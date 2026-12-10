---
name: installer
description: Installe Stage Agent pour un élève (Python, PDF, dossier de travail, CV, profil, fiche candidat) puis ouvre l'application. À lancer une fois, ou pour réparer une installation.
disable-model-invocation: true
---

# Installer Stage Agent

Tu installes Stage Agent pour l'élève, pas à pas, en expliquant chaque étape en une phrase simple.
Demande l'accord de l'élève avant d'installer un logiciel. Ne demande jamais de mot de passe.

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

## Étapes

1. **Système et Python** : détecte le système (Mac ou Windows). Vérifie Python 3.9+.
   - Absent sous Windows : propose `winget install -e --id Python.Python.3.12`, puis rouvre un terminal.
   - Absent sur Mac : propose `xcode-select --install` (installe python3) ou l'installateur de python.org.
2. **Fuseaux horaires (Windows seulement)** : `py -3 -m pip install --user tzdata`.
3. **Vérification** : `stage lancer --verifier`. S'il manque de quoi faire les PDF (ni Word ni
   LibreOffice), propose LibreOffice : Windows `winget install -e --id TheDocumentFoundation.LibreOffice`,
   Mac `brew install --cask libreoffice` (ou le site libreoffice.org).
4. **Dossier de travail** : propose `Documents/StageAgent` dans le dossier personnel (ou celui qu'il
   préfère), puis `stage installer "<chemin>"`.
5. **CV** : demande le chemin de son CV en Word (.docx) et, s'il l'a, en PDF. Copie-les dans
   `documents/` du dossier de travail (garde leurs noms). Sans PDF, exporte-le avec Word ou LibreOffice
   (`soffice --headless --convert-to pdf`). Lis le CV (`stage cv`, ou le PDF avec ton outil de lecture).
6. **Identité et critères** : à partir du CV, propose et fais valider par l'élève : prénom, nom, e-mail
   de candidature (de préférence l'adresse de l'école), téléphone, adresse (2 lignes), ville de départ,
   école, formation, alternance éventuelle, deux présentations courtes (français et anglais) et deux
   présentations en une phrase. Demande ensuite les dates du stage, les domaines (par priorité), les
   pays et les intitulés de poste. Écris un JSON dans `donnees/a_ajouter/profil.json` avec les clés
   `candidat` (ajoute `cv_docx` et `cv_pdf` : chemins relatifs `documents/…`) et, si fournis, `stage`,
   `domaines`, `pays`, `intitules`, `langues`, puis `stage profil definir donnees/a_ajouter/profil.json`
   et supprime le JSON.
7. **Fiche candidat** : écris `donnees/candidat.md` (modèle ci-dessous) **uniquement avec des faits du
   CV** et ce que l'élève te dit. Note le niveau exact de chaque langue (pas de « courant » s'il n'est
   pas écrit).
8. **Sa lettre et sa signature (facultatif)** : demande-lui s'il a déjà écrit une lettre de motivation
   en Word. Si oui, copie-la en `documents/ma-lettre.docx` : Stage Agent reprend sa police et ses
   marges, et tu t'inspires de son ton. Sinon, pas de problème : le modèle fourni est utilisé. S'il a
   une image de sa signature, copie-la en `documents/signature.png`. Ne lui demande pas plus.
9. **Ouvrir l'application** : `stage ouvrir`. Montre-lui la page Profil, puis Réglages › Messagerie
   (« Compte de l'école » si l'école l'a activé, sinon « Manuel »).
10. **Recherche quotidienne (à proposer systématiquement)** : explique que Claude peut chercher de
    nouvelles offres tout seul chaque matin, sans rien envoyer, tant que l'application Claude est
    ouverte (sinon la recherche se fait à la prochaine ouverture). Demande s'il la veut et à quelle heure
    (8 h par défaut). Préviens-le qu'une recherche utilise une bonne part de sa limite d'usage
    Claude du moment (surtout avec un abonnement Pro) : c'est pour ça qu'une seule par jour suffit.
    S'il accepte :
    - si tu as un outil pour créer une tâche planifiée, crée « Recherche Stage Agent », tous les jours à
      l'heure choisie, avec pour consigne exacte : « Utilise la skill stage-agent:recherche (session de
      recherche Stage Agent complète, n'envoie rien). » (installation simple sans plugin : « Lis
      ~/.stage-agent/app/skills/recherche/SKILL.md et suis-le, en remplaçant ${CLAUDE_PLUGIN_ROOT} par
      ~/.stage-agent/app. ») ;
    - sinon, explique-lui comment la créer dans l'application Claude (section des tâches planifiées)
      avec cette consigne, ou qu'il pourra le faire plus tard avec le bouton « Programme la recherche
      quotidienne » de l'accueil de Stage Agent.
    Sans tâche planifiée, il lance `/stage-agent:recherche` (ou le bouton « Lancer une recherche ») quand
    il veut.

Termine par un récapitulatif en 5 lignes : dossier de travail, ce qui est prêt, ce qu'il reste à faire.

## Modèle de fiche candidat (`donnees/candidat.md`)

```
# Fiche candidat — Prénom Nom

## Formation et alternance
- …

## Expériences à mettre en avant (toutes dans le CV)
- …

## Langues
- Français : … — Anglais : niveau exact du CV (ne jamais écrire plus).

## Faits personnels utilisables
- …

## Signature des mails
Prénom Nom
Formation courte | École, ville, pays
e-mail · téléphone
```
