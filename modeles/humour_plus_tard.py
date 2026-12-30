"""Post léger du samedi : la mise à jour qu'on repousse toujours ; le bouton « Plus tard » est usé, l'autre a une toile d'araignée.

    python modeles/humour_plus_tard.py

Sortie : calendrier/2027-01-09-humour-plus-tard/visuel.png (1080 × 1350). Une seule fenêtre, en grand.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, ROOT, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-09-humour-plus-tard"
W, H = 1080, 1350
JAUNE = (255, 206, 92)
FIL = (176, 196, 188)


def toile(c, x, y, r, a0, a1):
    """Une toile d'araignée dans un coin : des rayons, et des fils qui pendent entre eux."""
    n, w = 5, round(2 * c.s)
    rayons = [math.radians(a0 + (a1 - a0) * k / (n - 1)) for k in range(n)]
    for a in rayons:
        c.d.line(c._p(x, y, x + r * math.cos(a), y + r * math.sin(a)), fill=FIL, width=w)
    for q in (0.28, 0.5, 0.72, 0.93):
        for a, b in zip(rayons, rayons[1:]):
            m, pts = (a + b) / 2, []
            for k in range(9):
                t = k / 8
                rr = r * q * (1 - 0.16 * math.sin(math.pi * t))
                ang = a + (b - a) * t
                pts += [x + rr * math.cos(ang), y + rr * math.sin(ang)]
            c.d.line(c._p(*pts), fill=FIL, width=w, joint="curve")


def visuel():
    c = Canvas(W, H, s=3)
    s = c.s
    c.header(70, "LA VIE EN LIGNE")
    c.tag((c.m, 160), "mise_à_jour")
    c.para((c.m, 210), "Promis, je la fais ce soir.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    x0, x1, y0, y1 = c.m, W - c.m, 370, 1190
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=36 * s, fill=(10, 28, 21), outline=(126, 160, 146), width=4 * s)
    c.text((W / 2, y0 + 92), "Mise à jour disponible", c.display(50, 600), WHITE, anchor="mm")
    c.text((W / 2, y0 + 166), "Durée : 4 minutes", c.mono(30), TEXT, anchor="mm")
    c.text((W / 2, y0 + 218), "Déjà repoussée 214 fois", c.mono(30, 500), JAUNE, anchor="mm")
    # « Installer » : neuf, jamais touché, avec sa toile d'araignée
    a0, a1, b0, b1 = x0 + 60, x1 - 60, y0 + 300, y0 + 470
    c.d.rounded_rectangle(c._p(a0, b0, a1, b1), radius=26 * s, fill=(13, 74, 52), outline=GREEN, width=4 * s)
    c.text((W / 2, (b0 + b1) / 2), "Installer", c.display(54, 600), GREEN, anchor="mm")
    toile(c, a1 - 8, b0 + 8, 150, 90, 180)
    toile(c, a0 + 8, b1 - 8, 104, 270, 360)
    xa, ya = a1 - 190, b0 + 6                               # l'araignée, au bout de son fil
    c.d.line(c._p(xa, ya, xa, ya + 74), fill=FIL, width=2 * s)
    for k in (-1, 1):
        for d in (-12, -4, 5, 13):
            c.d.line(c._p(xa, ya + 88, xa + k * 17, ya + 82 + d, xa + k * 25, ya + 92 + d), fill=FIL, width=round(2.4 * s), joint="curve")
    c.d.ellipse(c._p(xa - 11, ya + 74, xa + 11, ya + 102), fill=FIL)
    # « Plus tard » : enfoncé, usé, avec les traces de doigt
    b0, b1 = y0 + 530, y0 + 700
    c.d.rounded_rectangle(c._p(a0, b0, a1, b1), radius=26 * s, fill=(38, 46, 43), outline=(104, 118, 112), width=4 * s)
    for k, coul in enumerate(((46, 55, 51), (55, 65, 60), (66, 77, 71))):
        rx, ry = 230 - 58 * k, 74 - 17 * k
        c.d.ellipse(c._p(W / 2 - rx, (b0 + b1) / 2 - ry, W / 2 + rx, (b0 + b1) / 2 + ry), fill=coul)
    c.text((W / 2, (b0 + b1) / 2), "Pl s ta d", c.display(54, 600), (150, 164, 157), anchor="mm")
    for pts in ((a0 + 4, b0 + 50, a0 + 44, b0 + 66, a0 + 58, b0 + 96, a0 + 104, b0 + 108), (a1 - 4, b0 + 104, a1 - 50, b0 + 92, a1 - 70, b0 + 60, a1 - 112, b0 + 50), (a1 - 70, b0 + 60, a1 - 64, b0 + 22)):
        c.d.line(c._p(*pts), fill=(12, 18, 15), width=4 * s, joint="curve")
    c.text((W / 2, y1 - 56), "Un des deux boutons a beaucoup servi.", c.mono(26), MUTED, anchor="mm")
    c.footer(H - 70, right="tag celui qui repousse toujours")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
