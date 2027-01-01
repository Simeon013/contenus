# Routines : proposer, puis créer

Consignes suivies par Claude. Siméon peut les modifier : elles sont relues à chaque passage.

## Le principe : rien n'est créé sans l'accord de Siméon

Décidé avec Siméon le 13 octobre 2026 : créer des visuels ou des vidéos qu'il n'a pas
choisis lui coûte des crédits pour rien, et les refaire en coûte encore. Donc trois temps :

1. **Proposer** (dimanche, 17 h 47) : des sujets, rien d'autre. Aucun visuel, aucune vidéo,
   aucun `post.yml`.
2. **Choisir** (Siméon, dans l'app, écran « Propositions ») : pour chaque sujet, accepter,
   refuser, ou le remplacer par sa propre idée ; il peut prendre un sujet de rechange.
3. **Créer** (mercredi, 17 h 47) : seulement les sujets acceptés. Les posts arrivent
   « À valider » comme avant ; Siméon les valide pour qu'ils soient programmés.

Pour une vidéo, la proposition donne un synopsis (les étapes, le style d'animation) : on ne
fabrique la vidéo qu'une fois le sujet **et** le synopsis acceptés.

## Le rythme d'une semaine

**3 posts principaux** (lundi, mercredi, vendredi, à une heure tirée au hasard entre 7 h 30
et 9 h 45, heure du Bénin) sur les trois réseaux ; **2 posts propres à Threads** (mardi et
jeudi, entre 12 h et 13 h 45) ; **samedi**, un post léger Instagram + Threads (10 h – 11 h 40) ;
**dimanche**, un post Threads seul (17 h – 18 h 40) ; jamais LinkedIn le week-end. Jamais
d'heure ronde (:00, :30). Supabase lance la publication à l'heure de chaque post, entre 7 h et 22 h.

**Choisir l'heure d'un post en plus** (24 novembre 2026, après un post programmé à 17 h 12 un vendredi, parti
le samedi à 10 h ; depuis janvier 2027, un post hors créneau part quand même à son heure, et les créneaux restent les bonnes heures) :
- toujours **dans un créneau** : lun.–ven. 7 h–9 h 50, 12 h–13 h 50 et 18 h–18 h 50, samedi 10 h–11 h 50, dimanche 17 h–18 h 50
  (heure du Bénin, la même que la France en hiver) ;
- **LinkedIn** : le matin (7 h 30–9 h 45) en priorité, du mardi au jeudi c'est encore mieux ; le midi (12 h–13 h 45)
  en second choix ; **jamais deux posts LinkedIn le même jour** (ils se font concurrence), jamais le week-end ;
- **Threads** : le matin ou le midi, et au moins une heure entre deux posts Threads ;
- **Instagram** (post ou story) : le midi ou le matin ; le samedi et le dimanche dans leur créneau.
- **Un post déjà programmé ne bouge jamais sans l'accord de Siméon** (24 novembre 2026) : ni son jour, ni son heure. Un post en plus
  (un projet, une actu chaude) se place autour des posts existants, jamais à leur place ; les posts habituels
  continuent, on ne parle pas que du projet.

**Les vidéos : jamais deux jours de suite** (Siméon, 30 décembre 2026). Lundi, mercredi, vendredi, et c'est tout : un reel d'humour
compte comme une vidéo, il prend donc une de ces trois places. **Le samedi, l'humour est une image**, jamais un reel. Avant de placer
une vidéo, regarder la veille et le lendemain dans `calendrier/` et dans les propositions.

**L'heure des vidéos : un test du 4 au 15 janvier 2027.** Lundi et vendredi vers 18 h 20, mercredi vers 12 h 20 (études Buffer 2026 :
Instagram faible le matin, fort le mercredi à 12 h et 18 h ; LinkedIn fort de 15 h à 20 h). Point de comparaison : les 7 vidéos avec voix
publiées le matin (28 octobre – 9 décembre) ont touché 96 à 135 personnes sur Instagram. Les vidéos dès le 18 janvier sont encore
le matin : fixer leur heure le dimanche 17 janvier d'après les résultats, avec l'accord de Siméon.

**Trois semaines d'avance** : chaque dimanche, on propose la semaine qui commence **dans
15 jours**. **L'actu, elle, reste fraîche** : chaque dimanche, 1 ou 2 sujets d'actu
candidats pour le **jeudi qui vient** (créneau Threads), écrits le mercredi une fois choisis.

## 1. Proposer (dimanche)

1. Mettre le clone à jour (`main`), lire `docs/ton.md` (il prime sur tout), `idees.md`,
   `boite/demandes.md`, `calendrier/` et les PR ouvertes (ne pas répéter un sujet des
   6 dernières semaines ; un projet au plus toutes les deux semaines).
2. Lire les **statistiques** (table `app.stats` dans Supabase, voir « Résultats » plus bas)
   et en tirer 2 ou 3 constats concrets, qui orientent la proposition.
3. Faire la **veille** (plus bas) : 1 ou 2 sujets d'actu pour le jeudi qui vient.
4. **La réserve d'abord** : les posts de `reserve/` sont déjà créés (textes et visuels).
   Les proposer en premier quand ils vont dans le mélange de la semaine, avec
   `reserve: <nom du dossier>` dans le sujet : s'ils sont acceptés, on ne crée rien, on les
   programme seulement (`python outils/modifier.py <nom> programmer "" <date en base64>`,
   ou depuis l'app). Siméon peut aussi les programmer lui-même depuis l'écran « Réserve ».
5. Écrire `propositions/semaine-AAAA-MM-JJ.yml` (date du lundi de la semaine proposée),
   au format :

   ```yaml
   semaine: 2026-11-02
   constats: |            # ce que disent les statistiques, en 2 ou 3 lignes
     …
   sujets:
     - id: lun            # lun, mar, mer, jeu, ven, sam, dim
       date: 2026-11-02
       reseaux: [linkedin, instagram, threads]
       type: saviez-vous  # conseil, actu, outil, saviez-vous, humour, projet, coulisses, enigme
       sujet: Une phrase qui dit de quoi parle le post
       format: carrousel 5 slides
       mise_en_page: grand chiffre   # une entrée du catalogue de docs/ton.md
       synopsis: |        # seulement pour une vidéo : étapes et style d'animation
         …
       sources: [https://…]
       reserve: threads-formulaire-contact   # seulement pour un post déjà prêt en réserve
       force: courte      # pour une actu : courte (Threads) ou forte (Threads + LinkedIn)
   rechange:              # 2 sujets de secours, même format, sans date
     - id: r1
       …
   actus:                 # pour le jeudi qui vient, même format
     - id: a1
       date: 2026-10-22
       …
   ```

   Mélange de la semaine : **3 conseils au plus**, au moins **une actu** (le jeudi), un
   « saviez-vous », un post léger le samedi, et **3 vidéos avec voix** (mercredi, vendredi, plus un reel court) ; jamais deux fois de suite la même mise en page
   ni le même style d'animation (voir le catalogue dans `docs/ton.md`).
6. Pousser ce seul fichier sur `main` (commit « Propositions de la semaine du JJ/MM »),
   régénérer et republier le tableau de bord (étape « Tableau de bord » plus bas), puis
   prévenir Siméon en une phrase : les propositions l'attendent dans l'app.

## 2. Choisir (Siméon, dans l'app)

L'écran « Propositions » enregistre chaque choix dans Supabase (`app.decisions` :
semaine, id du sujet, `accepte` / `refuse` / `remplace`, et sa note ou son idée de remplacement).

## 3. Créer (mercredi)

1. Lire les décisions de la semaine proposée et des actus du lendemain :
   `select * from app.decisions where semaine = 'AAAA-MM-JJ'`. Aucune décision ? Ne rien
   créer, rappeler simplement à Siméon que ses propositions l'attendent.
2. Un sujet accepté qui vient de la réserve (`reserve:`) n'est pas recréé : le programmer
   à sa date avec `outils/modifier.py <nom> programmer`. Une actu « forte » acceptée part
   sur Threads et LinkedIn le jeudi (voir « L'actualité » dans `docs/ton.md`).
   Ne rien recréer de ce qui existe déjà (dans `calendrier/` ou dans une PR ouverte « Semaine du … ») :
   une semaine peut avoir été créée en avance, dès que Siméon a choisi.
   Créer **seulement** les sujets acceptés, et les remplacements (l'idée de Siméon prend la
   place du sujet, sur le même créneau) ; un sujet de rechange accepté va sur le créneau
   qu'il indique, ou sur un créneau refusé.
3. **Produire** chaque sujet accepté dans `calendrier/AAAA-MM-JJ-sujet/` :
   - les visuels avec `outils/content_kit.py`, dans un modèle de `modeles/`
     (en créer un nouveau si besoin, sur le modèle des existants) ;
   - respecter les règles du glitch (docstring de `content_kit.py`) ;
   - **trois vidéos par semaine**, **avec voix** (voir « Animations » et « La voix » dans
     `docs/ton.md`) : écrire le texte parlé, le générer en un seul appel (`outils/voix.py`),
     puis caler la vidéo sur la voix ; un style d'animation différent à chaque fois ;
     « Voix générée par IA » dans la légende Instagram et le texte LinkedIn ;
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
4. **Vérifier** : `python -m unittest discover tests` et `python outils/publier.py verifier`
   passent ; regarder chaque visuel produit (lisible sur téléphone, rien de coupé).
5. **Ouvrir la PR** sur une branche `semaine-AAAA-MM-JJ` (et une petite PR « Actu du JJ/MM »
   pour l'actu du jeudi, à valider vite) : tableau jour / réseau / format / sujet, sources,
   et ce que Siméon doit vérifier en priorité.
6. **Demandes de l'app** : traiter aussi `boite/demandes.md` (chaque demande non cochée :
   l'appliquer, la cocher `- [x]` ou `- [-]` et écrire en dessous, en retrait, `→ ce qui a
   été fait`).
7. **Tableau de bord** (ci-dessous).

## Tableau de bord

- `python outils/tableau.py` (lit `main`, les propositions et les branches non fusionnées) ;
- republier la page au même `url` avec `file_path: tableau/index.html`, `root: tableau` et
  dans `files` chaque fichier de `tableau/m/` (chemins relatifs à `tableau/`) ;
- URL du tableau de bord : https://claude.ai/artifact/Aj3nyA8sPpWkxcDjMqyVxi

## Résultats

Chaque lundi, le workflow « Statistiques » relève les chiffres de chaque post publié
(Instagram et Threads par leur API ; LinkedIn ne les donne pas pour un profil personnel :
Siméon importe chaque semaine l'export `PostPerformance` de LinkedIn dans l'app,
onglet Statistiques › LinkedIn ; jamais de robot ni d'extension sur LinkedIn, c'est interdit) dans `app.stats`. La proposition du dimanche s'en sert : quels
types, formats, heures et réseaux marchent, et ce qu'on en change.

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

- **Aucun jour sans publication** (Siméon, 18 novembre 2026), le dimanche compris : au moins un post
  Threads chaque jour. Quand un post est retiré ou refusé, on le remplace tout de suite (sujet de
  rechange, ou nouveau sujet dans la même PR) ; on ne laisse jamais un créneau vide en attendant.

- Ne dire des produits (QuickEat, ICIBillet…) que ce qu'ils font aujourd'hui :
  aucun nombre de clients, pas de Mobile Money, pas de commande à emporter pour QuickEat.
- Aucun chiffre sans source.
- Tutoiement, phrases courtes, un appel à l'action par post.
- Ne jamais fusionner la PR soi-même.

## Jeu de l'Avent (du 30 novembre au 25 décembre 2026)

- **Un post par jour**, week-end compris : à 7 h 00 jusqu'au 13 décembre ; à partir du lundi 14, à **8 h 30 en
  semaine** (test décidé par Siméon le 13 décembre, les posts du jeu à 7 h faisant très peu de vues), sauf les
  jours où un autre post part déjà à moins d'une heure de 8 h 30 (alors 7 h 00), et toujours à 7 h 00 le samedi et le
  dimanche (seul créneau de publication du matin le week-end). Threads + story Instagram, modèle `modeles/avent_quotidien.py`.
- Il est créé chaque matin à 6 h 07 par la routine du matin, **après** la fermeture du classement de la veille
  (6 h) : il montre la solution d'hier, qu'on ne publie jamais avant. Les vraies grilles sont secrètes (table
  privée `avent_grilles`) : on ne les écrit jamais dans un dépôt, ni dans un post avant leur jour.
- Le podium n'apparaît qu'avec au moins 3 vrais joueurs classés. Jamais de lutins, jamais l'organisateur (Siméon).
- La routine du soir (21 h 13) vérifie la grille du lendemain, la page et la base, fait le bilan de la journée et
  résume les avis. Elle ne publie rien.
- **LinkedIn pendant le jeu** : un post par semaine, le mardi matin (jour sans autre post LinkedIn), avec une
  vraie leçon ou de vrais chiffres et le lien : mar. 1er déc. (lancement, vidéo), mar. 8 (une semaine de
  chiffres), mar. 15 (coulisses techniques : la triche, expliquée en principe), mar. 22 (ce que je referais
  autrement), lun. 28 (récap de A à Z, podium final). Les posts des 8, 15 et 22 s'écrivent la veille avec les
  vrais chiffres de l'admin.
- **Instagram pendant le jeu** : la story quotidienne, plus un carrousel le dimanche (6, 13 et 20 déc. : la
  semaine en grilles, le podium, un chiffre marquant) et le récap final le 28.
