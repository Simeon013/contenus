"""« Le saviez-vous » : le four à micro-ondes est né d'une barre qui a fondu (Percy Spencer, 1945).

    python modeles/saviez_vous_micro_ondes.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-06-saviez-vous-micro-ondes/.
Mise en page « archive » : le dessin du brevet US 2 495 429 (domaine public, office américain
des brevets), teinté dans la DA. brevet-US2495429.png est le dessin tel qu'extrait de la page 1
du brevet (patentimages.storage.googleapis.com/pdfs/US2495429.pdf).
Faits : dépôt le 8 octobre 1945, brevet accordé le 24 janvier 1950, cédé à Raytheon ; une
pomme de terre cuite avec environ 240 kW·s, contre 72 000 kW·s au four électrique (texte du
brevet, colonne 3) ; la barre : chocolatée ou aux cacahuètes selon les récits (Library of
Congress, Smithsonian), d'où la prudence du texte.
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, GREEN_SOFT, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-06-saviez-vous-micro-ondes"
W, H = 1080, 1350
TOTAL = 5
DESSIN = OUT / "brevet-US2495429.png"


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 04", f"{i:02d}/{TOTAL:02d}")
    return c


def barre_fondue(c, x, y, w, h):
    """Une barre chocolatée vue de face : la moitié droite s'affaisse et coule en gouttes."""
    brun, bord, creux = (98, 58, 32), (150, 96, 60), (72, 42, 22)
    ferme = w * 0.55
    # emballage (moitié gauche)
    c.d.polygon([c._p(*p) for p in [(x, y - 18), (x + ferme * 0.55, y - 18), (x + ferme * 0.55, y + h + 18), (x, y + h + 18),
                                     (x + 22, y + h * 0.75), (x, y + h / 2), (x + 22, y + h * 0.25)]], fill=(34, 24, 66), outline=VIOLET_SOFT)
    c.text((x + ferme * 0.28, y + h / 2), "CHOCO", c.mono(24, 500), VIOLET_SOFT, anchor="mm")
    # partie intacte, avec ses carrés
    x0 = x + ferme * 0.55
    c.d.rounded_rectangle(c._p(x0, y, x + ferme, y + h), radius=8 * c.s, fill=brun, outline=bord, width=3 * c.s)
    c.d.line(c._p((x0 + x + ferme) / 2, y + 10, (x0 + x + ferme) / 2, y + h - 10), fill=creux, width=3 * c.s)
    # partie fondue : le bord supérieur s'affaisse, des gouttes pendent
    xf = x + ferme
    haut = [(xf, y), (xf + w * 0.12, y + h * 0.18), (xf + w * 0.25, y + h * 0.45), (xf + w * 0.38, y + h * 0.75), (xf + w * 0.45, y + h * 0.95)]
    bas = [(xf + w * 0.45, y + h * 1.1), (xf + w * 0.3, y + h * 1.06), (xf + w * 0.16, y + h * 1.03), (xf, y + h)]
    c.d.polygon([c._p(*p) for p in haut + bas], fill=brun)
    for gx, longueur in [(0.10, 0.55), (0.24, 0.95), (0.36, 0.4)]:
        cx = xf + w * gx
        c.d.rounded_rectangle(c._p(cx - 9, y + h * 0.95, cx + 9, y + h * (1.05 + longueur)), radius=9 * c.s, fill=brun)
        r = 15
        c.d.ellipse(c._p(cx - r, y + h * (1.05 + longueur) - r, cx + r, y + h * (1.05 + longueur) + r), fill=brun)
    c.protect(x, y - 18, x + w, y + h * 2.2, pad=8)


def ondes(c, cx, cy, n=4, couleur=GREEN):
    for k in range(n):
        r = 40 + k * 34
        c.d.arc(c._p(cx - r, cy - r, cx + r, cy + r), start=-40, end=40, fill=couleur, width=3 * c.s)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Le micro-ondes est né d'une barre qui a fondu dans une poche.", c.display(68),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 20), "1945. Un ingénieur radar. Une poche toute collante.", c.mono(28), fill=MUTED)
    barre_fondue(c, 330, 820, 560, 130)
    ondes(c, 230, 885, couleur=GREEN)
    c.tear(700, 14, -26)
    c.tear(1180, 10, 24, color=GREEN, alpha=0.2)


def radar(c):
    c.tag((c.m, 170), "raytheon_1945")
    y = c.para((c.m, 226), "Percy Spencer fabrique des pièces de radar.", c.display(64), fill=WHITE, leading=1.14,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Il travaille chez Raytheon, aux États-Unis, sur le magnétron : la pièce qui produit les ondes des radars pendant la Seconde Guerre mondiale.",
               c.mono(28), fill=TEXT, width=W - 2 * c.m) + 50
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.bar(c.m, y, y + 170)
    c.para((c.m + 40, y + 34), "Un jour, près d'un magnétron en marche, il sent que la barre dans sa poche a fondu.",
           c.mono(29, 500), width=W - 2 * c.m - 80, fill=GREEN)
    c.para((c.m, y + 210), "Chocolatée ou aux cacahuètes ? Les récits ne sont pas d'accord. Mais elle avait fondu.", c.mono(23), fill=FAINT,
           width=W - 2 * c.m)
    c.tear(y + 380, 16, -24)


def declic(c):
    c.tag((c.m, 170), "le_déclic")
    y = c.para((c.m, 226), "Au lieu de s'énerver, il fait des tests.", c.display(66), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y += 50
    for k, (titre, texte) in enumerate([("Du maïs", "devant le magnétron : il éclate en pop-corn."),
                                        ("Un œuf", "il chauffe de l'intérieur, à toute vitesse."),
                                        ("Une boîte en métal", "pour garder les ondes enfermées avec la nourriture.")]):
        c.text((c.m, y), f"0{k + 1}", c.display(52), VIOLET)
        c.text((c.m + 110, y + 4), titre, c.display(40), WHITE)
        c.para((c.m + 110, y + 60), texte, c.mono(26), fill=TEXT, width=W - 2 * c.m - 110)
        y += 190
    c.para((c.m, y + 10), "C'est l'idée du four : des ondes qui chauffent l'eau des aliments, dans une boîte fermée.",
           c.mono(26, 500), fill=GREEN, width=W - 2 * c.m)
    c.tear(y + 150, 14, 26)


def teinter(chemin, couleur=GREEN_SOFT):
    """Traits sombres sur papier → traits clairs (couleur de la DA) sur fond transparent."""
    gris = Image.open(chemin).convert("L")
    alpha = ImageOps.invert(gris).point(lambda v: 0 if v < 40 else min(255, int(v * 1.3)))
    im = Image.new("RGBA", gris.size, couleur + (0,))
    im.putalpha(alpha)
    return im


def brevet(c):
    c.tag((c.m, 170), "le_brevet")
    y = c.para((c.m, 226), "Le 8 octobre 1945, il dépose le brevet.", c.display(64), fill=WHITE, leading=1.14,
               glitch=True, slice=1, width=W - 2 * c.m)
    c.text((c.m, y + 22), "Son titre : « Method of treating foodstuffs ».", c.mono(23), MUTED)
    y += 90
    x0, x1, y0, y1 = c.m, W - c.m, y, y + 600
    c.box(x0, y0, x1, y1, fill=(6, 22, 15), outline=LINE)
    dessin = teinter(DESSIN)
    lw = x1 - x0 - 40
    lh = lw * dessin.height / dessin.width
    dessin = dessin.resize((int(lw * c.s), int(lh * c.s)), Image.LANCZOS)
    oy = y0 + (y1 - y0 - lh) / 2
    c.img.paste(dessin, (int((x0 + 20) * c.s), int(oy * c.s)), dessin)
    # repère : les aliments sur le tapis roulant (en haut à droite du dessin d'origine)
    fx, fy = x0 + 20 + lw * 0.85, oy + lh * 0.45
    c.d.ellipse(c._p(fx - 62, fy - 62, fx + 62, fy + 62), outline=VIOLET, width=4 * c.s)
    lx, ly = fx - 250, fy + 150  # l'étiquette, sur un fond plein pour rester lisible sur le dessin
    c.d.line(c._p(fx - 40, fy + 48, lx + 150, ly), fill=VIOLET, width=3 * c.s)
    c.d.rectangle(c._p(lx - 14, ly - 8, lx + 196, ly + 40), fill=(6, 22, 15), outline=VIOLET, width=2 * c.s)
    c.text((lx + 91, ly + 16), "les aliments", c.mono(22, 500), WHITE, anchor="mm")
    c.protect(x0, y0, x1, y1, pad=6)
    c.para((c.m, y1 + 24), "Le dessin du brevet US 2 495 429, accordé le 24 janvier 1950 et cédé à Raytheon. Domaine public.",
           c.mono(21), fill=FAINT, width=W - 2 * c.m)


def chiffre(c):
    c.tag((c.m, 170), "dans_le_brevet")
    c.text((c.m, 250), "300", c.display(300, 700), GREEN)
    c.glitch((c.m, 250), "300", c.display(300, 700), fill=GREEN, offset=6)
    y = c.para((c.m, 590), "fois moins d'énergie qu'un four électrique pour cuire une pomme de terre.", c.display(46, 500),
               fill=WHITE, leading=1.2, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Dans son brevet, Spencer compte environ 240 kW·s avec son système, contre 72 000 kW·s au four.",
               c.mono(25), fill=TEXT, width=W - 2 * c.m) + 50
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.para((c.m + 40, y + 34), "La prochaine fois que tu réchauffes ton plat, pense à une barre fondue.", c.display(36, 500),
           fill=WHITE, width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, y + 210), "Sources : brevet US 2 495 429 ; Library of Congress ; National Inventors Hall of Fame.",
           c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [accroche, radar, declic, brevet, chiffre]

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
