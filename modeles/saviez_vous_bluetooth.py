"""« Le saviez-vous » : Bluetooth, le nom d'un roi viking, et son logo, ses initiales en runes.

    python modeles/saviez_vous_bluetooth.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-10-30-saviez-vous-bluetooth/.
Faits vérifiés sur le site officiel du Bluetooth SIG (bluetooth.com, « Origin of the name ») :
Harald « Bluetooth » Gormsson, roi danois du Xe siècle, a uni le Danemark et la Norvège
vers 958 ; le nom proposé en 1996 par Jim Kardach (Intel) devait être provisoire ; les
autres noms (RadioWire, PAN) ont été écartés ; le logo réunit les runes ᚼ (H) et ᛒ (B).
Les runes sont dessinées au trait (la police du site ne les a pas).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-30-saviez-vous-bluetooth"
W, H = 1080, 1350
TOTAL = 5


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 03", f"{i:02d}/{TOTAL:02d}")
    return c


def trait(c, pts, cx, cy, e, couleur, epaisseur=10):
    c.d.line([tuple(c._p(cx + x * e, cy + y * e)) for x, y in pts], fill=couleur, width=int(epaisseur * c.s), joint="curve")


def rune_h(c, cx, cy, e, couleur):
    """ᚼ (Hagall) : un trait vertical et une croix en X."""
    trait(c, [(0, -100), (0, 100)], cx, cy, e, couleur)
    trait(c, [(-50, -50), (50, 50)], cx, cy, e, couleur)
    trait(c, [(50, -50), (-50, 50)], cx, cy, e, couleur)


def rune_b(c, cx, cy, e, couleur):
    """ᛒ (Bjarkan) : un trait vertical et deux pointes à droite."""
    trait(c, [(0, -100), (0, 100)], cx, cy, e, couleur)
    trait(c, [(0, -100), (55, -50), (0, 0), (55, 50), (0, 100)], cx, cy, e, couleur)


def logo(c, cx, cy, e, couleur):
    """Les deux runes superposées : la forme du logo, redessinée au trait."""
    trait(c, [(0, -100), (0, 100)], cx, cy, e, couleur)
    trait(c, [(-50, -50), (55, 50), (0, 100)], cx, cy, e, couleur)
    trait(c, [(-50, 50), (55, -50), (0, -100)], cx, cy, e, couleur)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Bluetooth porte le nom d'un roi viking.", c.display(72), fill=WHITE,
               leading=1.12, glitch=True, slice=0)
    c.para((c.m, y + 20), "Et son logo, ce sont ses initiales. En runes.", c.mono(30), fill=MUTED)
    logo(c, W / 2, 860, 2.0, VIOLET_SOFT)
    c.protect(W / 2 - 130, 640, W / 2 + 130, 1080)
    c.tear(700, 16, -26)
    c.tear(1150, 12, 24, color=GREEN, alpha=0.2)


def roi(c):
    c.tag((c.m, 170), "vers_958")
    y = c.para((c.m, 226), "Harald « Dent bleue », roi du Danemark.", c.display(64), fill=WHITE,
               leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "Harald Gormsson a régné au Xe siècle. Vers 958, il réunit le Danemark et la Norvège.",
               c.mono(28), fill=TEXT) + 40
    y = c.para((c.m, y), "Son surnom, «\u00a0Bluetooth\u00a0» (dent bleue), viendrait d'une dent morte, d'un gris bleuté.",
               c.mono(28), fill=TEXT) + 50
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.bar(c.m, y, y + 170)
    c.para((c.m + 36, y + 32), "Retiens le mot important : il a réuni.", c.mono(30, 500),
           width=W - 2 * c.m - 72, fill=GREEN)
    c.tear(y + 230, 20, -26)


def idee(c):
    c.tag((c.m, 170), "1996")
    y = c.para((c.m, 226), "1996 : il faut un nom de code.", c.display(64), fill=WHITE,
               leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "Plusieurs entreprises travaillent ensemble sur une liaison sans fil à courte portée, pour relier ordinateurs et téléphones.",
               c.mono(28), fill=TEXT) + 40
    y = c.para((c.m, y), "Jim Kardach, ingénieur chez Intel, propose «\u00a0Bluetooth\u00a0». Un roi qui a uni deux pays, pour une technologie qui veut unir deux mondes.",
               c.mono(28), fill=TEXT) + 50
    for k, (nom, x) in enumerate([("ordinateur", c.m), ("téléphone", W - c.m - 300)]):
        c.box(x, y, x + 300, y + 110, outline=GREEN if k else VIOLET, fill=SURFACE, width=3)
        c.text((x + 150, y + 55), nom, c.mono(28, 500), WHITE, anchor="mm")
        c.protect(x, y, x + 300, y + 110, pad=6)
    for k in range(7):
        x = c.m + 330 + k * 30
        c.d.line(c._p(x, y + 55, x + 14, y + 55), fill=GREEN, width=4 * c.s)
    c.tear(y + 170, 18, -26)


def provisoire(c):
    c.tag((c.m, 170), "provisoire")
    y = c.para((c.m, 226), "Ça ne devait être qu'un nom provisoire.", c.display(64), fill=WHITE,
               leading=1.12, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "Le marketing devait trouver mieux. Les deux autres idées sont tombées à l'eau :",
               c.mono(28), fill=TEXT) + 30
    for nom, raison in [("PAN", "trop de résultats déjà existants sur le web"),
                        ("RadioWire", "la marque n'a pas pu être vérifiée à temps")]:
        c.text((c.m, y), nom, c.display(44), VIOLET)
        y = c.para((c.m + 260, y + 10), raison, c.mono(26), width=W - 2 * c.m - 260, fill=MUTED) + 30
    y += 20
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.bar(c.m, y, y + 170)
    c.para((c.m + 36, y + 32), "Le nom provisoire est resté. (Rien n'est plus permanent qu'une solution temporaire.)",
           c.mono(28, 500), width=W - 2 * c.m - 72, fill=GREEN)
    c.tear(y + 230, 20, -26)


def fin(c):
    c.tag((c.m, 170), "le_logo")
    y = c.para((c.m, 226), "Et le logo ? Ses initiales, en runes.", c.display(64), fill=WHITE,
               leading=1.14, glitch=True, slice=1)
    y = c.para((c.m, y + 30), "Deux runes nordiques superposées : Hagall pour H, Bjarkan pour B. Harald Bluetooth.",
               c.mono(28), fill=TEXT) + 70
    cy = y + 130
    rune_h(c, 220, cy, 1.1, VIOLET_SOFT)
    c.text((220, cy + 150), "H", c.mono(30, 500), MUTED, anchor="mm")
    c.text((370, cy), "+", c.display(60), FAINT, anchor="mm")
    rune_b(c, 500, cy, 1.1, VIOLET_SOFT)
    c.text((515, cy + 150), "B", c.mono(30, 500), MUTED, anchor="mm")
    c.text((660, cy), "=", c.display(60), FAINT, anchor="mm")
    logo(c, 840, cy, 1.1, GREEN)
    c.protect(140, cy - 130, 940, cy + 170)
    c.para((c.m, cy + 230), "La prochaine fois que tu connectes tes écouteurs, salue le roi.", c.display(38, 500),
           fill=GREEN, leading=1.2)
    c.para((c.m, 1150), "Source : Bluetooth SIG, bluetooth.com (Origin of the name).", c.mono(20), fill=FAINT)
    c.tear(cy + 200, 10, -24)


SLIDES = [accroche, roi, idee, provisoire, fin]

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
