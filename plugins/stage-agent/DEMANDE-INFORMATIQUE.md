# Demande au service informatique — connexion de Stage Agent à Microsoft 365

À envoyer une seule fois, au nom de la classe (idéalement avec l'appui d'un enseignant).

> Objet : Inscription d'une application pour l'outil de recherche de stages de la classe
>
> Bonjour,
>
> Notre classe utilise Stage Agent, un outil qui tourne uniquement sur l'ordinateur de chaque élève
> et l'aide à préparer ses candidatures de stage à l'étranger. Chaque élève envoie ses candidatures
> depuis sa boîte de l'école, après validation, et l'outil repère les réponses des entreprises.
>
> Pourriez-vous inscrire une application dans Entra ID (Azure AD) avec les réglages suivants ?
> - type : client public (application mobile et de bureau), sans secret ;
> - URI de redirection : `http://localhost:8765/auth/microsoft` ;
> - « Autoriser les flux clients publics » : oui ;
> - autorisations déléguées Microsoft Graph : `User.Read`, `Mail.Send`, `Mail.Read`, `offline_access` ;
> - consentement administrateur accordé pour les élèves concernés (ou pour l'organisation).
>
> Les permissions sont déléguées : chaque élève n'accède qu'à sa propre boîte, avec ses propres
> droits, et peut révoquer l'accès à tout moment (vous aussi). Aucun mot de passe n'est stocké par
> l'outil : la connexion passe par la page Microsoft de l'école.
>
> Il nous faudrait en retour l'**identifiant de l'application (Client ID)**.
>
> Merci d'avance,

Une fois le Client ID reçu : le copier dans `app/modeles/ecole.json` (champ `client_id`), reconstruire
et republier le plugin. Toute la classe en profite à la mise à jour suivante. En attendant, un élève
peut aussi le coller dans sa propre config (`MS_CLIENT_ID=` dans le fichier `config.env` du dossier privé : `stage dossier --prive` l'affiche).
