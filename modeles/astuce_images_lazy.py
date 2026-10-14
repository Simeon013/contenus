"""Astuce de code : charger les images seulement quand on les voit.

    python modeles/astuce_images_lazy.py

Sortie : calendrier/2026-10-26-astuce-images-lazy/visuel.png (1080 × 1350).
Source : MDN (attribut loading de <img>, width et height pour réserver la place).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, RED, ROOT, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-26-astuce-images-lazy"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H)
    c.header(70, "ASTUCE · HTML")
    c.tag((c.m, 170), "astuce")
    y = c.para((c.m, 226), "Tes images se chargent avant même qu'on les voie.", c.display(64), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 36
    c.cross(c.m, y + 4, 22)
    c.text((c.m + 40, y), "Tout se charge d'un coup, même tout en bas", c.mono(22), RED)
    y = c.code(c.m, y + 50, [
        '<img src="plat-du-jour.jpg">',
    ], size=24)
    y += 40
    c.check(c.m, y + 2, 22)
    c.text((c.m + 40, y), "Chargée quand elle approche de l'écran", c.mono(22), GREEN)
    y = c.code(c.m, y + 50, [
        '<img src="plat-du-jour.jpg"',
        '     loading="lazy"',
        '     width="800" height="600"',
        '     alt="Le plat du jour">',
    ], size=24)
    y += 36
    y = c.para((c.m, y), "loading=\"lazy\" : l'image attend son tour.\nwidth et height : la place est gardée, rien ne saute.",
               c.mono(25, 500), fill=TEXT, leading=1.5)
    c.para((c.m, y + 20), "Garde le chargement normal pour l'image du haut de la page : elle doit venir tout de suite.",
           c.mono(23), fill=MUTED)
    c.tear(640, 14, -24)
    c.tear(1190, 16, 28, color=GREEN, alpha=0.18)
    c.footer(H - 70, right="enregistre ce post")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print((OUT / "visuel.png").relative_to(ROOT))
