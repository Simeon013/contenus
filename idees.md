# Idées de contenus

Ligne éditoriale : **un dev web et mobile qui construit pour le terrain, à Cotonou.** Le ton, le rôle de chaque réseau et le mélange des contenus sont fixés dans `docs/ton.md`, qui prime sur ce fichier.
Tout part de ce que tu fais vraiment (QuickEat, ICIBillet Scan, tes projets) : c'est ce qui te distingue des comptes qui recyclent des conseils génériques.

Exemples visuels dans `exemples/`, regénérés par `python modeles/exemples.py`.

## Les 6 piliers

| Pilier | Pour qui | Pourquoi | Exemple fait |
|---|---|---|---|
| **Conseils de dev** | autres devs | crédibilité, partages | `01-post-conseil`, `03-code-astuce` |
| **Guides pour clients** | entrepreneurs, restaurateurs, organisateurs | ceux qui te paient | `02-carrousel-*`, `05-story-sondage` |
| **Réalité terrain** | tout le monde | ta différence : 3G, petits Android, soleil, salle pleine | `04-opinion`, `08-reel` |
| **Coulisses / build in public** | tout le monde | confiance, suivi dans le temps | `06-story-coulisses`, `07-miniature` |
| **Études de cas** | clients | preuve | `calendrier/2026-10-05-quickeat-etude-de-cas/` |
| **Actu et moments** | tout le monde | être dans le fil au bon moment : sorties d'outils, décisions des plateformes, tech au Bénin, périodes de l'année | veille chaque dimanche (`docs/routine-hebdo.md`) |

## Idées par format

### Visuel unique (post)
- Un statut, c'est un mot, pas juste une couleur *(fait)*
- 44 px : la taille minimum d'un bouton, et pourquoi 52 px sur une tablette de serveur
- Avant / après d'un écran que tu as refait
- « Le bug de la semaine » : le symptôme, la cause, le correctif, en 3 blocs
- Une citation « Mercenaire » : ta vision du métier en une phrase

### Carrousel
- 5 questions à te poser avant de faire développer ton appli *(fait, 3 slides sur 7)*
- Site web, appli mobile ou PWA : lequel pour ton business ?
- Combien de temps prend vraiment une appli, étape par étape (sans chiffres de prix inventés)
- Étude de cas ICIBillet Scan, sur le modèle de QuickEat
- Ma stack en 2026, et pourquoi chaque outil
- 7 erreurs que je vois sur les sites de restaurants à Cotonou

### Code / astuce technique
- Types générés depuis OpenAPI *(fait)*
- Flutter : un retour sonore et une vibration pour valider un scan
- Next.js : afficher une commande en temps réel sans recharger la page
- Images WebP générées au build (ce que fait ton portfolio)

### Opinion / débat (fait réagir en commentaires)
- « Ça marche sur mon PC » *(fait)*
- Le client n'a pas besoin d'une appli, il a besoin que ça marche
- Une maquette validée vaut mieux qu'un cahier des charges de 40 pages

### Stories (Instagram, WhatsApp, Facebook)
- Sondage A/B : appli ou QR code *(fait)*, suivi de la réponse le lendemain
- Coulisses : ce qui est sur mon écran cette semaine *(fait)*
- Quiz : « Qu'est-ce qui cloche sur cet écran ? »
- Boîte à questions : « Pose-moi ta question sur ton projet d'appli »
- Compte à rebours avant la mise en ligne d'un projet

### Vidéo courte (Reels, TikTok, Shorts), 10 à 45 s
- Texte animé sans voix : 3 réflexes mobile *(fait, `08-reel.mp4`)*
- Enregistrement d'écran accéléré : une fonctionnalité de zéro à fini
- POV : « le serveur reçoit la commande de la table 12 » (démo produit filmée en vrai, dans un resto pilote)
- Face caméra : « Une question qu'on me pose tout le temps… »
- Avant / après avec une transition glitch

### Vidéo longue / miniature (YouTube, LinkedIn)
- « J'ai codé le suivi de commande » *(miniature faite)* : un build commenté de 8 à 12 min
- Revue de site : j'améliore le site d'un commerce de Cotonou en direct (avec son accord)

### Actu et astuces du moment
- Une nouvelle version de Next.js ou de Flutter : ce qui change vraiment pour un projet en cours
- Une décision de Meta ou Google qui touche les commerçants (WhatsApp Business, fiches Google…)
- Un événement tech à Cotonou : ce que j'en retiens
- Les moments de l'année : « ton site est-il prêt pour les commandes de fin d'année ? », la rentrée, les Vodun Days
- Règle : source première citée, angle « ce que ça change pour toi », au plus un par semaine sauf urgence

### Texte seul (LinkedIn, fil X / Threads)
- Récit : le jour où un bout de papier perdu a fait naître QuickEat
- Leçon : ce que j'ai appris en livrant une appli utilisée debout et pressé
- Fil de 6 tweets : le contrat d'API expliqué simplement

## Rythme proposé (tenable seul)

| Jour | Format | Pilier |
|---|---|---|
| Lundi | carrousel | guide client ou étude de cas |
| Mercredi | visuel ou code | conseil dev |
| Vendredi | reel | réalité terrain ou coulisses |
| 2 à 3 fois par semaine | stories | sondage, coulisses, questions |

Une idée se décline en plusieurs formats : un carrousel donne un reel, deux stories et un post texte.

## Le glitch : l'identité, sans gêner la lecture

Appliqué automatiquement par `outils/content_kit.py` :

- **Captures et texte courant protégés.** Une déchirure qui les croise passe derrière : l'image démonstrative et le texte restent nets.
- **Les titres portent le glitch.** Dédoublement violet partout, et sur le titre principal une tranche recopiée en vert qui glisse sur le haut des lettres. Les lettres restent entières.
- **Une capture se glitche par son cadre** (dédoublé vert / violet), jamais par l'image.
- **Deux ou trois déchirures par visuel**, dans les zones vides, sur le globe ou derrière une capture.
- **En vidéo**, le glitch fort se limite aux transitions (0,2 s) : pendant la lecture, le texte est stable.

## Règles

- Ne dire que ce que les produits font aujourd'hui (règle de l'étude de cas du portfolio, `src/data/case-studies.ts`).
- Pas de chiffres inventés : ni clients, ni prix, ni statistiques sans source.
- Toujours finir par une action : enregistrer, commenter, répondre au sondage, aller voir l'étude de cas.
