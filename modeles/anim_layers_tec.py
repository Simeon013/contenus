"""Couverture animée de l'étude de cas Layers-Tec : le poids de la page qui fond.

    python modeles/anim_layers_tec.py

Sortie : 00-accroche-animee.mp4 (1080 × 1350, 7 s, en boucle) dans le dossier du post.
Première image = « 4,2 Mo » et la phrase d'accroche : c'est la miniature du carrousel.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, brouiller, video  # noqa: E402
from content_kit import GREEN, MUTED, VIOLET, WHITE  # noqa: E402
from etude_layers_tec import OUT, TOTAL, H, slide  # noqa: E402

DUREE = 7.0
# Temps clés (s)
BARRE, FONTE, FIN_FONTE, BOUCLE = 0.9, 1.5, 3.3, DUREE - 0.15


def poids(t):
    """De 4 200 Ko à 100 Ko, affiché comme un humain l'écrirait."""
    ko = 4200 - (4200 - 100) * adoucir((t - FONTE) / (FIN_FONTE - FONTE))
    if ko >= 1000:
        return f"{ko / 1000:.1f} Mo".replace(".", ",")
    return f"{int(round(ko / 10) * 10)} Ko"


def image(t):
    c = slide(1)
    i = int(t * FPS)
    f = c.display(170)
    c.tag((c.m, 170), "étude_de_cas")

    # 4,2 Mo : blanc, puis barré et éteint quand la fonte commence
    if t < BARRE:
        c.glitch_slice((c.m - 4, 230), "4,2 Mo", f, dx=22, band=(0.46, 0.58), offset=7)
    else:
        c.glitch((c.m - 4, 230), "4,2 Mo", f, fill=MUTED, offset=4)
        p = adoucir((t - BARRE) / 0.4)
        c.strike(c.m + 4, c.m + 4 + p * c.length("4,2 Mo", f), 330)

    # La flèche pousse, le compteur descend jusqu'à 100 Ko
    if t >= FONTE:
        c.arrow(c.m + 20, 470, length=80 * adoucir((t - FONTE) / 0.3), fill=GREEN)
        valeur = poids(t)
        if t < FIN_FONTE:
            c.text((c.m + 130, 420), valeur, c.display(110), GREEN)
        else:
            c.glitch((c.m + 130, 420), valeur, c.display(110), fill=GREEN, offset=6)

    y = c.para((c.m, 600), "On a refait le site de Layers-Tec. Voici la démarche, sans jargon.",
               c.display(46, 500), fill=WHITE, leading=1.2, protect=True)
    legende = "Le poids de la page d'accueil, avant et après."
    c.para((c.m, y + 30), brouiller(legende, (t - FIN_FONTE) / 0.6, i) if t >= FIN_FONTE else "",
           c.mono(24), fill=MUTED)

    c.tear(560, 16, -26)
    c.tear(1100, 20, 26, color=GREEN, alpha=0.2)
    # Glitch fort, 0,15 s : au début de la fonte, à l'arrivée, et pour boucler
    for moment in (FONTE, FIN_FONTE, BOUCLE):
        if 0 <= t - moment < 0.15:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(200, 1150), rnd.randint(12, 50), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="glisse", arrow=True)
    return c.render()


if __name__ == "__main__":
    sortie = OUT / "00-accroche-animee.mp4"
    video(image, DUREE, sortie)
    for t, nom in [(0, "a"), (2.2, "b"), (5, "c")]:
        image(t).save(Path("/tmp") / f"anim-{nom}.png")
    print(f"{sortie.relative_to(OUT.parent.parent)} ({TOTAL} slides fixes à côté)")
