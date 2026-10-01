"""Visuels des profils : bannière LinkedIn et couvertures des stories à la une Instagram.

    python modeles/profil.py

Sortie dans profil/visuels/.
- banniere-linkedin.png (1584 × 396) : le texte reste dans la moitié droite, car la
  photo de profil recouvre le bas à gauche et le mobile rogne les côtés.
- une-*.png (1080 × 1920) : Instagram n'affiche que le centre dans un rond ;
  l'icône tient dans ce cercle.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, LINE, MUTED, ROOT, VIOLET, WHITE, Canvas

OUT = ROOT / "profil" / "visuels"


def banniere():
    c = Canvas(1584, 396, s=4, margin=0, sortie=2)  # 3168 × 792 : net sur les écrans haute densité
    # Globe à gauche, derrière la photo de profil : une signature, pas le sujet.
    c.globe(250, 160, 230, spin=-8)
    c.tear(120, 16, -30)
    c.tear(300, 10, 24, color=GREEN, alpha=0.2)

    x = 640
    c.text((x, 64), "<mercenaire_du_développement>", c.display(24), GREEN)
    c.glitch_slice((x, 104), "Je transforme un vrai problème", c.display(50))
    c.glitch((x, 166), "de terrain en outil qui tourne.", c.display(50))
    c.para((x, 250), "Web · Mobile · Outils métier — Laravel · Flutter · Next.js", c.mono(22), width=880, fill=MUTED)
    c.text((x, 300), "simeon013.github.io", c.mono(22, 500), GREEN)
    c.text((x + c.length("simeon013.github.io", c.mono(22, 500)) + 24, 300), "·  Cotonou, Bénin", c.mono(22), MUTED)
    # Tout le bloc de texte est protégé : les déchirures passent derrière et ne se voient que sur le globe.
    c.protect(x - 20, 50, 1560, 336, pad=0)
    return c.save(OUT / "banniere-linkedin.png")


def couverture(nom: str, symbole: str, taille: int = 300):
    c = Canvas(1080, 1920, margin=0)
    cx, cy = 540, 960
    # Cercle discret : repère de ce qu'Instagram garde, et rappel de l'anneau du globe.
    for r, couleur in [(430, LINE), (400, (8, 48, 32))]:
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=couleur, width=3 * c.s)
    f = c.display(taille)
    largeur = c.length(symbole, f)
    haut = f.getbbox(symbole, anchor="la")
    hauteur = (haut[3] - haut[1]) / c.s
    y = cy - hauteur / 2 - haut[1] / c.s
    c.glitch_slice((cx - largeur / 2, y), symbole, f, dx=22, band=(0.5, 0.62), fill=GREEN, offset=10, color=WHITE)
    c.tear(cy + 70, 16, -26, alpha=0.3)
    return c.save(OUT / f"une-{nom}.png")


COUVERTURES = [
    ("projets", "</>", 300),
    ("process", ">>>", 300),
    ("faq", "?", 420),
    ("contact", "@", 400),
    ("coulisses", ">_", 340),
]

if __name__ == "__main__":
    banniere()
    for nom, symbole, taille in COUVERTURES:
        couverture(nom, symbole, taille)
    for f in sorted(OUT.iterdir()):
        print(f"{f.relative_to(ROOT)}")
