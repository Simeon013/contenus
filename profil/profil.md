# Profils : textes prêts à coller

**Promesse commune à tous les réseaux :** *Je transforme un vrai problème de terrain en outil qui tourne.*
Elle vient du portfolio (« des projets où l'on part d'un vrai problème […] et où l'on repart avec un outil qui tourne ») et relie les quatre publics : commerces et restaurants, événementiel, startups et PME, agences.

Tous les faits viennent du portfolio : rien d'inventé. Corrige ce qui ne te ressemble pas.

Visuels : `profil/visuels/` (régénérer : `python modeles/profil.py`) et `profil/logo/` (`python modeles/logo.py`).

---

## Logo

Le globe du site, centré sur Cotonou, avec le monogramme `SD_` : tes initiales et le curseur du terminal. Régénérer : `python modeles/logo.py`.

| Fichier | Usage |
|---|---|
| `logo/avatar.png` | **à téléverser** sur LinkedIn, Instagram et Threads |
| `logo/avatar-glitch.png` | grands formats seulement (visuels, vidéo) |
| `logo/monogramme.png` | `SD_` sans globe, pour les très petits formats |
| `logo/favicon.ico` | icône d'onglet (16, 32, 48 px), si on l'adopte pour le site |

`</SD>` reste la **signature** là où il y a de la place : site, bannière, en-tête des visuels.

**Pourquoi ces choix (mesurés, pas au jugé) :**
- **Une seule image pour toutes les tailles.** Les réseaux affichent le même fichier sur la page de profil et à 32 px dans les commentaires. L'avatar garde donc seulement le glitch qui reste lisible en petit : le décalage violet derrière les lettres, et une déchirure sur le globe, jamais sur les lettres.
- **`SD_` plutôt que `</SD>`.** Dans un avatar de 32 px, les lettres de `SD_` font 7,3 px de haut et le D reste distinct du O. Avec `<SD>`, elles tombent à 5,9 px, avec `</SD>` à 5,2 px, et le D se confond avec le O : on lirait « SO ».
- **Chakra Petch 700.** Testée contre 7 autres polices sur les confusions D/O et S/5 à la taille de l'avatar. Orbitron et Rajdhani confondent D et O ; Tektur confond S et 5 (« 5D ») ; Chakra Petch passe les deux, et c'est déjà la police du site.

---

## LinkedIn

### Photo
Le logo `logo/avatar.png` (voir la section Logo). Pas de photo : c'est ton choix, et le logo est le même sur les trois réseaux.

### Bannière
`visuels/banniere-linkedin.png` (1584 × 396). Le texte est à droite : la photo de profil recouvre le bas à gauche.

### Titre (français)
```
Développeur web & mobile freelance | Je transforme un vrai problème de terrain en outil qui tourne | Laravel · Flutter · Next.js | Cotonou, Bénin
```
Variante avec ta signature :
```
Mercenaire du développement · Dev web & mobile freelance | Je transforme un vrai problème de terrain en outil qui tourne | Laravel · Flutter · Next.js | Cotonou
```

### Infos (français)
```
Une commande qui se perd entre la table et la cuisine. Un billet à contrôler à l'entrée d'un événement. Une file d'attente qui déborde.

C'est là que j'interviens : je transforme un vrai problème de terrain en outil qui tourne.

Je suis Siméon, développeur web et mobile freelance à Cotonou depuis 2022. Je conçois et développe des sites avec back-office, des applications mobiles et des outils métier, du premier écran à la mise en ligne. Et ce qui est livré reste suivi : corrections, mises à jour, nouvelles fonctionnalités.

Quelques réalisations :
→ QuickEat : commande au QR code pour les restaurants. Interface web (Next.js, FastAPI), avec l'équipe Layers-Tec.
→ ICIBillet Scan : les organisateurs contrôlent les billets par QR code à l'entrée des événements (Flutter).
→ Les sites de Layers-Tec et d'Ola Compagny, avec un back-office pour gérer contenus et blog (Laravel, Filament).
→ Une application de gestion d'assurance auto : véhicules, contrats, échéanciers et relances (Flutter).

Je travaille avec :
• les commerces et restaurants
• les organisateurs d'événements
• les startups et PME
• les agences et équipes tech qui cherchent un renfort

Mes armes : Laravel, Filament, Next.js, FastAPI côté web ; Flutter côté mobile (Android et iOS).
Formation : Licence en Architecture Logicielle, ESGIS.

Un projet en tête ? Écris-moi en message privé, sur WhatsApp ou par e-mail : tout est sur simeon013.github.io
```

### Titre et Infos (anglais)
LinkedIn permet un profil dans une deuxième langue : **Profil › Ajouter un profil dans une autre langue › English**. Les visiteurs anglophones le voient automatiquement.

Titre :
```
Freelance web & mobile developer | I turn real-world problems into tools that run | Laravel · Flutter · Next.js | Cotonou, Benin · open to remote work
```

Infos :
```
An order lost between the table and the kitchen. A ticket to check at the door. A queue that keeps growing.

That's where I come in: I turn real-world problems into tools that run.

I'm Siméon, a freelance web and mobile developer based in Cotonou, Benin, since 2022. I design and build websites with back offices, mobile apps and business tools, from the first screen to launch. And what I ship stays looked after: fixes, updates, new features.

Selected work:
→ QuickEat: QR-code ordering for restaurants. Web interface (Next.js, FastAPI), with the Layers-Tec team.
→ ICIBillet Scan: event organisers check tickets by QR code at the door (Flutter).
→ Websites for Layers-Tec and Ola Compagny, with a back office for content and blog (Laravel, Filament).
→ A car insurance management app: vehicles, contracts, payment schedules and reminders (Flutter).

I work with:
• shops and restaurants
• event organisers
• startups and SMEs
• agencies and tech teams looking for an extra pair of hands

Stack: Laravel, Filament, Next.js, FastAPI on the web; Flutter on mobile (Android and iOS).
Education: Bachelor's in Software Architecture, ESGIS.

Got a project in mind? Send me a message, or find my WhatsApp and email at simeon013.github.io (English version: /en/).
```

### Sélection (*Featured*)
Dans cet ordre :
1. **Lien** : https://simeon013.github.io (Portfolio)
2. **Lien** : https://simeon013.github.io/projets/quickeat (Étude de cas QuickEat)
3. **Lien** : https://simeon013.github.io/projets/icibillet-scan (Étude de cas ICIBillet Scan)
4. **Post** : le carrousel de présentation, dès qu'il est publié (5 octobre)
5. **Lien** : https://simeon013.github.io/cv/simeon-daouda-cv.pdf (CV)

### Services
**Profil › Ouvert à › Fournir des services.** C'est gratuit, et ça te fait apparaître quand quelqu'un cherche un prestataire.
- Services : *Développement web*, *Développement d'applications mobiles*, *Développement de logiciels*, *Conception web*
- Lieu : Cotonou, et **Accepte le travail à distance** coché
- Description :
```
Je transforme un vrai problème de terrain en outil qui tourne : sites avec back-office, applications mobiles Flutter (Android et iOS) et outils métier, du premier écran à la mise en ligne, puis la maintenance. Pour les commerces et restaurants, l'événementiel, les startups et PME, et les agences qui cherchent un renfort.
```

### Expérience
- **Développeur web et mobile freelance** · Indépendant · 2022 – aujourd'hui · Cotonou
  `Sites web avec back-office, applications mobiles Flutter et outils métier pour des entreprises, une ONG et des startups. Réalisations : QuickEat (avec Layers-Tec), ICIBillet Scan, sites de Layers-Tec et Ola Compagny.`
- **Stage de fin d'études** · SeniorDev · avril – juillet 2022
  `Une plateforme d'envoi de SMS en masse et une application de gestion de stocks pour une PME.`
- **Layers-Tec** : si tu y as un rôle officiel (membre de l'équipe, associé…), ajoute-le comme expérience à part. Je n'ai pas cette information : je ne l'invente pas.

### Formation
Licence en Architecture Logicielle · ESGIS · 2022

### Compétences (les 5 premières sont les plus visibles)
Laravel · Flutter · Next.js · FastAPI · Développement d'applications mobiles · puis Filament, PHP, Dart, Tailwind CSS, MySQL, Figma

### Réglages
- URL : garde `linkedin.com/in/simeon013` (cohérent avec GitHub et Instagram).
- **Coordonnées** : site web (portfolio), e-mail.
- **Mode créateur** (bouton « Suivre » par défaut) : active-le pour que les visiteurs s'abonnent à tes posts sans devoir t'ajouter.

---

## Instagram

### Photo
`logo/avatar.png`, la même que sur LinkedIn et Threads : on te reconnaît d'un réseau à l'autre.

### Nom (64 caractères, pris en compte par la recherche)
```
Siméon Daouda · Dev web & mobile
```

### Nom d'utilisateur
Garde `@simeon013` : le même que sur GitHub et LinkedIn.

### Catégorie
*Développeur* (ou *Services informatiques*), affichée sur le profil.

### Bio (150 caractères)
```
Mercenaire du développement 🇧🇯
Je transforme un vrai problème de terrain en appli web ou mobile.
Conseils · coulisses · projets ↓
```

### Lien
`https://simeon013.github.io`

### Boutons de contact (compte professionnel)
**Modifier le profil › Options de contact** : e-mail et WhatsApp.

### Stories à la une
Couvertures dans `visuels/une-*.png`. Pour chacune : publie une story avec l'image, ajoute-la à une nouvelle story à la une, puis choisis-la comme couverture.

| À la une | Couverture | Quoi mettre dedans |
|---|---|---|
| Projets | `</>` | une story par réalisation : capture + une phrase + lien |
| Coulisses | `>_` | tes stories « sur mon écran cette semaine » |
| Contact | `@` | comment te joindre, ce qu'il faut préparer avant d'écrire |
| Process | `>>>` | plus tard : comment se passe un projet avec toi, étape par étape |
| FAQ | `?` | plus tard : les questions que les clients te posent vraiment |

Commence par **Projets**, **Coulisses** et **Contact**. Mieux vaut trois stories à la une remplies que cinq vides.

### Posts épinglés (3 maximum)
1. Le carrousel de présentation (5 octobre)
2. Le carrousel QuickEat (7 octobre)
3. Le reel « 3 réflexes mobile » (9 octobre), à remplacer plus tard par ton meilleur contenu

---

## Threads
La bio et la photo viennent d'Instagram à la création du compte. Une fois la publication automatique Threads branchée, on ajustera la bio pour le ton plus « conversation » de Threads.

---

## Liste de contrôle
- [ ] LinkedIn : photo, bannière, titre, infos
- [ ] LinkedIn : profil en anglais
- [ ] LinkedIn : sélection, services, expérience, compétences, mode créateur
- [ ] Instagram : nom, bio, lien, catégorie, boutons de contact
- [ ] Instagram : stories à la une Projets, Coulisses, Contact
- [ ] Instagram : épingler les posts après publication
