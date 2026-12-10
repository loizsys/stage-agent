# Stage Agent — recherche de stages à l'étranger, pour toute la classe

Stage Agent est un plugin pour Claude (onglet Code de l'application Claude, ou Claude Code). Il trouve
des stages à l'étranger selon ton profil, prépare tes lettres et tes mails, suit tes candidatures et
tes réponses, prépare tes entretiens et ton départ. **Rien ne part jamais sans ton clic.**

Chacun l'utilise avec **son propre abonnement Claude**, et **ses données restent sur son ordinateur**
(dossier `Documents/StageAgent`). Marche sur Mac et sur Windows.

## Installer (une seule fois, environ 15 minutes)

1. Installe l'application Claude (claude.com/download) et ouvre l'onglet **Code**.
2. Démarre une conversation (dossier au choix, par exemple Documents) et envoie :
   > Installe Stage Agent : https://github.com/loizsys/stage-agent
3. Claude t'explique quoi faire : à un moment, il te demandera de copier une commande `/plugin …`
   dans la zone de message ou de cliquer sur **+** › **Plugins**. Ensuite il vérifie Python et les PDF,
   lit ton CV, remplit ton profil avec toi, te propose une **recherche automatique chaque matin** et
   ouvre l'application.

Il te faut : un abonnement Claude qui donne accès à l'onglet Code, et ton CV en Word (.docx).

## Au quotidien

| Commande | Ce qu'elle fait |
|---|---|
| `/stage-agent:ouvrir` | Ouvre le tableau de bord (http://127.0.0.1:8765) |
| `/stage-agent:recherche` | Une session de recherche complète (programmable chaque matin : bouton « Programme la recherche quotidienne » de l'accueil) |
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
