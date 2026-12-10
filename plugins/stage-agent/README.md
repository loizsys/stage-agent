# Stage Agent — recherche de stages à l'étranger, pour toute la classe

Stage Agent est un plugin pour Claude (onglet Code de l'application Claude, ou Claude Code). Il trouve
des stages à l'étranger selon ton profil, prépare tes lettres et tes mails, suit tes candidatures et
tes réponses, prépare tes entretiens et ton départ. **Rien ne part jamais sans ton clic.**

Chacun l'utilise avec **son propre abonnement Claude**, et **ses données restent sur son ordinateur**
(dossier `Documents/StageAgent`). Marche sur Mac et sur Windows.

## Installer (une seule fois)

1. Ouvre l'application Claude, onglet **Code** (ou Claude Code dans un terminal).
2. Ajoute le catalogue de la classe, puis installe le plugin :
   ```
   /plugin marketplace add loizsys/stage-agent
   /plugin install stage-agent@stage-agent
   ```
   (Sans GitHub : décompresse le .zip reçu et, dans un terminal, lance
   `claude --plugin-dir chemin/vers/stage-agent/plugins/stage-agent`.)
3. Lance l'installation guidée : `/stage-agent:installer`. Claude vérifie Python et de quoi faire les
   PDF (Word ou LibreOffice), crée ton dossier, lit ton CV, remplit ton profil et ouvre l'application.

## Au quotidien

| Commande | Ce qu'elle fait |
|---|---|
| `/stage-agent:ouvrir` | Ouvre le tableau de bord (http://127.0.0.1:8765) |
| `/stage-agent:recherche` | Une session de recherche complète (aussi programmable chaque matin) |
| `/stage-agent:entretien <id>` | Dossier de préparation d'un entretien ; ajoute « simulation » pour t'entraîner |
| `/stage-agent:interlocuteur <id>` | Trouve qui contacter sur LinkedIn (tu envoies toi-même) |
| `/stage-agent:lettre <id> <demande>` | Retouche une lettre |
| `/stage-agent:depart <id>` | Plan de départ après une offre (budget, logement, trajet) |
| `/stage-agent:aides` | Aides financières à la mobilité |

Les boutons de l'application (« Lancer une recherche », « Préparer l'entretien »…) copient aussi la
demande : il suffit de la coller dans Claude.

## Messagerie

Dans l'application, page **Réglages › Messagerie** :
- **Compte de l'école** (recommandé) : « Se connecter avec Microsoft », avec ton compte de l'école.
  Envoi en un clic et relève des réponses. Disponible dès que le service informatique a validé
  l'application (voir `DEMANDE-INFORMATIQUE.md`).
- **Gmail** : avec un mot de passe d'application Google.
- **Manuel** : « Préparer dans Outlook » ouvre le mail tout prêt ; tu joins le CV et la lettre et tu envoies.

## Mises à jour

- **Automatique (conseillé)** : une fois, tape `/plugin`, onglet *Marketplaces*, choisis *stage-agent* et
  active la mise à jour automatique. Claude récupère ensuite les nouvelles versions tout seul.
- **Sinon** : l'application affiche un bandeau « Nouvelle version » ; suis ses deux étapes
  (`/plugin` › *Installed* › *stage-agent* › *Update now*, puis `/stage-agent:ouvrir`).

Tes données (profil, candidatures, lettres) ne sont jamais touchées par une mise à jour.
