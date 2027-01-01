# Contenus

Posts LinkedIn, Instagram et Threads de Siméon Daouda, dans la DA du portfolio (simeon013.github.io).

## Comment ça tourne

```
dimanche          lundi → vendredi                     à l'heure du post
Claude prépare  →  tu valides la pull request       →  GitHub publie ce qui est
la semaine         (tu corriges, puis tu fusionnes)     arrivé à son heure
```

1. **Préparer.** Chaque dimanche, une routine Claude suit `docs/routine-hebdo.md` : veille de l'actualité, choix des sujets dans `idees.md`, textes, visuels, vidéo. Elle ouvre une pull request « Semaine du … ».
2. **Valider.** Tu relis la PR : visuels, textes, dates. Tu demandes des changements en commentaire, ou tu modifies directement. Le workflow *Vérifier le calendrier* contrôle chaque post. **Rien ne part tant que la PR n'est pas fusionnée.**
3. **Publier.** Supabase lance le workflow *Publier* quand un post validé arrive à son heure (à 5 minutes près). Il publie les posts de `main` dont l'heure est passée, note le lien dans `publie.yml`, et ouvre une issue si quelque chose échoue.

Un post urgent (actualité, astuce du moment) suit le même chemin, en plus court : demande à Claude un « post express », fusionne la PR, il part à l'heure indiquée, ou tout de suite si elle est passée.

## Un post

Un dossier par post dans `calendrier/`, nommé `AAAA-MM-JJ-sujet`, avec ses fichiers et un `post.yml` :

```yaml
date: 2026-10-05 08:41          # heure du Bénin, tirée au hasard dans le créneau (7 h 30-9 h 45 ou 12 h-13 h 45)
titre: QuickEat, étude de cas   # pour s'y retrouver, jamais publié
pilier: etude-de-cas            # conseil | guide-client | terrain | coulisses | etude-de-cas | actu
sources: []                     # obligatoire pour « actu » : liens vérifiés

linkedin:
  texte: |
    Le texte du post. Les #hashtags deviennent de vrais hashtags.
  medias: [carrousel.pdf]       # un PDF (carrousel) | 1 à 20 images | une vidéo | rien
  titre_document: QuickEat — étude de cas

instagram:
  type: carrousel               # image | carrousel (2 à 10) | reel | story
  legende: |
    La légende.
  medias: [01-cover.png, 02-problem.png]

threads:
  texte: |                      # 500 caractères au plus : court, ton de conversation
    Une phrase forte ou une question.
  medias: [01-cover.png]        # facultatif : 0 à 20 images, ou une vidéo
  suite:                        # facultatif : réponses publiées en chaîne (mini-fil)
    - Deuxième post du fil.
    - Troisième post du fil.
```

Retirer la section d'un réseau = ne pas publier dessus. Les stories avec sticker (sondage, question) ne passent pas par l'API : elles restent à poster à la main.

## Commandes

```bash
pip install -r requirements.txt
python outils/publier.py verifier          # contrôle le calendrier
python outils/publier.py publier --essai   # ce qui partirait maintenant, sans publier
python modeles/exemples.py                 # régénère les exemples de formats
```

## Où est quoi

| Quoi | Où |
|---|---|
| DA : couleurs, polices, glitch, globe | `outils/content_kit.py`, `outils/polices/` |
| Modèles de visuels | `modeles/` |
| Captures des projets | `assets/` |
| Idées, piliers, règles | `idees.md` |
| Consignes de la routine du dimanche | `docs/routine-hebdo.md` |
| Mise en route (comptes, jetons, secrets) | `docs/installation.md` |
| Publication | `outils/publier.py`, `outils/linkedin.py`, `outils/instagram.py`, `outils/threads.py`, `outils/medias.py` |
