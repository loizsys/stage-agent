# Installer ou mettre à jour Stage Agent — guide pour Claude

Ce fichier s'adresse à Claude. Un élève t'a donné le lien https://github.com/loizsys/stage-agent et
t'a demandé d'installer (ou de mettre à jour) Stage Agent. Suis ces étapes dans l'ordre et parle-lui
en français, simplement, une étape à la fois. Ne lui demande jamais de mot de passe. Demande son accord
avant d'installer un logiciel. Ce dépôt ne contient que du code : rien ne doit être envoyé ailleurs.

## 1. Installer le plugin

Le but : que le plugin `stage-agent` du catalogue `loizsys/stage-agent` soit installé pour
l'utilisateur (portée « user »). Essaie dans cet ordre et arrête-toi dès que ça marche.

**A. Avec la commande `claude`** (si `claude --version` répond) :

```
claude plugin install stage-agent --marketplace loizsys/stage-agent
```

**B. Sinon, l'élève ajoute le catalogue à la souris** (tu ne peux pas cliquer à sa place). Le plugin
n'est pas dans le catalogue officiel : le chercher dans la barre de recherche ne donne rien tant que
le catalogue `loizsys/stage-agent` n'est pas ajouté. Guide-le :
1. dans l'application Claude, barre latérale › **Personnaliser** (*Customize*) › **Plugins**
   (ou, dans un navigateur, https://claude.ai/customize/plugins) ;
2. bouton **Ajouter** (*Add*) › **Ajouter un marketplace** (*Add marketplace*) ;
3. coller `loizsys/stage-agent` et valider ;
4. **Stage Agent** apparaît dans la liste : l'ouvrir et cliquer **Ajouter** (*Add*).
Sur Windows, l'application n'a pas toujours le bouton « Ajouter un marketplace » : fais-lui faire ces
étapes dans un navigateur, sur https://claude.ai/customize/plugins (même compte Claude).
Le plugin est alors lié à son compte Claude. Dans l'onglet Code, il se charge à la conversation
suivante (ou après `/reload-plugins`).

**B bis. Ou avec deux commandes** à copier dans la zone de message, l'une après l'autre :

```
/plugin marketplace add loizsys/stage-agent
/plugin install stage-agent@stage-agent
```

Une fois installé, conseille-lui d'activer la mise à jour automatique si l'option existe chez lui
(`/plugin` › onglet *Marketplaces* › *stage-agent*). Sinon l'application affichera un bandeau quand
une nouvelle version sortira.

**C. Si les plugins ne sont pas disponibles chez lui** (option absente, erreur persistante), fais une
installation simple, sans plugin :
- télécharge https://github.com/loizsys/stage-agent/archive/refs/heads/main.zip dans un dossier
  temporaire vide et décompresse-le (Mac : `unzip` ; Windows : `Expand-Archive` dans PowerShell) ;
- copie le dossier `plugins/stage-agent` de l'archive vers `~/.stage-agent/app`
  (Windows : `%USERPROFILE%\.stage-agent\app`), en remplaçant l'ancien s'il existe. Ce dossier ne
  contient que du code : les données de l'élève sont ailleurs et ne sont jamais touchées.

## 2. Trouver le dossier du plugin

Les commandes `/stage-agent:…` n'apparaîtront qu'à la prochaine conversation (ou après
`/reload-plugins`). Pour continuer tout de suite, trouve le dossier installé, celui qui contient
`app/stage.py` et `skills/` :
- Mac : `find ~/.claude/plugins -path "*stage-agent*" -name stage.py -path "*/app/*" 2>/dev/null` ;
- Windows (PowerShell) : `Get-ChildItem $HOME\.claude\plugins -Recurse -Filter stage.py | Where-Object FullName -like "*stage-agent*\app\*"` ;
- installation simple (C) : `~/.stage-agent/app`.

S'il y en a plusieurs, prends la version la plus récente. Ce dossier (le parent de `app/`) est
`${CLAUDE_PLUGIN_ROOT}` dans les fichiers du plugin.

## 3. Installation guidée

Lis `skills/installer/SKILL.md` dans ce dossier et suis-le en remplaçant `${CLAUDE_PLUGIN_ROOT}` par le
chemin trouvé (et `{{COMMUN}}` éventuel par le bloc « Lancer les outils » qu'il contient). Il vérifie
Python et les PDF, crée le dossier de travail, lit le CV, remplit le profil et ouvre l'application.

Si l'élève avait déjà installé Stage Agent (`~/.stage-agent/dossier.txt` existe et le dossier qu'il
indique contient `donnees/profil.json`), ne refais pas l'installation guidée : lance seulement
`<python> "<dossier du plugin>/app/stage.py" ouvrir`, qui redémarre l'application sur la nouvelle version.

## 4. Pour finir

Si la recherche quotidienne n'a pas été programmée pendant l'installation guidée, propose-la maintenant
(étape 10 de `skills/installer/SKILL.md`) : c'est ce qui fait gagner le plus de temps.

Dis-lui en trois lignes ce qui est prêt et ce qu'il fera ensuite :
- les commandes `/stage-agent:recherche`, `/stage-agent:entretien`, `/stage-agent:ouvrir`… (à partir de
  la prochaine conversation ; avec l'installation simple, il suffit de te demander « lance une
  recherche Stage Agent » ou d'utiliser les boutons de l'application) ;
- la recherche quotidienne (programmée ou non, et à quelle heure) ;
- rien n'est jamais envoyé sans son clic.

## Mettre à jour (installation simple seulement)

Si on te demande de mettre à jour une installation simple (C) : refais l'étape 1-C, puis lance
`<python> "~/.stage-agent/app/app/stage.py" ouvrir`. Avec le plugin, la mise à jour passe par `/plugin`.
