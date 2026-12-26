"""Vidéo avec voix du 4 janvier 2027 : ce que ton téléphone garde de ton empreinte (pas une photo).

    python modeles/anim_empreinte.py                            # les deux vidéos (ou un format : 4x5, 9x16)
    python modeles/anim_empreinte.py son                        # refait seulement la bande-son
    python modeles/anim_empreinte.py planche sortie.png [4x5]   # une image par moment clé
    python modeles/anim_empreinte.py maquette sortie.mp4        # 9:16 muette, le texte de la voix en bas

Style « métamorphose » (nouveau) : la même empreinte du début à la fin ; elle devient des repères, puis une
carte de points, puis un secret enfermé dans la puce. L'empreinte est inventée (`empreinte_da.py`), elle n'est à personne.
La carte quadrillée remplace une liste de nombres (Siméon, 25/12 : « on ne comprend pas concrètement que c'est les codes
de l'empreinte »).
Faits : Apple 105095 (aucune image gardée, une représentation mathématique ; impossible de refaire l'image à partir des
données ; chiffrées, lues par la seule Secure Enclave ; jamais sur les serveurs d'Apple ni iCloud ; inaccessibles à iOS
et aux applis ; code demandé après un redémarrage) ; Android, Fingerprint HAL (images et gabarits jamais hors du capteur
ou de la zone sécurisée, stockés chiffrés) ; Google Pixel 6285273 (les applis ne reçoivent pas l'empreinte ; code demandé
après un redémarrage ; une empreinte peut être moins sûre qu'un bon code).
« Une ligne qui s'arrête, une autre qui se divise » : des exemples de repères ; chaque fabricant a sa méthode.
"""

import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import empreinte_da  # noqa: E402
import voix as _voix  # noqa: E402
from animation import adoucir, video  # noqa: E402
from content_kit import GREEN, MUTED, RED, ROOT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from objets_da import doigt  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-04-saviez-vous-empreinte"
AMBRE = (242, 184, 75)
TRAIT, FOND = (52, 128, 98), (6, 22, 16)

VOIX = [
    "Est-ce que ton téléphone garde une photo de ton doigt ? Non. Ce qu'il garde est bien plus malin.",
    "Regarde ton doigt de près. Il y a des crêtes… et des creux. Quand tu le poses, le capteur lit ce relief, et en tire une image très précise.",
    "Dans cette image, il cherche des repères. Par exemple, une ligne qui s'arrête. Une autre qui se divise en deux. Leur place, leur direction : c'est ça qui te rend unique.",
    "Puis il note chaque repère, comme sur une carte : sa colonne, sa ligne, son sens. À la fin, il ne reste que des points. L'image de ton doigt, elle, n'est pas gardée.",
    "Dans l'autre sens, ça ne marche pas. Apple l'écrit : à partir de ces données, on ne peut pas refaire ton empreinte.",
    "La carte est chiffrée, et enfermée dans un coin protégé de ton téléphone. Elle n'en sort pas. L'appli de ta banque demande juste : c'est la bonne personne ? Et la puce répond oui… ou non.",
    "Mais alors, pourquoi il veut ton code quand tu le redémarres ? Parce que la vraie clé, c'est ton code. Ton doigt, c'est le raccourci.",
    "Donc soigne ton code. Pas ta date de naissance. Et surtout pas un, deux, trois, quatre.",
]
TITRES = ["Une photo de ton doigt ?", "1. Il lit le relief", "2. Il cherche des repères", "3. Il en fait une carte",
          "Impossible à l'envers", "Enfermée dans la puce", "Pourquoi ton code, alors ?", "Donc, soigne ton code"]
WAV, MOTS = OUT / "voix-empreinte.wav", OUT / "voix-empreinte-mots.json"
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


def grand():
    return F["H"] > 1400


# ---------- les objets ----------
RATIO = empreinte_da.H / empreinte_da.L


def empreinte(c, cx, cy, larg, couleur=GREEN, q=1.0, haut=0.0, bas=1.0, efface=0.0):
    """L'empreinte, centrée ; `haut`/`bas` : la bande visible (0 à 1) ; `efface` : elle tombe en morceaux."""
    l = round(larg * c.s)
    m = empreinte_da.masque(l)
    if haut > 0 or bas < 1 or efface > 0:
        a = np.asarray(m).copy()
        a[: int(haut * a.shape[0])] = 0
        a[int(bas * a.shape[0]):] = 0
        if efface > 0:                                      # des carrés s'éteignent un à un
            k = max(4, l // 26)
            hb, lb = a.shape[0] // k + 1, a.shape[1] // k + 1
            g = np.random.default_rng(4).random((hb, lb)) * 0.7 + np.linspace(0.3, 0, hb)[:, None]
            a = a * (np.kron(g, np.ones((k, k)))[: a.shape[0], : a.shape[1]] > efface)
        m = Image.fromarray(a.astype("uint8"))
    c.img.paste(Image.new("RGB", m.size, fondu(couleur, q)), (round(cx * c.s - l / 2), round(cy * c.s - m.height / 2)), m)
    return cx - larg / 2, cy - larg * RATIO / 2, larg, larg * RATIO


def poly(c, pts, coul):
    c.d.polygon([tuple(v * c.s for v in a) for a in pts], fill=coul)


def fleche(c, x0, y0, x1, y1, coul, larg=7):
    c.d.line(c._p(x0, y0, x1, y1), fill=coul, width=larg * c.s)
    a = math.atan2(y1 - y0, x1 - x0)
    poly(c, [(x1 + 20 * math.cos(a + b), y1 + 20 * math.sin(a + b)) for b in (0, 2.3, -2.3)], coul)


def croix(c, x, y, r, coul, larg=12):
    c.d.line(c._p(x - r, y - r, x + r, y + r), fill=coul, width=larg * c.s)
    c.d.line(c._p(x - r, y + r, x + r, y - r), fill=coul, width=larg * c.s)


def coche(c, x, y, r, coul, larg=10):
    c.d.line([tuple(v * c.s for v in a) for a in ((x - r, y), (x - r * 0.25, y + r * 0.7), (x + r, y - r * 0.7))], fill=coul, width=larg * c.s, joint="curve")


def boite(c, x0, y0, x1, y1, coul=TRAIT, fond=FOND, r=18, larg=3):
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=r * c.s, fill=fond, outline=coul, width=larg * c.s)


def cadenas(c, x, y, l, coul):
    """Un cadenas fermé, `l` de large."""
    c.d.arc(c._p(x - l * 0.31, y - l * 0.72, x + l * 0.31, y - l * 0.06), 180, 360, fill=coul, width=int(l * 0.12 * c.s))
    for s in (-1, 1):
        c.d.rectangle(c._p(x + s * l * 0.25 - l * 0.06, y - l * 0.40, x + s * l * 0.25 + l * 0.06, y), fill=coul)
    c.d.rounded_rectangle(c._p(x - l / 2, y - l * 0.14, x + l / 2, y + l * 0.6), radius=int(l * 0.1 * c.s), fill=coul)
    c.d.ellipse(c._p(x - l * 0.09, y + l * 0.08, x + l * 0.09, y + l * 0.26), fill=FOND)
    c.d.rectangle(c._p(x - l * 0.035, y + l * 0.18, x + l * 0.035, y + l * 0.40), fill=FOND)


@lru_cache(maxsize=1)
def reperes():
    """Une quinzaine de repères bien répartis, de haut en bas."""
    pts = [r for r in empreinte_da.reperes() if 0.08 < r[0] < 0.92 and 0.08 < r[1] < 0.9]
    pris = []
    for r in sorted(pts, key=lambda r: (r[2] != "fin", r[1])):
        if all((r[0] - s[0]) ** 2 + ((r[1] - s[1]) * RATIO) ** 2 > 0.13 ** 2 for s in pris):
            pris.append(r)
    return sorted(pris, key=lambda r: r[1])


COUL = {"fin": AMBRE, "fourche": VIOLET_SOFT}


def repere(c, x, y, genre, q, angle=None, r=15):
    if q <= 0:
        return
    r2 = r * (1.8 - 0.8 * q)
    c.d.ellipse(c._p(x - r2, y - r2, x + r2, y + r2), outline=fondu(COUL[genre], q), width=4 * c.s)
    if angle is not None:
        c.d.line(c._p(x + r * math.cos(angle), y - r * math.sin(angle), x + r * 2.5 * math.cos(angle), y - r * 2.5 * math.sin(angle)), fill=fondu(COUL[genre], q), width=4 * c.s)


COLS, RANGS = 10, 13


def carte(c, cx, cy, larg, q=1.0, points=1.0, lettres=True, melange=0.0, coul=GREEN, fond=(5, 17, 13), t=0.0, sauf=None):
    """La carte des repères : un quadrillage (colonnes A à J, lignes 1 à 13) et les points, chacun avec son sens.
    `points` : ceux déjà posés (0 à 1) ; `melange` : chiffrée, les points sautent n'importe où."""
    if q <= 0:
        return None
    h = larg * RATIO
    x0, y0 = cx - larg / 2, cy - h / 2
    if fond:
        c.d.rounded_rectangle(c._p(x0, y0, x0 + larg, y0 + h), radius=larg * 0.03 * c.s, fill=fondu(fond, q))
    fin = max(1, round(larg / 300 * c.s))
    for i in range(1, COLS):
        x = x0 + larg * i / COLS
        c.d.line(c._p(x, y0, x, y0 + h), fill=fondu((26, 66, 51), q), width=fin)
    for j in range(1, RANGS):
        y = y0 + h * j / RANGS
        c.d.line(c._p(x0, y, x0 + larg, y), fill=fondu((26, 66, 51), q), width=fin)
    c.d.rounded_rectangle(c._p(x0, y0, x0 + larg, y0 + h), radius=larg * 0.03 * c.s, outline=fondu(coul, q), width=max(2, round(larg / 130 * c.s)))
    if lettres:
        ta = max(13, int(larg * 0.042))
        for i in range(COLS):
            c.text((x0 + larg * (i + 0.5) / COLS, y0 - ta * 0.95), "ABCDEFGHIJ"[i], c.mono(ta, 500), fondu(MUTED, q), anchor="mm")
        for j in range(RANGS):
            c.text((x0 - ta * 0.6, y0 + h * (j + 0.5) / RANGS), str(j + 1), c.mono(ta, 500), fondu(MUTED, q), anchor="rm")
    pts = reperes()
    rnd = random.Random(int(t * 10))
    for i, (px, py, genre, ang) in enumerate(pts):
        z = max(0.0, min(1.0, points * len(pts) - i)) if sauf is None or pts[i] is not sauf else 0
        if melange:
            px, py, ang = px + (rnd.random() - px) * melange, py + (rnd.random() - py) * melange, ang + rnd.random() * 6 * melange
        repere(c, x0 + min(0.95, max(0.05, px)) * larg, y0 + min(0.95, max(0.05, py)) * h, genre, z * q, ang, r=max(4.5, larg * 0.021))
    return x0, y0, larg, h


# ---------- les scènes ----------
def scene_photo(c, t):
    h = (F["bas"] - F["haut"]) * 0.92
    cy = F["haut"] + h / 2 + 10
    n = p(t, quand(0, "Non"), 0.35)
    cx = c.m + h / 4.2 + 6
    batt = 1 + 0.02 * math.sin(t * 4)

    def ecran(x0, y0, x1, y1):
        m = (x0 + x1) / 2
        c.text((m, y0 + (y1 - y0) * 0.14), "08:21", c.display(int(h * 0.062)), WHITE, anchor="mm")
        l = (x1 - x0) * 0.52 * batt
        yy = y0 + (y1 - y0) * 0.60
        c.d.ellipse(c._p(m - l * 0.86, yy - l * 0.86, m + l * 0.86, yy + l * 0.86), fill=(8, 38, 28), outline=TRAIT, width=3 * c.s)
        empreinte(c, m, yy, l)

    c.telephone(cx, cy, h, contenu=ecran)
    # la « photo » qu'on imagine : un tirage, avec le doigt dedans
    X0, X1 = cx + h / 4.2 + 70, W - c.m
    m, l = (X0 + X1) / 2, X1 - X0
    yh = cy - l * 0.78
    c.d.rounded_rectangle(c._p(X0, yh, X1, yh + l * 1.52), radius=10 * c.s, fill=mix((226, 236, 231), (70, 60, 60), n * 0.75))
    c.d.rectangle(c._p(X0 + 18, yh + 18, X1 - 18, yh + l * 1.24), fill=(10, 26, 20))
    zone = Canvas(2, 2, s=1)                                # la photo : le doigt, recadré par le tirage
    zone.s, zone.img = c.s, Image.new("RGB", (round((X1 - X0 - 36) * c.s), round((l * 1.24 - 18) * c.s)), (10, 26, 20))
    zone.d = ImageDraw.Draw(zone.img)
    doigt(zone, (X1 - X0 - 36) / 2, l * 0.10, l * 0.62, couleur=mix((150, 224, 192), (150, 84, 84), n), longueur=2.6)
    c.img.paste(zone.img, (round((X0 + 18) * c.s), round((yh + 18) * c.s)))
    c.text((m, yh + l * 1.38), "doigt.jpg ?", c.mono(int(l * 0.095), 500), (12, 30, 23), anchor="mm")
    if n:
        r = l * 0.36 * (1.25 - 0.25 * n)
        croix(c, m, yh + l * 0.63, r, fondu(RED, n), larg=18)


def scene_relief(c, t):
    s = p(t, quand(1, "Quand tu le poses"), 0.3)
    lec = p(t, quand(1, "le capteur lit"), 2.0)
    ld = 316 if grand() else 238
    larg = ld * 0.82
    hd = Y(0.0) + (0 if grand() else -6)
    im = p(t, quand(1, "une image très précise"), 0.6)
    _, cy, _ = doigt(c, W / 2, hd, ld, couleur=mix((44, 120, 92), GREEN, max(im, 0.35)), longueur=2.12)
    hh = larg * RATIO
    zc = p(t, quand(1, "Il y a des crêtes"), 0.5)
    if zc:                                                  # la bande qu'on regarde de près
        yy = cy + hh * 0.10
        c.d.rectangle(c._p(W / 2 - larg / 2 - 12, yy - 16, W / 2 + larg / 2 + 12, yy + 16), outline=fondu(AMBRE, zc), width=4 * c.s)
        for sx, xb in ((-1, c.m), (1, W - c.m)):
            c.d.line(c._p(W / 2 + sx * (larg / 2 + 12), yy + 16, xb, Y(0.63)), fill=fondu(AMBRE, zc * 0.8), width=3 * c.s)
        # la coupe : la peau et ses crêtes, au-dessus du capteur
        ya, amp = Y(0.63), (Y(1) - Y(0.63))
        yb = ya + amp * 0.62                                # le dessus du capteur
        ecart = amp * 0.16 * (1 - s)
        n = 6
        def bas(x):
            u = (x - c.m) / (W - 2 * c.m) * n * 2 * math.pi
            v = 0.5 - 0.5 * math.cos(u)                     # 0 creux, 1 crête
            return yb - ecart - amp * 0.21 * (1 - min(1.0, v * 1.45) ** 0.8)
        xs = np.linspace(c.m, W - c.m, 200)
        poly(c, [(c.m, ya), (W - c.m, ya)] + [(x, bas(x)) for x in xs[::-1]], fondu((62, 46, 18), zc))
        c.d.line([(x * c.s, bas(x) * c.s) for x in xs], fill=fondu(AMBRE, zc), width=6 * c.s, joint="curve")
        k = 30
        for i in range(k):                                  # les cellules du capteur
            x0 = c.m + (W - 2 * c.m) * i / k
            x1 = x0 + (W - 2 * c.m) / k - 5
            u = ((x0 + x1) / 2 - c.m) / (W - 2 * c.m) * n * 2 * math.pi
            crete = min(1.0, (0.5 - 0.5 * math.cos(u)) * 1.45)
            vu = lec * k > i
            c.d.rounded_rectangle(c._p(x0, yb + 6, x1, yb + 6 + amp * 0.13), radius=4 * c.s, fill=fondu(mix((14, 48, 36), GREEN, crete ** 2) if vu else (14, 40, 31), zc))
        c.text((c.m, yb + amp * 0.27), "le capteur", c.mono(28, 500), fondu(MUTED, zc), anchor="lm")
        dx = (W - 2 * c.m) / n
        a, b = p(t, quand(1, "crêtes")), p(t, quand(1, "creux"))
        c.text((c.m + dx * 1.5, ya + amp * 0.17), "crête", c.mono(31, 500), fondu(WHITE, a), anchor="mm")
        c.text((c.m + dx * 4, ya + amp * 0.17), "creux", c.mono(31, 500), fondu(WHITE, b), anchor="mm")
        if b and s > 0.5:                                   # la flèche attend que le doigt touche : avant, le creux est trop près du mot
            fleche(c, c.m + dx * 4, ya + amp * 0.25, c.m + dx * 4, max(ya + amp * 0.31, yb - ecart - amp * 0.30), fondu(WHITE, b), 4)
        if a:
            fleche(c, c.m + dx * 1.5, ya + amp * 0.25, c.m + dx * 1.5, yb - ecart - amp * 0.14, fondu(WHITE, a), 4)
        if lec:
            c.text((W - c.m, yb + amp * 0.27), "crête = touche, creux = vide", c.mono(26), fondu(GREEN, lec), anchor="rm")
    if 0 < lec < 1:
        yl = cy - hh / 2 + hh * lec
        c.d.line(c._p(W / 2 - larg / 2 - 20, yl, W / 2 + larg / 2 + 20, yl), fill=GREEN, width=5 * c.s)


def place_reperes():
    larg = 590 if grand() else 500
    return c_m() + larg / 2, Y(0.47), larg


def c_m():
    return 84


def loupe(c, x, y, r, px, py, genre, q, titre):
    """Un gros plan sur un repère de l'empreinte."""
    if q <= 0:
        return
    l = round(r * 13 * c.s)
    m = empreinte_da.masque(l)
    R = round(r * c.s)
    X, Yy = round(px * m.width), round(py * m.height)
    g = Image.new("L", (2 * R, 2 * R))
    g.paste(m.crop((X - R, Yy - R, X + R, Yy + R)))
    rond = Image.new("L", (2 * R, 2 * R))
    ImageDraw.Draw(rond).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    vue = Image.composite(Image.new("RGB", g.size, fondu((40, 170, 120), q)), Image.new("RGB", g.size, (5, 18, 13)), g)
    c.img.paste(vue, (round(x * c.s) - R, round(y * c.s) - R), rond)
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), outline=fondu(COUL[genre], q), width=6 * c.s)
    c.d.ellipse(c._p(x - r * 0.42, y - r * 0.42, x + r * 0.42, y + r * 0.42), outline=fondu(COUL[genre], q), width=4 * c.s)
    for i, ligne in enumerate(titre):
        c.text((x, y + r + 34 + i * 38), ligne, c.mono(29, 500), fondu(WHITE, q), anchor="mm")


def choisis():
    """Les deux repères montrés à la loupe : loin des bords et du centre de la boucle."""
    pts = reperes()
    return min((r for r in pts if r[2] == "fin"), key=lambda r: abs(r[0] - 0.70) + abs(r[1] - 0.38)), min((r for r in pts if r[2] == "fourche"), key=lambda r: abs(r[0] - 0.59) + abs(r[1] - 0.63))


def scene_reperes(c, t):
    cx, cy, larg = place_reperes()
    x0, y0, l, h = empreinte(c, cx, cy, larg, (30, 132, 94))
    fin, four = choisis()
    a, b = p(t, quand(2, "une ligne qui")), p(t, quand(2, "Une autre"))
    d = p(t, quand(2, "leur direction"), 0.6)
    tous = quand(2, "Leur place")
    for i, r in enumerate(reperes()):
        q = a if r is fin else b if r is four else p(t, tous - 0.6 + i * 0.07, 0.3)
        repere(c, x0 + r[0] * l, y0 + r[1] * h, r[2], q, r[3] if d else None)
    r = 118 if grand() else 104
    X = W - c.m - r - 4
    for (pt, q, vy, titre) in ((fin, a, 0.20, ("une ligne", "qui s'arrête")), (four, b, 0.66, ("une ligne", "qui se divise"))):
        if q:
            yy = Y(vy)
            c.d.line(c._p(x0 + pt[0] * l + 16, y0 + pt[1] * h, X - r, yy), fill=fondu(COUL[pt[2]], q * 0.7), width=3 * c.s)
            loupe(c, X, yy, r, pt[0], pt[1], pt[2], q, titre)


def scene_nombres(c, t):
    """L'empreinte posée sur une carte : chaque repère a sa case et son sens ; puis l'image s'efface, les points restent."""
    larg = 660 if grand() else 500
    cx, cy = W / 2 + 24, Y(0.0) + 40 + larg * RATIO / 2 + (0 if grand() else 6)
    g = p(t, quand(3, "comme sur une carte"), 0.6)
    e = p(t, quand(3, "il ne reste"), 1.8)
    x0, y0, l, h = empreinte(c, cx, cy, larg * 0.98, (30, 132, 94), efface=e)
    x0, y0, l, h = cx - larg / 2, cy - larg * RATIO / 2, larg, larg * RATIO
    fin, _ = choisis()
    a, b, d = p(t, quand(3, "sa colonne"), 0.4), p(t, quand(3, "sa ligne"), 0.4), p(t, quand(3, "son sens"), 0.4)
    tous = p(t, quand(3, "son sens") + 0.6, 1.2)
    garde = 1 - p(t, quand(3, "il ne reste"), 0.5)          # la case montrée, tant qu'on l'explique
    i, j = int(fin[0] * COLS), int(fin[1] * RANGS)
    if a and garde:                                         # la colonne, puis la ligne, puis la case
        voile = Image.new("L", (1, 1), int(70 * a * garde))
        def bande(xa, ya, xb, yb, coul, f_):
            t_ = (round((xb - xa) * c.s), round((yb - ya) * c.s))
            c.img.paste(Image.new("RGB", t_, coul), (round(xa * c.s), round(ya * c.s)), Image.new("L", t_, int(84 * f_ * garde)))
        bande(x0 + l * i / COLS, y0, x0 + l * (i + 1) / COLS, y0 + h, AMBRE, a)
        if b:
            bande(x0, y0 + h * j / RANGS, x0 + l, y0 + h * (j + 1) / RANGS, AMBRE, b)
    carte(c, cx, cy, larg, g, tous, fond=None)
    X, Yy = x0 + fin[0] * l, y0 + fin[1] * h
    repere(c, X, Yy, fin[2], max(g, 0.01) if tous < 1 else 1, fin[3] if d else None, r=20 if garde else max(4.5, larg * 0.021))
    ta = max(13, int(larg * 0.042))
    if garde:
        for q, (xx, yy), s in ((a, (x0 + l * (i + 0.5) / COLS, y0 - ta * 0.95), "ABCDEFGHIJ"[i]), (b, (x0 - ta * 0.6 - 9, y0 + h * (j + 0.5) / RANGS), str(j + 1))):
            if q:
                c.d.rounded_rectangle(c._p(xx - 24, yy - 23, xx + 24, yy + 23), radius=8 * c.s, fill=fondu(AMBRE, q * garde))
                c.text((xx, yy), s, c.mono(ta + 6, 500), (10, 26, 20), anchor="mm")
        if d:                                               # sa fiche : « G 5, vers la droite »
            xb, yb = X + 46, Yy + 40
            c.d.rounded_rectangle(c._p(xb, yb, xb + 196, yb + 64), radius=12 * c.s, fill=(10, 26, 20), outline=fondu(AMBRE, d), width=4 * c.s)
            c.text((xb + 24, yb + 32), f"{'ABCDEFGHIJ'[i]}{j + 1}", c.display(42), fondu(AMBRE, d), anchor="lm")
            an = fin[3]
            xm, ym = xb + 142, yb + 32
            fleche(c, xm - 26 * math.cos(an), ym + 26 * math.sin(an), xm + 14 * math.cos(an), ym - 14 * math.sin(an), fondu(WHITE, d * garde), 6)
    z = p(t, quand(3, "n'est pas gardée"))
    if z:
        yb = y0 + h + (62 if grand() else 48)
        c.text((cx, yb), "l'image est effacée, la carte reste", c.mono(34 if grand() else 30, 500), fondu(GREEN, z), anchor="mm")


def scene_envers(c, t):
    r = p(t, quand(4, "Apple l'écrit"), 0.5)
    k = p(t, quand(4, "on ne peut pas"), 0.4)
    l = 270 if grand() else 214
    hh = l * RATIO
    xa, xb = c.m + l / 2 + 8, W - c.m - l / 2 - 8
    for rang, cy in enumerate((Y(0.21), Y(0.73))):
        q = 1.0 if rang == 0 else p(t, DEBUTS[4] + 0.5, 0.5)
        if not q:
            continue
        coul = GREEN if rang == 0 else mix(MUTED, RED, k)
        gauche, droite = (xa, xb) if rang == 0 else (xb, xa)
        if rang == 0 or k < 1:                              # l'empreinte de départ, ou celle qu'on essaie de refaire
            tremble = random.Random(int(t * 12)).random() if rang and r else 0
            empreinte(c, gauche, cy, l, GREEN if rang == 0 else (60, 90, 78), q=q * (1 if rang == 0 else (0.35 + 0.4 * tremble) * (1 - k)), efface=0 if rang == 0 else 0.55)
        if rang:
            c.d.rounded_rectangle(c._p(gauche - l / 2, cy - hh / 2, gauche + l / 2, cy + hh / 2), radius=30 * c.s, outline=fondu(mix(TRAIT, RED, k), q), width=4 * c.s)
            c.text((gauche, cy), "?", c.display(150), fondu(mix(MUTED, RED, k), q * (0.4 + 0.6 * k)), anchor="mm")
        carte(c, droite, cy, l, q, lettres=False)
        d = 1 if rang == 0 else p(t, quand(4, "à partir de"), 0.6)
        x0, x1 = xa + l / 2 + 34, xb - l / 2 - 44
        if rang == 0:
            fleche(c, x0, cy, x1, cy, GREEN, 9)
        elif d:
            fleche(c, xa + l / 2 + 34, cy, xb - l / 2 - 44, cy, fondu(coul, d), 9)
            if k:
                croix(c, (x0 + x1) / 2, cy, 40, fondu(RED, k), 14)
    if r:
        c.text((W / 2, Y(0.47)), "source : assistance Apple", c.mono(26), fondu(MUTED, r), anchor="mm")


def scene_coffre(c, t):
    h = (F["bas"] - F["haut"]) * 0.92
    cx, cy = c.m + h / 4.2 + 6, F["haut"] + h / 2 + 10
    f = p(t, quand(5, "enfermée"), 0.6)
    s = p(t, quand(5, "Elle n'en sort pas"))
    d, o = p(t, quand(5, "L'appli de ta banque")), p(t, quand(5, "Et la puce répond"))
    g = {}

    def dedans(x0, y0, x1, y1):
        l, hh = x1 - x0, y1 - y0
        a = (x0 + l * 0.12, y0 + hh * 0.18, x1 - l * 0.12, y0 + hh * 0.62)
        ouv = 1 - f
        boite(c, *a, coul=mix(TRAIT, GREEN, f), r=16, larg=5)
        m = (a[0] + a[2]) / 2
        for i in range(8):                                  # les pattes de la puce
            yy = a[1] + (a[3] - a[1]) * (i + 0.5) / 8
            for xa, xb in ((a[0] - 14, a[0]), (a[2], a[2] + 14)):
                c.d.line(c._p(xa, yy, xb, yy), fill=mix(TRAIT, GREEN, f), width=3 * c.s)
        ch = p(t, quand(5, "chiffrée"), 0.4)
        lc = l * 0.50
        fige = min(t, quand(5, "enfermée") + 0.5)           # chiffrée : les points sautent, puis se figent, méconnaissables
        carte(c, m, (a[1] + a[3]) / 2, lc, 1 - 0.45 * f, lettres=False, melange=ch, t=fige, coul=mix(GREEN, (90, 130, 114), ch))
        if f:
            cadenas(c, m, (a[1] + a[3]) / 2 - 26 * ouv, l * 0.30, fondu(GREEN, f))
        c.text((m, y0 + hh * 0.69), "zone protégée", c.mono(max(18, int(l * 0.066)), 500), fondu(GREEN, f), anchor="mm")
        g["puce"] = (a[2], (a[1] + a[3]) / 2)

    c.telephone(cx, cy, h, contenu=dedans)
    X0, X1 = cx + h / 4.2 + 74, W - c.m
    m = (X0 + X1) / 2
    if s and d < 1:                                         # rien ne sort : le nuage barré
        q = s * (1 - d)
        yy = Y(0.30)
        for dx, dy, r in ((-62, 14, 44), (-14, -18, 62), (52, 2, 52), (0, 28, 40)):
            c.d.ellipse(c._p(m + dx - r, yy + dy - r, m + dx + r, yy + dy + r), fill=fondu((58, 84, 74), q))
        c.d.rounded_rectangle(c._p(m - 100, yy + 6, m + 100, yy + 62), radius=28 * c.s, fill=fondu((58, 84, 74), q))
        croix(c, m, yy + 8, 62, fondu(RED, q), 14)
        c.text((m, yy + 130), "ne sort pas", c.mono(32, 500), fondu(WHITE, q), anchor="mm")
    if d:
        y0, y1 = Y(0.10), Y(0.10) + 268
        boite(c, X0, y0, X1, y1, fondu(VIOLET_SOFT, d), fond=fondu((20, 16, 34), d))
        c.text((m, y0 + 50), "ta banque", c.mono(30, 500), fondu(VIOLET_SOFT, d), anchor="mm")
        c.text((m, y0 + 132), "La bonne", c.display(46), fondu(WHITE, d), anchor="mm")
        c.text((m, y0 + 194), "personne\u00a0?", c.display(46), fondu(WHITE, d), anchor="mm")
        ym = Y(0.60)
        if o:
            boite(c, X0, ym, X1, ym + 190, fondu(GREEN, o), fond=fondu((8, 52, 38), o))
            c.text((m, ym + 44), "la puce", c.mono(30, 500), fondu(GREEN, o), anchor="mm")
            non = t > quand(5, "ou non") - 0.05
            c.text((m - 74, ym + 122), "oui", c.display(62), fondu(GREEN, o), anchor="mm")
            c.text((m + 74, ym + 122), "non", c.display(62), fondu(RED if non else (60, 80, 72), o), anchor="mm")
            fleche(c, m, ym - 18, m, y1 + 40, fondu(GREEN, o), 7)


def pave(c, x0, y0, x1, y1, t, chiffres="", q=1.0, titre="Entre ton code", n=6, coul=GREEN):
    """L'écran du code : les points, puis le pavé de chiffres."""
    l, h = x1 - x0, y1 - y0
    m = (x0 + x1) / 2
    c.text((m, y0 + h * 0.12), titre, c.mono(max(17, int(l * 0.072)), 500), fondu(WHITE, q), anchor="mm")
    for i in range(n):
        x = m + (i - (n - 1) / 2) * l * 0.115
        r = l * 0.026
        c.d.ellipse(c._p(x - r, y0 + h * 0.215 - r, x + r, y0 + h * 0.215 + r), fill=fondu(coul, q) if i < len(chiffres) else None, outline=fondu(coul if i < len(chiffres) else MUTED, q), width=3 * c.s)
    for i, ch in enumerate("123456789 0"):
        if ch == " ":
            continue
        x, y = m + (i % 3 - 1) * l * 0.28, y0 + h * (0.36 + 0.145 * (i // 3))
        r = l * 0.115
        vif = chiffres[-1:] == ch
        c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=fondu((16, 96, 68) if vif else (14, 40, 31), q), outline=fondu(coul if vif else TRAIT, q), width=3 * c.s)
        c.text((x, y), ch, c.display(max(20, int(l * 0.115))), fondu(WHITE, q), anchor="mm")


def tape(t, debut, code, vitesse=3.2):
    return code[: max(0, min(len(code), int((t - debut) * vitesse)))]


def fiche(c, x0, y, x1, h, q, titre, sous, coul, dessin):
    if q <= 0:
        return
    boite(c, x0, y, x1, y + h, fondu(coul, q), fond=fondu((8, 30, 22), q), larg=4)
    dessin(x0 + 78, y + h / 2, fondu(coul, q))
    c.text((x0 + 150, y + h / 2 - 26), titre, c.display(40), fondu(WHITE, q), anchor="lm")
    c.text((x0 + 150, y + h / 2 + 28), sous, c.mono(26, 500), fondu(coul, q), anchor="lm")


def cle(c, x, y, coul):
    c.d.ellipse(c._p(x - 46, y - 24, x + 2, y + 24), outline=coul, width=11 * c.s)
    c.d.rectangle(c._p(x, y - 6, x + 50, y + 6), fill=coul)
    for dx in (24, 40):
        c.d.rectangle(c._p(x + dx, y, x + dx + 9, y + 24), fill=coul)


def scene_code(c, t):
    h = (F["bas"] - F["haut"]) * 0.92
    cx, cy = c.m + h / 4.2 + 6, F["haut"] + h / 2 + 10
    red = quand(6, "quand tu le redémarres")
    allume = p(t, red + 1.0, 0.4)

    def ecran(x0, y0, x1, y1):
        m, yy = (x0 + x1) / 2, (y0 + y1) / 2
        if t < red + 1.0:                                   # il redémarre
            a = t * 260
            r = (x1 - x0) * 0.16
            c.d.arc(c._p(m - r, yy - r, m + r, yy + r), a, a + 270, fill=GREEN, width=8 * c.s)
            c.text((m, yy + r + 52), "redémarrage", c.mono(max(17, int((x1 - x0) * 0.07)), 500), MUTED, anchor="mm")
        else:
            pave(c, x0, y0, x1, y1, t, tape(t, quand(6, "la vraie clé"), "274906"), allume)

    c.telephone(cx, cy, h, contenu=ecran, ecran=(3, 10, 7) if t < red + 1.0 else (6, 22, 15))
    X0, X1 = cx + h / 4.2 + 44, W - c.m
    hc = 190
    fiche(c, X0, Y(0.17), X1, hc, p(t, quand(6, "la vraie clé")), "ton code", "la vraie clé", GREEN, lambda x, y, q: cle(c, x, y, q))
    fiche(c, X0, Y(0.52), X1, hc, p(t, quand(6, "Ton doigt")), "ton doigt", "le raccourci", AMBRE, lambda x, y, q: empreinte(c, x, y, 92, q))


def scene_bon_code(c, t):
    h = (F["bas"] - F["haut"]) * 0.92
    cx, cy = c.m + h / 4.2 + 6, F["haut"] + h / 2 + 10
    a, b = quand(7, "Pas ta date"), quand(7, "un, deux")
    fin = b + 2.1
    if t < a:
        code, coul = tape(t, DEBUTS[7] + 0.2, "2749"), GREEN
    elif t < quand(7, "Et surtout"):
        code, coul = tape(t, a, "140795", 5), AMBRE
    elif t < fin:
        code, coul = tape(t, b - 0.3, "1234", 2.6), RED
    else:
        code, coul = "274906"[: max(0, min(6, int((t - fin) * 9)))], GREEN
    c.telephone(cx, cy, h, contenu=lambda *e: pave(c, *e, t, code, coul=coul))
    X0, X1 = cx + h / 4.2 + 50, W - c.m
    for i, (q, l1, l2, bon) in enumerate(((p(t, a), "ta date de", "naissance", False), (p(t, b - 0.2), "1 2 3 4", "", False), (p(t, fin), "6 chiffres", "au hasard", True))):
        if not q:
            continue
        coul = GREEN if bon else RED
        y = Y(0.08 + 0.29 * i)
        hc = Y(0.24) - Y(0)
        boite(c, X0, y, X1, y + hc, fondu(coul, q), fond=fondu((8, 44, 32) if bon else (28, 8, 9), q), larg=4)
        (coche if bon else croix)(c, X0 + 62, y + hc / 2, 24, fondu(coul, q), 9)
        if l2:
            for j, l in enumerate((l1, l2)):
                c.text((X0 + 116, y + hc / 2 - 22 + j * 46), l, c.mono(30, 500), fondu(WHITE, q), anchor="lm")
        else:
            c.text((X0 + 116, y + hc / 2), l1, c.display(50), fondu(WHITE, q), anchor="lm")


SCENES = [scene_photo, scene_relief, scene_reperes, scene_nombres, scene_envers, scene_coffre, scene_code, scene_bon_code]


def image(t, sous_titre=False):
    k = max([0] + [i for i, d in enumerate(DEBUTS) if t >= d - PAUSE / 2])
    c = Canvas(W, H, s=1 if sous_titre else 2)
    c.header(70, "LE SAVIEZ-VOUS", f"{k + 1:02d}/{len(VOIX):02d}")
    c.tag((c.m, F["tag"]), "empreinte")
    c.para((c.m, F["titre"]), TITRES[k].replace(" ?", "\u00a0?"), c.display(F["px"]), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    SCENES[k](c, t)
    if sous_titre:
        c.d.rectangle(c._p(0, 1668, W, 1880), fill=(0, 0, 0))
        c.para((c.m, 1688), "voix : " + VOIX[k], c.mono(25), fill=AMBRE, width=W - 2 * c.m, leading=1.35)
        return c.render()
    c.footer(H - 70, right="voix générée par IA" if k == len(VOIX) - 1 else "")
    return c.render()


INSTANTS = [(0, None, 0), (3, "une carte", 0.5), (1, "creux", 0.6), (1, "en tire", 0.6), (2, "s'arrête", 0.6), (2, "unique", 0.4), (3, "son sens", 0.45), (3, "pas gardée", 0.6),
            (4, "ça ne marche", 0.4), (4, "refaire", 0.6), (5, "enfermée", 0.9), (5, "ou non", 0.4), (6, "redémarres", 0.3), (6, "le raccourci", 0.6), (7, "naissance", 0.5), (7, "quatre", 1.8)]

def bande_son(sortie):
    """Ambiance « l'enquête » : un vibraphone, une contrebasse, des balais."""
    import son
    q = quand
    e = [(q(0, "garde une photo"), son.clic_souris(1) * 1.6), (q(0, "Non."), son.buzzer(0.4)), (q(1, "le capteur"), son.balayage(1.4)), (q(1, "Regarde ton"), son.souffle(0.8, 1) * 0.6), (q(1, "en tire"), son.ping(79))]
    e += [(q(2, "une ligne qui"), son.ping(81)), (q(2, "Une autre"), son.ping(84)), (q(2, "c'est ça qui"), son.etincelles(0.9))]
    e += [(q(3, x), son.touche(i) * 1.8) for i, x in enumerate(("sa colonne", "sa ligne", "son sens"))] + [(q(3, "il ne reste") + 0.09 * i, son.tic(i) * 1.4) for i in range(10)] + [(q(3, "n'est pas gardée"), son.papier(3, 0.7) * 0.7)]
    e += [(q(4, "ça ne marche"), son.buzzer(0.45)), (q(4, "Apple"), son.touche(9)), (q(4, "on ne peut pas"), son.blip(55, 0.2))]
    e += [(q(5, "La carte"), son.glitch(0.3, 2)), (q(5, "enfermée"), son.serrure(2) * 1.2), (q(5, "L'appli"), son.ping(84)), (q(5, "répond oui"), son.reussite()), (q(5, "ou non"), son.blip(52, 0.2))]
    e += [(q(6, "quand tu le"), son.extinction(0.9) * 0.8), (q(6, "la vraie clé"), son.clochette(79)), (q(6, "c'est ton code"), son.serrure(4))]
    e += [(q(7, "Donc") , son.ping(79)), (q(7, "Pas ta date"), son.blip(55, 0.15))] + [(q(7, x), son.touche(20 + i) * 1.8) for i, x in enumerate(("un, deux", "deux, trois", "trois, quatre", "quatre."))] + [(DUREE - 1.9, son.reussite())]
    son.ecrire_wav(sortie, son.mixer_voix(DUREE, son.musique_vibraphone(DUREE), e, _voix.charger(WAV, son.TAUX), AVANT))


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
            sortie, wav = OUT / f"empreinte-voix-{nom}.mp4", OUT / f"bande-{nom}.wav"
            if not seul:
                video(image, DUREE, sortie)
            bande_son(wav)
            son.ajouter_son(sortie, wav)
            wav.unlink()
            print(f"{sortie.name} ({DUREE:.0f} s)")
