"""Reel « 3 réflexes mobile » (ven. 9 octobre), au rythme de lecture de la charte.

    python modeles/reel_3_reflexes.py          # vidéo + son
    python modeles/reel_3_reflexes.py apercu   # une image par scène

Première version trop rapide (10 s, texte illisible : demande de Siméon depuis l'app).
Ici chaque texte apparaît en 0,6 s puis reste immobile le temps d'être lu ; les trois
réflexes arrivent l'un après l'autre et restent à l'écran ensemble.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from animation import FPS, video  # noqa: E402
from content_kit import GREEN, MUTED, ROOT, VIOLET, WHITE, Canvas  # noqa: E402
from exemples import scramble  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-09-reel-3-reflexes"
REVELE = 0.6  # durée d'apparition d'un texte
ITEMS = ["Images en WebP, à la bonne taille", "Zones tactiles de 44 px minimum", "Un contraste lisible au soleil"]
ECART = 3.2   # un réflexe toutes les 3,2 s
# début de chaque scène : accroche, question, les 3 réflexes, signature
CUES = [0, 3.5, 8.5, 8.5 + 2 * ECART + 5.0]
DUREE = CUES[-1] + 4.0


def image(t):
    c = Canvas(1080, 1920, s=1)
    c.d.rectangle([0, 0, int(1080 * t / DUREE), 8], fill=GREEN)  # barre de progression
    c.text((c.m, 190), "</SD>", c.mono(26), GREEN)
    c.text((c.w - c.m, 190), "3 RÉFLEXES MOBILE", c.mono(24), MUTED, anchor="ra")
    f = c.display(96)
    scene = max(i for i, v in enumerate(CUES) if t >= v)
    local = t - CUES[scene]
    frame = int(t * FPS)
    # première image lisible en entier : c'est la miniature tant que la vidéo n'a pas démarré
    p = (lambda x: 1) if t == 0 else (lambda x: x / REVELE)

    if scene == 0:
        c.tag((c.m, 640), "réalité_terrain", size=40)
        c.para((c.m, 720), scramble("Ton appli marche sur ton PC.", p(local), frame), f, fill=WHITE, leading=1.1, glitch=True)
    elif scene == 1:
        c.para((c.m, 640), scramble("Et sur un petit Android, en 3G, en plein soleil ?", p(local), frame), f, fill=WHITE, leading=1.1, glitch=True)
    elif scene == 2:
        c.tag((c.m, 520), "3_réflexes", size=40)
        y = 620
        for i, item in enumerate(ITEMS):
            if local >= i * ECART:
                c.text((c.m, y), f"0{i + 1}", c.display(80), VIOLET)
                y2 = c.para((c.m + 130, y + 10), scramble(item, (local - i * ECART) / REVELE, frame + i), c.display(58, 500),
                            width=c.w - 2 * c.m - 130, fill=WHITE, leading=1.15)
                y = max(y2, y + 110) + 60
    else:
        c.globe(540, 760, 360, spin=-8 + local * 8)
        c.glitch((c.w / 2, 1240), "Siméon Daouda", c.display(80), anchor="ma")
        c.text((c.w / 2, 1350), "Mercenaire du développement", c.display(46, 500), GREEN, anchor="ma")
        c.text((c.w / 2, 1450), "Abonne-toi pour la suite", c.mono(32), MUTED, anchor="ma")

    # déchirures de 0,2 s aux changements de scène
    for cue in CUES[1:-1]:
        if 0 <= t - cue < 0.2:
            rnd = random.Random(frame)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(300, 1600), rnd.randint(10, 60), rnd.randint(-60, 60), color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    return c.render()


def bande_son(sortie):
    import son
    effets = []
    for k, d in enumerate(CUES[:-1]):
        if k:
            effets.append((d, son.glitch(graine=k)))
        if k < 2:  # le texte s'écrit
            effets += [(d + 0.05 + j * 0.05, son.tic(graine=k * 100 + j)) for j in range(11)]
    for i, n in enumerate((79, 83, 86)):  # un réflexe, une note qui monte
        d = CUES[2] + i * ECART
        effets += [(d + j * 0.05, son.tic(graine=500 + i * 20 + j) * 0.6) for j in range(10)]
        effets.append((d + REVELE, son.blip(n)))
    effets.append((CUES[3] + 0.3, son.reussite()))
    son.ecrire_wav(sortie, son.mixer(DUREE, son.musique(DUREE), effets))
    return sortie


if __name__ == "__main__":
    if sys.argv[1:] == ["apercu"]:
        for k, t in enumerate([0, 2.5, 6.5, CUES[2] + 2 * ECART + 2, CUES[3] + 1.5]):
            image(t).save(OUT / f"apercu-{k}.png")
        sys.exit()
    import son
    sortie = OUT / "reel.mp4"
    video(image, DUREE, sortie)
    wav = bande_son(OUT / "bande-son.wav")
    son.ajouter_son(sortie, wav)
    wav.unlink()
    print(f"{sortie.relative_to(ROOT)} ({DUREE:.1f} s)")
