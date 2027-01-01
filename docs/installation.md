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

GitHub ne lance pas les tâches planifiées à l'heure : en décembre 2026, avec 5 h 30 à
20 h de retard le plus souvent. C'est donc Supabase qui lance le workflow « Publier », et
**seulement quand un post validé est dû**.

- La table `app.echeances` garde l'heure de chaque post de `main` qui a encore un réseau à
  publier. Toutes les 5 minutes, de 7 h à 21 h 55 (heure du Bénin), `prive.publier_si_besoin()` la
  regarde et lance « Publier » si un post est dû. Cette vérification ne coûte aucune minute GitHub.
- **Pas parti après 30 minutes** : relancé, trois fois, puis toutes les 3 heures. **Lancement refusé
  par GitHub** : relancé 5 minutes après.
- La table est remplie par `python outils/publier.py echeances`, à la fin des workflows qui
  changent le calendrier : « Publier », « Modifier » et « Valider ». Une fusion faite sur GitHub ou un
  commit de Claude lance « Publier », qui la met à jour. La liste est complète à chaque fois.
- **Jamais deux fois** : chaque envoi est noté tout de suite dans `app.publications`, relue avant
  de publier. Si `publie.yml` n'a pas pu être enregistré, il est rétabli au lieu de republier.
  Supabase ne répond pas : rien ne part, et on réessaie.
- **Secours** : « Publier » passe aussi une fois par jour, dans la journée (demandé à 1 h 47, GitHub le
  lance des heures plus tard). S'il trouve un post en retard, il le publie et ouvre une issue.

**Si un post part en retard** (issue « Publication en échec », « EN RETARD ») : regarder la réponse de GitHub
dans Supabase, avec la seconde requête de l'étape 4 ci-dessous. 401 : le jeton a expiré, en créer un et
remplacer `github_publier` dans Supabase › Vault. Aucune réponse récente : voir si `publier-a-l-heure`
est actif (`select jobname, active from cron.job`), ou si le projet Supabase est en pause.

### Première installation

Sur un nouveau projet Supabase. Le projet actuel a déjà le jeton.

1. **Jeton GitHub** : GitHub › photo › Settings › Developer settings › Personal access
   tokens › Fine-grained tokens › Generate new token. Nom : `Déclencheur publication`.
   Expiration : 1 an (noter la date). Repository access : *Only select repositories* ›
   `contenus`. Permissions › Repository permissions › **Actions : Read and write**.
   Generate, copier le jeton (il ne se réaffiche pas).
2. Supabase › SQL Editor › New query : coller `outils/heure_exacte.sql` en remplaçant
   `COLLE_TON_JETON_ICI` par le jeton, puis Run. Il va dans le coffre (Vault), pas dans le dépôt.
3. Lancer `outils/supabase/1_echeances.sql`, puis « Publier » (Run workflow, essai **décoché** :
   il ne publie que ce qui est dû), puis `outils/supabase/2_nouveau_declenchement.sql`.

### Passer de l'ancien déclenchement au nouveau (janvier 2027)

L'ancien (toutes les 10 minutes dans les créneaux) reste actif jusqu'à l'étape 5. Les deux
peuvent tourner ensemble : « Publier » ne tourne jamais en double et ne republie rien.

1. **`outils/supabase/1_echeances.sql`** dans SQL Editor. Sans effet sur la publication.
2. **Fusionner la pull request.** Au créneau suivant, l'ancien déclenchement remplit la table.
3. **Vérifier la table** : elle doit lister les prochains posts, aux bonnes heures.

   ```sql
   select dossier, quand at time zone 'Africa/Porto-Novo' as heure, lancements from app.echeances order by quand;
   ```
4. **`outils/supabase/2_nouveau_declenchement.sql`**. Puis, dans les 5 minutes qui suivent l'heure d'un
   post, vérifier que le nouveau l'a lancé (réponse attendue : 204 ; GitHub la garde 6 heures) :

   ```sql
   select d.start_time at time zone 'Africa/Porto-Novo' as heure, d.status, d.return_message
     from cron.job_run_details d join cron.job j using (jobid)
    where j.jobname = 'publier-a-l-heure' order by d.start_time desc limit 5;
   select id, status_code, error_msg, created at time zone 'Africa/Porto-Novo' as heure
     from net._http_response order by id desc limit 5;
   ```
5. Après deux posts partis ainsi : **`outils/supabase/3_couper_ancien.sql`** met l'ancien en pause.

**Revenir en arrière**, à tout moment : `outils/supabase/retour_arriere.sql`. L'ancien repart, le nouveau s'arrête.

### Coût en minutes GitHub

Chaque job est arrondi à la minute supérieure. Le forfait gratuit des dépôts privés compte 2 000
minutes par mois, pour tous les dépôts du compte.

| Workflow | Lancé par | Runs par mois | Minutes par mois |
|---|---|---|---|
| Publier | un post dû (Supabase) | 33 | 60 |
| Publier | secours, une fois par jour | 30 | 30 |
| Publier | fusion ou commit qui change le calendrier | 20 | 20 |
| Vérifier | commit d'une pull request, sauf propositions seules | 47 | 49 |
| Boîte | envoi depuis l'app, demande cochée, lundi | 10 | 10 |
| Statistiques, Jetons | lundi | 9 | 14 |
| Valider, Modifier | l'app | 12 | 12 |
| **Total** | | **environ 160** | **environ 195** |

Estimation faite avec les durées de décembre 2026 (1,8 minute par publication en moyenne). Avant, le
même mois demandait environ 1 100 minutes, dont 1 000 pour « Publier ».

Un mois chargé comme décembre (61 publications) demanderait 245 à 270 minutes. Un post qui échoue sans
cesse est relancé une dizaine de fois en 24 heures : corriger ou déplacer le post quand l'issue « Publication en échec » s'ouvre.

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

Le PC doit être allumé et connecté à l'heure des posts ; sinon ils attendent et partent
quand il revient. Quand le quota revient (le 1er du mois),
supprimer la variable `RUNNER` : tout repart chez GitHub.
