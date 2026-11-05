"""Post léger du samedi : « je les lirai plus tard », les 47 onglets ouverts.

    python modeles/humour_onglets.py

Sortie : calendrier/2026-11-21-humour-onglets/visuel.png (1080 × 1350).
Mise en page « fausse interface » : une barre d'onglets de navigateur redessinée dans la DA
(aucun logo, aucun vrai site), qui déborde de minuscules onglets.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-21-humour-onglets"
W, H = 1080, 1350
AMBRE = (242, 184, 75)


def fenetre(c, x0, y0, x1, y1, n_onglets, actif_titre):
    """Une fenêtre de navigateur : la rangée d'onglets (de plus en plus étroits), la barre d'adresse."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * c.s, fill=SURFACE, outline=LINE, width=2 * c.s)
    c.protect(x0, y0, x1, y1, pad=6)
    rnd = random.Random(n_onglets)
    largeur = (x1 - x0 - 60) / n_onglets
    for k in range(n_onglets):
        ox = x0 + 20 + k * largeur
        actif = k == n_onglets - 1
        c.d.rounded_rectangle(c._p(ox, y0 + 16, ox + largeur - 3, y0 + 56), radius=6 * c.s,
                              fill=(14, 52, 38) if actif else (10, 30, 22), outline=GREEN if actif else LINE, width=1 * c.s)
        r = min(7, largeur / 3)
        if largeur > 10:
            px = ox + 16 if largeur > 140 else ox + largeur / 2  # l'icône du site : à gauche du titre s'il y a la place
            c.d.ellipse(c._p(px - r, y0 + 36 - r, px + r, y0 + 36 + r),
                        fill=[GREEN, VIOLET_SOFT, AMBRE, RED, MUTED][rnd.randrange(5)])
        if largeur > 140:
            c.text((ox + 30, y0 + 36), actif_titre if actif else "Article à lire", c.mono(16), TEXT, anchor="lm")
    c.d.rounded_rectangle(c._p(x0 + 20, y0 + 70, x1 - 20, y0 + 110), radius=20 * c.s, fill=(6, 22, 15), outline=LINE, width=2 * c.s)
    c.text((x0 + 44, y0 + 90), "« je le lirai plus tard »", c.mono(18), FAINT, anchor="lm")


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE NUMÉRIQUE")
    c.tag((c.m, 160), "onglets_ouverts")
    c.para((c.m, 210), "« Je les lirai plus tard. »", c.display(62), fill=WHITE, leading=1.1, glitch=True, slice=0,
           width=W - 2 * c.m)
    y = 330
    for k, (n, legende, couleur) in enumerate([(3, "Lundi", GREEN), (14, "Mercredi", AMBRE), (47, "Vendredi", RED)]):
        c.text((c.m, y), legende.upper(), c.mono(20, 500), couleur)
        fenetre(c, c.m, y + 34, W - c.m, y + 170, n, "Recette du poulet DG")
        c.text((W - c.m, y), f"{n} onglets", c.mono(20, 500), couleur, anchor="ra")
        y += 225
    c.box(c.m, y + 10, W - c.m, y + 190, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y + 10, W - c.m, y + 190, pad=4)
    c.para((c.m + 40, y + 44), "Plus tard : trois mois après. Le navigateur se ferme. Tout disparaît. Soulagement.",
           c.display(34, 500), fill=WHITE, width=W - 2 * c.m - 80, leading=1.25)
    c.tear(320, 8, -22)
    c.tear(y - 5, 8, 22, color=GREEN, alpha=0.2)
    c.footer(H - 70, right="tag celui qui en a 47")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
