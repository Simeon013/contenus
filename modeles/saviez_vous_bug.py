"""« Le saviez-vous » : le premier « bug » informatique était un vrai papillon de nuit (1947).

    python modeles/saviez_vous_bug.py [dossier]

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/<dossier>/.
Faits vérifiés (sources dans le post.yml) : Smithsonian (National Museum of American History,
objet 1994.0191.01) et U.S. Naval History and Heritage Command (photo NH 96566-KN).
La page du journal est redessinée dans la DA (la photo d'archive n'a pas pu être téléchargée).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

DOSSIER = sys.argv[1] if len(sys.argv) > 1 else "2026-10-16-saviez-vous-premier-bug"
OUT = ROOT / "calendrier" / DOSSIER
W, H = 1080, 1350
TOTAL = 5


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 02", f"{i:02d}/{TOTAL:02d}")
    return c


def papillon(c, cx, cy, e=1.0, couleur=VIOLET_SOFT, contour=VIOLET):
    """Papillon de nuit stylisé, vu de dessus : 4 ailes, un corps, deux antennes."""
    def pts(liste):
        return [c._p(cx + x * e, cy + y * e) for x, y in liste]
    for sens in (-1, 1):
        haut = [(0, -10), (sens * 60, -70), (sens * 150, -62), (sens * 170, -20), (sens * 120, 18), (sens * 20, 10)]
        bas = [(0, 6), (sens * 100, 22), (sens * 120, 70), (sens * 80, 110), (sens * 30, 90), (0, 40)]
        c.d.polygon(pts(haut), fill=couleur, outline=contour, width=int(3 * c.s))
        c.d.polygon(pts(bas), fill=couleur, outline=contour, width=int(3 * c.s))
        # nervures
        c.d.line(pts([(sens * 10, -4), (sens * 120, -40)]), fill=contour, width=int(2 * c.s))
        c.d.line(pts([(sens * 10, 14), (sens * 85, 70)]), fill=contour, width=int(2 * c.s))
        c.d.line(pts([(sens * 4, -40), (sens * 40, -100), (sens * 56, -104)]), fill=contour, width=int(3 * c.s))
    c.d.ellipse(pts([(-12, -46), (12, 70)]), fill=(20, 8, 40), outline=contour, width=int(3 * c.s))
    c.protect(cx - 175 * e, cy - 110 * e, cx + 175 * e, cy + 115 * e, pad=6)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Le premier « bug » informatique était… un vrai insecte.", c.display(70),
               fill=WHITE, leading=1.12, glitch=True, slice=0)
    c.para((c.m, y + 20), "Un papillon de nuit, coincé dans une machine, en 1947.", c.mono(28), fill=MUTED)
    papillon(c, W / 2, 860, e=1.9)
    c.tear(640, 16, -26)
    c.tear(1150, 12, 24, color=GREEN, alpha=0.2)


def machine(c):
    c.tag((c.m, 170), "1947_harvard")
    y = c.para((c.m, 226), "Le 9 septembre 1947, le Mark II fait des erreurs.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "Le Mark II, c'est un calculateur géant de l'université Harvard. Pas de puces : des milliers de relais, de petits interrupteurs qui claquent.",
               c.mono(28), fill=TEXT) + 50
    # une rangée de relais, l'un d'eux en défaut
    x0, taille, ecart = c.m + 20, 92, 34
    for k in range(7):
        x = x0 + k * (taille + ecart)
        defaut = k == 4
        c.box(x, y, x + taille, y + taille + 40, outline=VIOLET if defaut else LINE, fill=SURFACE, width=3)
        c.d.line(c._p(x + 20, y + 30, x + taille - 20, y + 30 + (24 if defaut else 0)), fill=VIOLET if defaut else GREEN, width=int(5 * c.s))
        c.text((x + taille / 2, y + taille + 8), f"#{66 + k}", c.mono(20), VIOLET if defaut else FAINT, anchor="ma")
    c.protect(x0, y, x0 + 7 * (taille + ecart), y + taille + 40, pad=6)
    y += taille + 110
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.bar(c.m, y, y + 150)
    c.para((c.m + 36, y + 30), "Les opérateurs ouvrent les panneaux, un par un, pour trouver ce qui cloche.",
           c.mono(28, 500), width=W - 2 * c.m - 72, fill=GREEN)
    c.tear(y + 210, 20, -26)


def journal(c):
    c.tag((c.m, 170), "15_h_45")
    y = c.para((c.m, 226), "Relais n° 70, panneau F : un papillon de nuit.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y += 40
    # la page du journal de bord, redessinée
    x0, x1, y0, y1 = c.m, W - c.m, y, y + 640
    c.box(x0, y0, x1, y1, outline=LINE, fill=(232, 240, 228), width=2)
    for k in range(1, 12):
        c.d.line(c._p(x0 + 20, y0 + k * 52, x1 - 20, y0 + k * 52), fill=(196, 214, 204), width=int(2 * c.s))
    encre = (28, 40, 90)
    c.text((x0 + 36, y0 + 64), "1545", c.mono(30, 500), encre)
    c.text((x0 + 150, y0 + 64), "Relay #70 Panel F", c.mono(30, 500), encre)
    c.text((x0 + 150, y0 + 116), "(moth) in relay.", c.mono(30, 500), encre)
    # le papillon scotché, avec son ruban adhésif
    papillon(c, (x0 + x1) / 2, y0 + 330, e=0.9, couleur=(150, 132, 112), contour=(70, 58, 46))
    c.d.rectangle(c._p((x0 + x1) / 2 - 190, y0 + 300, (x0 + x1) / 2 + 190, y0 + 360), fill=(244, 246, 236))
    papillon(c, (x0 + x1) / 2, y0 + 330, e=0.9, couleur=(150, 132, 112), contour=(70, 58, 46))
    c.text((x0 + 150, y0 + 500), "First actual case of", c.mono(30, 500), encre)
    c.text((x0 + 150, y0 + 552), "bug being found.", c.mono(30, 500), encre)
    c.protect(x0, y0, x1, y1, pad=6)
    c.para((c.m, y1 + 24), "« Premier cas réel de bug trouvé. » Le papillon est scotché dans le journal de bord. (Page redessinée d'après l'original.)",
           c.mono(24), fill=MUTED)


def blague(c):
    c.tag((c.m, 170), "le_clin_d_oeil")
    y = c.para((c.m, 226), "Le mot « bug » existait déjà. C'est ça qui est drôle.", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "Dès les années 1870, Thomas Edison appelait « bugs » les petits défauts de ses machines. Les ingénieurs le disaient depuis longtemps.",
               c.mono(28), fill=TEXT) + 40
    y = c.para((c.m, y), "En 1947, pour une fois, le bug était un vrai insecte. D'où la note, pleine d'humour.",
               c.mono(28), fill=TEXT) + 50
    c.box(c.m, y, W - c.m, y + 190, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 190, pad=4)
    c.bar(c.m, y, y + 190)
    c.para((c.m + 36, y + 30), "L'équipe du Mark II, dont la mathématicienne Grace Hopper, a ensuite popularisé « bug » et « debug » en informatique.",
           c.mono(28, 500), width=W - 2 * c.m - 72, fill=GREEN)
    c.tear(y + 250, 20, -26)


def fin(c):
    c.tag((c.m, 170), "la_suite")
    y = c.para((c.m, 226), "La page existe toujours, papillon compris.", c.display(64),
               fill=WHITE, leading=1.14, glitch=True, slice=1)
    y = c.para((c.m, y + 30), "Elle est conservée au musée national d'histoire américaine, à Washington (Smithsonian).",
               c.mono(28), fill=TEXT) + 40
    papillon(c, 250, y + 150, e=0.9)
    c.para((470, y + 70), "La prochaine fois que ton code plante, tu sais quoi vérifier.", c.display(40, 500),
           width=W - 470 - c.m, fill=GREEN, leading=1.2)
    c.para((c.m, y + 360), "Abonne-toi pour d'autres « le saviez-vous ».", c.mono(26), fill=MUTED)
    c.para((c.m, 1120), "Sources : Smithsonian, National Museum of American History ; U.S. Naval History and Heritage Command.",
           c.mono(20), fill=FAINT)
    c.tear(y + 300, 12, -24)


SLIDES = [accroche, machine, journal, blague, fin]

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
