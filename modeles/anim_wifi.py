"""Vidéo avec voix du 8 janvier 2027 : pourquoi le Wi-Fi rame dans la chambre.

    python modeles/anim_wifi.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « carte de couverture » (nouveau) : la maison vue de dessus, et le signal calculé en chaque point (la distance,
plus ce que chaque mur traversé enlève). Quand la box bouge, la carte se recalcule : ce n'est pas un dégradé posé à la main.
Le calcul est simplifié (pas de reflets), les pertes par mur sont des ordres de grandeur.
Faits : Apple, HT201542 (bois et verre : faible ; eau, brique : moyen ; béton : élevé ; métal : très élevé ; éloigner des
micro-ondes) ; Intel (2,4 GHz : plus de portée et passe mieux les murs ; 5 GHz : plus rapide) ; Arcep (la box dans une
pièce centrale, en hauteur, à 2 m d'un micro-ondes ; répéteur à mi-distance) ; four à micro-ondes : 2,45 GHz, dans la
bande des 2,4 GHz (Wikipédia ; Oscium).
"""

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, RED, WHITE  # noqa: E402
from objets_da import CLAIR, CORPS, CORPS2, NOIR, TRAIT, Repere, barres_wifi, box_wifi, micro_ondes  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Dans le salon, ta vidéo passe toute seule. Dans la chambre, elle tourne en rond. C'est pourtant le même Wi-Fi. Alors, pourquoi ?",
    "Ta box parle avec des ondes radio. Elles partent dans tous les sens, comme la lumière d'une lampe. Et plus tu t'éloignes, plus elles faiblissent.",
    "Voici une maison, vue de dessus. En vert, ça passe bien. En rouge, ça rame. La box est dans un coin du salon… et la chambre, tout au bout.",
    "Il n'y a pas que la distance : chaque mur prend sa part. Le bois, un peu. La brique, plus. Le béton, beaucoup. Et le métal arrête presque tout.",
    "Ta box a souvent deux réseaux. Le cinq gigahertz : très rapide, mais il passe mal les murs. Le deux virgule quatre : plus lent, mais il va plus loin.",
    "Et le micro-ondes ? Il chauffe avec des ondes presque pareilles à celles du deux virgule quatre. Quand il tourne, il peut brouiller ton Wi-Fi.",
    "Alors, sors ta box de son coin. Au centre de la maison, en hauteur, loin du métal et du micro-ondes. Regarde la chambre.",
    "Tu ne peux pas la déplacer ? Mets un répéteur à mi-chemin. Il reçoit le signal, et il le relance.",
]
TITRES = ["Pourquoi ça rame ici ?", "Des ondes, partout", "Ta maison, vue de dessus", "Chaque mur prend sa part",
          "Deux réseaux différents", "Le voisin bruyant", "Mets-la au centre", "Ou ajoute un relais"]
f = Film("2027-01-08-comment-wifi", "wifi", "wifi", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS

# ---------- la maison : 100 × 88 unités, soit 12 m de large ----------
METRE = 12 / 100
MURS = [  # (x0, y0, x1, y1, perte en dB, épaisseur)
    (0, 0, 100, 0, 12, 2.2), (0, 88, 100, 88, 12, 2.2), (0, 0, 0, 88, 12, 2.2), (100, 0, 100, 88, 12, 2.2),
    (0, 38, 22, 38, 7, 1.5), (31, 38, 44, 38, 7, 1.5), (52, 38, 64, 38, 7, 1.5), (73, 38, 100, 38, 7, 1.5),
    (36, 0, 36, 38, 7, 1.5), (56, 0, 56, 38, 9, 1.5), (60, 49, 60, 62, 7, 1.5), (60, 71, 60, 88, 7, 1.5), (60, 49, 100, 49, 7, 1.5),
]
COIN, CENTRE, RELAIS = (6.5, 82), (52, 47), (57, 43.5)
LIT = (83, 17)


@lru_cache(maxsize=4)
def _grille(nx=150, ny=132):
    x = (np.arange(nx) + 0.5) / nx * 100
    y = (np.arange(ny) + 0.5) / ny * 88
    return np.meshgrid(x, y)


@lru_cache(maxsize=256)
def signal(bx, by, base=-36.0):
    """La puissance reçue en chaque point, en dBm : la distance, puis chaque mur croisé."""
    X, Yy = _grille()
    d = np.hypot(X - bx, Yy - by) * METRE
    s = base - 24 * np.log10(np.maximum(d, 0.35))
    for x0, y0, x1, y1, perte, _ in MURS:
        # le segment box→point croise-t-il le mur ? (mur toujours horizontal ou vertical)
        if y0 == y1:
            u = (y0 - by) / np.where(np.abs(Yy - by) < 1e-6, 1e-6, Yy - by)
            v = bx + u * (X - bx)
            dedans = 1 / (1 + np.exp(-np.clip(np.minimum(v - x0, x1 - v) * 1.6, -30, 30)))
        else:
            u = (x0 - bx) / np.where(np.abs(X - bx) < 1e-6, 1e-6, X - bx)
            v = by + u * (Yy - by)
            dedans = 1 / (1 + np.exp(-np.clip(np.minimum(v - y0, y1 - v) * 1.6, -30, 30)))
        s = s - perte * dedans * ((u > 0) & (u < 1))
    return s


def qualite(s):
    """De 0 (ça rame) à 1 (plein débit)."""
    return np.clip((s + 77) / 30, 0, 1)


ECHELLE = np.array([(70, 12, 20), (172, 44, 46), (206, 120, 40), (150, 160, 52), (30, 176, 112), (24, 214, 142)], float)


def plan(c, x, y, larg, t, sources, voile=1.0, q=1.0, carte=1.0):
    """La maison, ses meubles, et la carte du signal pour une ou plusieurs sources [(x, y, base)]."""
    k = larg / 100
    haut = 88 * k
    if carte > 0:
        s = np.max([signal(round(bx, 1), round(by, 1), b) for bx, by, b in sources], axis=0)
        n = qualite(s) * (len(ECHELLE) - 1)
        i = np.clip(n.astype(int), 0, len(ECHELLE) - 2)
        rgb = ECHELLE[i] + (ECHELLE[i + 1] - ECHELLE[i]) * (n - i)[..., None]
        X, Yy = _grille()
        onde = np.min([np.hypot(X - bx, Yy - by) for bx, by, _ in sources], axis=0)
        rgb = rgb * (0.50 + 0.13 * np.sin(onde * 0.75 - t * 6) * np.exp(-onde / 60))[..., None] * carte * q
        im = Image.fromarray(rgb.clip(0, 255).astype("uint8")).resize((round(larg * c.s), round(haut * c.s)), Image.BICUBIC)
        c.img.paste(im, (round(x * c.s), round(y * c.s)))
    r = Repere(c, x, y, k, q)
    M, D = (214, 232, 224), (12, 26, 21)
    def meuble(xa, ya, xb, yb, rr=1.2, fond=(16, 34, 27)):
        r.rect(xa, ya, xb, yb, rr, fond, M, 0.42)
    meuble(3, 58, 7, 76)                                    # le meuble télé et l'écran
    r.rect(6.4, 60, 7.6, 74, 0.4, M)
    meuble(24, 56, 36, 80, 2)                               # le canapé : dossier à droite, trois coussins
    r.rect(32.6, 57, 35.4, 79, 1, (34, 62, 51), M, 0.3)
    for i in range(3):
        r.rect(25, 58 + i * 7, 32, 64 + i * 7, 1, (34, 62, 51), M, 0.3)
    meuble(13, 63, 20, 73, 1)
    meuble(44, 70, 54, 80, 5)                               # la table ronde et ses chaises
    for a, b in ((49, 67), (49, 83), (41, 75), (57, 75)):
        r.rond(a, b, 1.9, fond=(34, 62, 51), trait=M, larg=0.35)
    meuble(74, 8, 97, 27, 1.5)                              # le lit : oreillers, couette
    for yy in (10, 18.5):
        r.rect(89, yy, 95.5, yy + 7, 1.4, (52, 88, 73), M, 0.35)
    r.rect(74, 8, 87, 27, 1.5, (30, 56, 46), M, 0.35)
    meuble(58.5, 3, 63, 22, 0.8)                            # l'armoire
    r.ligne([(60.8, 3.4), (60.8, 21.6)], M, 0.3)
    meuble(4, 6, 20, 20, 1.5)                               # l'autre chambre
    r.rect(4.8, 8, 9, 18, 1.2, (52, 88, 73), M, 0.35)
    r.rect(39, 3, 48, 13, 1, (16, 34, 27), M, 0.42)         # la douche
    for a in range(3):
        for b in range(3):
            r.rond(41.5 + a * 2, 6 + b * 2, 0.4, fond=M)
    r.rond(51.7, 27, 2.3, 3, fond=(16, 34, 27), trait=M, larg=0.42)
    r.rect(49, 31, 54.5, 34, 0.6, (16, 34, 27), M, 0.42)
    meuble(92, 53, 97.5, 85, 0.6)                           # la cuisine : plan de travail, évier, plaques, micro-ondes
    r.rect(93, 66, 96.6, 72, 0.6, D, M, 0.3)
    for yy in (76, 80):
        r.rond(94.8, yy, 1.5, fond=D, trait=M, larg=0.3)
    r.rect(92.6, 54.5, 97, 61, 0.4, (90, 66, 26), AMBRE, 0.4)
    for x0, y0, x1, y1, _, e in MURS:
        r.rect(min(x0, x1) - e / 2, min(y0, y1) - e / 2, max(x0, x1) + e / 2, max(y0, y1) + e / 2, 0.3, (222, 236, 230))
    return lambda a, b: (x + a * k, y + b * k)


def petite_box(c, x, y, k, t, coul=GREEN, relais=False):
    """La box vue de dessus, avec ses ondes."""
    for i in range(3):
        u = ((t * 0.8 + i / 3) % 1)
        rr = (3 + 12 * u) * k
        c.d.ellipse(c._p(x - rr, y - rr, x + rr, y + rr), outline=mix((10, 30, 22), WHITE, 1 - u), width=max(1, round(0.35 * k * c.s)))
    r = Repere(c, x, y, k)
    if relais:
        r.rect(-2.4, -3.2, 2.4, 3.2, 1, NOIR, coul, 0.6)
        r.rond(0, 0, 0.9, fond=coul)
    else:
        for s in (-1, 1):
            r.ligne([(s * 3, -2), (s * 4.2, -6.4)], WHITE, 1.1)
        r.rect(-4.6, -2.6, 4.6, 2.6, 1, NOIR, coul, 0.7)
        for i in range(3):
            r.rond(-2.2 + i * 2.2, 0, 0.55, fond=coul)


def niveau_au_lit(sources):
    X, Yy = _grille()
    s = np.max([signal(round(a, 1), round(b, 1), d) for a, b, d in sources], axis=0)
    return float(qualite(s)[int(LIT[1] / 88 * s.shape[0]), int(LIT[0] / 100 * s.shape[1])])


# ---------- les scènes ----------
def paysage(c, x0, y0, x1, y1, t, lum):
    """La vidéo que tu regardes : un coucher de soleil sur la mer, des vagues, un oiseau."""
    l, h = x1 - x0, y1 - y0
    for i in range(14):                                     # le ciel
        c.d.rectangle(c._p(x0, y0 + h * 0.62 * i / 14, x1, y0 + h * 0.62 * (i + 1) / 14 + 1), fill=fondu(mix((44, 30, 74), (232, 132, 72), i / 13), lum))
    sx, sy, r = x0 + l * 0.62, y0 + h * 0.50, l * 0.13
    c.d.ellipse(c._p(sx - r, sy - r, sx + r, sy + r), fill=fondu((255, 214, 120), lum))
    c.d.rectangle(c._p(x0, y0 + h * 0.60, x1, y1), fill=fondu((18, 74, 88), lum))
    for j in range(6):
        yy = y0 + h * (0.64 + j * 0.06)
        for i in range(5):
            xx = x0 + ((i * 0.23 + j * 0.11 + t * (0.05 + j * 0.012)) % 1.0) * l
            b = min(x1, xx + l * 0.10)
            trait(c, [(xx, yy), (b, yy)], fondu((92, 164, 168) if abs(xx - sx) > l * 0.16 else (250, 196, 120), lum), 3)
    bx, by, e = x0 + (0.12 + (t * 0.06) % 0.8) * l, y0 + h * 0.2, l * 0.05 * (0.6 + 0.4 * math.sin(t * 7))
    trait(c, [(bx - l * 0.05, by - e), (bx, by), (bx + l * 0.05, by - e)], fondu((20, 16, 34), lum), 4)


def scene_deux(c, t):
    h = f.h * f.ou(0.74, 0.80)
    l = h / 2.1
    yb = Y(f.ou(0.06, 0.02)) + h / 2
    for i, (nom, d, bon) in enumerate((("le salon", 0, True), ("la chambre", quand(0, "Dans la chambre"), False))):
        cx = f.X0 + l / 2 + 12 if i == 0 else f.X1 - l / 2 - 12
        q = 1.0

        def ecran(x0, y0, x1, y1, bon=bon):
            w, hh = x1 - x0, y1 - y0
            tt = t if bon else min(t, 0.4) + 0.12 * math.floor(max(0, t - 0.4) / 2.6)
            paysage(c, x0, y0 + hh * 0.20, x1, y0 + hh * 0.62, tt, 1.0 if bon else 0.38)
            barres_wifi(c, x1 - w * 0.12, y0 + hh * 0.075, w * 0.085, 1.0 if bon else 0.2, GREEN if bon else RED)
            yy = y0 + hh * 0.66                              # la barre de lecture
            c.d.rounded_rectangle(c._p(x0 + w * 0.06, yy, x1 - w * 0.06, yy + 8), radius=4 * c.s, fill=(40, 62, 54))
            u = 0.25 + (t * 0.03 if bon else 0.02)
            c.d.rounded_rectangle(c._p(x0 + w * 0.06, yy, x0 + w * (0.06 + 0.88 * u), yy + 8), radius=4 * c.s, fill=GREEN if bon else RED)
            c.d.ellipse(c._p(x0 + w * (0.06 + 0.88 * u) - 9, yy - 5, x0 + w * (0.06 + 0.88 * u) + 9, yy + 13), fill=WHITE)
            for j, ll in enumerate((0.80, 0.56, 0.68)):
                c.d.rounded_rectangle(c._p(x0 + w * 0.06, yy + hh * (0.07 + j * 0.05), x0 + w * (0.06 + ll * 0.88), yy + hh * (0.07 + j * 0.05) + 12), radius=6 * c.s, fill=(24, 58, 46))
            if not bon:                                     # le rond qui tourne
                X, Yy, r = (x0 + x1) / 2, y0 + hh * 0.41, w * 0.13
                a = t * 300
                c.d.arc(c._p(X - r, Yy - r, X + r, Yy + r), 0, 360, fill=(90, 90, 96), width=round(w * 0.028 * c.s))
                c.d.arc(c._p(X - r, Yy - r, X + r, Yy + r), a, a + 80, fill=WHITE, width=round(w * 0.028 * c.s))

        c.telephone(cx, yb, h, contenu=ecran)
        mot(c, cx, yb + h / 2 + f.ou(56, 42), nom, f.ou(38, 32), GREEN if bon else RED)


def scene_ondes(c, t):
    x, y = f.W / 2, Y(0.97)
    larg = f.ou(560, 440)
    src = (x, y - larg * 0.55)
    for i in range(9):                                      # les ondes, de plus en plus pâles
        u = ((t * 0.16 + i / 9) % 1.0)
        r = 60 + u * f.ou(980, 760)
        force = (1 - u) ** 1.7
        if force > 0.02:
            c.d.arc(c._p(src[0] - r, src[1] - r, src[0] + r, src[1] + r), 180, 360, fill=fondu(GREEN, force), width=max(1, round((3 + 9 * force) * c.s)))
    c.d.rectangle(c._p(0, f.F["tag"] - 20, f.W, Y(0) - 40), fill=(0, 0, 0))
    box_wifi(c, x, y, larg, t)
    s = p(t, quand(1, "Et plus tu"))
    if s:                                                   # le même téléphone, de plus en plus loin
        for i, (dx, v, niv, coul) in enumerate(((-0.02, 0.44, 1.0, GREEN), (0.24, 0.24, 0.55, AMBRE), (-0.28, 0.09, 0.2, RED))):
            q = p(t, quand(1, "Et plus tu") + i * 0.7)
            if q:
                X, Yy = f.W / 2 + dx * f.W, Y(v)
                h = f.ou(178, 140)
                c.telephone(X, Yy, h, q=q, contenu=lambda a, b, cc, d: barres_wifi(c, (a + cc) / 2, (b + d) / 2 + 14, h * 0.15, niv, fondu(coul, q)))


def legende(c, y, q=1.0):
    l = 520
    x0 = f.W / 2 - l / 2
    for i in range(60):
        n = i / 59 * (len(ECHELLE) - 1)
        j = min(int(n), len(ECHELLE) - 2)
        c.d.rectangle(c._p(x0 + l * i / 60, y, x0 + l * (i + 1) / 60 + 1, y + 20), fill=fondu(tuple(ECHELLE[j] + (ECHELLE[j + 1] - ECHELLE[j]) * (n - j)), q))
    mot(c, x0 - 20, y + 10, "ça rame", 27, (236, 110, 100), q, "rm")
    mot(c, x0 + l + 20, y + 10, "ça passe", 27, GREEN, q, "lm")


def ma_maison(c, t, sources, carte=1.0):
    larg = f.ou(912, 800)
    x, y = f.W / 2 - larg / 2, Y(0.06 if f.grand else 0.0)
    P = plan(c, x, y, larg, t, sources, carte=carte)
    return P, larg / 100, y + larg * 0.88


def telephone_lit(c, P, k, niveau, t, q=1.0):
    X, Yy = P(*LIT)
    h = 17 * k
    coul = GREEN if niveau > 0.55 else AMBRE if niveau > 0.33 else RED
    boite_ = (X - 8.6 * k, Yy - 10.5 * k, X + 8.6 * k, Yy + 10.5 * k)
    c.d.rounded_rectangle(c._p(*boite_), radius=round(2 * k * c.s), fill=NOIR, outline=fondu(coul, q), width=round(0.6 * k * c.s))
    c.telephone(X, Yy, h, q=q, contenu=lambda a, b, cc, d: barres_wifi(c, (a + cc) / 2, (b + d) / 2 + 2 * k, h * 0.17, niveau, fondu(coul, q)))


def scene_plan(c, t):
    carte = p(t, quand(2, "En vert"), 1.2)
    P, k, bas = ma_maison(c, t, [(*COIN, -36.0)], carte)
    b = p(t, quand(2, "La box est"))
    if b or carte:
        petite_box(c, *P(*COIN), k, t)
    if b:
        mot(c, *P(18, 51.5), "la box", 30, GREEN, b, fond=NOIR)
    z = p(t, quand(2, "et la chambre"))
    if z:
        telephone_lit(c, P, k, niveau_au_lit([(*COIN, -36.0)]), t, z)
        mot(c, *P(78, 33), "la chambre", 30, RED, z, fond=NOIR)
    legende(c, bas + f.ou(92, 70), carte)


def texture(c, genre, x0, y0, x1, y1):
    """Une coupe de mur qui ressemble à sa matière."""
    l, h = x1 - x0, y1 - y0
    rnd = random.Random(genre)
    if genre == "bois":
        c.d.rectangle(c._p(x0, y0, x1, y1), fill=(134, 88, 46))
        for i in range(5):
            a = x0 + l * (i + 0.5) / 5 + rnd.uniform(-3, 3)
            trait(c, [(a + 5 * math.sin(j * 0.6 + i), y0 + h * j / 12) for j in range(13)], (96, 60, 30), 3)
        for a, b in ((0.35, 0.3), (0.62, 0.72)):
            for rr in (13, 7):
                c.d.ellipse(c._p(x0 + l * a - rr, y0 + h * b - rr * 1.6, x0 + l * a + rr, y0 + h * b + rr * 1.6), outline=(88, 54, 26), width=3 * c.s)
    elif genre == "brique":
        c.d.rectangle(c._p(x0, y0, x1, y1), fill=(170, 160, 148))
        n = 5
        hb = h / n
        for i in range(n):
            for a, b in (((0, 0.62), (0.66, 1)) if i % 2 else ((0, 0.34), (0.38, 1))):
                c.d.rectangle(c._p(x0 + l * a, y0 + hb * i + 3, x0 + l * b, y0 + hb * (i + 1) - 3), fill=mix((166, 74, 48), (196, 96, 62), rnd.random()))
    elif genre == "beton":
        c.d.rectangle(c._p(x0, y0, x1, y1), fill=(122, 128, 126))
        for _ in range(70):
            a, b, rr = rnd.uniform(x0 + 5, x1 - 5), rnd.uniform(y0 + 5, y1 - 5), rnd.uniform(2, 6)
            c.d.ellipse(c._p(a - rr, b - rr * 0.8, a + rr, b + rr * 0.8), fill=rnd.choice(((96, 102, 100), (150, 156, 153), (108, 114, 112))))
        for a in (0.3, 0.7):                                # les fers à béton
            c.d.ellipse(c._p(x0 + l * a - 9, y0 + h / 2 - 9, x0 + l * a + 9, y0 + h / 2 + 9), fill=(70, 52, 40), outline=(40, 30, 24), width=2 * c.s)
    else:
        for i in range(24):
            v = 0.5 + 0.5 * math.sin(i * 0.55)
            c.d.rectangle(c._p(x0 + l * i / 24, y0, x0 + l * (i + 1) / 24 + 1, y1), fill=mix((96, 110, 116), (206, 220, 224), v))
        for a in (0.12, 0.88):
            for b in (0.15, 0.85):
                rr = 5
                c.d.ellipse(c._p(x0 + l * a - rr, y0 + h * b - rr, x0 + l * a + rr, y0 + h * b + rr), fill=(70, 82, 88))
    c.d.rectangle(c._p(x0, y0, x1, y1), outline=CLAIR, width=2 * c.s)


def onde(c, x0, x1, y, amp, longueur, t, coul, larg=6, vitesse=7.0, bruit=0.0):
    """Une onde qui avance ; `amp` peut être une fonction de x."""
    n = max(2, int((x1 - x0) / 4))
    rnd = random.Random(int(t * 16))
    pts = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        a = amp(x) if callable(amp) else amp
        pts.append((x, y + a * math.sin(2 * math.pi * x / longueur - t * vitesse) + (rnd.uniform(-1, 1) * bruit if bruit else 0)))
    trait(c, pts, coul, larg)


def scene_murs(c, t):
    rangs = (("bois", "Le bois", "le bois", 0.80), ("brique", "La brique", "la brique", 0.48), ("beton", "Le béton", "le béton", 0.20), ("metal", "Et le métal", "le métal", 0.03))
    hr = f.h / 4
    xa, xb = f.X0 + 250, f.X0 + 250 + f.ou(150, 150)
    for i, (genre, extrait, nom, reste) in enumerate(rangs):
        y = Y(0) + hr * (i + 0.5)
        q = p(t, quand(3, extrait), 0.5)
        y0, y1 = y - hr * 0.40, y + hr * 0.40
        amp = hr * 0.26
        coul = mix(RED, GREEN, min(1, reste * 1.5))
        if q:
            texture(c, genre, xa, y0, xb, y1)
        onde(c, f.X0, xa - 4 if q else entre(f.X0, xa, p(t, DEBUTS[3] + i * 0.15, 0.6)), y, amp, 74, t, GREEN if q or i == 0 else fondu(GREEN, 0.5), 7)
        if q:
            fin = entre(xb, f.X1 - f.ou(196, 196), q)
            onde(c, xb + 4, fin, y, max(1.5, amp * reste), 74, t, coul, max(3, 7 * reste ** 0.5))
            mot(c, f.X1, y - 22, nom, f.ou(34, 31), WHITE, q, "rm")
            for j in range(5):                              # ce qu'il reste
                x = f.X1 - 150 + j * 32
                plein = j < round(reste * 5) or (j == 0 and reste > 0.1)
                c.d.rounded_rectangle(c._p(x, y + 12, x + 24, y + 34), radius=5 * c.s, fill=fondu(coul if plein else (32, 48, 42), q))


def scene_bandes(c, t):
    xa = f.X0 + 470
    xb = xa + 116
    for i, (extrait, nom, l1, l2, long_, reste, coul) in enumerate((("Le cinq", "5 GHz", "très rapide", "passe mal les murs", 34, 0.22, (120, 200, 255)),
                                                                     ("Le deux", "2,4 GHz", "plus lent", "va plus loin", 71, 0.62, GREEN))):
        q = p(t, quand(4, extrait), 0.5)
        if not q:
            continue
        y0 = Y(0.02 + 0.50 * i)
        hh = f.h * 0.46
        y = y0 + hh * 0.62
        mot(c, f.X0, y0 + hh * 0.10, nom, f.ou(70, 58), coul, q, "lm", display=True)
        mot(c, f.X1, y0 + hh * 0.05, l1, f.ou(33, 29), WHITE, q, "rm")
        v = p(t, quand(4, "mais il passe mal" if i == 0 else "mais il va plus"), 0.5)
        mot(c, f.X1, y0 + hh * 0.17, l2, f.ou(33, 29), RED if i == 0 else GREEN, v, "rm")
        amp = hh * 0.17
        onde(c, f.X0, entre(f.X0 + 10, xa - 4, q), y, amp, long_, t, fondu(coul, q), 6, 9)
        if q > 0.9:
            texture(c, "brique", xa, y - hh * 0.30, xb, y + hh * 0.30)
            u = p(t, quand(4, extrait) + 0.5, 0.7)
            portee = 0.55 if i == 0 else 0.97               # il s'épuise plus tôt, ou plus tard
            fin = entre(xb + 5, xb + (f.X1 - xb) * portee, u)
            onde(c, xb + 4, fin, y, lambda x: amp * reste * max(0.0, 1 - (x - xb) / ((f.X1 - xb) * portee) * (0.98 if i == 0 else 0.45)), long_, t, coul, 5, 9)
        n = 9 if i == 0 else 4                              # le débit : plus ou moins de paquets sur la même durée
        for j in range(n):
            x = f.X0 + ((j / n + t * 0.45) % 1.0) * (xa - f.X0 - 40)
            c.d.rounded_rectangle(c._p(x, y + hh * 0.27, x + 26, y + hh * 0.27 + 20), radius=4 * c.s, fill=fondu(coul, q * 0.9))


def scene_four(c, t):
    m = p(t, quand(5, "Il chauffe"), 0.6)
    b = p(t, quand(5, "il peut brouiller"), 0.6)
    y = Y(0.30)
    lm = f.ou(560, 470)
    xm = f.W / 2
    yb = Y(0.98)
    ht = lm * 0.59
    # le Wi-Fi qui passe, en haut
    box_wifi(c, f.X0 + 105, y + 70, 210, t)
    hp = f.ou(290, 230)
    niv = entre(1.0, 0.32, b)
    coul = mix(GREEN, RED, b)
    c.telephone(f.X1 - 74, y, hp, contenu=lambda x0, y0, x1, y1: barres_wifi(c, (x0 + x1) / 2, (y0 + y1) / 2 + 16, hp * 0.16, niv, coul))
    xa, xz = f.X0 + 226, f.X1 - 74 - hp / 4.2 - 20
    onde(c, xa, xz, y, f.ou(58, 46), 71, t, mix(GREEN, (190, 170, 90), b), 7, 9, bruit=34 * b)
    if m:                                                   # les ondes du four, presque la même longueur
        for i in range(5):
            u = ((t * 0.5 + i / 5) % 1.0)
            r = 60 + u * f.ou(480, 360)
            c.d.arc(c._p(xm - r, yb - ht * 0.6 - r, xm + r, yb - ht * 0.6 + r), 205, 335, fill=fondu(AMBRE, m * (1 - u) ** 1.2), width=round((3 + 7 * (1 - u)) * c.s))
    micro_ondes(c, xm, yb, lm, t, m)
    mot(c, f.X0, y - f.ou(200, 150), "Wi-Fi 2,4 GHz", f.ou(32, 28), GREEN, 1.0, "lm")
    mot(c, xm + lm / 2 + 14, yb - ht * 0.5, "2,45", f.ou(38, 32), AMBRE, m, "lm")
    mot(c, xm + lm / 2 + 14, yb - ht * 0.5 + 44, "GHz", f.ou(32, 28), AMBRE, m, "lm")


def scene_centre(c, t):
    u = p(t, quand(6, "Au centre"), 2.0)
    # elle suit le couloir : d'abord sortir du coin, puis monter au centre
    a = min(1, u * 2)
    b = max(0, u * 2 - 1)
    pos = (entre(entre(COIN[0], 40, a), CENTRE[0], b), entre(entre(COIN[1], 52, a), CENTRE[1], b))
    src = [(*pos, -36.0)]
    P, k, bas = ma_maison(c, t, src)
    petite_box(c, *P(*pos), k, t)
    telephone_lit(c, P, k, niveau_au_lit(src), t)
    z = p(t, quand(6, "loin du métal"))
    if z:
        X, Yy = P(94.8, 57.8)
        croix(c, X, Yy, 3.2 * k, fondu(RED, z), 0.9 * k)
    v = p(t, quand(6, "Regarde"))
    if v:
        X, Yy = P(*LIT)
        rr = (15 + 1.2 * math.sin(t * 5)) * k
        c.d.ellipse(c._p(X - rr, Yy - rr, X + rr, Yy + rr), outline=fondu(WHITE, v), width=round(0.6 * k * c.s))
    legende(c, bas + f.ou(92, 70))


def scene_relais(c, t):
    r = p(t, quand(7, "Mets un répéteur"), 0.6)
    s = p(t, quand(7, "et il le relance"), 0.9)
    src = [(*COIN, -36.0)] + ([(*RELAIS, entre(-80, -37, s))] if s else [])
    P, k, bas = ma_maison(c, t, src)
    petite_box(c, *P(*COIN), k, t)
    e = p(t, quand(7, "Il reçoit"), 0.6)
    if e:
        (xa, ya), (xb, yb) = P(*COIN), P(*RELAIS)
        for i in range(8):
            u = (i / 8 + t * 0.5) % 1
            if u < e:
                X, Yy = entre(xa, xb, u), entre(ya, yb, u)
                c.d.ellipse(c._p(X - 6, Yy - 6, X + 6, Yy + 6), fill=WHITE)
    if r:
        X, Yy = P(*RELAIS)
        if s:
            petite_box(c, X, Yy, k * 0.9, t + 0.4, AMBRE, relais=True)
        else:
            petite_box(c, X, Yy, k * 0.9 * r, 0, AMBRE, relais=True)
        mot(c, *P(42, 52.5), "le répéteur", 29, AMBRE, r, fond=NOIR)
    telephone_lit(c, P, k, niveau_au_lit(src), t)
    legende(c, bas + f.ou(92, 70))


f.scenes = [scene_deux, scene_ondes, scene_plan, scene_murs, scene_bandes, scene_four, scene_centre, scene_relais]
f.instants = [(0, None, 0), (0, "en rond", 0.6), (1, "lampe", 0.3), (1, "faiblissent", 0.8), (2, "vue de", 0.2), (2, "tout au bout", 0.6), (3, "brique", 0.6), (3, "presque", 0.7),
              (4, "gigahertz", 0.8), (4, "plus loin", 0.6), (5, "pareilles", 0.4), (5, "brouiller", 0.8), (6, "de son coin", 0.1), (6, "la chambre", 0.5), (7, "à mi-chemin", 0.2), (7, "relance", 1.2)]

def bande_son(son):
    """Ambiance « ondes » : des notes qui s'éloignent en se répétant."""
    q = quand
    e = [(q(0, "ta vidéo"), son.ping(84)), (q(0, "elle tourne") + 0.1, son.parasites(0.9)), (q(0, "pourquoi"), son.blip(64, 0.14))]
    e += [(q(1, "Elles partent") + 0.45 * i, son.ping(79, 0.9) * 0.8 ** i) for i in range(5)] + [(q(1, "Et plus tu") + 0.7 * i, son.ping(76 - 2 * i, 0.6) * 0.75 ** i) for i in range(4)]
    e += [(q(2, "vue de dessus"), son.papier(2, 0.6) * 0.6), (q(2, "En vert"), son.blip(76)), (q(2, "En rouge"), son.blip(60, 0.14)), (q(2, "La box est"), son.ping(84)), (q(2, "et la chambre"), son.blip(55, 0.2))]
    e += [(q(3, x), son.lame(son.note(n), 0.5, 9) * g) for x, n, g in (("Le bois", 62, 0.7), ("La brique", 55, 0.8), ("Le béton", 48, 1.0))] + [(q(3, "Et le métal"), son.metal_coince())]
    e += [(q(4, "Le cinq"), son.balayage(0.5, 900, 2600)), (q(4, "Le deux"), son.balayage(0.8, 700, 300)), (q(4, "mais il passe mal"), son.blip(57, 0.15))]
    e += [(q(5, "Il chauffe"), son.bourdon(max(1.5, DEBUTS[6] - q(5, "Il chauffe") - 0.5))), (q(5, "il peut brouiller"), son.parasites(1.2, 3)), (DEBUTS[6] - 0.55, son.ping(93, 0.6))]
    e += [(q(6, "Au centre"), son.souffle(1.6, 3) * 0.7), (q(6, "Regarde"), son.reussite())]
    e += [(q(7, "Mets un répéteur"), son.touche(3) * 2), (q(7, "Il reçoit"), son.ping(79)), (q(7, "et il le relance"), son.ping(86, 0.8)), (f.DUREE - 1.9, son.reussite())]
    return son.musique_ondes(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
