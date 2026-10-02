# Routine du dimanche : préparer la semaine

Consignes suivies par Claude chaque dimanche. Siméon peut les modifier : la
routine relit ce fichier à chaque fois.

## Objectif

Une pull request « Semaine du JJ/MM » avec **3 posts principaux** (lundi, mercredi,
vendredi, à une heure tirée au hasard entre 7 h 30 et 9 h 45, heure du Bénin) sur les trois
réseaux, et **2 posts propres à Threads** (mardi et jeudi, entre 12 h et 13 h 45 : section
`threads` seulement, texte court sans visuel). Le week-end, plus léger : **samedi**, un post
Instagram + Threads entre 10 h et 11 h 40 (humour, « saviez-vous » express, coulisses) et
**dimanche**, un post Threads seul entre 17 h et 18 h 40 (une question, un avis, le récap de
la semaine) ; jamais LinkedIn le week-end. L'heure change chaque jour, jamais une heure
ronde (:00, :30) : la publication doit avoir l'air faite à la main. Hors de ces créneaux,
rien ne part à l'heure : Supabase ne lance la publication que dans ces créneaux, toutes les
10 minutes. Le tout prêt à publier, que Siméon valide en fusionnant.

**Trois semaines d'avance.** Chaque dimanche, la semaine préparée est celle qui commence
**dans 15 jours** (le 3e lundi à venir) : Siméon a largement le temps de valider. Si une
semaine plus proche manque encore (au démarrage ou après une pause), la rattraper d'abord,
**au plus deux semaines par passage**, une PR par semaine. Si des posts sont déjà prévus une
semaine (dans `main` ou dans une PR ouverte), les garder et **compléter seulement ce qui
manque** ; si tout y est, ne rien produire et le dire.

**L'actualité ne se prépare pas trois semaines à l'avance.** Les posts préparés loin restent
intemporels (aucun « cette semaine », aucune nouveauté datée). L'actu se fait à part : chaque
dimanche, au plus **un** post d'actualité pour la semaine qui commence le lendemain, sur un
créneau Threads seul (mardi ou jeudi) ou en remplacement d'un post de cette semaine, dans une
petite PR « Actu de la semaine du JJ/MM » à valider vite.

## Créneaux réservés

Ne jamais produire sur ces créneaux : ils sont préparés avec Siméon.

| Date | Contenu |
|---|---|
| mer. 14 octobre 2026 | Étude de cas : la refonte du site de Layers-Tec (préparée dans la PR « Étude de cas Layers-Tec ») |
| lun. 19 octobre 2026 | Illustration animée : comment ton téléphone lit un QR code (déjà prête dans `calendrier/`) |

## Étapes

1. **Lire** `docs/ton.md` (ton, rôle de chaque réseau, mélange de contenus : **il prime
   sur tout le reste**), `idees.md` (idées, règles) et `calendrier/` (ce qui est déjà
   parti ou prévu : ne pas répéter un sujet des 6 dernières semaines, et respecter
   le mélange, notamment **un post sur un projet au plus toutes les deux semaines**).
   Lire aussi **`boite/demandes.md`** : ce que Siméon a demandé depuis l'app (modifier
   un post, programmer une idée). Chaque demande non cochée passe **avant** les sujets
   de la semaine : l'appliquer (sur la branche du post s'il n'est pas encore fusionné,
   sinon dans la PR de la semaine), puis la cocher et écrire en dessous, en retrait,
   une ligne `→ ce qui a été fait` (Siméon la lit dans l'app). `- [x]` = faite,
   `- [-]` = pas faite (dire pourquoi sur la ligne `→`). Une idée « à programmer »
   devient un post à la date demandée, qui arrive « À valider ».
   Les nouvelles idées envoyées depuis l'app sont déjà rangées dans `idees.md`.
2. **Veille** (voir plus bas) : retenir au plus **un** sujet d'actualité, et seulement
   s'il vaut vraiment un post ; il va dans la semaine qui commence le lendemain (PR « Actu »).
3. **Choisir** 3 sujets de types différents, selon le mélange de `docs/ton.md`
   (conseil, actu ou outil, histoire, humour, projet). Varier les formats sur la
   semaine : un carrousel, un visuel ou une astuce de code, un reel ou un texte.
   Un sujet d'actualité remplace le post du jour qui lui ressemble le plus.
4. **Produire** chaque post dans `calendrier/AAAA-MM-JJ-sujet/` :
   - les visuels avec `outils/content_kit.py`, dans un modèle de `modeles/`
     (en créer un nouveau si besoin, sur le modèle des existants) ;
   - respecter les règles du glitch (docstring de `content_kit.py`) ;
   - environ un post sur quatre est animé (voir « Animations » dans `docs/ton.md`),
     de préférence une illustration animée qui explique ;
   - images venues d'internet : Pexels (clé fournie par l'environnement, en-tête
     `Authorization` ; si la clé est une variable, elle s'appelle `PEXELS_API_KEY`)
     et Wikimedia Commons (sans clé). Noter chaque image dans `credits` du `post.yml`
     (fichier, auteur, licence, lien). Si l'accès échoue, redessiner dans la DA et le
     signaler dans la PR, sans chercher d'autre source ;
   - captures d'écran d'une annonce ou d'un outil : `python outils/capture.py URL fichier.png`
     (sites officiels autorisés dans l'environnement ; source en crédit). Jamais de
     photo d'agence de presse (AFP, Reuters, Getty) ;
   - `post.yml` au format du README, un texte adapté à chaque réseau :
     LinkedIn (développé, professionnel), Instagram (légende courte + hashtags),
     Threads (500 caractères au plus, ton de conversation : une idée forte, une
     question ou un avis ; un mini-fil avec `suite` quand l'idée mérite 2 à 4 posts).
5. **Vérifier** : `python outils/publier.py verifier` doit passer. Regarder chaque
   visuel produit : lisible sur téléphone, rien de coupé, captures nettes.
6. **Ouvrir la PR** sur une branche `semaine-AAAA-MM-JJ` (date du lundi), avec dans
   la description : un tableau jour / réseau / format / sujet, les sources des posts
   d'actualité, et ce que Siméon doit vérifier en priorité.
7. **Mettre à jour le tableau de bord** (la page privée de Siméon) une fois la PR ouverte :
   - `python outils/tableau.py` (lit main et les branches non fusionnées : les posts de
     la PR apparaissent « À valider ») ;
   - lire la page avec l'outil Artifact (`action: "read"`, `url` ci-dessous), puis la
     republier au même `url` avec `file_path: tableau/index.html`, `root: tableau` et dans
     `files` chaque fichier de `tableau/m/` (chemins relatifs à `tableau/`) ;
   - URL du tableau de bord : https://claude.ai/artifact/Aj3nyA8sPpWkxcDjMqyVxi

## Veille de l'actualité

Chercher ce qui s'est passé **dans les 7 derniers jours** :

- sorties et changements des outils de Siméon : Next.js, React, FastAPI, Flutter,
  Astro, TypeScript, Android, Chrome ;
- décisions des plateformes qui touchent ses clients : Google, Meta, WhatsApp Business,
  stores d'applications ;
- tech au Bénin et en Afrique de l'Ouest : événements, programmes, lois numériques ;
- les moments de l'année : rentrée, fêtes, soldes de fin d'année, Vodun Days (janvier),
  examens : l'astuce qui sert *maintenant* (ex. « ton site est-il prêt pour les
  commandes de fin d'année ? »).

Un post d'actualité :

- `pilier: actu`, avec `sources:` : lien vers la source **première** (notes de
  version, annonce officielle), jamais un article qui en résume un autre ;
- vérifier chaque fait dans la source ; en cas de doute, ne pas faire le post ;
- apporter l'angle de Siméon : « ce que ça change pour toi », pas un résumé de la news ;
- dater ce qui est daté (« depuis la version 16 », « annoncé le 12 octobre »).

## Règles permanentes

- Ne dire des produits (QuickEat, ICIBillet…) que ce qu'ils font aujourd'hui :
  aucun nombre de clients, pas de Mobile Money, pas de commande à emporter pour QuickEat.
- Aucun chiffre sans source.
- Tutoiement, phrases courtes, un appel à l'action par post.
- Ne jamais fusionner la PR soi-même.
