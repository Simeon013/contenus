"""« Le saviez-vous » : le QR code, inventé pour des pièces de voiture après une partie de go.

    python modeles/saviez_vous_qr.py [dossier]

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/<dossier>/.
Faits vérifiés (sources dans le post.yml) : Denso Wave, qrcode.com, Japan Patent Office.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import qrcode  # noqa: E402
from content_kit import BLACK, FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

DOSSIER = sys.argv[1] if len(sys.argv) > 1 else "2026-10-05-saviez-vous-qr-code"
OUT = ROOT / "calendrier" / DOSSIER
W, H = 1080, 1350
TOTAL = 5


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 01", f"{i:02d}/{TOTAL:02d}")
    return c


def goban(c, x, y, taille, cases=9, pierres=None):
    """Plateau de go stylisé : grille verte, pierres blanches et violettes."""
    pas = taille / (cases - 1)
    for k in range(cases):
        c.d.line(c._p(x, y + k * pas, x + taille, y + k * pas), fill=LINE, width=3 * c.s)
        c.d.line(c._p(x + k * pas, y, x + k * pas, y + taille), fill=LINE, width=3 * c.s)
    r = pas * 0.42
    for (i, j, couleur) in pierres or []:
        cx, cy = x + i * pas, y + j * pas
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=WHITE if couleur == "b" else VIOLET,
                    outline=BLACK, width=2 * c.s)
    c.protect(x - r, y - r, x + taille + r, y + taille + r, pad=4)


PIERRES = [(2, 2, "b"), (3, 2, "n"), (3, 3, "b"), (4, 3, "n"), (2, 4, "n"), (5, 4, "b"), (4, 5, "b"),
           (5, 5, "n"), (6, 6, "b"), (3, 6, "b"), (6, 3, "n"), (1, 5, "b"), (5, 1, "n"), (7, 2, "b")]


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Le QR code a été inventé pour… des pièces de voiture.", c.display(70),
               fill=WHITE, leading=1.12, glitch=True, slice=0)
    c.para((c.m, y + 20), "Et l'idée est venue d'une partie de go.", c.mono(28), fill=MUTED)
    goban(c, 250, 700, 520, pierres=PIERRES)
    c.tear(820, 18, -26)
    c.tear(1170, 12, 24, color=GREEN, alpha=0.2)


def probleme(c):
    c.tag((c.m, 170), "1994_japon")
    y = c.para((c.m, 226), "Chez Denso, fabricant de pièces auto, le code-barres ne suit plus.", c.display(60),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y += 40
    for ligne in ["Une vingtaine de caractères au maximum.", "Il faut le viser dans le bon sens."]:
        c.text((c.m, y), "×", c.display(34), VIOLET)
        y = c.para((c.m + 48, y + 4), ligne, c.mono(29), width=W - 2 * c.m - 48) + 22
    y += 30
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.bar(c.m, y, y + 170)
    c.para((c.m + 36, y + 32), "La mission de l'ingénieur Masahiro Hara : un code qui stocke plus, et se lit vite.",
           c.mono(28, 500), width=W - 2 * c.m - 72, fill=GREEN)
    c.tear(y + 230, 20, -26)


def idee(c):
    c.tag((c.m, 170), "l_idée")
    c.glitch_slice((c.m, 222), "Une partie de go", c.display(66))
    c.glitch((c.m, 300), "à la pause déjeuner.", c.display(66))
    c.para((c.m, 410), "Des pierres noires et blanches sur une grille : une information qu'on lit dans les deux sens, en un coup d'œil.",
           c.mono(28), fill=TEXT)
    goban(c, 180, 640, 440, pierres=PIERRES)
    c.arrow(700, 860, length=60, fill=GREEN)
    # esquisse d'un QR : damier de modules + un repère carré
    x0, y0, m = 790, 700, 32
    motif = ["1110101", "1010011", "1110110", "0001010", "1101111", "0110101", "1011011"]
    for j, ligne in enumerate(motif):
        for i, v in enumerate(ligne):
            if v == "1":
                c.d.rectangle(c._p(x0 + i * m, y0 + j * m, x0 + (i + 1) * m - 3, y0 + (j + 1) * m - 3), fill=GREEN)
    c.protect(x0, y0, x0 + 7 * m, y0 + 7 * m, pad=4)
    c.tear(1180, 16, 24, color=GREEN, alpha=0.2)


def liberte(c):
    c.tag((c.m, 170), "le_coup_de_génie")
    y = c.para((c.m, 226), "Denso aurait pu le faire payer. Elle l'a laissé libre.", c.display(66),
               fill=WHITE, leading=1.12, glitch=True, slice=0)
    y = c.para((c.m, y + 30), "L'entreprise garde le brevet, mais a annoncé dès le départ qu'elle ne l'exercerait pas pour les QR codes standard.",
               c.mono(28), fill=TEXT) + 50
    c.text((c.m, y), "Résultat : il est partout.", c.display(44), GREEN)
    y += 90
    x = c.m
    for mot in ["menus", "billets", "paiements", "wifi", "colis"]:
        x = c.chip(x, y, mot, size=24) + 14
    c.tear(y + 150, 20, -26)


def fin(c):
    c.tag((c.m, 170), "la_morale")
    y = c.para((c.m, 226), "Une bonne idée vient parfois d'un plateau de jeu.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=1)
    q = qrcode.QRCode(border=2, box_size=12, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data("https://simeon013.github.io")
    q.make(fit=True)
    # Modules sombres sur fond clair, comme le veut la norme : un QR inversé (clair sur sombre)
    # échoue sur beaucoup de lecteurs.
    img = q.make_image(fill_color=(0, 0, 0), back_color=(30, 242, 160)).convert("RGB")
    cote = 360
    img = img.resize((cote * c.s, cote * c.s))
    c.img.paste(img, (int(c.m * c.s), int((y + 60) * c.s)))
    c.protect(c.m, y + 60, c.m + cote, y + 60 + cote, pad=10)
    c.para((c.m + cote + 50, y + 90), "Celui-là, c'est un vrai. Scanne-le : il mène à mon portfolio.",
           c.mono(28, 500), width=W - 2 * c.m - cote - 50, fill=GREEN)
    c.para((c.m + cote + 50, y + 290), "Abonne-toi pour d'autres « le saviez-vous ».",
           c.mono(24), width=W - 2 * c.m - cote - 50, fill=MUTED)
    c.para((c.m, 1120), "Sources : Denso Wave (qrcode.com), Japan Patent Office.", c.mono(20), fill=FAINT)
    c.tear(y + 40, 12, -24)


SLIDES = [accroche, probleme, idee, liberte, fin]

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
