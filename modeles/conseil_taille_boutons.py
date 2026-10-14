"""Conseil : 44 px, la taille minimum d'une zone à toucher.

    python modeles/conseil_taille_boutons.py

Sortie : calendrier/2026-10-21-conseil-taille-boutons/visuel.png (1080 × 1350).
Chiffres des guides officiels (sources dans le post.yml) : Apple 44 × 44 points,
Android 48 × 48 dp, W3C (WCAG 2.5.5) 44 × 44 pixels CSS.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-21-conseil-taille-boutons"
W, H = 1080, 1350


def doigt(c, cx, cy, r, couleur):
    """La trace d'un doigt : un disque translucide cerné."""
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=couleur, width=3 * c.s)
    c.d.ellipse(c._p(cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18), fill=couleur)


def visuel():
    c = Canvas(W, H)
    c.header(70, "CONSEIL UX · 02")
    c.tag((c.m, 170), "conseil")
    y = c.para((c.m, 226), "44 px : la taille minimum d'un bouton.", c.display(70), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 40
    half = (W - 2 * c.m - 30) / 2
    for i, bon in enumerate([False, True]):
        x = c.m + i * (half + 30)
        c.box(x, y, x + half, y + 380, fill=SURFACE, outline=GREEN if bon else LINE)
        c.protect(x, y, x + half, y + 380, pad=6)
        (c.check if bon else c.cross)(x + 30, y + 34, 24)
        c.text((x + 70, y + 32), "44 px et plus" if bon else "24 px", c.display(30), GREEN if bon else RED)
        cx = x + half / 2
        if bon:
            # une rangée d'icônes de 44 px (à l'échelle 2 : 88 px), bien espacées
            for k in range(3):
                bx = cx - 150 + k * 110
                c.box(bx, y + 160, bx + 88, y + 248, outline=GREEN, fill=(6, 40, 27), width=2)
            doigt(c, cx - 106 + 110, y + 204, 52, GREEN)
            c.text((cx, y + 310), "le doigt tombe juste", c.mono(22), GREEN, anchor="mm")
        else:
            for k in range(4):
                bx = cx - 106 + k * 56
                c.box(bx, y + 180, bx + 48, y + 228, outline=MUTED, fill=(20, 30, 26), width=2)
            doigt(c, cx - 10, y + 204, 52, RED)
            c.text((cx, y + 310), "deux boutons sous le doigt", c.mono(22), RED, anchor="mm")
    y += 430
    c.text((c.m, y), "CE QUE DISENT LES GUIDES", c.mono(20), FAINT)
    y += 46
    for nom, taille in [("Apple (iPhone, iPad)", "44 × 44 points"), ("Google (Android)", "48 × 48 dp"),
                        ("W3C (accessibilité web)", "44 × 44 px")]:
        c.text((c.m, y), nom, c.mono(26), TEXT)
        c.text((W - c.m, y), taille, c.mono(26, 500), GREEN, anchor="ra")
        c.hline(y + 50)
        y += 70
    c.para((c.m, y + 24), "Le dessin peut être plus petit.\nLa zone qu'on touche, non.", c.mono(27, 500), fill=GREEN)
    c.tear(668, 14, -24, color=VIOLET)
    c.tear(1190, 18, 28, color=GREEN, alpha=0.18)
    c.footer(H - 70, right="enregistre ce post")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print((OUT / "visuel.png").relative_to(ROOT))
