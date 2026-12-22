"""« Le saviez-vous » de Noël : comment l'armée américaine s'est mise à « suivre » le Père Noël (NORAD Tracks Santa).

    python modeles/saviez_vous_norad.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-25-saviez-vous-norad/.
Remplace la vidéo avec voix prévue le 25/12 (Siméon, 22/12 : « combler 23 et 25 » avec des posts sans voix).
Mise en page « archive » redessinée (aucune vraie coupure de journal ni logo officiel : tout est dessiné dans la DA).
Faits, sites officiels de l'US Air Force (af.mil, « NORAD tracks Santa ») et de la Garde nationale (nationalguard.mil) :
en 1955, une publicité d'un journal local invite les enfants à appeler le Père Noël, mais le numéro est mal imprimé ;
l'appel arrive au centre d'opérations du Continental Air Defense Command (CONAD), chez le colonel Harry Shoup, qui
joue le jeu et fait donner la position du Père Noël ; la tradition continue quand NORAD est créé en 1958 ; c'est
aujourd'hui l'un des plus grands programmes du ministère américain de la Défense tournés vers le public.
Laissés de côté, faute de source officielle lue : le nom du magasin, le jour exact de l'appel, les chiffres de bénévoles.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402
from carte import Carte  # noqa: E402
from photos_da import etiquette, lueur, pointilles, poser  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-25-saviez-vous-norad"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
PAPIER = (226, 214, 190)
ENCRE = (50, 38, 26)
SOURCE = "Sources : US Air Force (af.mil) ; Garde nationale des États-Unis (nationalguard.mil)."


def nb(s):
    for a, b in ((" :", "\u00a0:"), (" ?", "\u00a0?"), (" !", "\u00a0!"), ("« ", "«\u00a0"), (" »", "\u00a0»")):
        s = s.replace(a, b)
    return s


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · NOËL", f"{i:02d}/{TOTAL:02d}")
    return c


def titre(c, balise, texte, taille=62):
    c.tag((c.m, 170), balise)
    return c.para((c.m, 226), nb(texte), c.display(taille), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)


def texte(c, y, s, couleur=TEXT, taille=27, poids=400):
    return c.para((c.m, y), nb(s), c.mono(taille, poids), fill=couleur, width=W - 2 * c.m)


def vieux_telephone(c, cx, cy, largeur, couleur=RED, angle=0):
    """Une vraie photo d'un téléphone américain de 1951 (domaine public), détourée, sur un halo de couleur."""
    lueur(c, cx, cy, largeur * 0.82, couleur, 0.8)
    poser(c, "telephone-1951", cx, cy, largeur, angle)


def couverture(c):
    y = titre(c, "le_saviez_vous", "« Allô, le Père Noël ? » L'armée américaine a décroché.")
    texte(c, y + 24, "Un numéro mal imprimé dans un journal, en 1955. Et un colonel qui aurait pu raccrocher.", MUTED)
    vieux_telephone(c, W / 2, 855, 800)
    c.text((c.m, 1206), "Photo : un téléphone américain de 1951 (domaine public).", c.mono(19), FAINT)


def annonce(c):
    y = titre(c, "1955", "Une publicité invite les enfants à appeler le Père Noël.") + 30
    # la coupure de journal, redessinée
    x0, y0, x1, y1 = 170, y, W - 170, y + 470
    c.d.rectangle(c._p(x0 + 10, y0 + 10, x1 + 10, y1 + 10), fill=(20, 16, 12))
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=PAPIER)
    c.text(((x0 + x1) / 2, y0 + 60), "ENFANTS !", c.display(54), ENCRE, anchor="mm")
    c.text(((x0 + x1) / 2, y0 + 130), "Appelez le Père Noël", c.display(40), ENCRE, anchor="mm")
    c.text(((x0 + x1) / 2, y0 + 180), "en personne, à ce numéro :", c.mono(26), ENCRE, anchor="mm")
    c.d.rectangle(c._p(x0 + 60, y0 + 230, x1 - 60, y0 + 330), outline=ENCRE, width=3 * c.s)
    num, fn = "MA 4-1225", c.display(56)
    larg = c.length(num, fn)
    xn = (x0 + x1) / 2 - larg / 2
    c.text((xn, y0 + 280), num, fn, ENCRE, anchor="lm")
    # le numéro fautif, entouré
    c.d.ellipse(c._p(xn - 34, y0 + 238, xn + larg + 34, y0 + 322), outline=(200, 40, 40), width=5 * c.s)
    c.text(((x0 + x1) / 2, y0 + 372), "ce numéro est faux", c.mono(28, 500), (190, 40, 40), anchor="mm")
    c.text(((x0 + x1) / 2, y0 + 430), "(annonce et numéro inventés pour l'exemple)", c.mono(19), (110, 90, 70), anchor="mm")
    c.protect(x0, y0, x1 + 10, y1 + 10, pad=6)
    yy = texte(c, y1 + 44, "Les enfants croient appeler le Père Noël. Ça sonne ailleurs.", AMBRE, 30, 500)
    vieux_telephone(c, W / 2, 1120, 270)


def traineau(c, x, y, k, couleur):
    """Un petit traîneau et ses rennes, en ombre, qui montent vers la droite."""
    d, s = c.d, c.s
    P = lambda *pts: [tuple(v * s for v in (x + px * k, y + py * k)) for px, py in pts]
    d.polygon(P((-60, -8), (-60, -34), (-50, -38), (-42, -14), (-18, -14), (-10, -26), (-4, -26), (-8, 0), (-52, 0)), fill=couleur)
    d.ellipse(c._p(x - 44 * k, y - 46 * k, x - 24 * k, y - 26 * k), fill=couleur)        # le Père Noël
    d.polygon(P((-46, -12), (-22, -12), (-26, -32), (-42, -32)), fill=couleur)
    d.polygon(P((-43, -40), (-26, -42), (-46, -58)), fill=couleur)                         # le bonnet
    d.line(P((-58, 8), (-6, 8), (2, 0)), fill=couleur, width=max(1, int(4 * k * s)))
    d.line(P((-6, -16), (70, -26)), fill=couleur, width=max(1, int(2 * k * s)))
    for i in range(2):
        rx, ry = 32 + i * 46, -14 - i * 7
        d.ellipse(c._p(x + (rx - 16) * k, y + (ry - 9) * k, x + (rx + 14) * k, y + (ry + 7) * k), fill=couleur)
        d.polygon(P((rx + 8, ry - 4), (rx + 16, ry - 24), (rx + 30, ry - 20), (rx + 28, ry - 14), (rx + 20, ry - 13), (rx + 15, ry + 3)), fill=couleur)
        for lx, dx in ((-12, -8), (-7, -2), (8, 8), (12, 14)):
            d.line(P((rx + lx, ry + 4), (rx + lx + dx, ry + 20)), fill=couleur, width=max(1, int(3 * k * s)))
        for bx in (-6, 5):
            d.line(P((rx + 18, ry - 22), (rx + 18 + bx, ry - 38)), fill=couleur, width=max(1, int(2 * k * s)))
            d.line(P((rx + 18 + bx * 0.5, ry - 30), (rx + 18 + bx * 2, ry - 34)), fill=couleur, width=max(1, int(2 * k * s)))


def radar(c, cx, cy, r):
    """L'écran de défense aérienne : une vraie carte de l'Amérique du Nord dans un rond de radar."""
    im0 = c.img.copy()
    k = Carte(c, (-140, 14, -60, 68), (cx - r, cy - r, cx + r, cy + r))
    k.mer((3, 24, 17)); k.terres((16, 74, 52), (60, 170, 124), 2); k.frontieres((34, 116, 84))
    masque = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(masque).ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=255)
    c.img.paste(im0, (0, 0), ImageChops.invert(masque))
    for q in (0.33, 0.66, 1):
        c.d.ellipse(c._p(cx - r * q, cy - r * q, cx + r * q, cy + r * q), outline=GREEN if q == 1 else (30, 110, 80), width=(5 if q == 1 else 2) * c.s)
    c.d.line(c._p(cx - r, cy, cx + r, cy), fill=(30, 110, 80), width=2 * c.s)
    c.d.line(c._p(cx, cy - r, cx, cy + r), fill=(30, 110, 80), width=2 * c.s)
    x, y = k.xy(-104.8, 38.8)                                 # Colorado Springs
    c.d.ellipse(c._p(x - 9, y - 9, x + 9, y + 9), fill=AMBRE)
    c.text((x + 18, y + 6), "Colorado", c.mono(24, 500), AMBRE, anchor="lm")
    tx, ty = cx + 40, cy - r * 0.5
    pointilles(c, (cx - r * 0.72, cy - r * 0.18), (tx - 90, ty + 6), RED, 4, 18)
    traineau(c, tx, ty, 1.35, WHITE)
    c.protect(cx - r, cy - r, cx + r, cy + r, pad=6)


def decroche(c):
    y = titre(c, "le_telephone_sonne", "Il sonne… dans un centre de défense aérienne.") + 26
    y = texte(c, y, "L'appel arrive chez le colonel Harry Shoup, au centre d'opérations du commandement de la défense aérienne américaine (CONAD), au Colorado.") + 26
    texte(c, y, "Au lieu de raccrocher, il joue le jeu : son équipe donne aux enfants la position du Père Noël.", AMBRE, 28, 500)
    radar(c, W / 2, 965, 262)
    etiquette(c, W / 2 + 40, 902, "le Père Noël est ici", WHITE)


def tradition(c):
    y = titre(c, "depuis", "Une erreur devenue une tradition.") + 40
    etapes = (("1955", "le premier appel, et un colonel qui joue le jeu"),
              ("1958", "naissance de NORAD, la défense aérienne commune des États-Unis et du Canada : il reprend le flambeau"),
              ("chaque 24 décembre", "le « suivi » du Père Noël recommence"))
    for an, d in etapes:
        c.d.ellipse(c._p(c.m + 4, y + 8, c.m + 28, y + 32), fill=GREEN)
        c.text((c.m + 54, y), an, c.display(40), AMBRE)
        y = c.para((c.m + 54, y + 56), nb(d), c.mono(27), fill=TEXT, width=W - 2 * c.m - 54) + 40
    c.d.line(c._p(c.m + 16, 392, c.m + 16, y - 60), fill=(24, 90, 66), width=3 * c.s)
    y += 10
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE)
    c.bar(c.m, y, y + 150)
    c.para((c.m + 36, y + 30), nb("Aujourd'hui, c'est l'un des plus grands programmes de l'armée américaine tournés vers le public : noradsanta.org."),
           c.mono(26, 500), fill=GREEN, width=W - 2 * c.m - 72)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.para((c.m, 1170), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def fin(c):
    c.tag((c.m, 170), "joyeux_noel")
    y = c.para((c.m, 226), "Un numéro mal imprimé, et plus de 70 ans plus tard, le monde entier suit le Père Noël.", c.display(60),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m) + 40
    y = texte(c, y, "Ce qui a tout changé : quelqu'un qui aurait pu raccrocher, et qui a préféré répondre.", AMBRE, 28, 500) + 30
    vieux_telephone(c, W / 2, 880, 520, couleur=GREEN)
    c.para((c.m, 1112), "Joyeux Noël 🎄".replace(" 🎄", ""), c.display(44), fill=GREEN)
    c.para((c.m, 1180), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, annonce, decroche, tradition, fin]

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
