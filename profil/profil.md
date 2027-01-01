# Profils : ce qu'on change, textes prêts à coller

**Rôle des réseaux : une vitrine.** Montrer qui tu es et ce que tu sais faire, pour qu'on te contacte le jour où on a besoin de toi. On mesure les vues de profil et les prises de contact, pas le nombre d'abonnés.

**Promesse :** *Je transforme un vrai problème de terrain en outil qui tourne.* Tirée de ta propre phrase dans le portfolio.

**Décisions prises :** le logo à la place d'une photo · bios en français · le portfolio comme lien unique (pas Bento) · on ne parle pas de l'absence : on reprend avec un post utile.

Fichiers : `logo/` (`python modeles/logo.py`) et `visuels/` (`python modeles/profil.py`).

---

## Logo

Le globe du site, centré sur Cotonou, avec le monogramme `SD_` : tes initiales et le curseur du terminal.

| Fichier | Usage |
|---|---|
| `logo/avatar.png` | **à téléverser** sur LinkedIn, Instagram et Threads |
| `logo/avatar-glitch.png` | grands formats seulement (visuels, vidéo) |
| `logo/monogramme.png` | `SD_` sans globe, pour les très petits formats |
| `logo/favicon.ico` | icône d'onglet, si on l'adopte pour le site (en 16 px, les lettres se lisent mal : à retravailler avant) |

`</SD>` reste la **signature** là où il y a de la place : site, bannière, en-tête des visuels.

**Pourquoi ces choix (mesurés, pas au jugé) :**
- **Une seule image pour toutes les tailles.** Les réseaux affichent le même fichier sur la page de profil et à 32 px dans les commentaires. L'avatar garde donc seulement le glitch lisible en petit : le décalage violet derrière les lettres, et une déchirure sur le globe, jamais sur les lettres.
- **`SD_` plutôt que `</SD>`.** Dans un avatar de 32 px, les lettres de `SD_` font 7,3 px de haut et le D reste distinct du O. Avec `<SD>` elles tombent à 5,9 px, avec `</SD>` à 5,2 px, et le D se confond avec le O : on lirait « SO ».
- **Chakra Petch 700.** Testée contre 7 autres polices sur les confusions D/O et S/5 à la taille de l'avatar. Orbitron et Rajdhani confondent D et O ; Tektur confond S et 5 (« 5D ») ; Chakra Petch passe les deux, et c'est déjà la police du site.

---

## LinkedIn

### Ce qu'on change par rapport à aujourd'hui

| Section | Aujourd'hui | À faire |
|---|---|---|
| Photo | ancien logo `</SD>` | `logo/avatar.png` |
| Bannière | « Web & Mobile Developer » | `visuels/banniere-linkedin.png` |
| Titre | « Freelance Developer \| Flutter & Laravel Expert \| Creator of Innovative Tech Solutions » | titres ci-dessous (français et anglais) |
| Infos | formules génériques, sans preuve | textes ci-dessous |
| Expérience | une seule ligne, sans description | trois postes ci-dessous (Layers-Tec, freelance, stage SeniorDev) |
| Formation | « Licence professionnelle, Computer Programming » | **Licence en Architecture Logicielle** · ESGIS · 2022 |
| Langues | English, notions de base (+ score Duolingo 23) | **Français** : bilingue ou langue maternelle · **Anglais** : compétence professionnelle limitée (comme sur le CV : lecture technique). **Retirer l'application Duolingo** (section « Connecter des applications ») |
| Certifications (13) | en tête : « Comprendre le marché des Actions », « ChatGPT For Beginners » | **supprimer celles sans rapport avec le dev** (la bourse). LinkedIn les trie par date : on ne peut pas les réordonner |
| Compétences (19) | « Web Development », « Android Development » en tête | réorganiser : Laravel, Flutter, Next.js, FastAPI, Développement d'applications mobiles en premier |
| Sélection | absente | voir plus bas |
| Projets | absente | **ajouter la section** : voir plus bas |
| Services | absent | voir plus bas |
| « À l'écoute d'opportunités » | actif | **le garder visible des recruteurs uniquement** (pas de cadre vert) |
| Coordonnées | portfolio | ajouter GitHub : `github.com/Simeon013` |

### Titre (français)
```
Développeur web & mobile · Cofondateur & CTO de Layers-Tec | Je transforme un vrai problème de terrain en outil qui tourne | Laravel · Flutter · Next.js | Cotonou, Bénin
```

### Infos (français)
```
Une commande qui se perd entre la table et la cuisine. Un billet à contrôler à l'entrée d'un événement. Une file d'attente qui déborde.

C'est là que j'interviens : je transforme un vrai problème de terrain en outil qui tourne.

Je suis Siméon, développeur web et mobile à Cotonou : freelance depuis 2022, cofondateur et CTO de Layers-Tec depuis 2024. Je conçois et développe des sites avec back-office, des applications mobiles et des outils métier, du premier écran à la mise en ligne. Et ce qui est livré reste suivi : corrections, mises à jour, nouvelles fonctionnalités.

Quelques réalisations :
→ QuickEat (Layers-Tec) : commande au QR code pour les restaurants. J'en ai développé l'interface web (Next.js) et contribué à l'API (FastAPI).
→ ICIBillet Scan : les organisateurs contrôlent les billets par QR code à l'entrée des événements (Flutter).
→ Les sites de Layers-Tec, d'OC Digital et du Groupe ADECO (Layers-Tec), avec un back-office pour gérer contenus et blog (Laravel, Filament).
→ Une application de gestion d'assurance auto : véhicules, contrats, échéanciers et relances (Flutter).

Je travaille avec :
• les commerces et restaurants
• les organisateurs d'événements
• les startups et PME
• les agences et équipes tech qui cherchent un renfort

Mes armes : Laravel, Filament, Next.js, FastAPI côté web ; Flutter côté mobile (Android et iOS).
Formation : Licence en Architecture Logicielle, ESGIS.

Ici, je partage des astuces, de l'actu tech et quelques coulisses. Un projet en tête ? Écris-moi en message privé : WhatsApp et e-mail sont sur simeon013.github.io
```

### Titre et Infos (anglais)
Ton profil existe déjà en anglais : mets-y ces textes.

Titre :
```
Web & mobile developer · Co-founder & CTO of Layers-Tec | I turn real-world problems into tools that run | Laravel · Flutter · Next.js | Cotonou, Benin · open to remote work
```

Infos :
```
An order lost between the table and the kitchen. A ticket to check at the door. A queue that keeps growing.

That's where I come in: I turn real-world problems into tools that run.

I'm Siméon, a web and mobile developer based in Cotonou, Benin: freelance since 2022, and co-founder and CTO of Layers-Tec since 2024. I design and build websites with back offices, mobile apps and business tools, from the first screen to launch. And what I ship stays looked after: fixes, updates, new features.

Selected work:
→ QuickEat (Layers-Tec): QR-code ordering for restaurants. I built the web interface (Next.js) and contributed to the API (FastAPI).
→ ICIBillet Scan: event organisers check tickets by QR code at the door (Flutter).
→ Websites for Layers-Tec, OC Digital and Groupe ADECO (Layers-Tec), with a back office for content and blog (Laravel, Filament).
→ A car insurance management app: vehicles, contracts, payment schedules and reminders (Flutter).

I work with:
• shops and restaurants
• event organisers
• startups and SMEs
• agencies and tech teams looking for an extra pair of hands

Stack: Laravel, Filament, Next.js, FastAPI on the web; Flutter on mobile (Android and iOS).
Education: Bachelor's in Software Architecture, ESGIS.

Got a project in mind? Send me a message; my WhatsApp and email are at simeon013.github.io (English version: /en/).
```

### Expérience
1. **Cofondateur & CTO** · Layers-Tec · 2024 – aujourd'hui · Cotonou
   *Associe la Page LinkedIn de Layers-Tec pour afficher son logo.*
   ```
   Cofondateur et CTO de Layers-Tec : choix des technologies, répartition du travail, déploiement. Sur QuickEat, commande au QR code pour les restaurants : développement de l'interface web (carte côté client, écran de salle des serveurs, back-office du manager) en Next.js, et contributions à l'API FastAPI. Sites de Layers-Tec, d'OC Digital et du Groupe ADECO, avec back-office pour gérer contenus et blog (Laravel, Filament).
   ```
2. **Développeur web et mobile freelance** · Indépendant · août 2022 – aujourd'hui · Cotonou
   ```
   Applications mobiles Flutter pour des entreprises et des startups. Réalisations : ICIBillet Scan (contrôle des billets par QR code, toute l'application mobile), application de gestion d'assurance auto, application de commande pour une pâtisserie.
   ```
3. **Stagiaire développeur (stage de fin d'études)** · SeniorDev · avril – juillet 2022
   ```
   Une plateforme d'envoi de SMS en masse et une application de gestion de stocks pour une PME.
   ```

### Projets (nouvelle section)
**Ajouter une section › Recommandé › Ajouter des projets.** Pour chacun : nom, description courte, compétences, lien, et une capture (dans `assets/` du dépôt).

| Projet | Description | Lien |
|---|---|---|
| QuickEat | Commande au QR code en restaurant : le client commande depuis sa table, la salle suit en direct. Interface web (Next.js), API FastAPI. | https://simeon013.github.io/projets/quickeat |
| ICIBillet Scan | Les organisateurs et contrôleurs scannent le QR code des billets pour gérer l'accès aux événements (Flutter). | https://simeon013.github.io/projets/icibillet-scan |
| Sites Layers-Tec, OC Digital et Groupe ADECO | Sites avec back-office pour gérer contenus et blog (Laravel, Filament). | https://layers-tec.com |
| SmartQueue (en cours) | Gestion de files d'attente : établissements, services, tickets et historique (Laravel). | https://github.com/Simeon013/SmartQueue |

### Sélection (*Featured*)
1. **Lien** : https://simeon013.github.io (Portfolio)
2. **Lien** : https://simeon013.github.io/projets/quickeat (Étude de cas QuickEat)
3. **Lien** : https://simeon013.github.io/projets/icibillet-scan (Étude de cas ICIBillet Scan)
4. **Lien** : https://simeon013.github.io/cv/simeon-daouda-cv.pdf (CV)

### Services
**Profil › Ouvert à › Fournir des services.**
- Services : *Développement web*, *Développement d'applications mobiles*, *Développement de logiciels*, *Conception web*
- Lieu : Cotonou, **Accepte le travail à distance** coché
- Description :
```
Je transforme un vrai problème de terrain en outil qui tourne : sites avec back-office, applications mobiles Flutter (Android et iOS) et outils métier, du premier écran à la mise en ligne, puis la maintenance. Pour les commerces et restaurants, l'événementiel, les startups et PME, et les agences qui cherchent un renfort.
```

### Recommandations
Pour une vitrine, c'est ce qui rassure le plus. Demande-en 2 ou 3 : un collègue de Layers-Tec, un client (OC Digital ou le Groupe ADECO par exemple), ton maître de stage chez SeniorDev. **Profil › Plus › Demander une recommandation**, avec un message comme :
```
Salut [prénom], j'espère que tu vas bien ! Je remets mon profil LinkedIn à jour. Est-ce que tu accepterais d'écrire quelques lignes sur notre travail ensemble sur [projet] ? Deux ou trois phrases suffisent : ce que j'ai fait, et comment ça s'est passé. Merci beaucoup, et si je peux te rendre la pareille, dis-moi !
```

### Réglages
- URL : garde `linkedin.com/in/simeon013`.
- **Mode créateur** (bouton « Suivre » par défaut) : active-le, pour que les gens suivent tes posts sans devoir t'ajouter.

---

## Instagram

| Champ | Aujourd'hui | Nouveau |
|---|---|---|
| Photo | ancien logo | `logo/avatar.png` |
| Nom | Siméon Daouda | `Siméon Daouda · Dev web & mobile` (le nom est pris en compte par la recherche) |
| Catégorie | Science, Technology & Engineering | *Développeur* si proposé, sinon garde l'actuelle |
| Bio | en anglais, générique | ci-dessous |
| Lien | Bento + 2 autres | **`https://simeon013.github.io` seul** |
| Boutons de contact | – | **Modifier le profil › Options de contact** : e-mail et WhatsApp |

Bio (150 caractères) :
```
Dev web & mobile à Cotonou 🇧🇯
Astuces, actu tech, coulisses et quelques blagues de dev.
Mercenaire du développement ⚔️
```

**Stories à la une** (couvertures dans `visuels/une-*.png`) : commence par **Projets** `</>`, **Coulisses** `>_` et **Contact** `@`. Process `>>>` et FAQ `?` viendront quand tu auras la matière. Mieux vaut trois stories à la une remplies que cinq vides.

**Abonnements :** 530 abonnements pour 81 abonnés, ça fait « follow pour follow ». Trie petit à petit les comptes inactifs, jamais en masse (Instagram n'aime pas ça).

**Anciens posts** (démos Flutter : météo, horloge, login animé) : garde-les, ils montrent ton savoir-faire.

---

## Threads

| Champ | Aujourd'hui | Nouveau |
|---|---|---|
| Photo | ancien logo | `logo/avatar.png` (repris d'Instagram) |
| Bio | en anglais, identique à Instagram | ci-dessous |
| Lien | `url-r.fr/…` (lien raccourci, fait un peu spam) | **`https://simeon013.github.io`** |

Bio :
```
Dev web & mobile à Cotonou 🇧🇯 Je parle code, outils, actu tech, et parfois de mes galères. Mercenaire du développement.
```

---

## Liste de contrôle
- [ ] Les trois avatars remplacés par `logo/avatar.png`
- [ ] LinkedIn : bannière, titre et infos (français et anglais)
- [ ] LinkedIn : expérience (Layers-Tec, freelance, SeniorDev), formation, langues, Duolingo retiré
- [ ] LinkedIn : certifications triées, compétences réorganisées, GitHub dans les coordonnées
- [ ] LinkedIn : sections Projets, Sélection, Services ; mode créateur
- [ ] LinkedIn : 2 ou 3 demandes de recommandation envoyées
- [ ] Instagram : nom, bio, lien, boutons de contact
- [ ] Instagram : stories à la une Projets, Coulisses, Contact
- [ ] Threads : bio et lien
