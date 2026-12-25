"""Des objets réels, redessinés dans la DA d'après leur vraie forme (à réutiliser d'une vidéo à l'autre).

    python modeles/objets_da.py planche.png       # tous les objets, pour les juger d'un coup d'œil

Références regardées avant de dessiner : le compteur à prépaiement publié par la SBEE (sbee.bj, « Types de compteurs »),
l'intérieur d'un chargeur sans fil et un socle rond (Wikipédia, « Qi », « Inductive charging »), un routeur à antenne
(Wikipédia, « Wireless router »), l'anneau de Faraday (Royal Institution). Aucun logo ni marque n'est repris.
Le téléphone et l'ordinateur sont dans `content_kit.py` (Canvas.telephone, Canvas.ordinateur).
"""

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import empreinte_da  # noqa: E402
from content_kit import GREEN, MUTED, RED, WHITE, Canvas  # noqa: E402

AMBRE = (242, 184, 75)
CLAIR, TRAIT = (150, 192, 174), (58, 120, 96)            # le contour d'un objet, ses détails
CORPS, CORPS2, NOIR = (20, 44, 35), (30, 62, 50), (6, 16, 12)
CUIVRE, CUIVRE_F = (236, 158, 92), (120, 70, 34)


def fondu(c, q):
    return tuple(int(v * max(0.0, min(1.0, q))) for v in c)


def mix(a, b, q):
    q = max(0.0, min(1.0, q))
    return tuple(int(x + (y - x) * q) for x, y in zip(a, b))


class Repere:
    """Dessiner un objet dans ses propres coordonnées : origine (x, y), échelle k."""

    def __init__(self, c, x, y, k, q=1.0):
        self.c, self.x, self.y, self.k, self.q = c, x, y, k, q

    def P(self, x, y):
        return self.x + x * self.k, self.y + y * self.k

    def _b(self, x0, y0, x1, y1):
        return self.c._p(*self.P(x0, y0), *self.P(x1, y1))

    def _l(self, larg):
        return max(1, round(larg * self.k * self.c.s))

    def rect(self, x0, y0, x1, y1, r=0, fond=None, trait=None, larg=3):
        self.c.d.rounded_rectangle(self._b(x0, y0, x1, y1), radius=max(0, round(r * self.k * self.c.s)),
                                   fill=fond and fondu(fond, self.q), outline=trait and fondu(trait, self.q), width=self._l(larg))

    def rond(self, x, y, rx, ry=None, fond=None, trait=None, larg=3):
        ry = rx if ry is None else ry
        self.c.d.ellipse(self._b(x - rx, y - ry, x + rx, y + ry), fill=fond and fondu(fond, self.q), outline=trait and fondu(trait, self.q), width=self._l(larg))

    def ligne(self, pts, coul, larg=3):
        l = self._l(larg)
        q = [tuple(v * self.c.s for v in self.P(*a)) for a in pts]
        self.c.d.line(q, fill=fondu(coul, self.q), width=l, joint="curve")
        if l > 4:                                           # des bouts ronds
            for a in (q[0], q[-1]):
                self.c.d.ellipse((a[0] - l / 2, a[1] - l / 2, a[0] + l / 2, a[1] + l / 2), fill=fondu(coul, self.q))

    def poly(self, pts, fond, trait=None, larg=3):
        q = [tuple(v * self.c.s for v in self.P(*a)) for a in pts]
        self.c.d.polygon(q, fill=fond and fondu(fond, self.q))
        if trait:
            self.c.d.line(q + [q[0], q[1]], fill=fondu(trait, self.q), width=self._l(larg), joint="curve")

    def arc(self, x, y, rx, ry, a0, a1, coul, larg=3):
        self.c.d.arc(self._b(x - rx, y - ry, x + rx, y + ry), a0, a1, fill=fondu(coul, self.q), width=self._l(larg))

    def texte(self, x, y, t, taille, coul, anchor="mm", display=False, gras=500):
        px = max(8, round(taille * self.k))
        self.c.text(self.P(x, y), t, self.c.display(px) if display else self.c.mono(px, gras), fondu(coul, self.q), anchor=anchor)


# ---------- le compteur à prépaiement ----------
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg",
            "9": "abcdfg", "-": "g", " ": "", "E": "afged", "r": "eg", "o": "gcde", "n": "egc", "d": "bcdeg", "A": "abcefg", "c": "ged", "P": "abfge", "t": "fged", "F": "afge", "i": "c", "S": "afgcd"}


def sept_segments(r, x, y, h, texte, coul, eteint=None):
    """Un afficheur à cristaux liquides : `texte` calé à droite en x. Le point et la virgule comptent pour un demi-pas."""
    l, e = h * 0.5, h * 0.11
    for ch in reversed(texte):
        if ch in ".,":
            x -= h * 0.12
            r.rond(x + e * 0.2, y + h - e / 2, e * 0.62, fond=coul)
            x -= h * 0.10
            continue
        x -= l
        g = e * 0.75
        for s, pts in (("a", (g, 0, l - g, 0)), ("g", (g, h / 2, l - g, h / 2)), ("d", (g, h, l - g, h)), ("f", (0, g, 0, h / 2 - g)),
                       ("b", (l, g, l, h / 2 - g)), ("e", (0, h / 2 + g, 0, h - g)), ("c", (l, h / 2 + g, l, h - g))):
            on = s in SEGMENTS.get(ch, "")
            if on or eteint:
                r.ligne([(x + pts[0], y + pts[1]), (x + pts[2], y + pts[3])], coul if on else eteint, e)
        x -= h * 0.2
    return x


def compteur(c, cx, y, largeur, affiche="12.4", unite="kWh", touche=None, voyant=0.0, coupe=False, q=1.0, coffret=True, message=None, coul=None):
    """Le compteur à prépaiement, d'après celui de la SBEE : le coffret, sa vitre, et derrière, l'écran, le clavier à douze
    touches (Entrée en rouge), les voyants, le bornier. Largeur = celle du coffret ; hauteur = largeur × 2,06 (ou celle du
    compteur seul : × 1,41 avec `coffret=False`). Renvoie {touche: (x, y)}, plus « ecran », « voyant », « bornes »."""
    k = largeur / (1160 if coffret else 800)
    r = Repere(c, cx - largeur / 2 - (0 if coffret else 180 * k), y - (0 if coffret else 255 * k), k, q)
    if coffret:
        r.rect(0, 0, 1160, 2390, 60, CORPS, CLAIR, 9)
        r.rect(0, 2250, 1160, 2390, 40, (16, 36, 29), CLAIR, 7)
        r.rect(60, 80, 1100, 1430, 60, (15, 35, 28), TRAIT, 7)       # le cadre de la vitre
        for x in (70, 1010):
            r.rect(x, 90, x + 80, 250, 16, CORPS2, TRAIT, 5)
        for i in range(10):                                          # les nervures, à gauche
            x = 70 + i * 44
            for y0, y1 in ((1540, 1800), (2010, 2180)) if i < 8 else ((1540, 2180),):
                r.rect(x, y0, x + 16, y1, 8, CORPS2)
        r.rect(100, 1825, 400, 1985, 10, CORPS2)
        r.ligne([(262, 1845), (225, 1912), (272, 1912), (238, 1965)], TRAIT, 14)
        r.rect(600, 1520, 1050, 2170, 14, (24, 52, 42), CLAIR, 6)    # la trappe
        r.ligne([(600, 1650), (1050, 1650)], TRAIT, 5)
        for i in range(24):                                          # son code-barres
            if (i * 7) % 5:
                r.rect(690 + i * 11, 2050, 690 + i * 11 + (3 if i % 3 else 7), 2110, 0, TRAIT)
        r.rect(765, 2170, 885, 2240, 6, NOIR, TRAIT, 4)
        r.rect(480, 2275, 640, 2430, 22, CORPS, CLAIR, 6)            # la patte et sa vis
        r.rond(560, 2350, 32, fond=(96, 128, 114), trait=CLAIR)
        r.ligne([(542, 2362), (578, 2338)], NOIR, 7)
    r.rect(180, 255, 980, 1385, 34, (3, 11, 8), TRAIT, 5)
    r.rect(215, 275, 945, 1010, 20, (178, 200, 190))                 # la façade claire
    r.rect(230, 995, 930, 1120, 8, (150, 174, 163))
    encre, pale = (22, 48, 38), (120, 146, 134)
    r.rect(262, 300, 898, 620, 22, (62, 88, 77))                     # l'écran
    eteint = coul == "eteint"
    fond_lcd = (24, 40, 33) if eteint else (150, 206, 150) if coul is None else coul
    r.rect(284, 322, 876, 598, 12, fond_lcd, (18, 40, 31), 6)
    noir = (12, 34, 24)
    if not eteint:
        if message:
            sept_segments(r, 590 + len(message) * 48, 400, 120, message, noir)
        else:
            sept_segments(r, 730, 385, 150, affiche, noir, mix(fond_lcd, noir, 0.09))
            r.texte(806, 512, unite, 52, noir)
    r.rect(470, 655, 860, 692, 18, NOIR)                             # la réglette des voyants
    for i, (x, col) in enumerate(((510, RED), (700, GREEN), (750, AMBRE), (800, (110, 140, 128)))):
        v = voyant if i == 0 else (0.0 if eteint else 0.55 if i == 1 else 0.15)
        r.rond(x, 673, 11, fond=mix((36, 22, 20) if i == 0 else (20, 44, 34), col, v))
    r.rect(418, 716, 692, 976, 28, (160, 184, 173), pale, 5)         # le clavier
    pos = {}
    for i, t in enumerate("123456789<0>"):
        x, yy = 474 + (i % 3) * 82, 768 + (i // 3) * 53
        appui = t == touche
        r.rect(x - 34, yy - 19, x + 34, yy + 19, 19, (196, 40, 66) if t == ">" else mix((206, 224, 216), GREEN, 0.85 if appui else 0), encre if appui else (96, 124, 112), 6 if appui else 3)
        if t == "<":
            r.ligne([(x - 14, yy), (x + 14, yy)], encre, 6)
        elif t == ">":
            r.ligne([(x + 14, yy - 7), (x + 14, yy + 5), (x - 12, yy + 5)], WHITE, 5)
            r.poly([(x - 19, yy + 5), (x - 7, yy - 4), (x - 7, yy + 14)], WHITE)
        else:
            r.texte(x, yy, t, 32, encre)
        pos[t] = r.P(x, yy)
    for i in range(7):                                               # la plaque d'identité, le numéro, le bouton
        r.ligne([(240, 780 + i * 30), (240 + (130, 150, 96, 120, 140, 104, 126)[i], 780 + i * 30)], pale, 6)
    r.rect(262, 712, 330, 744, 4, None, pale, 4)
    for i in range(20):
        if i % 4 != 2:
            r.rect(712, 744 + i * 10, 744, 744 + i * 10 + (3 if i % 3 else 6), 0, encre)
    for yy in (806, 906):
        r.rond(836, yy, 50, fond=(160, 184, 173), trait=pale, larg=5)
    r.rect(806, 794, 866, 816, 8, pale)
    for i in list(range(8)) + [10, 11, 12, 13]:                      # les petits trous des bornes de service
        r.rond(330 + i * 34, 1072, 11, fond=NOIR)
    r.rect(200, 1120, 960, 1365, 40, (10, 26, 20), TRAIT, 5)         # le bornier
    for x in (405, 545, 670, 810):
        for yy in (1190, 1265):
            r.rond(x, yy, 27, fond=(120, 150, 137), trait=CLAIR, larg=4)
            r.ligne([(x - 14, yy - 14), (x + 14, yy + 14)], (26, 46, 38), 7)
            r.ligne([(x - 14, yy + 14), (x + 14, yy - 14)], (26, 46, 38), 7)
    if coffret:                                                      # le reflet de la vitre
        r.ligne([(905, 330), (955, 410)], (74, 112, 96), 8)
        r.ligne([(925, 300), (960, 356)], (74, 112, 96), 5)
    pos["ecran"], pos["voyant"], pos["bornes"], pos["bas"] = r.P(580, 460), r.P(510, 673), r.P(608, 1365), r.P(0, 2430 if coffret else 1385)[1]
    return pos


# ---------- le réseau ----------
def box_wifi(c, cx, y, largeur, t=0.0, q=1.0, antennes=2):
    """Une box ou un routeur, de face : le boîtier, ses voyants, ses antennes. `y` = le bas. Renvoie le haut des antennes."""
    k = largeur / 1000
    r = Repere(c, cx, y, k, q)
    bouts = []
    for i in range(antennes):
        s = -1 if i < antennes / 2 else 1
        x = (-1 + 2 * i / max(1, antennes - 1)) * 380 if antennes > 1 else 330
        a = s * 0.13
        bx, by = x + math.sin(a) * 560, -300 - math.cos(a) * 560
        r.ligne([(x, -262), (x + math.sin(a) * 70, -262 - math.cos(a) * 70)], CLAIR, 62)
        r.ligne([(x, -262), (x + math.sin(a) * 66, -262 - math.cos(a) * 66)], CORPS2, 50)
        r.ligne([(x + math.sin(a) * 80, -262 - math.cos(a) * 80), (bx, by)], CLAIR, 54)
        r.ligne([(x + math.sin(a) * 80, -262 - math.cos(a) * 80), (bx, by)], CORPS2, 42)
        bouts.append(r.P(bx, by))
    r.poly([(-430, -290), (430, -290), (500, -190), (-500, -190)], CORPS2, CLAIR, 7)      # le dessus
    for i in range(9):
        x = -300 + i * 75
        r.ligne([(x * 0.93, -268), (x, -214)], TRAIT, 9)
    r.rect(-500, -200, 500, -20, 26, CORPS, CLAIR, 8)
    for x in (-390, 330):
        r.rect(x, -22, x + 60, 0, 6, CLAIR)
    for i in range(6):                                     # les voyants
        x = -400 + i * 92
        vif = 1.0 if i in (0, 1) else 0.25 + 0.75 * (random.Random(int(t * 7) * 11 + i).random() > 0.45)
        r.rect(x, -122, x + 52, -100, 11, mix((20, 60, 45), GREEN, vif))
    r.arc(330, -86, 66, 66, 225, 315, GREEN, 13)
    r.arc(330, -86, 40, 40, 225, 315, GREEN, 13)
    r.rond(330, -86, 10, fond=GREEN)
    return bouts


def barres_wifi(c, x, y, r0, niveau, coul, q=1.0, eteint=(40, 62, 54)):
    """Le symbole du Wi-Fi (trois arcs et un point), rempli selon `niveau` (0 à 1)."""
    r = Repere(c, x, y, r0 / 100, q)
    for i, rr in enumerate((100, 68, 36)):
        r.arc(0, 0, rr, rr, 225, 315, coul if niveau > (0.7, 0.4, 0.12)[i] else eteint, 17)
    r.rond(0, -6, 12, fond=coul if niveau > 0.02 else eteint)


def micro_ondes(c, cx, y, largeur, t=0.0, marche=0.0, q=1.0):
    """Un four à micro-ondes, de face : la vitre grillagée, le plateau, la poignée, le panneau. `y` = le bas."""
    k = largeur / 1000
    r = Repere(c, cx - largeur / 2, y - 590 * k, k, q)
    for x in (90, 850):
        r.rect(x, 560, x + 70, 592, 8, CLAIR)
    r.rect(0, 0, 1000, 565, 30, CORPS, CLAIR, 8)
    r.rect(26, 26, 740, 540, 20, (14, 32, 25), TRAIT, 6)
    r.rect(80, 90, 640, 476, 26, mix((6, 16, 12), (92, 66, 22), marche), TRAIT, 6)
    r.rond(360, 418, 210, 26, fond=mix((22, 44, 36), (120, 92, 38), marche), trait=CLAIR, larg=4)
    a = t * 1.4 * marche
    dx = 60 * math.cos(a)
    r.poly([(290 + dx, 290), (430 + dx, 290), (410 + dx, 404), (310 + dx, 404)], mix((60, 100, 84), (200, 156, 80), marche), CLAIR, 5)   # un bol
    r.rond(360 + dx, 290, 70, 14, fond=mix((36, 66, 54), (150, 110, 50), marche), trait=CLAIR, larg=5)
    for i in range(0, 13):                                  # la grille de la porte
        for j in range(0, 9):
            r.rond(104 + i * 43, 116 + j * 42, 4, fond=mix((26, 52, 42), (150, 112, 46), marche))
    r.rect(676, 80, 712, 486, 18, CORPS2, CLAIR, 6)         # la poignée
    r.rect(776, 60, 962, 146, 10, NOIR, TRAIT, 5)
    r.texte(869, 104, f"0:{max(0, 42 - int(t) % 40):02d}" if marche > 0.5 else "8:21", 58, GREEN, display=True)
    for i in range(12):
        r.rect(778 + (i % 3) * 64, 176 + (i // 3) * 58, 830 + (i % 3) * 64, 218 + (i // 3) * 58, 8, CORPS2, TRAIT, 4)
    r.rect(778, 428, 960, 500, 14, mix(CORPS2, (22, 120, 84), marche), CLAIR, 5)


def serveurs(c, cx, y, largeur, t=0.0, q=1.0, rangs=6):
    """Une baie de serveurs : des tiroirs, leurs voyants, leurs grilles. `y` = le haut. Hauteur = largeur × (0,2 + 0,2 × rangs)."""
    k = largeur / 1000
    r = Repere(c, cx - largeur / 2, y, k, q)
    h = 200 + 200 * rangs
    r.rect(0, 0, 1000, h - 40, 34, (12, 28, 22), CLAIR, 9)
    for x in (70, 850):
        r.rect(x, h - 42, x + 80, h, 8, CLAIR)
    for i in range(rangs):
        y0 = 70 + i * 200
        r.rect(60, y0, 940, y0 + 160, 16, CORPS, TRAIT, 6)
        for j in range(4):                                  # les disques
            r.rect(100 + j * 118, y0 + 30, 200 + j * 118, y0 + 130, 8, CORPS2, TRAIT, 4)
            r.ligne([(118 + j * 118, y0 + 108), (182 + j * 118, y0 + 108)], TRAIT, 7)
        for j in range(5):
            for m in range(3):
                r.rond(612 + j * 34, y0 + 48 + m * 32, 8, fond=(8, 20, 15))
        for j in range(3):
            on = random.Random(int(t * 6) * 31 + i * 7 + j).random() > 0.35
            r.rond(890, y0 + 40 + j * 40, 12, fond=mix((18, 50, 38), GREEN if j < 2 else AMBRE, 1.0 if on else 0.1))


# ---------- la charge sans fil ----------
class _Feuille:
    """Une petite feuille transparente, pour dessiner à plat puis incliner."""

    def __init__(self, cote, s):
        self.s, self.img = s, Image.new("RGBA", (cote, cote))
        self.d = ImageDraw.Draw(self.img)

    def _p(self, *v):
        return tuple(x * self.s for x in v)


def bobine(c, cx, cy, rayon, incl=1.0, tours=9, vif=0.0, q=1.0, support=True, phase=0.0, dedans=0.40):
    """Une bobine plate en fil de cuivre, comme dans un chargeur : `incl` = 1 vue de dessus, 0,3 en perspective. `vif` : le courant."""
    if incl < 0.95:                                         # dessinée à plat, puis inclinée : les fils gardent leur écart
        m = rayon * 1.25
        f = _Feuille(round(2 * m * c.s * 2), c.s * 2)
        bobine(f, m, m, rayon, 1.0, tours, vif, q, support, phase, dedans)
        f = f.img.resize((round(2 * m * c.s), max(1, round(2 * m * incl * c.s))), Image.LANCZOS)
        c.img.paste(f.convert("RGB"), (round((cx - m) * c.s), round((cy - m * incl) * c.s)), f.getchannel("A"))
        return
    r = Repere(c, cx, cy, rayon / 100, q)
    if support:                                             # la plaque de ferrite, dessous
        r.rond(0, 5 * (1 - incl) + 1, 110, 110 * incl, fond=(18, 30, 27), trait=TRAIT, larg=2)
    pas = (100 - 100 * dedans) / tours
    pts = []
    n = 72
    for i in range(tours * n + 1):                          # une vraie spirale, pas des cercles séparés
        a = 2 * math.pi * i / n
        rr = 100 - pas * i / n
        pts.append((rr * math.cos(a), rr * math.sin(a) * incl))
    r.ligne(pts, CUIVRE_F, pas * 1.02)
    r.ligne(pts, mix((206, 128, 66), (255, 206, 140), vif), pas * 0.58)
    if incl > 0.5:
        r.ligne([(x * 0.997 - pas * 0.12, y * 0.997 - pas * 0.12) for x, y in pts], mix((246, 186, 128), WHITE, vif * 0.6), pas * 0.14)
    if vif > 0:                                             # le courant qui tourne
        m = 10
        for j in range(m):
            i = int((((j / m) + phase) % 1.0) * (len(pts) - 1))
            r.rond(*pts[i], 3.4, fond=mix(CUIVRE, WHITE, vif))
    xb, yb = pts[-1]
    r.ligne([(xb, yb), (xb * 0.2, yb), (0, 8 * incl), (0, 118 * incl + 6)], CUIVRE_F, pas * 0.95)
    r.ligne([(xb, yb), (xb * 0.2, yb), (0, 8 * incl), (0, 118 * incl + 6)], mix((206, 128, 66), (255, 206, 140), vif), pas * 0.5)


def socle(c, cx, cy, rayon, incl=0.3, q=1.0, voyant=0.0, fil=True, couvercle=1.0):
    """Le socle de charge rond, vu un peu d'en haut. `couvercle` à 0 : on voit la bobine à l'intérieur (la dessiner après)."""
    r = Repere(c, cx, cy, rayon / 100, q)
    e = 15
    if fil:
        cable = [(92 + i * 7, e * 0.7 + 10 * math.sin(i * 0.22) * min(1, i / 6)) for i in range(int((fil if fil > 1 else 150) / 7))]
        r.ligne(cable, CLAIR, 7)
        r.ligne(cable, CORPS2, 4.6)
        r.rect(88, e * 0.7 - 5, 108, e * 0.7 + 5, 3, CORPS2, CLAIR, 1.6)
    r.rond(0, e, 100, 100 * incl, fond=(14, 32, 26))
    r.poly([(-100, 0), (100, 0), (100, e), (-100, e)], (14, 32, 26))
    for x in (-100, 100):
        r.ligne([(x, 0), (x, e)], CLAIR, 2)
    r.arc(0, e, 100, 100 * incl, 0, 180, CLAIR, 2)
    r.rond(0, 0, 100, 100 * incl, fond=mix((8, 20, 16), CORPS, couvercle), trait=CLAIR, larg=2)
    if couvercle > 0.5:
        r.rond(0, 0, 90, 90 * incl, trait=TRAIT, larg=1.4)
        r.ligne([(-9, 0), (9, 0)], TRAIT, 2.4)
        r.ligne([(0, -9 * incl), (0, 9 * incl)], TRAIT, 2.0)
    r.rond(0, 100 * incl + e * 0.5, 2.6, fond=mix((20, 60, 45), GREEN, voyant))


def anneau_faraday(c, cx, cy, rayon, vif1=0.0, vif2=0.0, q=1.0):
    """L'anneau de Faraday (1831) : un anneau de fer, deux enroulements séparés, leurs fils."""
    r = Repere(c, cx, cy, rayon / 100, q)
    r.rond(0, 0, 100, fond=None, trait=CLAIR, larg=34)
    r.rond(0, 0, 97, fond=None, trait=(52, 74, 65), larg=28)
    for cote, vif in ((-1, vif1), (1, vif2)):
        for i in range(15):                                 # les tours de fil, chacun en travers de l'anneau
            a = math.radians(-56 + i * 8)
            ux, uy = cote * math.cos(a), math.sin(a)
            b = 0.045
            r.ligne([(ux * 104 - uy * b * 60 * cote, uy * 104), (ux * 62 + uy * b * 60 * cote, uy * 62)], CUIVRE_F, 9)
            r.ligne([(ux * 104 - uy * b * 60 * cote, uy * 104), (ux * 62 + uy * b * 60 * cote, uy * 62)], mix((206, 128, 66), (255, 214, 150), vif), 5)
        for s in (-1, 1):
            a = math.radians(56 * s)
            x, yy = cote * 104 * math.cos(a), 104 * math.sin(a)
            r.ligne([(x, yy), (x + cote * 34, yy + 10 * s), (x + cote * 80, 22 * s)], mix((206, 128, 66), (255, 214, 150), vif), 4)


# ---------- la main, les clés ----------
def doigt(c, cx, y, largeur, q=1.0, couleur=GREEN, longueur=2.3, crete=1.0, incl=0.0):
    """Un doigt vu côté pulpe, l'empreinte sur le bout. `y` = le haut du doigt. Renvoie le centre et la largeur de l'empreinte."""
    r = Repere(c, cx, y, largeur / 200, q)
    h = 200 * longueur
    pts = []
    for i in range(41):                                     # le bout, un peu plus étroit que la phalange
        a = math.pi + math.pi * i / 40
        pts.append((96 * math.cos(a), 118 + 118 * math.sin(a)))
    droite = [(96 - 4 * math.sin(math.pi * min(1, i / 14)) + 6 * max(0, i - 14) / 10, 122 + (h - 122) * i / 24) for i in range(25)]
    pts += droite + [(-x, yy) for x, yy in droite[::-1]]
    r.poly(pts, (34, 58, 47), CLAIR, 5)
    for yy, l in ((288, 74), (300, 80), (314, 72)):         # le pli de la phalange
        r.ligne([(-l, yy + 5), (-l * 0.4, yy), (l * 0.4, yy), (l, yy + 5)], TRAIT, 4)
    l = largeur * 0.82
    m = empreinte_da.masque(round(l * c.s))
    X, Yy = r.P(0, 134)
    c.img.paste(Image.new("RGB", m.size, fondu(couleur, q * crete)), (round(X * c.s - m.width / 2), round(Yy * c.s - m.height / 2)), m)
    return X, Yy, l


def cle(c, x, y, longueur, coul, dents=(3, 6, 2, 5, 4), q=1.0, vertical=False, trou=NOIR, texte=None):
    """Une clé, avec ses propres dents. (x, y) = le centre de l'anneau ; elle pointe à droite (ou en bas)."""
    r = Repere(c, x, y, longueur / 300, q)
    R = (lambda a, b: (-b, a)) if vertical else (lambda a, b: (a, b))
    r.rond(0, 0, 62, fond=coul)
    r.rond(*R(-18, 0), 22, fond=trou)
    pts = [(48, -17), (236, -17), (250, 0), (240, 17)]
    pas = 150 / len(dents)
    for i in range(len(dents) - 1, -1, -1):                 # les dents, dessous
        a, b = 88 + i * pas, 88 + (i + 1) * pas
        p = 17 + dents[i] * 6
        pts += [(b - pas * 0.12, 17), (b - pas * 0.28, p), (a + pas * 0.28, p), (a + pas * 0.12, 17)]
    pts += [(48, 17)]
    r.poly([R(*a) for a in pts], coul)
    r.ligne([R(70, -5), R(228, -5)], mix(coul, NOIR, 0.45), 5)


def cadenas(c, x, y, l, coul, ouvert=0.0, q=1.0, serrure=NOIR):
    """Un cadenas, `l` de large, centré sur son corps. `ouvert` : l'anse se lève et pivote."""
    r = Repere(c, x, y, l / 100, q)
    d = 24 * ouvert
    r.arc(0, -44 - d, 31, 34, 180, 360, coul, 13)
    r.rect(-31, -46 - d, -18, -14, 0, coul)
    r.rect(18, -46 - d, 31, -14 - 22 * (ouvert > 0.05), 0, coul)
    r.rect(-50, -22, 50, 52, 12, coul)
    r.rond(0, 8, 11, fond=serrure)
    r.rect(-4.5, 12, 4.5, 34, 3, serrure)


# ---------- la maison ----------
def ampoule(c, x, y, h, allume=1.0, q=1.0):
    """Une ampoule, culot en haut (suspendue). (x, y) = le haut du culot."""
    r = Repere(c, x, y, h / 100, q)
    if allume > 0:
        from dessins_da import lueur
        lueur(c, x, y + h * 0.62, h * 1.25, AMBRE, 0.55 * allume * q)
    coul = mix((38, 60, 51), (255, 218, 130), allume)
    pts = [(-11, 26), (-13, 36), (-24, 48), (-30, 62), (-26, 80), (-14, 92), (0, 96), (14, 92), (26, 80), (30, 62), (24, 48), (13, 36), (11, 26)]
    from dessins_da import _lisse
    r.poly(_lisse(pts), coul, CLAIR, 2.6)
    r.rect(-12, 0, 12, 28, 3, (96, 128, 114), CLAIR, 2)
    for yy in (8, 15, 22):
        r.ligne([(-12, yy + 1.5), (12, yy - 1.5)], (40, 64, 54), 2.4)


def ventilo(c, x, y, h, t=0.0, vitesse=1.0, q=1.0):
    """Un ventilateur sur pied. (x, y) = le bas du pied, h = la hauteur."""
    r = Repere(c, x, y, h / 300, q)
    r.rond(0, -8, 62, 13, fond=CORPS2, trait=CLAIR, larg=5)
    r.rect(-7, -150, 7, -12, 3, CORPS2, CLAIR, 4)
    r.rect(-16, -170, 16, -128, 8, CORPS2, CLAIR, 4)
    cy = -212
    r.rond(0, cy, 86, fond=(9, 24, 18), trait=CLAIR, larg=6)
    for i in range(3):
        a = t * 11 * vitesse + i * 2 * math.pi / 3
        pts = [(14 * math.cos(a), cy + 14 * math.sin(a))] + [(rr * math.cos(a + d), cy + rr * math.sin(a + d)) for rr, d in ((46, 0.05), (74, 0.25), (76, 0.62), (62, 0.95), (30, 0.95))]
        r.poly(pts, (52, 150, 112))
    for rr in (30, 50, 68):
        r.rond(0, cy, rr, trait=TRAIT, larg=2.4)
    for i in range(18):
        a = i * math.pi / 9
        r.ligne([(16 * math.cos(a), cy + 16 * math.sin(a)), (84 * math.cos(a), cy + 84 * math.sin(a))], TRAIT, 2)
    r.rond(0, cy, 16, fond=CORPS2, trait=CLAIR, larg=4)


def fer(c, x, y, larg, chaud=0.0, q=1.0):
    """Un fer à repasser, de profil. (x, y) = le bas gauche de la semelle."""
    r = Repere(c, x, y, larg / 300, q)
    from dessins_da import _lisse
    r.poly(_lisse([(22, -30), (28, -92), (60, -130), (130, -134), (196, -108), (250, -62), (292, -22), (292, -20), (22, -22)], n=6), CORPS2, CLAIR, 6)
    r.poly(_lisse([(74, -98), (84, -114), (140, -114), (184, -92), (172, -84), (96, -82)], n=6), NOIR, CLAIR, 5)          # la poignée évidée
    r.poly([(10, -24), (296, -24), (304, -6), (10, -6)], mix((104, 134, 121), RED, chaud), CLAIR, 5)
    r.rond(70, -52, 15, fond=mix((40, 70, 58), RED, chaud), trait=CLAIR, larg=4)
    r.ligne([(30, -92), (4, -116), (-18, -96), (-44, -118)], CLAIR, 9)


def planche(sortie):
    c = Canvas(1800, 2300, s=2)
    p = compteur(c, 230, 40, 380, "12.4", touche="5", voyant=1)
    compteur(c, 720, 40, 480, "0.0", coffret=False)
    box_wifi(c, 1360, 420, 640)
    micro_ondes(c, 720, 1130, 440, 3, 1.0)
    micro_ondes(c, 1230, 1130, 440)
    serveurs(c, 1620, 640, 260)
    bobine(c, 180, 1180, 130, vif=0.6)
    socle(c, 560, 1350, 190)
    socle(c, 1150, 1350, 190, couvercle=0, fil=False)
    bobine(c, 1150, 1348, 150, 0.3)
    anneau_faraday(c, 1530, 1360, 110, 1, 0.3)
    doigt(c, 170, 1500, 220)
    cle(c, 420, 1560, 260, GREEN)
    cle(c, 420, 1680, 260, AMBRE, (6, 2, 5, 3, 1))
    cadenas(c, 830, 1580, 120, GREEN)
    cadenas(c, 1010, 1580, 120, AMBRE, 1)
    ampoule(c, 1180, 1500, 190)
    ventilo(c, 1420, 1790, 330, 1.2)
    fer(c, 1580, 1720, 200, 0.6)
    barres_wifi(c, 830, 1830, 70, 1, GREEN)
    barres_wifi(c, 1010, 1830, 70, 0.3, RED)
    c.render().save(sortie)


if __name__ == "__main__":
    planche(sys.argv[1])
