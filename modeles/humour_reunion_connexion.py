"""Post léger du samedi : la connexion qui lâche en pleine réunion en ligne, en BD de 3 cases.

    python modeles/humour_reunion_connexion.py

Sortie : calendrier/2026-11-07-humour-reunion-connexion/visuel.png (1080 × 1350).
Mise en page « BD en 3 cases » ; personnages dessinés dans la DA (têtes rondes, traits simples).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-07-humour-reunion-connexion"
W, H = 1080, 1350


def reseau(c, x, y, barres, couleur):
    """L'icône du Wi-Fi : un point et 3 arcs, dont `barres` allumés (le reste en gris)."""
    cx, cy = x + 40, y + 36
    c.d.ellipse(c._p(cx - 5, cy - 5, cx + 5, cy + 5), fill=couleur if barres else FAINT)
    for k in range(3):
        r = 14 + k * 11
        c.d.arc(c._p(cx - r, cy - r, cx + r, cy + r), start=225, end=315, fill=couleur if k < barres else FAINT, width=4 * c.s)
    if barres == 0:
        c.cross(cx + 30, cy - 34, 16, fill=couleur)


def tete(c, cx, cy, r, bouche="parle", couleur=TEXT):
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=couleur, width=4 * c.s)
    if bouche == "grimace":  # yeux de travers, bouche tordue
        c.d.line(c._p(cx - r * 0.5, cy - r * 0.3, cx - r * 0.15, cy - r * 0.15), fill=couleur, width=4 * c.s)
        c.d.ellipse(c._p(cx + r * 0.2, cy - r * 0.42, cx + r * 0.5, cy - r * 0.08), outline=couleur, width=4 * c.s)
        c.d.line(c._p(cx - r * 0.45, cy + r * 0.45, cx - r * 0.1, cy + r * 0.25, cx + r * 0.15, cy + r * 0.55, cx + r * 0.5, cy + r * 0.3),
                 fill=couleur, width=4 * c.s)
        return
    for sx in (-1, 1):
        c.d.ellipse(c._p(cx + sx * r * 0.35 - 6, cy - r * 0.25 - 6, cx + sx * r * 0.35 + 6, cy - r * 0.25 + 6), fill=couleur)
    if bouche == "parle":
        c.d.ellipse(c._p(cx - r * 0.22, cy + r * 0.25, cx + r * 0.22, cy + r * 0.55), outline=couleur, width=4 * c.s)
    else:  # « attend » : bouche plate
        c.d.line(c._p(cx - r * 0.3, cy + r * 0.4, cx + r * 0.3, cy + r * 0.4), fill=couleur, width=4 * c.s)


def case(c, y0, y1, numero):
    c.box(c.m, y0, W - c.m, y1, fill=SURFACE, outline=LINE)
    c.text((c.m + 20, y0 + 14), f"0{numero}", c.mono(20, 500), FAINT)
    c.protect(c.m, y0, W - c.m, y1, pad=6)


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE DE DEV")
    c.tag((c.m, 160), "réunion_en_ligne")
    c.para((c.m, 210), "Le réseau qui lâche en réunion.", c.display(58), fill=WHITE, leading=1.1, glitch=True,
           slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    hc = 280
    ys = [330, 330 + hc + 22, 330 + 2 * (hc + 22)]

    # case 1 : tu présentes, tout va bien
    y = ys[0]
    case(c, y, y + hc, 1)
    reseau(c, x1 - 140, y + 20, 3, GREEN)
    tete(c, x0 + 140, y + 160, 62, "parle", WHITE)
    c.d.rounded_rectangle(c._p(x0 + 240, y + 70, x1 - 40, y + 210), radius=24 * c.s, fill=(14, 40, 30), outline=LINE, width=2 * c.s)
    c.para((x0 + 270, y + 92), "« Donc, le point le plus important de ce projet, c'est… »", c.mono(26), fill=TEXT, width=x1 - x0 - 330)
    c.text((x0 + 140, y + 240), "toi", c.mono(20), MUTED, anchor="mm")

    # case 2 : les autres ne t'entendent plus
    y = ys[1]
    case(c, y, y + hc, 2)
    reseau(c, x1 - 140, y + 20, 1, RED)
    for k, nom in enumerate(["le client", "le chef", "l'autre dev"]):
        cx = x0 + 150 + k * 300
        tete(c, cx, y + 130, 48, "attend", TEXT)
        c.text((cx, y + 196), nom, c.mono(19), MUTED, anchor="mm")
    c.para((x0 + 40, y + 214), "« Tu nous entends ?…  …tends ?…  …ends ? »", c.mono(26, 500), fill=VIOLET_SOFT, width=x1 - x0 - 80)

    # case 3 : l'image figée sur ta grimace
    y = ys[2]
    case(c, y, y + hc, 3)
    reseau(c, x1 - 140, y + 20, 0, RED)
    c.d.rectangle(c._p(x0 + 60, y + 44, x0 + 330, y + 224), outline=WHITE, width=3 * c.s)
    tete(c, x0 + 195, y + 134, 64, "grimace", WHITE)
    c.text((x0 + 195, y + 250), "image figée", c.mono(19, 500), RED, anchor="mm")
    c.para((x0 + 380, y + 60), "Ta pire grimace, figée en grand sur l'écran de tout le monde.", c.display(34, 500), fill=WHITE,
           width=x1 - x0 - 420, leading=1.2)
    c.para((x0 + 380, y + 214), "Pendant 40 secondes.", c.mono(24), fill=MUTED)

    c.tear(ys[1] - 12, 8, -22)
    c.tear(ys[2] - 12, 8, 22, color=GREEN, alpha=0.2)
    c.footer(H - 70, right="partage-le à ton équipe")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
