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
from content_kit import FAINT, GREEN, GREEN_SOFT, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-06-saviez-vous-micro-ondes"
W, H = 1080, 1350
TOTAL = 5
AMBRE_CHAUD = (242, 184, 75)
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


def magnetron(c, x, y, w=220, h=170, actif=True):
    """Le magnétron, dessiné simplement : un bloc avec des aimants et une sortie d'ondes."""
    c.d.rounded_rectangle(c._p(x, y, x + w, y + h), radius=14 * c.s, fill=SURFACE, outline=VIOLET_SOFT, width=4 * c.s)
    cx, cy = x + w / 2, y + h / 2
    c.d.ellipse(c._p(cx - 46, cy - 46, cx + 46, cy + 46), outline=TEXT, width=4 * c.s)
    for k in range(8):  # les cavités de l'anode, vues de face
        import math
        a = k * math.pi / 4
        c.d.ellipse(c._p(cx + 30 * math.cos(a) - 7, cy + 30 * math.sin(a) - 7, cx + 30 * math.cos(a) + 7, cy + 30 * math.sin(a) + 7), outline=TEXT, width=2 * c.s)
    c.d.ellipse(c._p(cx - 8, cy - 8, cx + 8, cy + 8), fill=GREEN if actif else FAINT)
    c.d.rectangle(c._p(x + w, cy - 16, x + w + 30, cy + 16), fill=VIOLET_SOFT)


def ondes_vers(c, x0, x1, cy, couleur=GREEN, n=5):
    """Des ondes qui partent vers la droite : arcs qui s'élargissent."""
    pas = (x1 - x0) / n
    for k in range(n):
        r = 30 + k * 8
        cx = x0 + k * pas
        c.d.arc(c._p(cx - r, cy - r, cx + r, cy + r), start=-45, end=45, fill=couleur, width=4 * c.s)


def poche(c, x, y, fondu=True):
    """Une poche de veste vue de face, avec la barre dedans, qui coule."""
    brun = (98, 58, 32)
    c.d.rounded_rectangle(c._p(x, y, x + 230, y + 270), radius=20 * c.s, outline=MUTED, width=3 * c.s)
    c.d.line(c._p(x, y + 70, x + 230, y + 70), fill=MUTED, width=3 * c.s)  # le rabat
    c.d.rounded_rectangle(c._p(x + 70, y + 30, x + 160, y + 200), radius=10 * c.s, fill=brun)
    c.d.rectangle(c._p(x + 70, y + 30, x + 160, y + 80), fill=(34, 24, 66))
    c.text((x + 115, y + 55), "CHOCO", c.mono(18, 500), VIOLET_SOFT, anchor="mm")
    if fondu:
        for gx, lg in [(90, 70), (118, 110), (145, 50)]:
            c.d.rounded_rectangle(c._p(x + gx - 8, y + 190, x + gx + 8, y + 200 + lg), radius=8 * c.s, fill=brun)
            c.d.ellipse(c._p(x + gx - 13, y + 190 + lg, x + gx + 13, y + 216 + lg), fill=brun)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Le micro-ondes est né d'une barre qui a fondu dans une poche.", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 20), "1945. Un ingénieur radar. Une poche toute collante.", c.mono(28), fill=MUTED)
    y0 = 700
    magnetron(c, c.m, y0, 220, 170)
    ondes_vers(c, c.m + 270, c.m + 520, y0 + 85)
    poche(c, W - c.m - 250, y0 - 50)
    c.text((c.m + 110, y0 + 200), "le magnétron", c.mono(22, 500), WHITE, anchor="ma")
    c.text((c.m + 110, y0 + 232), "(il fabrique les ondes", c.mono(19), MUTED, anchor="ma")
    c.text((c.m + 110, y0 + 258), "des radars)", c.mono(19), MUTED, anchor="ma")
    c.text((c.m + 395, y0 + 150), "les ondes", c.mono(22, 500), GREEN, anchor="ma")
    c.text((W - c.m - 135, y0 + 310), "la barre fond", c.mono(22, 500), RED, anchor="ma")
    c.protect(c.m, y0 - 60, W - c.m, y0 + 340, pad=6)
    c.tear(640, 14, -26)


def radar(c):
    c.tag((c.m, 170), "raytheon_1945")
    y = c.para((c.m, 226), "Percy Spencer fabrique des pièces de radar.", c.display(64), fill=WHITE, leading=1.14,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Il travaille chez Raytheon, aux États-Unis, sur le magnétron : la pièce qui fabrique les ondes des radars.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    # le radar : le magnétron envoie des ondes, elles rebondissent sur un avion et reviennent
    magnetron(c, c.m, y + 20, 180, 140)
    ondes_vers(c, c.m + 230, c.m + 560, y + 90, GREEN, 6)
    ax, ay = W - c.m - 150, y + 90  # un avion, de profil
    c.d.polygon([c._p(ax - 90, ay), c._p(ax + 90, ay - 10), c._p(ax + 110, ay), c._p(ax + 90, ay + 10)], fill=TEXT)
    c.d.polygon([c._p(ax - 10, ay), c._p(ax + 30, ay - 70), c._p(ax + 50, ay - 70), c._p(ax + 30, ay)], fill=TEXT)
    c.d.polygon([c._p(ax - 70, ay), c._p(ax - 60, ay - 34), c._p(ax - 48, ay - 34), c._p(ax - 50, ay)], fill=TEXT)
    c.text((c.m + 90, y + 180), "magnétron", c.mono(20, 500), WHITE, anchor="ma")
    c.text((c.m + 400, y + 160), "les ondes partent…", c.mono(19), GREEN, anchor="ma")
    c.text((ax + 10, y + 130), "…rebondissent sur l'avion", c.mono(19), MUTED, anchor="ma")
    c.protect(c.m, y, W - c.m, y + 210, pad=6)
    y += 260
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.bar(c.m, y, y + 150)
    c.para((c.m + 40, y + 30), "Un jour, devant un magnétron en marche, il sent que la barre dans sa poche a fondu.",
           c.mono(27, 500), width=W - 2 * c.m - 80, fill=GREEN)
    c.para((c.m, y + 186), "Chocolatée ou aux cacahuètes ? Les récits ne sont pas d'accord. Mais elle avait fondu.", c.mono(22), fill=FAINT,
           width=W - 2 * c.m)


def molecule(c, x, y, angle, couleur):
    """Une molécule d'eau stylisée : un O et deux H, tournée de `angle` degrés."""
    import math
    r = math.radians(angle)
    for da in (-52, 52):
        a2 = r + math.radians(da)
        hx, hy = x + 30 * math.sin(a2), y - 30 * math.cos(a2)
        c.d.line(c._p(x, y, hx, hy), fill=couleur, width=3 * c.s)
        c.d.ellipse(c._p(hx - 9, hy - 9, hx + 9, hy + 9), fill=TEXT)
    c.d.ellipse(c._p(x - 15, y - 15, x + 15, y + 15), fill=couleur)


def declic(c):
    c.tag((c.m, 170), "le_déclic")
    y = c.para((c.m, 226), "Au lieu de s'énerver, il fait des tests.", c.display(62), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m) + 30
    for k, (titre, texte) in enumerate([("Du maïs", "devant le magnétron : il éclate en pop-corn."),
                                        ("Un œuf", "il chauffe de l'intérieur, à toute vitesse.")]):
        c.text((c.m, y), f"0{k + 1}", c.display(44), VIOLET)
        c.text((c.m + 90, y + 2), titre, c.display(36), WHITE)
        c.text((c.m + 300, y + 22), texte, c.mono(22), TEXT, anchor="lm")
        y += 80
    y += 30
    c.text((c.m, y), "CE QUI SE PASSE DANS L'ALIMENT", c.mono(19, 500), GREEN)
    y += 50
    # avant : molécules d'eau calmes ; après : elles tournent dans tous les sens = chaleur
    bw = (W - 2 * c.m - 80) / 2
    for k, (titre, agite) in enumerate([("sans ondes : l'eau est calme", False), ("avec les ondes : l'eau s'agite", True)]):
        x0 = c.m + k * (bw + 80)
        c.box(x0, y, x0 + bw, y + 280, fill=SURFACE, outline=RED if agite else LINE)
        import random
        rnd = random.Random(3)
        for i in range(9):
            mx, my = x0 + 60 + (i % 3) * (bw - 120) / 2, y + 60 + (i // 3) * 80
            ang = rnd.uniform(-160, 160) if agite else 0
            molecule(c, mx, my + 10, ang, RED if agite else VIOLET_SOFT)
            if agite:
                c.d.arc(c._p(mx - 34, my - 24, mx + 34, my + 44), start=200, end=320, fill=AMBRE_CHAUD, width=2 * c.s)
        c.text((x0 + bw / 2, y + 300), titre, c.mono(19, 500), RED if agite else MUTED, anchor="ma")
    ondes_vers(c, c.m + bw + 4, c.m + bw + 60, y + 140, GREEN, 3)
    c.protect(c.m, y, W - c.m, y + 330, pad=6)
    y += 360
    c.para((c.m, y), "Les ondes font tourner les molécules d'eau des aliments des milliards de fois par seconde. Ce frottement, c'est la chaleur. Enfermées dans une boîte en métal, elles cuisent vite : c'est le four.",
           c.mono(23), fill=TEXT, width=W - 2 * c.m)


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
    def etiquette(fx, fy, texte, lx, ly, couleur=VIOLET):
        """Une étiquette en français, reliée à la pièce du dessin (positions en fraction du dessin)."""
        px, py = x0 + 20 + lw * fx, oy + lh * fy
        tw = c.length(texte, c.mono(20, 500)) + 24
        c.d.ellipse(c._p(px - 8, py - 8, px + 8, py + 8), outline=couleur, width=3 * c.s)
        c.d.line(c._p(px, py, lx + tw / 2, ly + 18), fill=couleur, width=3 * c.s)
        if not texte:  # deuxième pièce reliée à la même étiquette
            return
        c.d.rectangle(c._p(lx, ly, lx + tw, ly + 36), fill=(6, 22, 15), outline=couleur, width=2 * c.s)
        c.text((lx + 12, ly + 18), texte, c.mono(20, 500), WHITE, anchor="lm")
    etiquette(0.365, 0.64, "", x0 + 30, y0 + 20)
    etiquette(0.365, 0.32, "fabriquent les ondes", x0 + 30, y0 + 20)
    etiquette(0.66, 0.48, "conduit les ondes", x0 + 380, y1 - 60, GREEN)
    etiquette(0.85, 0.45, "les aliments", x1 - 230, y0 + 20, RED)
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
