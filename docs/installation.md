# Mise en route

À faire une fois. Compter une heure, surtout pour Meta. Les clés vont dans
**Settings › Secrets and variables › Actions** du dépôt : elles ne sont
visibles de personne, ni de Claude.

## 1. LinkedIn

1. Aller sur https://www.linkedin.com/developers/apps et **Create app**.
   LinkedIn demande une Page entreprise à associer : créer une page simple à ton nom
   (ou « Siméon Daouda — Développement ») si tu n'en as pas.
2. Onglet **Products** : ajouter **Share on LinkedIn** et **Sign In with LinkedIn using OpenID Connect**.
3. Onglet **Auth** : noter le *Client ID* et le *Client Secret*.
4. Générer le jeton avec l'outil de LinkedIn : https://www.linkedin.com/developers/tools/oauth/token-generator
   - choisir ton app, cocher `openid`, `profile`, `w_member_social` ;
   - se connecter, copier le jeton.
5. Secrets à créer :
   - `LINKEDIN_TOKEN` : le jeton ;
   - `LINKEDIN_CLIENT_ID` et `LINKEDIN_CLIENT_SECRET` : pour connaître la date d'expiration.

Le jeton dure **60 jours**. Le workflow *Jetons* ouvre une issue 10 jours avant :
refaire l'étape 4 et remplacer `LINKEDIN_TOKEN`. Deux minutes.

## 2. Instagram

1. Dans l'app Instagram : **Paramètres › Type de compte › Passer à un compte professionnel**
   (Créateur ou Entreprise, c'est gratuit).
2. Sur https://developers.facebook.com/apps : **Créer une app**, cas d'usage
   **Gérer les messages et le contenu sur Instagram** (API Instagram avec connexion Instagram).
3. Dans **Instagram › Configuration de l'API avec connexion Instagram** :
   - **Ajouter un compte** : ton compte Instagram (il est ajouté comme testeur de l'app,
     ce qui suffit pour publier sur ton propre compte, sans revue de Meta) ;
   - **Générer un jeton** pour ce compte, avec `instagram_business_basic` et
     `instagram_business_content_publish`. C'est un jeton longue durée (60 jours).
4. Secret : `INSTAGRAM_TOKEN`.

Le workflow *Jetons* prolonge ce jeton chaque lundi. Pour qu'il puisse enregistrer
le nouveau jeton à la place de l'ancien :

5. Créer un jeton GitHub : https://github.com/settings/personal-access-tokens/new
   - *Repository access* : seulement `contenus` ;
   - *Permissions* : **Secrets : Read and write**.
6. Secret : `GH_PAT`.

## 2 bis. Threads

Dans la **même app Meta** que pour Instagram :

1. **Cas d'usage › Ajouter un cas d'usage** : **Accéder à l'API Threads**.
2. Sur ce cas d'usage, **Personnaliser** › **Autorisations** : ajouter `threads_basic` et `threads_content_publish`.
3. **Rôles de l'app › Rôles › Ajouter des personnes** : cocher **Testeur Threads** (et rien d'autre), puis entrer ton nom d'utilisateur Threads.
4. Accepter l'invitation dans Threads : **Paramètres du compte › Autorisations du site web › Invitations** (sur threads.net depuis un navigateur si l'appli ne l'affiche pas).
5. Générer le jeton : sur le cas d'usage Threads, **Paramètres** › **Générateur de token d'accès utilisateur** (*User Token Generator*) › **Générer** en face de ton compte. Il affiche un jeton longue durée (60 jours), une seule fois.
6. Secret : `THREADS_TOKEN`.

Le workflow *Jetons* le prolonge chaque lundi, comme celui d'Instagram (il utilise aussi `GH_PAT`).

## 3. Hébergement des images (Supabase)

Instagram télécharge lui-même les fichiers depuis une adresse publique.

1. Dans ton projet Supabase : **Storage › New bucket**, nom `contenus`, **Public bucket** coché.
2. **Project Settings › API** : copier l'URL du projet et la clé `service_role`.
3. Secrets : `SUPABASE_URL` et `SUPABASE_SERVICE_KEY`.

## 4. Premier essai

1. **Actions › Jetons › Run workflow** : les deux jetons doivent être « valides ».
2. **Actions › Publier › Run workflow**, case *Essai* cochée : le résumé liste ce qui
   partirait maintenant, sans rien publier.

## Variables optionnelles

Dans **Variables** (pas Secrets) :

| Variable | Défaut | Quand la changer |
|---|---|---|
| `LINKEDIN_VERSION` | `202608` | LinkedIn retire une version au bout d'un an environ : l'erreur le dira |
| `INSTAGRAM_VERSION` | `v23.0` | idem pour Meta, environ deux ans |
| `THREADS_VERSION` | `v1.0` | si Meta publie une nouvelle version de l'API Threads |
| `SUPABASE_BUCKET` | `contenus` | si le bucket porte un autre nom |

## Heure de publication (Supabase pg_cron)

GitHub ne lance pas les tâches planifiées à l'heure : en pratique toutes les 4 à 7 h.
Supabase lance donc le workflow « Publier » par l'API GitHub **toutes les 10 minutes dans
les créneaux** (heure du Bénin, du lundi au vendredi) : 7 h-9 h 50, 12 h-13 h 50 et 18 h-18 h 50. Chaque
post a une heure tirée au hasard dans son créneau (7 h 30-9 h 45 ou 12 h-13 h 45) et part
au plus 10 minutes après. Le jeton utilisé n'a que le droit « Actions » sur ce dépôt.
Environ 36 lancements par jour de semaine, soit ~800 minutes d'Actions par mois (le
forfait gratuit des dépôts privés en compte 2 000).

1. **Jeton GitHub** : GitHub › photo › Settings › Developer settings › Personal access
   tokens › Fine-grained tokens › Generate new token. Nom : `Déclencheur publication`.
   Expiration : 1 an (noter la date). Repository access : *Only select repositories* ›
   `contenus`. Permissions › Repository permissions › **Actions : Read and write**.
   Generate, copier le jeton (il ne se réaffiche pas).
2. **Supabase** : projet des contenus › SQL Editor › New query, coller le script
   `outils/heure_exacte.sql` en remplaçant `COLLE_TON_JETON_ICI` par le jeton, puis Run.
   Le jeton est rangé dans le coffre (Vault) de Supabase, pas dans le dépôt.
3. Vérifier : Actions › Publier doit montrer une exécution « workflow_dispatch » après
   le test du script (rien n'est publié tant qu'aucun post n'est à l'heure).

Pour changer les créneaux : `select cron.unschedule('publier-matin');` (et
`publier-midi`), puis relancer les deux `cron.schedule` du script avec d'autres heures.
Heures en UTC (Bénin = UTC+1, toute l'année).

## Runner sur le PC (quand le quota GitHub est épuisé)

Les dépôts privés ont 2 000 minutes d'Actions gratuites par mois. Quand elles sont épuisées,
les workflows peuvent tourner sur un PC Windows : ses minutes ne comptent pas.

1. **Outils** (PowerShell) : `winget install Git.Git Python.Python.3.12 GitHub.cli`, puis
   dans un nouveau terminal : `pip install -r requirements.txt` depuis une copie du dépôt.
2. **Runner** : GitHub › `contenus` › Settings › Actions › Runners › New self-hosted runner ›
   Windows, et suivre les commandes affichées (dans `C:\actions-runner`, chemin court).
   À `config.cmd`, répondre **Y** pour l'installer comme service et donner **son propre compte
   Windows** (celui qui a Python et Git), pas NETWORK SERVICE.
3. **Aiguillage** : Settings › Secrets and variables › Actions › Variables › New repository
   variable : `RUNNER` = `self-hosted`. Tous les workflows partent alors sur le PC.
4. **Essai** : Actions › Publier › Run workflow (essai coché) : le rapport doit lister ce qui
   partirait, sans rien publier.

Le PC doit être allumé et connecté pendant les créneaux (7 h-9 h 50 et 12 h-13 h 50) ; sinon
les posts attendent et partent au prochain lancement. Quand le quota revient (le 1er du mois),
supprimer la variable `RUNNER` : tout repart chez GitHub.
