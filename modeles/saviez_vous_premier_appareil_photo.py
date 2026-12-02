"""« Le saviez-vous » : le premier appareil photo numérique (Kodak, 1975).

    python modeles/saviez_vous_premier_appareil_photo.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-18-saviez-vous-premier-appareil-photo/.
Mise en page « grand chiffre » : un nombre énorme par slide (0,01 ; 100 × 100 ; 23 s ; 3,6 kg ; × 5 000).
Faits (Wikipédia, article « Steven Sasson », d'après BBC Future, décembre 2025) : appareil portable construit
par Steven Sasson chez Kodak en 1975 ; capteur CCD Fairchild de 100 × 100 pixels (0,01 mégapixel) ; images en
noir et blanc ; enregistrement numérique sur cassette, 23 secondes par image ; 3,6 kg (8 livres).
Comparaison : un téléphone de 50 mégapixels compte 5 000 fois plus de points (50 000 000 / 10 000).
La page « histoire » de Kodak ne répond plus (404) : on cite Wikipédia et la BBC.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-18-saviez-vous-premier-appareil-photo"
W, H = 1080, 1350
TOTAL = 5


def slide(i):
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 09", f"{i:02d}/{TOTAL:02d}")
    return c


def grand(c, y, chiffre, unite, couleur=GREEN, taille=220):
    """Le grand chiffre, puis son unité juste dessous."""
    c.glitch((c.m - 6, y), chiffre, c.display(taille, 700), couleur, offset=8)
    c.text((c.m, y + taille * 1.2), unite, c.display(44, 600), WHITE)
    return y + taille * 1.2 + 80


def pixels(c, x0, y0, taille, n, graine=3):
    """Une image très pixelisée : n × n carrés en niveaux de gris, comme une photo de 1975."""
    rnd = random.Random(graine)
    p = taille / n
    for i in range(n):
        for j in range(n):
            # un visage très grossier : un disque clair au centre, sur un fond plus sombre
            dx, dy = (i - n / 2 + 0.5) / n, (j - n / 2 + 0.3) / n
            clair = 1 - min(1, (dx * dx + dy * dy) * 5)
            v = int(40 + 170 * clair + rnd.randint(-18, 18))
            v = max(20, min(235, v))
            c.d.rectangle(c._p(x0 + i * p, y0 + j * p, x0 + (i + 1) * p - 1, y0 + (j + 1) * p - 1), fill=(v, v, v))


def couverture(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = grand(c, 230, "0,01", "mégapixel")
    c.para((c.m, y), "C'est la définition du tout premier appareil photo numérique portable, construit chez Kodak en 1975 par un jeune ingénieur, Steven Sasson.",
           c.mono(28), fill=TEXT, width=W - 2 * c.m, leading=1.45)
    pixels(c, W - c.m - 300, 860, 300, 12)
    c.text((W - c.m - 300, 1180), "à quoi ressemblait une photo", c.mono(19), FAINT)


def definition(c):
    c.tag((c.m, 170), "la_definition")
    y = grand(c, 230, "100 × 100", "points, et pas un de plus", taille=170)
    c.para((c.m, y), "10 000 points au total, en noir et blanc. Assez pour reconnaître une silhouette, pas pour lire un visage.",
           c.mono(28), fill=TEXT, width=W - 2 * c.m, leading=1.45)
    pixels(c, c.m, 830, 330, 20, graine=5)
    c.text((c.m + 350, 880), "une image", c.mono(22), MUTED)
    c.text((c.m + 350, 914), "de 1975", c.mono(22), MUTED)
    c.text((c.m + 350, 990), "(agrandie,", c.mono(20), FAINT)
    c.text((c.m + 350, 1020), "chaque carré = 1 point)", c.mono(20), FAINT)


def cassette(c, x0, y0, w):
    s, h = c.s, w * 0.62
    c.d.rounded_rectangle(c._p(x0, y0, x0 + w, y0 + h), radius=14 * s, fill=SURFACE, outline=MUTED, width=3 * s)
    c.d.rounded_rectangle(c._p(x0 + w * 0.12, y0 + h * 0.18, x0 + w * 0.88, y0 + h * 0.62), radius=10 * s, outline=LINE, width=3 * s)
    for k in (0.32, 0.68):
        cx, cy, r = x0 + w * k, y0 + h * 0.4, w * 0.09
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=GREEN, width=4 * s)
        c.d.ellipse(c._p(cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), fill=GREEN)
    c.d.polygon([(v * s) for v in (x0 + w * 0.25, y0 + h, x0 + w * 0.32, y0 + h * 0.78, x0 + w * 0.68, y0 + h * 0.78, x0 + w * 0.75, y0 + h)],
                outline=MUTED)


def lenteur(c):
    c.tag((c.m, 170), "la_patience")
    y = grand(c, 230, "23 s", "pour enregistrer une seule photo")
    c.para((c.m, y), "L'image était gravée sur une cassette audio, comme une chanson. Aujourd'hui, ton téléphone prend plusieurs photos par seconde.",
           c.mono(28), fill=TEXT, width=W - 2 * c.m, leading=1.45)
    cassette(c, W / 2 - 220, 880, 440)


def poids(c):
    c.tag((c.m, 170), "le_poids")
    y = grand(c, 230, "3,6 kg", "pour le prototype de 1975", couleur=VIOLET_SOFT)
    c.para((c.m, y), "Portable et sur batterie, mais plus lourd que deux grandes bouteilles d'eau. Un téléphone d'aujourd'hui pèse autour de 200 g, près de 18 fois moins.",
           c.mono(28), fill=TEXT, width=W - 2 * c.m, leading=1.45)
    # la balance : le prototype d'un côté, un téléphone de l'autre
    yb = 1060
    c.d.line(c._p(c.m + 80, yb, W - c.m - 80, yb), fill=MUTED, width=4 * c.s)
    c.d.rounded_rectangle(c._p(c.m + 100, yb - 150, c.m + 380, yb - 4), radius=14 * c.s, fill=SURFACE, outline=VIOLET_SOFT, width=3 * c.s)
    c.text((c.m + 240, yb - 77), "3,6 kg", c.display(40, 600), VIOLET_SOFT, anchor="mm")
    c.telephone(W - c.m - 200, yb - 70, 130)
    c.text((W - c.m - 200, yb + 30), "~ 0,2 kg", c.mono(22), MUTED, anchor="mm")


def fin(c):
    c.tag((c.m, 170), "aujourd_hui")
    y = grand(c, 230, "× 5 000", "plus de points dans ton téléphone", taille=190)
    y = c.para((c.m, y), "Un téléphone de 50 mégapixels compte 5 000 fois plus de points que l'appareil de 1975. En couleur, en un clin d'œil, et dans ta poche.",
               c.mono(28), fill=TEXT, width=W - 2 * c.m, leading=1.45)
    c.para((c.m, y + 30), "Tout a commencé avec 10 000 points en noir et blanc, et 23 secondes de patience.",
           c.mono(26), fill=MUTED, width=W - 2 * c.m, leading=1.45)
    c.para((c.m, 1120), "Sources : Wikipédia (« Steven Sasson ») ; BBC Future, décembre 2025.", c.mono(21), fill=MUTED, width=W - 2 * c.m)


SLIDES = [couverture, definition, lenteur, poids, fin]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
