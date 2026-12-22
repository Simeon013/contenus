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

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402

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


def vieux_telephone(c, cx, cy, k=1.0, couleur=RED):
    """Un téléphone à cadran des années 1950 : socle, cadran, combiné posé dessus."""
    d = c.d
    fonce = tuple(int(v * 0.55) for v in couleur)
    d.polygon([tuple(v * c.s for v in p) for p in ((cx - 150 * k, cy + 110 * k), (cx + 150 * k, cy + 110 * k),
                                                   (cx + 105 * k, cy - 40 * k), (cx - 105 * k, cy - 40 * k))], fill=couleur)
    d.rectangle(c._p(cx - 150 * k, cy + 110 * k, cx + 150 * k, cy + 128 * k), fill=fonce)
    # le cadran
    d.ellipse(c._p(cx - 62 * k, cy - 8 * k, cx + 62 * k, cy + 116 * k), fill=PAPIER, outline=fonce, width=3 * c.s)
    for i in range(10):
        a = math.radians(-60 + i * 28)
        x, y = cx + 44 * k * math.cos(a), cy + 54 * k + 44 * k * math.sin(a)
        d.ellipse(c._p(x - 9 * k, y - 9 * k, x + 9 * k, y + 9 * k), fill=(20, 20, 20))
    d.ellipse(c._p(cx - 16 * k, cy + 38 * k, cx + 16 * k, cy + 70 * k), fill=fonce)
    # le combiné, posé en haut
    d.rounded_rectangle(c._p(cx - 170 * k, cy - 92 * k, cx + 170 * k, cy - 52 * k), radius=int(20 * k * c.s), fill=couleur)
    for sgn in (-1, 1):
        d.ellipse(c._p(cx + sgn * 150 * k - 42 * k, cy - 108 * k, cx + sgn * 150 * k + 42 * k, cy - 36 * k), fill=fonce)
    c.protect(cx - 200 * k, cy - 120 * k, cx + 200 * k, cy + 130 * k, pad=6)


def ondes(c, cx, cy, n=3, couleur=AMBRE):
    for i in range(1, n + 1):
        r = 40 + i * 34
        for a0 in (-60,):
            c.d.arc(c._p(cx - r, cy - r, cx + r, cy + r), a0 - 25, a0 + 25, fill=couleur, width=4 * c.s)


def couverture(c):
    y = titre(c, "le_saviez_vous", "« Allô, le Père Noël ? » L'armée américaine a décroché.")
    texte(c, y + 24, "Un numéro mal imprimé dans un journal, en 1955. Et un colonel qui aurait pu raccrocher.", MUTED)
    vieux_telephone(c, W / 2, 870, 1.3)
    ondes(c, W / 2 + 120, 740)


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
    # le chiffre fautif entouré
    xi = xn + c.length("MA 4-1", fn)
    wi = c.length("2", fn)
    c.d.ellipse(c._p(xi - 12, y0 + 236, xi + wi + 12, y0 + 324), outline=RED, width=5 * c.s)
    c.text(((x0 + x1) / 2, y0 + 400), "(annonce et numéro inventés pour l'exemple)", c.mono(19), (110, 90, 70), anchor="mm")
    c.protect(x0, y0, x1 + 10, y1 + 10, pad=6)
    texte(c, y1 + 50, "Problème : le numéro imprimé est faux.", AMBRE, 30, 500)


def radar(c, cx, cy, r):
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=(4, 26, 18), outline=GREEN, width=3 * c.s)
    for k in (0.33, 0.66):
        c.d.ellipse(c._p(cx - r * k, cy - r * k, cx + r * k, cy + r * k), outline=(24, 90, 66), width=2 * c.s)
    c.d.line(c._p(cx - r, cy, cx + r, cy), fill=(24, 90, 66), width=2 * c.s)
    c.d.line(c._p(cx, cy - r, cx, cy + r), fill=(24, 90, 66), width=2 * c.s)
    a = math.radians(-35)
    c.d.line(c._p(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)), fill=GREEN, width=4 * c.s)
    # le traîneau : un point et sa traînée
    for i in range(6):
        x, y = cx - r * 0.55 + i * 26, cy + r * 0.25 - i * 18
        rr = 4 + i * 1.5
        c.d.ellipse(c._p(x - rr, y - rr, x + rr, y + rr), fill=tuple(int(v * (0.3 + i * 0.14)) for v in RED))
    c.protect(cx - r, cy - r, cx + r, cy + r, pad=6)


def decroche(c):
    y = titre(c, "le_telephone_sonne", "Il sonne… dans un centre de défense aérienne.") + 26
    y = texte(c, y, "L'appel arrive chez le colonel Harry Shoup, au centre d'opérations du commandement de la défense aérienne américaine (CONAD), au Colorado.") + 26
    texte(c, y, "Au lieu de raccrocher, il joue le jeu : son équipe donne aux enfants la position du Père Noël.", AMBRE, 28, 500)
    radar(c, W / 2, 960, 200)


def tradition(c):
    y = titre(c, "depuis", "Une erreur devenue une tradition.") + 40
    etapes = (("1955", "le premier appel, et un colonel qui joue le jeu"),
              ("1958", "naissance de NORAD, la défense aérienne commune des États-Unis et du Canada : il reprend le flambeau"),
              ("chaque 24 décembre", "le « suivi » du Père Noël recommence"))
    for an, d in etapes:
        c.d.ellipse(c._p(c.m + 4, y + 8, c.m + 28, y + 32), fill=GREEN)
        c.text((c.m + 54, y), an, c.display(40), AMBRE)
        y = c.para((c.m + 54, y + 56), nb(d), c.mono(27), fill=TEXT, width=W - 2 * c.m - 54) + 40
    c.d.line(c._p(c.m + 16, 300 + 60, c.m + 16, y - 60), fill=(24, 90, 66), width=3 * c.s)
    y += 10
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE)
    c.bar(c.m, y, y + 150)
    c.para((c.m + 36, y + 30), nb("Aujourd'hui, c'est l'un des plus grands programmes de l'armée américaine tournés vers le public : noradsanta.org."),
           c.mono(26, 500), fill=GREEN, width=W - 2 * c.m - 72)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.para((c.m, 1170), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def fin(c):
    c.tag((c.m, 170), "joyeux_noel")
    y = c.para((c.m, 226), "Un chiffre mal imprimé, et plus de 70 ans plus tard, le monde entier suit le Père Noël.", c.display(60),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m) + 40
    y = texte(c, y, "Ce qui a tout changé : quelqu'un qui aurait pu raccrocher, et qui a préféré répondre.", AMBRE, 28, 500) + 30
    vieux_telephone(c, W / 2, 900, 0.9, couleur=GREEN)
    c.para((c.m, 1120), "Joyeux Noël 🎄".replace(" 🎄", ""), c.display(44), fill=GREEN)
    c.para((c.m, 1190), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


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
