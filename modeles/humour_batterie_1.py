"""Post léger du samedi : la batterie à 1 % au moment de payer.

    python modeles/humour_batterie_1.py

Sortie : calendrier/2026-12-05-humour-batterie-1/visuel.png (1080 × 1350).
Mise en page « fausse interface » : un écran de paiement redessiné dans la DA (aucun vrai service,
aucun logo), et l'alerte « batterie faible » qui tombe juste au-dessus du bouton « Confirmer ».
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-05-humour-batterie-1"
W, H = 1080, 1350
AMBRE = (242, 184, 75)


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE NUMÉRIQUE")
    c.tag((c.m, 160), "batterie_faible")
    c.para((c.m, 210), "Ton téléphone choisit toujours son moment.", c.display(56), fill=WHITE, leading=1.1,
           glitch=True, slice=0, width=W - 2 * c.m)
    # le téléphone
    x0, x1, y0, y1 = 250, 830, 360, 1150
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=48 * c.s, fill=SURFACE, outline=MUTED, width=3 * c.s)
    c.protect(x0, y0, x1, y1, pad=8)
    ex0, ey0, ex1, ey1 = x0 + 22, y0 + 56, x1 - 22, y1 - 30
    c.d.rectangle(c._p(ex0, ey0, ex1, ey1), fill=(6, 20, 14))
    # la barre d'état : l'heure, et la batterie à 1 %
    c.text((ex0 + 24, ey0 + 26), "12:47", c.mono(22, 500), TEXT, anchor="lm")
    bx = ex1 - 120
    c.d.rounded_rectangle(c._p(bx, ey0 + 14, bx + 56, ey0 + 38), radius=5 * c.s, outline=RED, width=2 * c.s)
    c.d.rectangle(c._p(bx + 4, ey0 + 18, bx + 8, ey0 + 34), fill=RED)
    c.text((bx + 66, ey0 + 26), "1 %", c.mono(22, 500), RED, anchor="lm")
    # la page de paiement, derrière
    y = ey0 + 90
    c.text((ex0 + 30, y), "Paiement", c.mono(26, 500), MUTED)
    c.text((ex0 + 30, y + 60), "Panier : 3 articles", c.mono(24), TEXT)
    c.text((ex0 + 30, y + 130), "15 500 F", c.display(72, 600), WHITE)
    c.d.rounded_rectangle(c._p(ex0 + 30, ey1 - 150, ex1 - 30, ey1 - 70), radius=18 * c.s, fill=(10, 52, 36), outline=GREEN, width=2 * c.s)
    c.text(((ex0 + ex1) / 2, ey1 - 110), "Confirmer le paiement", c.mono(26, 500), GREEN, anchor="mm")
    # l'alerte, par-dessus
    ay0, ay1 = ey0 + 330, ey0 + 560
    c.d.rounded_rectangle(c._p(ex0 + 20, ay0, ex1 - 20, ay1), radius=22 * c.s, fill=(34, 10, 14), outline=RED, width=3 * c.s)
    c.text(((ex0 + ex1) / 2, ay0 + 54), "Batterie faible", c.display(40, 600), WHITE, anchor="mm")
    c.text(((ex0 + ex1) / 2, ay0 + 112), "1 % restant", c.mono(28, 500), RED, anchor="mm")
    c.d.line(c._p(ex0 + 20, ay0 + 160, ex1 - 20, ay0 + 160), fill=(80, 30, 36), width=2 * c.s)
    c.text(((ex0 + ex1) / 2, ay0 + 196), "OK", c.mono(26, 500), AMBRE, anchor="mm")
    c.tear(330, 8, -22)
    c.tear(ay0 - 40 + 0, 6, 18, color=VIOLET, alpha=0.25)
    c.footer(H - 70, right="tag celui à qui c'est arrivé")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
