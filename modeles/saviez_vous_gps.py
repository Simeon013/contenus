"""« Le saviez-vous » : comment ton téléphone sait où tu es (le GPS), en carrousel.

    python modeles/saviez_vous_gps.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-23-saviez-vous-gps/.
Remplace la vidéo avec voix prévue le 23/12 (pas eu le temps de valider images et voix avant Noël ;
Siméon, 22/12 : « combler 23 et 25 » avec des posts sans voix). Refait le 22/12 au soir (Siméon : « on n'arrive même pas à comprendre que c'est
vraiment un globe ») : vraies images de la NASA et de gps.gov, chaque objet porte son nom, et le calcul se
montre sur une vraie carte (Lomé, Abomey, Lagos → Cotonou).
Faits (gps.gov, page « Space Segment », archive officielle) : 31 satellites en service (le minimum garanti est 24),
orbite d'environ 20 200 km (31 en service au 3 juillet 2023), deux tours de la Terre par jour, horloges atomiques à bord ; il faut au moins
4 satellites (3 pour la position ; précision d'un téléphone : environ 4,9 m en plein air, page « Accuracy », 1 de plus pour corriger l'horloge du téléphone). Calculs : à 300 000 km/s,
le signal met environ 0,07 s pour arriver ; une erreur d'un millionième de seconde fait 300 m.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402
from photos_da import etiquette, lueur, pointe, pointilles, poser  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-23-saviez-vous-gps"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
BLEU = (88, 166, 255)
SOURCE = "Source : gps.gov (gouvernement des États-Unis)."


def nb(s):
    for a, b in ((" :", "\u00a0:"), (" ?", "\u00a0?"), (" !", "\u00a0!"), ("« ", "«\u00a0"), (" »", "\u00a0»"),
                 (" km", "\u00a0km"), (" m ", "\u00a0m "), (" s.", "\u00a0s."), ("20 200", "20\u00a0200"),
                 ("300 000", "300\u00a0000")):
        s = s.replace(a, b)
    return s


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · GPS", f"{i:02d}/{TOTAL:02d}")
    return c


def titre(c, balise, texte, y=170, taille=62):
    c.tag((c.m, y), balise)
    return c.para((c.m, y + 56), nb(texte), c.display(taille), fill=WHITE, leading=1.12, glitch=True, slice=0,
                  width=W - 2 * c.m)


def texte(c, y, s, couleur=TEXT, taille=27, poids=400):
    return c.para((c.m, y), nb(s), c.mono(taille, poids), fill=couleur, width=W - 2 * c.m)


def plan(c, ex0, ey0, ex1, ey1):
    """L'écran du téléphone : une appli de cartes (rues, parc, eau) et le point bleu."""
    w, h = ex1 - ex0, ey1 - ey0
    p = lambda x, y: (ex0 + x * w, ey0 + y * h)
    def poly(pts, coul):
        c.d.polygon([tuple(v * c.s for v in p(*q)) for q in pts], fill=coul)
    def rue(a, b, l):
        c.d.line([tuple(v * c.s for v in p(*a)), tuple(v * c.s for v in p(*b))], fill=(196, 206, 200), width=int(l * w * c.s))
    poly([(0.02, 0.0), (0.98, 0.0), (0.98, 0.97), (0.02, 0.97)], (52, 66, 60))
    poly([(0.02, 0.80), (0.98, 0.70), (0.98, 0.97), (0.02, 0.97)], (38, 104, 168))
    poly([(0.60, 0.08), (0.96, 0.08), (0.96, 0.27), (0.60, 0.30)], (36, 124, 84))
    rue((0.02, 0.36), (0.98, 0.31), 0.06); rue((0.02, 0.60), (0.98, 0.53), 0.06)
    rue((0.30, 0.0), (0.36, 0.76), 0.06); rue((0.70, 0.31), (0.74, 0.72), 0.05); rue((0.02, 0.14), (0.31, 0.12), 0.04)
    x, y = p(0.345, 0.575)
    r = w * 0.17
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=(96, 140, 186))
    r = w * 0.085
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    r = w * 0.06
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=(30, 120, 255))


def smartphone(c, cx, cy, h):
    c.telephone(cx, cy, h, contenu=lambda *e: plan(c, *e))


def ondes(c, a, b, couleur, ts=(0.3, 0.5, 0.7), r=34):
    """Le signal : un trait pointillé de a vers b, et des ondes qui avancent dans ce sens."""
    pointilles(c, a, b, couleur, 3)
    pointe(c, a, b, couleur, 22)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for t in ts:
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        c.d.arc(c._p(x - r, y - r, x + r, y + r), ang - 42, ang + 42, fill=couleur, width=5 * c.s)


def couverture(c):
    y = titre(c, "le_saviez_vous", "Ton téléphone n'envoie rien aux satellites GPS. Il les écoute.", taille=60) + 14
    texte(c, y, "Une radio, le ciel, et un calcul.", MUTED)
    lueur(c, W / 2, 1010, 420, (20, 90, 160), 0.5)
    for a, b in (((235, 640), (440, 860)), ((540, 610), (540, 790)), ((850, 640), (640, 860))):
        ondes(c, a, b, GREEN)
    poser(c, "satellite-gps-iii", 205, 590, 250, 8)
    poser(c, "satellite-gps-iii", 545, 545, 250, -4)
    poser(c, "satellite-gps-iii", 880, 590, 250, -14)
    smartphone(c, W / 2, 1015, 410)
    etiquette(c, 203, 482, "satellites GPS", BLEU)
    etiquette(c, 800, 1010, "ton téléphone", WHITE)


def constellation(c):
    y = titre(c, "dans_le_ciel", "Une trentaine de satellites, à 20 200 km.") + 20
    texte(c, y, "31 en service en 2023. Chacun fait deux fois le tour de la Terre par jour, avec des horloges atomiques à bord.")
    cx, cy, r = W / 2, 830, 185
    lueur(c, cx, cy, 380, (30, 90, 190), 0.55)
    devant, sats = [], []
    for rot, phases in ((-28, (0.35, 2.75)), (28, (0.2, 3.6)), (90, (0.35, 3.0))):
        a0, A, B = math.radians(rot), (400 if rot != 90 else 300), 105
        pos = lambda t: (cx + A * math.cos(t) * math.cos(a0) - B * math.sin(t) * math.sin(a0),
                         cy + A * math.cos(t) * math.sin(a0) + B * math.sin(t) * math.cos(a0))
        for k in range(180):
            t, t2 = 2 * math.pi * k / 180, 2 * math.pi * (k + 1) / 180
            if math.sin(t + 0.017) > 0:
                devant.append((pos(t), pos(t2)))
            else:                                   # la moitié arrière passe derrière la Terre
                c.d.line(c._p(*pos(t), *pos(t2)), fill=(50, 96, 130), width=2 * c.s)
        sats += [pos(t) for t in phases]
    poser(c, "terre-apollo-17", cx, cy, 2 * r, protege=False)
    for a, b in devant:
        c.d.line(c._p(*a, *b), fill=(120, 190, 235), width=3 * c.s)
    for i, (x, yy) in enumerate(sats):
        poser(c, "satellite-gps-iii", x, yy, 150, (-10, 12, 4, -16, 8, -6)[i], protege=False)
    c.protect(c.m, cy - 320, W - c.m, cy + 330, pad=0)
    etiquette(c, cx, cy + 40, "la Terre", WHITE)
    etiquette(c, 232, 528, "un satellite GPS", BLEU)
    c.para((c.m, 1168), nb("Tailles et distances non respectées, pour que ça se voie. Terre : NASA (Apollo 17). Satellite : gps.gov."), c.mono(19), fill=FAINT, width=W - 2 * c.m)


def message(c):
    y = titre(c, "le_message", "« Je suis ici, et il est telle heure. »") + 20
    texte(c, y, "C'est tout ce que dit un satellite, en boucle.")
    lueur(c, 860, 830, 300, (20, 90, 160), 0.5)
    ondes(c, (330, 680), (740, 830), GREEN, (0.25, 0.75), 40)
    poser(c, "satellite-gps-iii", 230, 610, 330, 4)
    smartphone(c, 860, 830, 400)
    # ce qu'il dit, et quand le téléphone l'entend
    for x0, x1, yy, lab, heure, coul in ((c.m, 460, 810, "part à", "12:00:00,000", WHITE), (640, W - c.m, 480, "arrive à", "12:00:00,067", GREEN)):
        c.box(x0, yy, x1, yy + 112, fill=SURFACE, outline=coul)
        c.text((x0 + 24, yy + 34), lab, c.mono(22), MUTED, anchor="lm")
        c.text((x0 + 24, yy + 76), heure, c.mono(36, 500), coul, anchor="lm")
        c.protect(x0, yy, x1, yy + 112, pad=4)
    etiquette(c, 620, 690, "0,067 s de trajet", AMBRE)
    y = texte(c, 1065, "0,067 s × 300 000 km/s = environ 20 000 km", WHITE, 32, 500) + 10
    texte(c, y, "Le retard donne la distance. Une erreur d'un millionième de seconde, et c'est 300 m d'écart.", AMBRE, 26, 500)


VILLES = (("Lomé", 1.22, 6.13, RED, (-14, -30, "rm")), ("Abomey", 1.99, 7.18, AMBRE, (0, -34, "mm")), ("Lagos", 3.40, 6.45, BLEU, (18, -26, "lm")))
COTONOU = (2.43, 6.37)


def km(a, b):
    (lo1, la1), (lo2, la2) = [tuple(map(math.radians, p)) for p in (a, b)]
    return 6371 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def cercles(c):
    from carte import Carte
    y = titre(c, "le_calcul", "Trois distances, un seul endroit possible.") + 20
    texte(c, y, "Imagine : tu connais juste ta distance à trois villes. Une seule position colle avec les trois.")
    x0, y0, x1, y1 = c.m, 490, W - c.m, 1030
    lon0, lon1, lat0 = -0.3, 4.7, 5.3
    k = Carte(c, (lon0, lat0, lon1, lat0 + (lon1 - lon0) * (y1 - y0) / (x1 - x0) * 0.993), (x0, y0, x1, y1))
    k.mer((8, 40, 66)); k.terres((38, 66, 52), (120, 160, 140), 2); k.frontieres((96, 128, 112))
    ix, iy = k.xy(*COTONOU)
    with k.decoupe():
        for nom, lo, la, coul, _ in VILLES:
            x, yy = k.xy(lo, la)
            r = math.dist((x, yy), (ix, iy))
            c.d.ellipse(c._p(x - r, yy - r, x + r, yy + r), outline=coul, width=5 * c.s)
    for nom, lo, la, coul, (dx, dy, anc) in VILLES:
        x, yy = k.xy(lo, la)
        pointilles(c, (x, yy), (ix, iy), coul, 3, 16)
        c.d.ellipse(c._p(x - 9, yy - 9, x + 9, yy + 9), fill=coul)
        c.text((x + dx, yy + dy), nb(f"{nom} : {round(km((lo, la), COTONOU))} km"), c.mono(25, 500), WHITE, anchor=anc)
    c.d.ellipse(c._p(ix - 17, iy - 17, ix + 17, iy + 17), fill=WHITE)
    c.d.ellipse(c._p(ix - 12, iy - 12, ix + 12, iy + 12), fill=(30, 120, 255))
    etiquette(c, ix + 10, iy + 62, "toi, à Cotonou", WHITE)
    c.d.rectangle(c._p(x0, y0, x1, y1), outline=LINE, width=3 * c.s)
    c.protect(x0, y0, x1, y1, pad=4)
    texte(c, 1050, "Ton téléphone fait pareil avec des satellites. Il en faut un 4e pour corriger son horloge, moins précise que les leurs.", WHITE, 26, 500)
    c.text((c.m, 1190), "Distances à vol d'oiseau. Fond de carte : Natural Earth.", c.mono(19), FAINT)


def immeuble(c, x0, y0, x1, y1, coul=(30, 44, 40)):
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=coul, outline=(110, 140, 126), width=3 * c.s)
    n = max(2, int((x1 - x0) // 62))
    pas = (x1 - x0) / n
    yy, k = y0 + 26, 0
    while yy + 34 < y1 - 60:
        for i in range(n):
            k += 1
            c.d.rectangle(c._p(x0 + i * pas + pas * 0.27, yy, x0 + i * pas + pas * 0.73, yy + 34), fill=(236, 200, 110) if k * 7 % 5 < 2 else (58, 80, 74))
        yy += 62


def limites(c):
    y = titre(c, "et_en_ville", "Pourquoi le point bleu saute parfois.") + 20
    texte(c, y, "Entre les immeubles, le signal rebondit : il arrive en retard, et la distance calculée est fausse.")
    sol = 1050
    immeuble(c, c.m, 720, 360, sol)
    immeuble(c, 760, 620, W - c.m, sol)
    c.d.rectangle(c._p(c.m, sol, W - c.m, sol + 10), fill=(110, 140, 126))
    sat, tel, mur, toit = (330, 572), (500, 950), (757, 770), (352, 716)
    pointilles(c, (296, 625), (262, 716), RED, 5)
    c.cross(246, 700, 34)
    etiquette(c, 176, 668, "bloqué", RED)
    pointilles(c, (400, 612), mur, AMBRE, 5)
    pointilles(c, mur, (562, 900), AMBRE, 5)
    pointe(c, mur, (562, 900), AMBRE, 26)
    etiquette(c, 610, 790, "rebond = retard", AMBRE)
    poser(c, "satellite-gps-iii", *sat, 225)
    smartphone(c, tel[0], tel[1], 190)
    c.protect(c.m, 620, W - c.m, sol + 10, pad=4)
    y = texte(c, 1082, "En plein air : environ 5 m près. En ville, il s'aide du Wi-Fi et des antennes du réseau.", WHITE, 26, 500)
    c.para((c.m, 1190), SOURCE + " Image du satellite : gps.gov.", c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, constellation, message, cercles, limites]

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
