"""Vidéo avec voix du 6 janvier 2027 : pourquoi ton téléphone chauffe, et comment il se défend.

    python modeles/anim_telephone_chaud.py                            # les deux vidéos (ou un format : 4x5, 9x16)
    python modeles/anim_telephone_chaud.py son                        # refait seulement la bande-son
    python modeles/anim_telephone_chaud.py planche sortie.png [4x5]   # une image par moment clé
    python modeles/anim_telephone_chaud.py maquette sortie.mp4        # 9:16 muette, le texte de la voix en bas

Style « caméra thermique » (nouveau) : le même téléphone du début à la fin, vu de l'extérieur puis aux rayons X ;
sa couleur suit sa chaleur (vert, ambre, rouge) et un thermomètre monte à chaque cause, puis redescend.
Le thermomètre n'a pas de chiffres (une illustration), sauf dans l'étape qui cite Apple.
La vidéo suit la voix (voix-telephone-chaud-mots.json ; « assombrit l'écran, ralentit les applis », sauté par la
transcription, a été relu à part). Ambiance sonore « braise » (nouvelle), plus dense quand le thermomètre monte.
Remplace le carrousel du même sujet (Siméon, 22/12 : plus de vidéos avec voix).
Faits : Apple, 118431 (0 à 35 °C ambiants ; recharge sans fil, jeux, caméra, vidéo ; recharge ralentie ou arrêtée,
écran assombri, performances réduites, flash coupé ; éteindre, mettre à l'ombre, attendre ; réduction permanente de
l'autonomie) ; Google Pixel 3333708 (processeur, charge, flash, appareil photo ; voiture, plein soleil ; arrêter les
applis gourmandes pendant la charge) ; Samsung France (jeux, vidéo, GPS, plein soleil ; débrancher et attendre).
"""

import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import voix as _voix  # noqa: E402
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-06-saviez-vous-telephone-chaud"
AMBRE = (242, 184, 75)

VOIX = [
    "Ton téléphone est brûlant dans ta main. C'est grave ? Pas forcément. Regardons ce qui se passe à l'intérieur.",
    "Là, c'est le processeur : la puce qui calcule tout. Et chaque calcul dégage un peu de chaleur. Un jeu… une longue vidéo… l'appareil photo… et elle chauffe.",
    "Deuxième source : la batterie. Pendant la charge, une partie de l'énergie se perd en chaleur. Surtout sur un chargeur sans fil.",
    "Un ordinateur a souvent un ventilateur pour souffler l'air chaud dehors. Ton téléphone, non. Sa chaleur sort par la coque… donc dans ta main.",
    "Le vrai problème, c'est quand tout s'additionne : un jeu, pendant la charge, en plein soleil.",
    "Apple donne un chiffre : un iPhone est fait pour un air entre zéro et trente-cinq degrés. En plein soleil, on dépasse vite.",
    "Alors, ton téléphone se défend. Il ralentit la charge, ou l'arrête. Il assombrit l'écran. Il ralentit les applis. Il peut même couper le flash. Ce n'est pas une panne : il se protège.",
    "S'il est brûlant : débranche-le, ferme le jeu, pose-le à l'ombre… et attends. Parce que trop de chaleur, ça use la batterie pour de bon.",
]
TITRES = ["Téléphone brûlant : grave ?", "1. Le processeur", "2. La batterie en charge", "Pas de ventilateur",
          "Quand tout s'additionne", "La limite donnée par Apple", "Alors, il se défend", "S'il est brûlant"]
WAV, MOTS = OUT / "voix-telephone-chaud.wav", OUT / "voix-telephone-chaud-mots.json"
AVANT, PAUSE = 0.5, 0.75
if MOTS.exists():
    _I = _voix.instants(VOIX, json.loads(MOTS.read_text(encoding="utf-8")))
    DUREE = AVANT + _voix.duree(WAV) + 2.0
else:                                            # avant la voix : environ 17 caractères par seconde
    _D = [len(t) / 17 + 0.5 for t in VOIX]
    _I = [(lambda x, d0=sum(_D[:k]) + PAUSE * k, k=k: d0 + x / len(VOIX[k]) * _D[k]) for k in range(len(VOIX))]
    DUREE = AVANT + sum(_D) + PAUSE * len(VOIX) + 1.5
DEBUTS = [AVANT + f(0) for f in _I]

FORMATS = {"4x5": dict(W=1080, H=1350, tag=140, titre=186, px=58, haut=350, bas=1190),
           "9x16": dict(W=1080, H=1920, tag=250, titre=300, px=70, haut=540, bas=1640)}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("9x16")


def quand(k, extrait):
    return AVANT + _I[k](VOIX[k].index(extrait))


def p(t, debut, duree=0.45):
    return adoucir((t - debut) / duree) if t > debut else 0.0


def fondu(c, q):
    return tuple(int(v * max(0.0, min(1.0, q))) for v in c)


def mix(a, b, q):
    q = max(0.0, min(1.0, q))
    return tuple(int(x + (y - x) * q) for x, y in zip(a, b))


def Y(v):
    return F["haut"] + v * (F["bas"] - F["haut"])


def chaleur(n):
    """La couleur d'une température : vert (0), ambre (0,5), rouge (1)."""
    return mix(GREEN, AMBRE, n * 2) if n < 0.5 else mix(AMBRE, RED, n * 2 - 1)


# ---------- la courbe de température, une seule pour toute la vidéo ----------
def _paliers():
    q = quand
    return [(0, 0.86), (q(0, "Regardons"), 0.86), (q(0, "Regardons") + 1.2, 0.16),
            (q(1, "Un jeu"), 0.18), (q(1, "Un jeu") + 0.8, 0.28), (q(1, "une longue"), 0.28), (q(1, "une longue") + 0.8, 0.38),
            (q(1, "l'appareil"), 0.38), (q(1, "l'appareil") + 0.8, 0.50), (DEBUTS[2] - 0.6, 0.52), (DEBUTS[2] + 0.4, 0.20),
            (q(2, "Pendant"), 0.20), (q(2, "se perd"), 0.40), (q(2, "Surtout"), 0.42), (q(2, "Surtout") + 1.2, 0.58),
            (DEBUTS[4] - 0.4, 0.58), (DEBUTS[4] + 0.4, 0.20), (q(4, "un jeu"), 0.20), (q(4, "un jeu") + 0.7, 0.45), (q(4, "pendant la"), 0.45),
            (q(4, "pendant la") + 0.7, 0.68), (q(4, "en plein"), 0.68), (q(4, "en plein") + 0.8, 1.0), (DEBUTS[7] + 1.2, 0.97),
            (q(7, "débranche"), 0.95), (q(7, "Parce que"), 0.30), (DUREE, 0.16)]


PALIERS = _paliers()


def niveau(t):
    for (a, x), (b, y) in zip(PALIERS, PALIERS[1:]):
        if a <= t <= b:
            u = (t - a) / max(1e-6, b - a)
            return x + (y - x) * (3 * u * u - 2 * u ** 3)
    return PALIERS[-1][1]


# ---------- les objets ----------
@lru_cache(maxsize=None)
def _tache(d):
    g = (np.arange(d) - d / 2 + 0.5) / (d / 2)
    r = np.sqrt(g[None, :] ** 2 + g[:, None] ** 2)
    return Image.fromarray((np.clip(1 - r, 0, 1) ** 1.7 * 255).astype("uint8"))


def halo(c, x, y, r, couleur, force):
    """Une tache de chaleur, ajoutée à l'image (seulement là où elle est : la vidéo reste rapide à rendre)."""
    if force <= 0.01:
        return
    d = int(2 * r * c.s)
    m = _tache(d // 8).resize((d, d), Image.BILINEAR)
    X, Y0 = int((x - r) * c.s), int((y - r) * c.s)
    boite = (max(0, X), max(0, Y0), min(c.img.width, X + d), min(c.img.height, Y0 + d))
    if boite[0] >= boite[2] or boite[1] >= boite[3]:
        return
    m = m.crop((boite[0] - X, boite[1] - Y0, boite[2] - X, boite[3] - Y0))
    teinte = Image.composite(Image.new("RGB", m.size, fondu(couleur, force)), Image.new("RGB", m.size), m)
    c.img.paste(ImageChops.add(c.img.crop(boite), teinte), boite[:2])


def geometrie():
    h = (F["bas"] - F["haut"]) * 0.90
    return 84 + h / 4.2, F["haut"] + h / 2 + 6, h                 # centre x, centre y, hauteur


def jeu(c, e, t, lum=1.0, vitesse=1.0):
    """Un petit jeu de vaisseau, pour que l'écran vive."""
    x0, y0, x1, y1 = e
    w, h = x1 - x0, y1 - y0
    rnd = random.Random(3)
    tt = math.floor(t * 4) / 4 if vitesse < 1 else t        # quand il ralentit, l'image saccade
    for i in range(22):
        sx, sv = rnd.random(), rnd.uniform(0.15, 0.4)
        sy = (rnd.random() + tt * sv) % 1
        c.d.ellipse(c._p(x0 + 8 + sx * (w - 16), y0 + sy * h, x0 + 11 + sx * (w - 16), y0 + sy * h + 3), fill=fondu(MUTED, lum))
    for i in range(6):
        ex = x0 + w * (0.2 + 0.3 * (i % 3)) + 12 * math.sin(tt * 2 + i)
        ey = y0 + h * (0.14 + 0.11 * (i // 3))
        k = w * 0.055
        c.d.polygon([tuple(v * c.s for v in q) for q in ((ex - k, ey - k), (ex + k, ey - k), (ex + k * 0.6, ey + k), (ex - k * 0.6, ey + k))], fill=fondu(VIOLET_SOFT, lum))
    vx, vy, k = x0 + w * (0.5 + 0.22 * math.sin(tt * 1.3)), y0 + h * 0.80, w * 0.085
    for j in range(3):
        ty = vy - ((tt * 1.5 + j / 3) % 1) * h * 0.5
        c.d.rectangle(c._p(vx - 2, ty - 14, vx + 2, ty), fill=fondu(AMBRE, lum))
    c.d.polygon([tuple(v * c.s for v in q) for q in ((vx, vy - k * 1.3), (vx + k, vy + k), (vx, vy + k * 0.5), (vx - k, vy + k))], fill=fondu(GREEN, lum))
    c.text((x0 + 18, y0 + 10), f"{int(tt * 37) + 1240}", c.mono(max(16, int(w * 0.07)), 500), fondu(WHITE, lum))


def interieur(c, e, t, n, actif):
    """Le téléphone aux rayons X : la caméra, la puce, la batterie. `actif` = la pièce qui chauffe."""
    x0, y0, x1, y1 = e
    w, h = x1 - x0, y1 - y0
    trait = (52, 128, 98)
    P = lambda x, y: (x0 + x * w, y0 + y * h)
    for i in range(3):                                      # la caméra
        x, y = P(0.20 + 0.0 * i, 0.055 + 0.052 * i)
        r = w * 0.055
        c.d.ellipse(c._p(x - r, y - r, x + r, y + r), outline=trait, width=3 * c.s)
        c.d.ellipse(c._p(x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill=trait)
    puce, bat = (0.40, 0.055, 0.86, 0.25), (0.10, 0.36, 0.90, 0.90)
    for cle, (a, b, d, f) in (("puce", puce), ("batterie", bat)):
        q = n if actif in (cle, "tout") else 0.0
        (ax, ay), (bx, by) = P(a, b), P(d, f)
        coul = mix(trait, chaleur(q), 1.0 if q else 0.0)
        c.d.rounded_rectangle(c._p(ax, ay, bx, by), radius=10 * c.s, fill=mix((7, 26, 19), fondu(chaleur(q), 0.35), q and 0.6 + 0.4 * q), outline=coul, width=4 * c.s)
        if cle == "puce":
            for i in range(6):
                yy = ay + (i + 0.5) / 6 * (by - ay)
                for xa, xb in ((ax - 14, ax), (bx, bx + 14)):
                    c.d.line(c._p(xa, yy, xb, yy), fill=coul, width=3 * c.s)
            c.text(((ax + bx) / 2, (ay + by) / 2), "0110" if not q or int(t * 6) % 2 else "1001", c.mono(int(w * 0.09), 500), coul, anchor="mm")
        else:
            c.d.rectangle(c._p((ax + bx) / 2 - w * 0.09, ay - 12, (ax + bx) / 2 + w * 0.09, ay), fill=coul)
            c.text(((ax + bx) / 2, by - 40), "batterie", c.mono(int(w * 0.075), 500), coul, anchor="mm")
        if q:
            halo(c, (ax + bx) / 2, (ay + by) / 2, w * (0.5 + 0.45 * q) * (1.0 if cle == "puce" else 1.25), chaleur(q), 0.15 + 0.5 * q)
    (ax, ay), (bx, by) = P(0.63, 0.25), P(0.63, 0.345)
    c.d.line(c._p(ax, ay, bx, by), fill=trait, width=4 * c.s)
    return P(0.63, 0.15), P(0.5, 0.62)


def telephone(c, t, n, vue, lum=1.0, vitesse=1.0, actif="tout", message=0.0):
    """Le téléphone, sa chaleur autour, et dedans : l'écran (« jeu ») ou l'intérieur (« rayons »)."""
    cx, cy, h = geometrie()
    halo(c, cx, cy, h * 0.62, chaleur(n), 0.10 + 0.42 * n)
    points = {}

    def dedans(*e):
        if vue == "jeu":
            jeu(c, e, t, lum, vitesse)
        elif vue == "rayons":
            points["puce"], points["batterie"] = interieur(c, e, t, n, actif)
        else:                                               # le passage de l'un à l'autre : un balayage
            jeu(c, e, t)
            yb = e[1] + (e[3] - e[1]) * vue
            c.d.rectangle(c._p(e[0] + 6, e[1] - 6, e[2] - 6, yb), fill=(5, 18, 13))
            c.d.line(c._p(e[0], yb, e[2], yb), fill=GREEN, width=6 * c.s)
        if message:
            ym = (e[1] + e[3]) / 2
            c.d.rounded_rectangle(c._p(e[0] + 18, ym - 92, e[2] - 18, ym + 92), radius=18 * c.s, fill=(30, 8, 9), outline=fondu(RED, message), width=3 * c.s)
            c.text(((e[0] + e[2]) / 2, ym - 34), "Température", c.mono(29, 500), fondu(RED, message), anchor="mm")
            for i, l in enumerate(("Le téléphone doit", "refroidir.")):
                c.text(((e[0] + e[2]) / 2, ym + 14 + i * 34), l, c.mono(23), fondu(WHITE, message), anchor="mm")

    c.telephone(cx, cy, h, contenu=dedans, ecran=mix((5, 18, 13), (0, 0, 0), 1 - lum))
    l = h / c.TELEPHONE_RATIO                               # la coque prend la couleur de la chaleur
    c.d.rounded_rectangle(c._p(cx - l / 2, cy - h / 2, cx + l / 2, cy + h / 2), radius=int(l * 0.14 * c.s), outline=chaleur(n), width=5 * c.s)
    return points


def ondes_chaleur(c, t, n):
    """L'air chaud qui monte au-dessus du téléphone."""
    cx, cy, h = geometrie()
    if n < 0.55:
        return
    q = (n - 0.55) / 0.45
    for i in range(3):
        x0, yb = cx - 90 + i * 90, cy - h / 2 - 14
        pts = [(x0 + 9 * math.sin(k * 0.55 + t * 5 + i), yb - k * 5) for k in range(12)]
        c.d.line([tuple(v * c.s for v in a) for a in pts], fill=fondu(chaleur(n), q), width=4 * c.s, joint="curve")


def thermometre(c, n, x=950, reperes=()):
    y0, y1 = Y(0.03), Y(0.80)
    coul = chaleur(n)
    halo(c, x, y1 + 34, 120, coul, 0.35)
    c.d.rounded_rectangle(c._p(x - 26, y0, x + 26, y1 + 20), radius=26 * c.s, fill=(6, 20, 14), outline=(60, 120, 95), width=3 * c.s)
    c.d.ellipse(c._p(x - 50, y1 - 14, x + 50, y1 + 86), fill=coul, outline=(6, 20, 14), width=4 * c.s)
    c.d.rounded_rectangle(c._p(x - 13, y1 - (y1 - y0 - 34) * n, x + 13, y1 + 20), radius=12 * c.s, fill=coul)
    for i in range(1, 10):
        yy = y1 - (y1 - y0 - 34) * i / 10
        c.d.line(c._p(x + 30, yy, x + (44 if i % 5 else 54), yy), fill=(60, 120, 95), width=2 * c.s)


def case(c, x, y, q, dessin, nom, coul, larg=250):
    """Une carte au milieu : un pictogramme et son nom."""
    if q <= 0:
        return
    x += (1 - q) * 30
    c.d.rounded_rectangle(c._p(x, y, x + larg, y + 168), radius=16 * c.s, fill=fondu((8, 30, 21), q), outline=fondu(coul, q), width=3 * c.s)
    dessin(c, x + larg / 2, y + 66, fondu(coul, q))
    c.text((x + larg / 2, y + 138), nom, c.mono(25, 500), fondu(WHITE, q), anchor="mm")


# ---------- les pictogrammes ----------
def _poly(c, pts, coul, fond=0.25):
    c.d.polygon([tuple(v * c.s for v in a) for a in pts], fill=fondu(coul, fond), outline=coul, width=3 * c.s)


def i_jeu(c, x, y, coul):
    c.d.rounded_rectangle(c._p(x - 58, y - 32, x + 58, y + 34), radius=30 * c.s, fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    c.d.line(c._p(x - 44, y, x - 16, y), fill=coul, width=6 * c.s)
    c.d.line(c._p(x - 30, y - 14, x - 30, y + 14), fill=coul, width=6 * c.s)
    for a, b in ((24, 8), (40, -8)):
        c.d.ellipse(c._p(x + a - 7, y + b - 7, x + a + 7, y + b + 7), fill=coul)


def i_video(c, x, y, coul):
    c.d.rounded_rectangle(c._p(x - 60, y - 38, x + 60, y + 38), radius=10 * c.s, fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    c.d.polygon([v * c.s for v in (x - 14, y - 20, x + 22, y, x - 14, y + 20)], fill=coul)


def i_photo(c, x, y, coul):
    c.d.rounded_rectangle(c._p(x - 58, y - 28, x + 58, y + 40), radius=10 * c.s, fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    c.d.rectangle(c._p(x - 20, y - 42, x + 20, y - 28), fill=coul)
    c.d.ellipse(c._p(x - 24, y - 18, x + 24, y + 30), outline=coul, width=4 * c.s)
    c.d.ellipse(c._p(x - 9, y - 3, x + 9, y + 15), fill=coul)


def i_eclair(c, x, y, coul):
    _poly(c, ((x + 12, y - 46), (x - 28, y + 8), (x - 2, y + 8), (x - 12, y + 46), (x + 28, y - 10), (x + 2, y - 10)), coul, 1.0)


def i_soleil(c, x, y, coul):
    c.d.ellipse(c._p(x - 23, y - 23, x + 23, y + 23), fill=coul)
    for i in range(8):
        a = i * math.pi / 4
        c.d.line(c._p(x + 32 * math.cos(a), y + 32 * math.sin(a), x + 48 * math.cos(a), y + 48 * math.sin(a)), fill=coul, width=5 * c.s)


def i_ecran(c, x, y, coul):
    c.d.ellipse(c._p(x - 30, y - 30, x + 30, y + 30), outline=coul, width=4 * c.s)
    c.d.pieslice(c._p(x - 30, y - 30, x + 30, y + 30), 90, 270, fill=coul)


def i_lent(c, x, y, coul):
    c.d.arc(c._p(x - 44, y - 30, x + 44, y + 58), 180, 360, fill=coul, width=5 * c.s)
    c.d.line(c._p(x, y + 14, x - 28, y - 4), fill=coul, width=5 * c.s)
    c.d.ellipse(c._p(x - 7, y + 7, x + 7, y + 21), fill=coul)


def i_flash(c, x, y, coul):
    i_eclair(c, x, y, coul)
    c.d.line(c._p(x - 42, y + 40, x + 42, y - 40), fill=RED, width=7 * c.s)


def i_prise(c, x, y, coul):
    c.d.rounded_rectangle(c._p(x - 26, y - 14, x + 26, y + 26), radius=8 * c.s, fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    for a in (-13, 13):
        c.d.line(c._p(x + a, y - 14, x + a, y - 38), fill=coul, width=6 * c.s)
    c.d.line(c._p(x, y + 26, x, y + 46), fill=coul, width=6 * c.s)


def i_fermer(c, x, y, coul):
    c.d.rounded_rectangle(c._p(x - 48, y - 36, x + 48, y + 36), radius=8 * c.s, outline=coul, width=3 * c.s)
    for a in (1, -1):
        c.d.line(c._p(x - 17, y - 17 * a, x + 17, y + 17 * a), fill=coul, width=6 * c.s)


def i_ombre(c, x, y, coul):
    c.d.pieslice(c._p(x - 58, y - 44, x + 58, y + 60), 180, 360, fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    c.d.line(c._p(x, y + 8, x, y + 42), fill=coul, width=5 * c.s)


def i_attendre(c, x, y, coul):
    c.d.ellipse(c._p(x - 36, y - 36, x + 36, y + 36), outline=coul, width=4 * c.s)
    c.d.line([v * c.s for v in (x, y - 22, x, y, x + 16, y + 10)], fill=coul, width=5 * c.s)


XM = 592                                       # le bord gauche de la colonne du milieu


def colonne(n):
    """Les hauteurs de n cartes réparties dans la colonne du milieu."""
    a, b = Y(0.02), Y(0.90) - 168
    return [a + (b - a) * i / max(1, n - 1) for i in range(n)] if n > 1 else [(a + b) / 2]


# ---------- les scènes ----------
def scene_brulant(c, t):
    n = niveau(t)
    b = quand(0, "Regardons")
    vue = "jeu" if t < b else "rayons" if t > b + 1.3 else (t - b) / 1.3
    telephone(c, t, n, vue, actif="aucun")
    ondes_chaleur(c, t, n)
    thermometre(c, n)
    q = p(t, quand(0, "Pas forcément"))
    if t < quand(0, "Pas forcément"):
        for i, (l, coul) in enumerate((("Trop", WHITE), ("chaud", RED), ("?", RED))):
            c.text((XM + 125, Y(0.28) + i * 100), l, c.display(92), coul, anchor="mm")
    else:
        for i, l in enumerate(("Pas", "forcé-", "ment.")):
            c.text((XM + 125, Y(0.28) + i * 100), l, c.display(84), fondu(GREEN, q), anchor="mm")


def scene_puce(c, t):
    n = niveau(t)
    pts = telephone(c, t, n, "rayons", actif="puce")
    thermometre(c, n)
    px, py = pts["puce"]
    q = p(t, DEBUTS[1])
    if t < quand(1, "Un jeu"):
        x = XM + 125
        c.d.line(c._p(px + 95, py, px + 95 + (XM - px - 105) * q, py), fill=GREEN, width=4 * c.s)
        c.d.rounded_rectangle(c._p(XM - 6, py - 50, XM + 256, py + 50), radius=12 * c.s, fill=(3, 16, 10), outline=fondu(GREEN, q), width=3 * c.s)
        c.text((x, py), "processeur", c.mono(34, 500), fondu(GREEN, q), anchor="mm")
        u = p(t, quand(1, "Et chaque calcul"))
        for i, l in enumerate(("1 calcul", "=", "un peu de", "chaleur")):
            c.text((x, Y(0.40) + i * 62), l, c.mono(38, 500), fondu(AMBRE if i > 1 else WHITE, u), anchor="mm")
    for (mot, dessin, nom), y in zip((("Un jeu", i_jeu, "un jeu"), ("une longue", i_video, "une vidéo"), ("l'appareil", i_photo, "la caméra")), colonne(3)):
        q = p(t, quand(1, mot))
        case(c, XM, y, q, dessin, nom, chaleur(n))
        if q:                                               # le travail envoyé à la puce : un trait et des points
            a, b = (XM - 4, y + 84), (px + 100, py)
            c.d.line(c._p(a[0], a[1], a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q), fill=fondu(chaleur(n), 0.6), width=3 * c.s)
            for j in range(4):
                u = (t * 0.9 + j / 4) % 1
                if u < q:
                    x, yy = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                    c.d.ellipse(c._p(x - 6, yy - 6, x + 6, yy + 6), fill=chaleur(n))


def scene_batterie(c, t):
    n = niveau(t)
    cx, cy, h = geometrie()
    sf = p(t, quand(2, "Surtout"), 0.6)
    pts = telephone(c, t, n, "rayons", actif="batterie")
    thermometre(c, n)
    bx, by = pts["batterie"]
    u = p(t, quand(2, "Pendant"))
    if u:                                                   # l'énergie entre par le bas ; une partie s'échappe en rouge
        for j in range(14):
            v = (t * 0.55 + j / 14) % 1
            perdu = j % 4 == 0 and t > quand(2, "une partie")
            x0 = cx + ((j * 53) % 90 - 45)
            y0 = cy + h / 2 - 20 - v * h * 0.42
            if perdu and v > 0.45:
                w = (v - 0.45) / 0.55
                x0 += (170 if j % 8 else -170) * w
                y0 -= 30 * w
            c.d.ellipse(c._p(x0 - 7, y0 - 7, x0 + 7, y0 + 7), fill=fondu(RED if perdu else GREEN, u * (1 - v * 0.5)))
    ys = colonne(3)
    case(c, XM, ys[0], u, i_eclair, "la charge", GREEN)
    q = p(t, quand(2, "une partie"))
    if q:
        for i, l in enumerate(("une partie", "se perd", "en chaleur")):
            c.text((XM + 125, ys[1] + 30 + i * 52), l, c.mono(34, 500), fondu(AMBRE, q), anchor="mm")
    if sf:                                                  # le socle sans fil, et ses ondes
        y = ys[2]
        c.d.rounded_rectangle(c._p(XM, y, XM + 250, y + 168), radius=16 * c.s, fill=fondu((30, 16, 8), sf), outline=fondu(chaleur(n), sf), width=3 * c.s)
        for i in range(3):
            r = 14 + ((t * 26 + i * 20) % 60)
            c.d.ellipse(c._p(XM + 125 - r, y + 62 - r * 0.8, XM + 125 + r, y + 62 + r * 0.8), outline=fondu(chaleur(n), sf * (1 - r / 80)), width=4 * c.s)
        c.text((XM + 125, y + 140), "sans fil : plus", c.mono(25, 500), fondu(WHITE, sf), anchor="mm")
        for i in range(3):
            r = 40 + ((t * 45 + i * 40) % 120)
            c.d.ellipse(c._p(bx - r * 0.9, by - r * 0.9, bx + r * 0.9, by + r * 0.9), outline=fondu(chaleur(n), sf * (1.15 - r / 200)), width=4 * c.s)


def ventilateur(c, x, y, r, t, coul):
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=(6, 22, 16), outline=coul, width=4 * c.s)
    for i in range(7):
        a = t * 9 + i * 2 * math.pi / 7
        pts = [(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a))]
        pts += [(x + r * k * math.cos(a + 0.25 + 0.5 * k), y + r * k * math.sin(a + 0.25 + 0.5 * k)) for k in (0.5, 0.86)]
        pts += [(x + r * k * math.cos(a + 0.75 + 0.3 * k), y + r * k * math.sin(a + 0.75 + 0.3 * k)) for k in (0.86, 0.4)]
        c.d.polygon([tuple(v * c.s for v in q) for q in pts], fill=fondu(coul, 0.6))
    c.d.ellipse(c._p(x - r * 0.22, y - r * 0.22, x + r * 0.22, y + r * 0.22), fill=coul)


def fleche(c, x, y, dx, dy, coul):
    c.d.line(c._p(x, y, x + dx, y + dy), fill=coul, width=6 * c.s)
    a = math.atan2(dy, dx)
    X, Yy = x + dx, y + dy
    c.d.polygon([tuple(v * c.s for v in q) for q in ((X + 16 * math.cos(a), Yy + 16 * math.sin(a)), (X + 13 * math.cos(a + 2.2), Yy + 13 * math.sin(a + 2.2)),
                                                    (X + 13 * math.cos(a - 2.2), Yy + 13 * math.sin(a - 2.2)))], fill=coul)


def scene_ventilateur(c, t):
    n = niveau(t)
    cx, cy, h = geometrie()
    telephone(c, t, n, "rayons", actif="tout")
    s = p(t, quand(3, "Sa chaleur"))
    if s:                                                   # la chaleur sort par toute la coque
        l = h / c.TELEPHONE_RATIO
        for i in range(5):
            yy = cy - h * 0.38 + i * h * 0.19
            d = 26 + 14 * math.sin(t * 5 + i)
            fleche(c, cx + l / 2 + 12, yy, d, 0, fondu(chaleur(n), s))
            fleche(c, cx - l / 2 - 12, yy, -d, 0, fondu(chaleur(n), s))
    q = p(t, DEBUTS[3])
    x0, y0, x1, y1 = 634, Y(0.02), W - c.m - 20, Y(0.46)
    # un ordinateur portable ouvert : l'écran, puis le clavier vu de dessus avec son ventilateur
    mx, he = (x0 + x1) / 2, y1 - y0
    ye = y0 + he * 0.42
    c.d.rounded_rectangle(c._p(x0 + 40, y0, x1 - 40, ye), radius=12 * c.s, fill=fondu((5, 20, 14), q), outline=fondu(GREEN, q), width=4 * c.s)
    for i, l in enumerate((0.55, 0.35, 0.45)):
        c.d.line(c._p(x0 + 66, y0 + 34 + i * 30, x0 + 66 + l * (x1 - x0 - 132), y0 + 34 + i * 30), fill=fondu((60, 150, 112), q), width=6 * c.s)
    yb = y0 + he * 0.88
    c.d.polygon([tuple(v * c.s for v in z) for z in ((x0 + 40, ye + 6), (x1 - 40, ye + 6), (x1, yb), (x0, yb))], fill=fondu((8, 30, 21), q), outline=fondu(GREEN, q), width=4 * c.s)
    r = (yb - ye) * 0.38
    my = (ye + yb) / 2 + 3
    ventilateur(c, mx, my, r, t, fondu(GREEN, q))
    c.text((mx, y1 - 4), "un ordinateur", c.mono(29, 500), fondu(WHITE, q), anchor="mm")
    v = p(t, quand(3, "pour souffler"))
    if v:
        for i in range(3):
            fleche(c, x1 - 14 + 0, ye + 34 + i * 34, 22 + 8 * math.sin(t * 6 + i), 0, fondu(AMBRE, v))
    e = p(t, quand(3, "Ton téléphone, non"))
    if e:
        y2 = Y(0.52)
        c.d.rounded_rectangle(c._p(x0, y2, x1, y2 + 150), radius=18 * c.s, fill=(28, 8, 9), outline=fondu(RED, e), width=4 * c.s)
        c.text((mx, y2 + 48), "ton téléphone :", c.mono(29, 500), fondu(WHITE, e), anchor="mm")
        c.text((mx, y2 + 104), "pas de ventilateur", c.mono(27, 500), fondu(RED, e), anchor="mm")
    if s:
        for i, l in enumerate(("la chaleur sort", "par la coque,", "dans ta main")):
            c.text((mx, Y(0.76) + i * 48), l, c.mono(33, 500), fondu(chaleur(n), s), anchor="mm")


def scene_total(c, t):
    n = niveau(t)
    telephone(c, t, n, "jeu")
    ondes_chaleur(c, t, n)
    thermometre(c, n)
    ys = colonne(3)
    for i, ((mot, dessin, nom, coul), y) in enumerate(zip((("un jeu", i_jeu, "un jeu", GREEN), ("pendant la", i_eclair, "en charge", AMBRE), ("en plein", i_soleil, "au soleil", RED)), ys)):
        q = p(t, quand(4, mot))
        case(c, XM, y, q, dessin, nom, coul)
        if i and q:
            ym = (ys[i - 1] + 168 + y) / 2
            c.text((XM + 125, ym), "+", c.display(64), fondu(WHITE, q), anchor="mm")
    q = p(t, quand(4, "en plein"))
    if q:                                                   # le soleil, dans le coin, éclaire tout
        halo(c, 60, F["haut"] - 20, 420, AMBRE, 0.35 * q)


def scene_chiffre(c, t):
    """Une vraie échelle, cette fois : la zone prévue par Apple, et l'air au soleil qui la dépasse."""
    x, y0, y1 = 300, Y(0.03), Y(0.93)
    V = lambda d: y1 - (d + 10) / 60 * (y1 - y0)            # de -10 à 50 °C
    q = p(t, quand(5, "un iPhone"))
    a, b = p(t, quand(5, "entre zéro"), 1.0), p(t, quand(5, "En plein soleil"), 1.6)
    d = 24 + 19 * b
    coul = GREEN if d <= 35 else RED
    c.d.rounded_rectangle(c._p(x - 60, y0, x + 60, y1), radius=20 * c.s, fill=(6, 20, 14), outline=(60, 120, 95), width=3 * c.s)
    if a:
        haut = V(0) + (V(35) - V(0)) * a
        c.d.rectangle(c._p(x - 56, haut, x + 56, V(0)), fill=(12, 74, 52))
    if b:
        c.d.rectangle(c._p(x - 56, V(35) - (V(35) - y0 - 20) * b, x + 56, V(35)), fill=mix((6, 20, 14), (86, 22, 24), b))
    for g in range(0, 51, 5):
        c.d.line(c._p(x + 60, V(g), x + (84 if g % 10 else 98), V(g)), fill=(60, 120, 95), width=3 * c.s)
        if g % 10 == 0:
            c.text((x - 84, V(g)), f"{g}°", c.mono(30), MUTED, anchor="rm")
    c.d.polygon([tuple(v * c.s for v in z) for z in ((x + 66, V(d)), (x + 104, V(d) - 24), (x + 104, V(d) + 24))], fill=coul)
    c.d.line(c._p(x - 56, V(d), x + 66, V(d)), fill=coul, width=6 * c.s)
    c.text((x + 120, V(d)), "en plein soleil" if b > 0.15 else "l'air autour", c.mono(32, 500), coul, anchor="lm")
    if b > 0.5:
        c.text((x + 120, V(d) + 38), "(exemple)", c.mono(23), MUTED, anchor="lm")
    X = 640
    if a:
        c.text((X, V(17)), "0 à 35 °C", c.display(82), fondu(GREEN, a), anchor="lm")
        c.text((X, V(17) + 70), "la zone prévue", c.mono(30, 500), fondu(TEXT, a), anchor="lm")
        c.text((X, V(17) + 112), "pour un iPhone", c.mono(30, 500), fondu(TEXT, a), anchor="lm")
        c.text((X, V(17) + 160), "(source : Apple)", c.mono(24), fondu(MUTED, a), anchor="lm")
    if b:
        i_soleil(c, W - c.m - 70, y0 + 60, fondu(RED, b))
        halo(c, W - c.m - 70, y0 + 60, 190, RED, 0.4 * b)


def scene_defense(c, t):
    n = niveau(t)
    e = p(t, quand(6, "Il assombrit"), 0.8)
    r = t > quand(6, "Il ralentit les applis")
    m = p(t, quand(6, "Ce n'est pas"))
    telephone(c, t, n, "jeu", lum=1 - 0.62 * e, vitesse=0.5 if r else 1.0, message=m)
    ondes_chaleur(c, t, n)
    ys = colonne(4)
    for (mot, dessin, nom), y in zip((("Il ralentit la charge", i_prise, "charge ralentie, ou stop"), ("Il assombrit", i_ecran, "écran plus sombre"),
                                      ("Il ralentit les applis", i_lent, "applis plus lentes"), ("Il peut même", i_flash, "flash coupé")), ys):
        case(c, XM, y, p(t, quand(6, mot)), dessin, nom, GREEN, larg=W - c.m - XM)


def scene_gestes(c, t):
    n = niveau(t)
    ferme = t > quand(7, "ferme le jeu") + 0.4
    telephone(c, t, n, "rayons" if ferme else "jeu", actif="tout")
    ondes_chaleur(c, t, n)
    thermometre(c, n)
    for i, ((mot, dessin, nom), y) in enumerate(zip((("débranche", i_prise, "débranche"), ("ferme le jeu", i_fermer, "ferme le jeu"), ("pose-le", i_ombre, "à l'ombre"), ("et attends", i_attendre, "attends")), colonne(4))):
        case(c, XM, y, p(t, quand(7, mot)), dessin, f"{i + 1}. {nom}", GREEN)


SCENES = [scene_brulant, scene_puce, scene_batterie, scene_ventilateur, scene_total, scene_chiffre, scene_defense, scene_gestes]


def image(t, sous_titre=False):
    k = max([0] + [i for i, d in enumerate(DEBUTS) if t >= d - PAUSE / 2])
    c = Canvas(W, H, s=1 if sous_titre else 2)
    c.header(70, "LE SAVIEZ-VOUS", f"{k + 1:02d}/{len(VOIX):02d}")
    c.tag((c.m, F["tag"]), "téléphone_chaud")
    c.para((c.m, F["titre"]), TITRES[k].replace(" ?", "\u00a0?").replace(" °", "\u00a0°").replace(" :", "\u00a0:"), c.display(F["px"]), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    SCENES[k](c, t)
    if sous_titre:
        c.d.rectangle(c._p(0, 1668, W, 1880), fill=(0, 0, 0))
        c.para((c.m, 1688), "voix : " + VOIX[k], c.mono(25), fill=AMBRE, width=W - 2 * c.m, leading=1.35)
        return c.render()
    c.footer(H - 70, right="voix générée par IA" if k == len(VOIX) - 1 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « braise », pilotée par le thermomètre, et un bruitage par idée."""
    import son
    q = quand
    e = [(0.15, son.alerte_douce() * 0.6), (q(0, "Pas forcément"), son.ping(84, 0.6)), (q(0, "Regardons"), son.souffle(1.2, 1))]
    e += [(DEBUTS[1] + 0.2, son.blip(76, 0.10))]
    e += [(q(1, m), son.blip(n, 0.11)) for m, n in (("Un jeu", 64), ("une longue", 67), ("l'appareil", 71))]
    e += [(q(2, "Pendant"), son.vibre(0.45) * 0.8), (q(2, "Surtout"), son.ping(69, 0.9))]
    e += [(DEBUTS[3], son.souffle_ventilateur(q(3, "Ton téléphone, non") - DEBUTS[3] + 0.4) * 0.4), (q(3, "Ton téléphone, non") + 0.5, son.blip(50, 0.22) * 0.8),
          (q(3, "Sa chaleur"), son.souffle(1.1, 5) * 0.8)]
    e += [(q(4, m), son.blip(n, 0.13)) for m, n in (("un jeu", 64), ("pendant la", 69), ("en plein", 74))] + [(q(4, "en plein") + 0.6, son.vapeur())]
    e += [(q(5, "entre zéro") + i * 0.1, son.tic(i)) for i in range(9)] + [(q(5, "En plein soleil") + 0.7, son.alerte_douce() * 0.7)]
    e += [(q(6, "Il ralentit la charge"), son.blip(62, 0.12)), (q(6, "Il assombrit"), son.souffle(0.8, 7, monte=False) * 0.6),
          (q(6, "Il ralentit les applis"), son.blip(57, 0.20)), (q(6, "Il peut même"), son.touche(4) * 1.6), (q(6, "Ce n'est pas"), son.ping(81, 0.8))]
    e += [(q(7, m), son.touche(10 + i) * 1.6) for i, m in enumerate(("débranche", "ferme le jeu", "pose-le", "et attends"))]
    e += [(q(7, "débranche") + 0.3, son.vapeur(1.8) * 0.7), (q(7, "et attends") + 0.3, son.descente() * 0.6), (DUREE - 1.9, son.ping(76, 1.0))]
    e = [(t, x * 0.45) for t, x in e]
    v = _voix.charger(WAV, son.TAUX)
    e.append((AVANT, v * 0.8 / (np.abs(v).max() or 1) / son.EFFETS))
    db, son.MUSIQUE_DB = son.MUSIQUE_DB, son.MUSIQUE_DB - 9
    piste = son.mixer(DUREE, son.musique_braise(DUREE, niveau), e)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)


INSTANTS = [(0, None, 0), (0, "Regardons", 0.6), (1, "la puce", 0.3), (1, "un peu de", 0.4), (1, "et elle", 0.5), (2, "se perd", 0.5), (2, "sans fil", 0.4),
            (3, "dehors", 0.2), (3, "dans ta", 0.4), (4, "pendant la", 0.6), (4, "soleil", 0.6), (5, "trente", 0.6), (5, "dépasse", 0.6),
            (6, "Il ralentit les", 0.6), (6, "il se protège", 0.4), (7, "Parce", 0.8)]

if __name__ == "__main__":
    mode = sys.argv[1:]
    if mode[:1] == ["planche"]:
        regler(mode[2] if len(mode) > 2 else "9x16")
        h = 405 * H // W
        planche = Image.new("RGB", (405 * 4, h * 4))
        for i, (k, mot, plus) in enumerate(INSTANTS):
            t = 0 if mot is None else quand(k, mot) + plus
            planche.paste(image(t).resize((405, h)), (405 * (i % 4), h * (i // 4)))
        planche.save(mode[1])
    elif mode[:1] == ["maquette"]:
        video(lambda t: image(t, True).resize((720, 1280)), DUREE, Path(mode[1]), fps=15)
        print(f"{DUREE:.0f} s")
    else:
        import son
        seul = mode[:1] == ["son"]
        for nom in mode[seul:] or list(FORMATS):
            regler(nom)
            sortie, wav = OUT / f"telephone-chaud-voix-{nom}.mp4", OUT / f"bande-{nom}.wav"
            if not seul:
                video(image, DUREE, sortie)
            bande_son(wav)
            son.ajouter_son(sortie, wav)
            wav.unlink()
            print(f"{sortie.relative_to(ROOT)} ({DUREE:.0f} s)")
