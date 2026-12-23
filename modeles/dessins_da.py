"""Les objets réels, redessinés dans la DA (traits verts, aplats sombres) : globe, satellite, téléphone des années 50.

    from dessins_da import globe_terre, satellite, telephone_1951, lueur, etiquette
    globe_terre(c, 540, 800, 180)                    # les vraies côtes, l'Afrique de face
    satellite(c, 300, 500, 240, angle=-12)
    telephone_1951(c, 540, 850, 780, couleur=RED)

Siméon, 22/12/2026 : les premiers dessins ne ressemblaient à rien (« on dirait même pas que c'est un téléphone »),
puis les vraies photos sortaient de la DA (« ça fait bizarre ; la carte du monde en restant dans notre DA, c'est beaucoup
mieux »). D'où la règle : on redessine dans la DA, mais d'après la vraie forme. Le globe vient des côtes de Natural
Earth ; le téléphone est décalqué sur la photo d'un Western Electric 500 de 1951 (ProhibitOnions, domaine public) ;
le satellite reprend les proportions d'un GPS III (gps.gov). Chaque objet porte son nom à l'écran.
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from carte import anneaux  # noqa: E402
from content_kit import GREEN, WHITE  # noqa: E402

FOND = (5, 22, 15)
MOYEN = (12, 52, 37)
TRAIT = (30, 150, 104)


def teinte(couleur, k):
    return tuple(int(v * k) for v in couleur)


# ---------- le globe ----------
@lru_cache(maxsize=1)
def _terres():
    """Les terres du monde en noir et blanc, une ligne = une latitude (projection plate)."""
    m = Image.new("L", (4096, 2048), 0)
    d = ImageDraw.Draw(m)
    for ring in anneaux("land-50m"):
        decal, pts = 0, [ring[0]]                        # on déplie les terres à cheval sur la ligne de date
        for (a, _), (b, la) in zip(ring, ring[1:]):
            decal += -360 if b - a > 180 else 360 if a - b > 180 else 0
            pts.append((b + decal, la))
        if min(la for _, la in ring) < -80:              # l'Antarctique : on ferme par le pôle
            pts += [(pts[-1][0], -90), (pts[0][0], -90)]
        for k in (-360, 0, 360):
            d.polygon([((lo + k + 180) / 360 * 4096, (90 - la) / 180 * 2048) for lo, la in pts], fill=255)
    return np.asarray(m)


def globe_terre(c, cx, cy, r, lon=12, lat=8, couleur=GREEN, point=None):
    """La Terre vue de l'espace : océans sombres, terres vertes, côtes nettes, ombre d'un côté.
    `point` = (lon, lat) d'un lieu à allumer."""
    R = int(r * c.s)
    g = (np.arange(2 * R) - R + 0.5) / R
    x, y = np.meshgrid(g, -g)
    rho2 = x ** 2 + y ** 2
    dedans = rho2 <= 1
    z = np.sqrt(np.clip(1 - rho2, 0, 1))
    p0, l0 = math.radians(lat), math.radians(lon)
    la = np.degrees(np.arcsin(np.clip(y * math.cos(p0) + z * math.sin(p0), -1, 1)))
    lo = np.degrees(l0 + np.arctan2(x, z * math.cos(p0) - y * math.sin(p0)))
    lo = (lo + 180) % 360
    terre = _terres()[np.clip(((90 - la) / 180 * 2048).astype(int), 0, 2047), np.clip((lo / 360 * 4096).astype(int), 0, 4095)] > 127
    # le quadrillage : méridiens et parallèles tous les 30°, seulement sur la mer
    larg = 0.9 * 57 / R * c.s
    grille = (np.abs((la + 15) % 30 - 15) < larg) | (np.abs((lo + 15) % 30 - 15) < larg / np.maximum(np.cos(np.radians(la)), 0.15))
    mt = Image.fromarray((terre * 255).astype("uint8"))
    bord = np.asarray(ImageChops.subtract(mt.filter(ImageFilter.MaxFilter(3 if c.s == 1 else 5)), mt)) > 127
    lumiere = np.clip(0.42 + 0.75 * (z * 0.75 - x * 0.35 + y * 0.35), 0.35, 1.05)[..., None]
    im = np.zeros((2 * R, 2 * R, 3))
    im[...] = teinte(couleur, 0.10)
    im[grille & ~terre] = teinte(couleur, 0.24)
    im[terre] = teinte(couleur, 0.52)
    im = im * lumiere
    im[bord] = teinte(couleur, 0.95)
    calque = Image.fromarray(np.clip(im, 0, 255).astype("uint8"))
    c.img.paste(calque, (int(cx * c.s) - R, int(cy * c.s) - R), Image.fromarray((dedans * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8)))
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=couleur, width=3 * c.s)
    if point:
        a, b = math.radians(point[0] - lon), math.radians(point[1])
        px = cx + r * math.cos(b) * math.sin(a)
        py = cy - r * (math.cos(p0) * math.sin(b) - math.sin(p0) * math.cos(b) * math.cos(a))
        c.d.ellipse(c._p(px - 13, py - 13, px + 13, py + 13), outline=WHITE, width=2 * c.s)
        c.d.ellipse(c._p(px - 6, py - 6, px + 6, py + 6), fill=WHITE)


# ---------- le satellite ----------
def satellite(c, cx, cy, largeur, angle=0, couleur=GREEN):
    """Un satellite : un corps en volume, une antenne en bas, deux grands panneaux solaires quadrillés."""
    k, t = largeur / 400, math.radians(angle)
    e = max(1.0, k ** 0.5)
    P = lambda x, y: ((cx + (x * math.cos(t) - y * math.sin(t)) * k) * c.s, (cy + (x * math.sin(t) + y * math.cos(t)) * k) * c.s)
    fin, gros = max(1, int(1.3 * c.s * e)), max(2, int(2.6 * c.s * e))

    def forme(pts, fond, trait=couleur, l=gros):
        q = [P(*p) for p in pts]
        c.d.polygon(q, fill=fond)
        c.d.line(q + [q[0], q[1]], fill=trait, width=l, joint="curve")

    for s in (-1, 1):
        c.d.line([P(s * 40, 0), P(s * 74, 0)], fill=WHITE, width=gros)                       # le bras
        x0, x1, dy = 74, 200, 10
        coins = [(s * x0, -48 - dy * 0.2), (s * x1, -48 - dy), (s * x1, 48 - dy), (s * x0, 48 - dy * 0.2)]
        forme(coins, teinte(couleur, 0.26))
        mix = lambda a, b, q: (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        n = 6 if largeur > 170 else 3
        for i in range(1, n):
            c.d.line([P(*mix(coins[0], coins[1], i / n)), P(*mix(coins[3], coins[2], i / n))], fill=teinte(couleur, 0.75), width=fin)
        for j in ((1, 2, 3) if largeur > 170 else (2,)):
            c.d.line([P(*mix(coins[0], coins[3], j / 4)), P(*mix(coins[1], coins[2], j / 4))], fill=teinte(couleur, 0.75), width=fin)
    # le corps : face, côté, dessus
    forme([(-40, -46), (22, -46), (22, 46), (-40, 46)], (22, 40, 33), WHITE)
    forme([(22, -46), (42, -60), (42, 30), (22, 46)], (12, 24, 19), WHITE)
    forme([(-40, -46), (-20, -60), (42, -60), (22, -46)], (44, 70, 59), WHITE)
    c.d.line([P(-40, -14), P(22, -14)], fill=(120, 150, 137), width=fin)
    # l'antenne parabolique, tournée vers la Terre
    c.d.line([P(-9, 46), P(-9, 66)], fill=WHITE, width=gros)
    arc = [(-9 + 40 * math.cos(a), 88 - 24 * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
    forme(arc, (22, 40, 33), WHITE)
    c.d.line([P(-9, 88), P(-9, 104)], fill=WHITE, width=gros)
    x, y = P(-9, 107)
    q = max(2, 5 * k) * c.s
    c.d.ellipse([x - q, y - q, x + q, y + q], fill=couleur)
    r = largeur / 2
    c.protect(cx - r, cy - r * 0.6, cx + r, cy + r * 0.7, pad=2)


# ---------- le téléphone à cadran, décalqué sur un modèle 500 de 1951 ----------
def _lisse(pts, ferme=True, n=8):
    """Une courbe douce qui passe par les points (Catmull-Rom)."""
    m, s = len(pts), []
    for i in range(m if ferme else m - 1):
        a, b, d, e = (pts[(i + j) % m] if ferme else pts[max(0, min(m - 1, i + j))] for j in (-1, 0, 1, 2))
        for q in range(n):
            u = q / n
            s.append(tuple(0.5 * (2 * b[z] + (d[z] - a[z]) * u + (2 * a[z] - 5 * b[z] + 4 * d[z] - e[z]) * u * u
                                  + (3 * b[z] - a[z] - 3 * d[z] + e[z]) * u ** 3) for z in (0, 1)))
    return s if ferme else s + [pts[-1]]


_CORDON = [(400, 415), (340, 440), (275, 375), (195, 300), (112, 312), (80, 385), (92, 490), (130, 585), (200, 665), (285, 735),
           (335, 805), (338, 885), (290, 965), (240, 1045), (240, 1125), (300, 1190), (390, 1205), (470, 1165), (530, 1085),
           (548, 1000), (562, 920), (600, 855), (625, 815)]
_COMBINE = [(478, 232), (700, 150), (960, 92), (1200, 60), (1450, 47), (1640, 58), (1785, 82), (1830, 140), (1866, 250), (1878, 340),
            (1862, 415), (1815, 470), (1750, 508), (1690, 518), (1630, 500), (1585, 440), (1560, 370), (1520, 305), (1430, 288),
            (1230, 308), (1020, 338), (900, 362), (835, 395), (808, 450), (788, 520), (735, 595), (690, 642), (620, 650), (555, 626),
            (500, 580), (466, 520), (442, 450), (438, 380), (452, 300)]
_CORPS = [(905, 575), (1015, 540), (1612, 496), (1662, 588), (1735, 950), (1787, 1330), (1784, 1430), (1720, 1478), (1200, 1556),
          (940, 1572), (886, 1548), (845, 1300), (808, 900), (797, 690)]
_FLANC = [(752, 640), (905, 372), (905, 575), (797, 690), (812, 940), (790, 860)]
_TROUS = [(1443, 838), (1338, 790), (1222, 802), (1130, 872), (1083, 978), (1095, 1097), (1167, 1195), (1275, 1240), (1390, 1228), (1482, 1155)]
_CHIFFRES = [("1", 1512, 742), ("2", 1342, 672), ("3", 1172, 690), ("4", 1022, 790), ("5", 950, 962), ("6", 968, 1140), ("7", 1078, 1290),
             ("8", 1250, 1362), ("9", 1425, 1345), ("0", 1575, 1235)]


def telephone_1951(c, cx, cy, largeur, couleur=GREEN):
    k = largeur / 1916
    P = lambda p: ((cx + (p[0] - 958) * k) * c.s, (cy + (p[1] - 800) * k) * c.s)
    gros, fin = max(2, int(9 * k * c.s)), max(1, int(5 * k * c.s))
    sombre, moyen, clair, trait = teinte(couleur, 0.10), teinte(couleur, 0.20), teinte(couleur, 0.34), teinte(couleur, 0.55)

    def forme(pts, fond, ligne=couleur, l=gros):
        q = [P(p) for p in pts]
        c.d.polygon(q, fill=fond)
        c.d.line(q + q[:2], fill=ligne, width=l, joint="curve")

    def rond(p, r, fond, ligne=None, l=fin):
        x, y = P(p)
        r *= k * c.s
        c.d.ellipse([x - r, y - r, x + r, y + r], fill=fond, outline=ligne, width=l)

    # le cordon : des spires le long de son trajet
    chemin = np.array(_lisse(_CORDON, False, 24))
    pas = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(chemin, axis=0).T))])
    nb_spires = int(pas[-1] / 46)
    s = np.linspace(0, pas[-1], nb_spires * 22)
    x, y = np.interp(s, pas, chemin[:, 0]), np.interp(s, pas, chemin[:, 1])
    dx, dy = np.gradient(x), np.gradient(y)
    n = np.hypot(dx, dy)
    a = s / pas[-1] * nb_spires * 2 * math.pi
    ligne = [P((x[i] - dy[i] / n[i] * 46 * math.sin(a[i]) + dx[i] / n[i] * 26 * math.cos(a[i]),
                y[i] + dx[i] / n[i] * 46 * math.sin(a[i]) + dy[i] / n[i] * 26 * math.cos(a[i]))) for i in range(len(s))]
    c.d.line(ligne, fill=couleur, width=max(2, int(12 * k * c.s)), joint="curve")
    c.d.line([P(p) for p in _lisse([(625, 815), (680, 850), (740, 852), (812, 846)], False)], fill=couleur, width=int(20 * k * c.s) or 1, joint="curve")
    c.d.line([P((385, 415)), P((445, 405))], fill=couleur, width=int(30 * k * c.s) or 1)
    # le corps
    forme(_FLANC[:4], sombre)
    forme([(905, 372), (1612, 300), (1612, 498), (1015, 540), (905, 575)], sombre, trait, fin)
    forme(_CORPS, moyen)
    c.d.line([P(p) for p in ((872, 1452), (1200, 1452), (1780, 1352))], fill=trait, width=fin, joint="curve")
    # le cadran
    rond((1292, 1022), 418, sombre, couleur, gros)
    rond((1312, 1015), 292, clair, couleur, fin)
    for t in _TROUS:
        rond(t, 50, (2, 6, 4), couleur, fin)
    rond((1318, 1015), 128, (214, 232, 222), couleur, fin)
    for ch, xx, yy in _CHIFFRES:
        c.d.text(P((xx, yy)), ch, font=c.display(max(8, int(74 * k))), fill=WHITE, anchor="mm")
    forme([(1478, 1080), (1560, 1092), (1590, 1050), (1636, 1048), (1628, 1118), (1560, 1120)], WHITE, WHITE, 1)     # la butée
    # les fourches, puis le combiné posé dessus
    for q in ([(925, 345), (1022, 335), (1030, 522), (925, 548)], [(1418, 292), (1512, 292), (1524, 486), (1424, 486)]):
        forme(q, moyen, couleur, fin)
    forme(_lisse(_COMBINE), clair)
    c.d.line([P(p) for p in _lisse([(488, 392), (640, 325), (850, 268), (1080, 230), (1330, 208), (1600, 206), (1850, 232)], False)], fill=trait, width=fin, joint="curve")
    c.protect(cx - largeur / 2, cy - 780 * k, cx + largeur / 2, cy + 790 * k, pad=4)


# ---------- autour des objets ----------
def lueur(c, cx, cy, r, couleur, force=0.55):
    """Un halo rond qui s'éteint vers les bords (ajouté à l'image, sans masquer la trame)."""
    n = 300
    m = Image.radial_gradient("L").resize((n, n)).point(lambda v: int(max(0.0, 1 - v / 181) ** 1.6 * 255 * force))
    d = int(2 * r * c.s)
    m = m.resize((d, d), Image.BICUBIC)
    calque = Image.new("RGB", c.img.size)
    calque.paste(Image.new("RGB", (d, d), couleur), (int((cx - r) * c.s), int((cy - r) * c.s)), m)
    c.img.paste(ImageChops.add(c.img, calque))


def etiquette(c, cx, cy, texte, couleur=(232, 240, 236), taille=24):
    f = c.mono(taille, 500)
    l = c.length(texte, f) / 2 + 16
    c.d.rounded_rectangle(c._p(cx - l, cy - 22, cx + l, cy + 22), radius=6 * c.s, fill=(3, 12, 8), outline=couleur, width=2 * c.s)
    c.text((cx, cy), texte, f, couleur, anchor="mm")
    c.protect(cx - l, cy - 22, cx + l, cy + 22, pad=4)


def pointilles(c, a, b, couleur, largeur=4, pas=22, plein=0.55):
    import math
    d = math.dist(a, b)
    for k in range(int(d // pas) + 1):
        t0, t1 = k * pas / d, min(1, (k + plein) * pas / d)
        p = [a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1]
        c.d.line(c._p(*p), fill=couleur, width=largeur * c.s)


def pointe(c, a, b, couleur, taille=20):
    """La pointe d'une flèche qui arrive en b en venant de a."""
    import math
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    pts = [b] + [(b[0] - taille * math.cos(t + s), b[1] - taille * math.sin(t + s)) for s in (0.45, -0.45)]
    c.d.polygon([tuple(v * c.s for v in p) for p in pts], fill=couleur)
