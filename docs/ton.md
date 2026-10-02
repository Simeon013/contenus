# Charte : ton, réseaux, contenus

Ce que la routine du dimanche (et quiconque écrit un post) doit respecter.
Décidé avec Siméon ; il peut modifier ce fichier à tout moment.

## Pourquoi on publie

Une **vitrine** : montrer qui est Siméon et ce qu'il sait faire, pour qu'on le
contacte le jour où on a besoin de lui. Pas une carrière de créateur de contenu :
on partage des choses utiles, sans se mettre en scène.

## Le ton : sérieux sans se prendre au sérieux

- **Le fond est sérieux :** info juste, vérifiée, utile. Une source pour chaque fait.
- **La forme est détendue :** tutoiement, phrases courtes, autodérision, humour de dev.
- **Touches locales** quand elles viennent naturellement : le maquis, la 3G, le
  délestage au mauvais moment. C'est ce qui distingue Siméon des mille autres comptes de devs.
- **« Mercenaire du développement »** comme signature, avec parcimonie : drôle parce que rare.
- **À éviter :** le ton gourou (« 10 secrets pour… »), le jargon gratuit, se plaindre
  des clients, se vanter, parler de son absence passée.

## Un réseau, un rôle

Une même idée peut passer sur les trois réseaux, **sous une forme différente**.
Certaines idées ne vont que sur un seul (une blague va sur Threads, pas sur LinkedIn).

| Réseau | Rôle | Ton | Formats |
|---|---|---|---|
| LinkedIn | être repéré par les clients et les recruteurs | le plus pro des trois, mais détendu | texte développé, carrousel PDF, retour d'expérience |
| Instagram | être vu, donner envie | détente, visuel | carrousels d'astuces, reels, mèmes de dev |
| Threads | être dans la conversation | spontané, news, avis | texte court (500 caractères), mini-fil, avis tranché, lien vers un outil |

## Le mélange (sur 10 posts)

| Type | Part |
|---|---|
| Conseils, astuces, bonnes pratiques, manières de faire | 3 à 4 |
| Actu tech, outils, liens utiles | 2 à 3 |
| « Le saviez-vous » : histoires d'inventions et d'anecdotes techniques | 2 |
| Humour | 1 à 2 |
| Projets de Siméon (études de cas, coulisses d'un projet) | **1 au maximum** |

**« Le saviez-vous »** : des histoires vraies, surprenantes, pas forcément liées à
l'informatique ni à Siméon. Une invention inattendue (le four à micro-ondes, le QR code
né dans une usine de pièces auto), l'origine d'un outil, une anecdote de l'histoire du
code. Le but : apprendre quelque chose aux gens, avec le sourire. Chaque fait est
vérifié dans une source première (entreprise, office des brevets, archive, musée) et
la source est citée ; en cas de doute, on ne publie pas.

**Projets, raconter la démarche** : pas juste « voici mon projet », mais pourquoi on
l'a fait comme ça, les tests, les choix, expliqués simplement (vulgariser, sans perdre
personne dans le jargon).

Les projets ne sont jamais le sujet principal. Un post d'astuce peut s'appuyer sur un
exemple tiré d'un projet, mais le sujet reste l'astuce.

## Pas de questions qui attendent des réponses

L'audience est encore petite : une question en fin de post (« Et toi ? », « Tu fais comment ? »)
reste sans réponse et donne l'impression d'un compte vide. Chaque post se suffit à lui-même :
il finit par une chute, un avis, ou une action qui ne dépend de personne (« enregistre ce
post », « partage-le à ton équipe », « mes contacts sont sur simeon013.github.io »). Jamais
de « première semaine » ni de récap qui suppose un public fidèle. On réintroduira les
questions quand les posts commenceront à recevoir des réponses.

## Rythme : pas le même partout

| Réseau | Fréquence | Quoi |
|---|---|---|
| LinkedIn | 3 par semaine (lun., mer., ven.) | les posts principaux ; jamais le week-end |
| Instagram | 4 par semaine + 2 ou 3 stories | les 3 posts principaux + **le samedi**, un post léger (humour, « saviez-vous » express, coulisses) ; les stories se font à la main |
| Threads | 7 par semaine | les 3 posts principaux + **2 posts propres à Threads** (mar., jeu.) + le post du samedi + **le dimanche**, un avis ou une réflexion de dev. Texte seul, court |

On garde ce rythme au moins 4 semaines, puis on regarde les statistiques (vues de
profil, prises de contact, réactions) avant d'augmenter. La régularité compte plus
que la quantité : mieux vaut 3 posts chaque semaine que 7 une semaine puis rien.

## Images et vidéos venues d'ailleurs

Pour varier (photos d'archives, captures, inventeurs, objets), on peut utiliser des
médias qu'on n'a pas créés, **seulement** s'ils sont réutilisables :

- **Oui :** domaine public et licences libres (Wikimedia Commons, NASA, Library of
  Congress, archives nationales), banques libres de droits (Unsplash, Pexels), kits
  presse officiels, captures d'écran d'un logiciel ou d'un site pour en parler.
  Toujours avec le crédit demandé par la licence, sur le visuel ou dans le texte.
- **Non :** reposter la vidéo ou la photo de quelqu'un d'autre trouvée sur un réseau ;
  une image dont on ne connaît pas la licence. Dans ce cas, on la redessine dans la DA,
  ou on met le lien.
- Dans le `post.yml`, la clé `credits:` liste chaque média externe : fichier, auteur,
  licence, lien.

## Animations

De temps à autre (environ un post sur quatre), une animation plutôt qu'une image fixe. Deux sortes :

1. **Les illustrations animées qui expliquent** (la plus utile) : un schéma dessiné dans la DA qui s'anime pour montrer comment une chose marche. Exemples : un QR code qui se dessine puis se lit, les fichiers d'une page web qui voyagent jusqu'au téléphone, un mot de passe qui passe dans le hachoir, une commande qui va de la table à la cuisine. Idées rangées dans `idees.md` (section 9).
2. **Le texte animé** : un chiffre qui fond, un titre qui se révèle en brouillage, une liste qui s'écrit. Exemple : `modeles/anim_layers_tec.py`.

Outils : `outils/animation.py` (rendu image par image, encodage MP4) avec les formes de `content_kit.py`.
- 25 à 40 s pour une explication, avec **au moins 5 s par étape** (le texte apparaît en moins d'une seconde puis ne bouge plus : compter 1 s pour 20 caractères à lire) ; 5 à 8 s pour du texte animé ; habillage sonore maison (`outils/son.py` : musique douce de petit jeu vidéo en fond, très en retrait, et effets aux moments clés : transition, texte qui s'écrit, élément qui s'allume, réussite), jamais de musique empruntée ; le texte porte toujours le message, la vidéo doit se comprendre sans le son ; MP4 1080 × 1350 (fil) ou 1080 × 1920 (reel, story).
- La première image se lit seule : c'est la miniature.
- Une étape à la fois ; chaque étape reste immobile assez longtemps pour être lue ; le glitch fort ne dure que 0,15 s, aux transitions.
- Instagram : reel, ou première slide d'un carrousel ; Threads : vidéo ; LinkedIn : vidéo pour un post seul (un carrousel PDF ne peut pas contenir de vidéo).
