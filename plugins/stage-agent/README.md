# Stage Agent — recherche de stages à l'étranger, pour toute la classe

Stage Agent est un plugin pour Claude (onglet Code de l'application Claude, ou Claude Code). Il trouve
des stages à l'étranger selon ton profil, prépare tes lettres et tes mails, suit tes candidatures et
tes réponses, prépare tes entretiens et ton départ. **Rien ne part jamais sans ton clic.**

Chacun l'utilise avec **son propre abonnement Claude**, et **ses données restent sur son ordinateur**
(dossier `Documents/StageAgent`). Marche sur Mac et sur Windows.

## Installer (une seule fois, environ 15 minutes)

Il te faut : l'application Claude (claude.com/download) avec un abonnement qui donne accès à l'onglet
**Code**, et ton CV en Word (.docx).

> Stage Agent n'est pas dans le catalogue officiel : le chercher dans la barre de recherche des plugins
> ne donne rien. Il faut d'abord **ajouter son catalogue** (étape 1).

**1. Ajouter le plugin (2 minutes)**
- Dans l'application Claude : barre latérale › **Personnaliser** › **Plugins**
  (ou sur le web : https://claude.ai/customize/plugins).
- **Ajouter** › **Ajouter un marketplace** › colle `loizsys/stage-agent` › valide.
- **Stage Agent** apparaît dans la liste : ouvre-le et clique **Ajouter**.

**Sur Windows**, l'application n'a pas (encore) le bouton « Ajouter un marketplace » : fais cette étape
dans un **navigateur**, sur https://claude.ai/customize/plugins, connecté avec le même compte Claude. Le
plugin est lié à ton compte et arrive tout seul dans l'application (ferme-la et rouvre-la si besoin).

*Autre méthode* : dans une conversation de l'onglet Code, envoie `/plugin marketplace add loizsys/stage-agent`,
puis `/plugin install stage-agent@stage-agent`.

**2. Installation guidée**
- Ouvre une **nouvelle** conversation dans l'onglet **Code** (dossier au choix, par exemple Documents)
  et envoie `/stage-agent:installer`.
- Si la commande n'apparaît pas, envoie simplement :
  > Installe Stage Agent : https://github.com/loizsys/stage-agent
- Claude vérifie Python et les PDF, lit ton CV, remplit ton profil avec toi, te propose une
  **recherche automatique chaque matin** et ouvre l'application.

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

## Ce que ça consomme

Stage Agent utilise **ton abonnement Claude**, comme une conversation normale. Une session de
recherche complète (recherche web, vérifications, lettres) est longue : avec un abonnement Pro, elle
peut prendre une bonne part de ta limite d'usage du moment. Conseils :
- une recherche par jour suffit (la recherche automatique du matin, ou le bouton « Lancer une recherche ») ;
- 5 candidatures par session par défaut : la qualité compte plus que le volume (réglable dans Profil) ;
- si tu atteins ta limite, la recherche reprendra la fois suivante : rien n'est perdu.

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
