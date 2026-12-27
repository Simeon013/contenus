"""Vidéo avec voix du 18 janvier 2027 : pourquoi une photo perd en netteté sur WhatsApp.

    python modeles/anim_photo_whatsapp.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « la loupe » (nouveau) : une vraie photo, du début à la fin ; on plonge dedans jusqu'aux pixels. Rien n'est imité : les
pixels, les carrés, les motifs et les défauts sont ceux d'une vraie compression JPEG de cette photo.
Photo : NASA, KSC-20190925-PH-GEB01_0010 (domaine public), 6720 × 4480, 5,6 Mo.
Faits : aide WhatsApp 759301289012856 (qualité standard ou HD, bouton HD à l'envoi, réglage « Qualité d'envoi des médias ») ;
MacRumors, 4/12/2023 (envoyer comme document garde le fichier d'origine ; standard et HD compressent tous les deux) ; Wikipédia,
« JPEG » (carrés de 8 × 8, transformée en cosinus, les détails fins arrondis à zéro, perte irréversible, qui s'ajoute à chaque
nouvel enregistrement). Les chiffres affichés (30 millions de points, 5,6 Mo) sont ceux de la photo.
"""

import io
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, RED, WHITE  # noqa: E402
from objets_da import CLAIR, CORPS, NOIR, TRAIT  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Tu envoies une belle photo sur WhatsApp. De l'autre côté, elle arrive moins nette. Où sont passés les détails ?",
    "Zoome très fort dans une photo. Elle est faite de petits points de couleur : les pixels. Celle-ci en a trente millions. C'est beau… mais c'est lourd.",
    "Alors, avant l'envoi, WhatsApp l'allège. D'abord, il garde moins de points : plusieurs voisins deviennent un seul.",
    "Ensuite, l'image est découpée en petits carrés, de huit points sur huit. Et chaque carré est travaillé à part.",
    "Un carré, c'est un mélange de motifs : des plus simples aux plus fins. On garde les simples, et on jette une grande partie des fins. Ton œil ne voit presque rien.",
    "Mais si on en jette trop, les carrés apparaissent. Et ce qui est jeté ne revient jamais. À chaque nouvel enregistrement, la photo peut perdre encore un peu.",
    "Alors, avant d'envoyer, touche HD : tu gardes plus de détails. Et pour envoyer la photo intacte, envoie-la comme document.",
]
TITRES = ["Où sont les détails ?", "Des millions de points", "1. Moins de points", "2. Des petits carrés", "3. On jette le plus fin", "Trop, et ça se voit", "Envoie-la en HD"]
f = Film("2027-01-18-comment-photo-whatsapp", "photo-whatsapp", "photo", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
PHOTO = Path(__file__).resolve().parent / "photos" / "aigrette-nasa-2019.jpg"
OEIL = (0.5790, 0.3850)                                     # le centre de l'œil, en part de la photo


# ---------- la photo, et ce que la compression lui fait ----------
@lru_cache(maxsize=1)
def photo():
    return Image.open(PHOTO).convert("RGB")


@lru_cache(maxsize=40)
def reduite(largeur, qualite=None, fois=1):
    """La photo réduite à `largeur` points, puis vraiment compressée en JPEG (`fois` : enregistrée plusieurs fois)."""
    im = photo().resize((largeur, round(largeur * 2 / 3)), Image.LANCZOS)
    for _ in range(fois if qualite else 0):
        b = io.BytesIO()
        im.save(b, "JPEG", quality=qualite, subsampling=2)
        im = Image.open(io.BytesIO(b.getvalue())).convert("RGB")
    return im


def coller(c, im, x0, y0, x1, y1, r=18, q=1.0, bord=None, larg=4, rond=False):
    """Une image dans un cadre arrondi (ou rond)."""
    if q <= 0:
        return
    b = tuple(round(v) for v in c._p(x0, y0, x1, y1))
    im = im.resize((b[2] - b[0], b[3] - b[1]), Image.LANCZOS) if im.size != (b[2] - b[0], b[3] - b[1]) else im
    m = Image.new("L", im.size)
    d = ImageDraw.Draw(m)
    (d.ellipse if rond else lambda z, **k: d.rounded_rectangle(z, radius=round(r * c.s), **k))((0, 0, im.width - 1, im.height - 1), fill=round(255 * q))
    c.img.paste(im, b[:2], m)
    if bord:
        (c.d.ellipse if rond else lambda z, **k: c.d.rounded_rectangle(z, radius=round(r * c.s), **k))(c._p(x0, y0, x1, y1), outline=fondu(bord, q), width=round(larg * c.s))


def vue(im, cx, cy, l, h, taille, net=False):
    """La partie de `im` centrée en (cx, cy) (parts de l'image), large de `l` et haute de `h` points, agrandie à `taille`."""
    x, y = cx * im.width - l / 2, cy * im.height - h / 2
    x, y = min(max(0, x), im.width - l), min(max(0, y), im.height - h)
    return im.transform(taille, Image.EXTENT, (x, y, x + l, y + h), Image.NEAREST if net else Image.BICUBIC), x, y


@lru_cache(maxsize=1)
def cosinus():
    a = np.array([[math.sqrt((1 if u == 0 else 2) / 8) * math.cos((2 * x + 1) * u * math.pi / 16) for x in range(8)] for u in range(8)])
    return a


@lru_cache(maxsize=1)
def carre():
    """Un vrai carré de 8 × 8 de la photo réduite (le bord de l'œil), et le poids de ses 64 motifs."""
    im = reduite(1000).convert("YCbCr")
    x, y = CARRE
    coul = np.asarray(im.crop((x, y, x + 8, y + 8)), float)
    A = cosinus()
    return coul, A @ (coul[..., 0] - 128) @ A.T


CARRE = (560, 240)                                          # au bord de l'œil : du jaune, du brun, et des détails fins
ZIGZAG = sorted(((u, v) for u in range(8) for v in range(8)), key=lambda a: (a[0] + a[1], a[0] if (a[0] + a[1]) % 2 else a[1]))


def refait(n):
    """Le même carré, reconstruit avec les `n` premiers motifs seulement."""
    coul, k = carre()
    m = np.zeros((8, 8))
    for u, v in ZIGZAG[:n]:
        m[u, v] = 1
    A = cosinus()
    s = coul.copy()
    s[..., 0] = A.T @ (k * m) @ A + 128
    for j in (1, 2):                                        # les couleurs : seulement les grandes lignes
        kc = A @ (coul[..., j] - 128) @ A.T
        s[..., j] = A.T @ (kc * m * (np.add.outer(range(8), range(8)) < 5)) @ A + 128
    return Image.fromarray(np.clip(s, 0, 255).astype("uint8"), "YCbCr").convert("RGB")


@lru_cache(maxsize=64)
def motif(u, v):
    A = cosinus()
    g = np.outer(A[u], A[v])
    g = 0.5 + 0.5 * g / np.abs(g).max()
    return Image.fromarray((np.stack([g * 236 + 8, g * 244 + 10, g * 238 + 9], -1)).astype("uint8"))


# ---------- les scènes ----------
def discussion_photo(c, x0, y0, x1, y1, nom, im, droite, q=1.0, prete=True):
    w = x1 - x0
    c.d.rectangle(c._p(x0, y0 - w * 0.04, x1, y0 + w * 0.17), fill=(12, 40, 30))
    r = w * 0.055
    c.d.ellipse(c._p(x0 + w * 0.09 - r, y0 + w * 0.075 - r, x0 + w * 0.09 + r, y0 + w * 0.075 + r), fill=(70, 120, 100))
    mot(c, x0 + w * 0.19, y0 + w * 0.075, nom, w * 0.085, WHITE, 1, "lm")
    if prete:
        lb = w * 0.86
        xa = x1 - lb - w * 0.04 if droite else x0 + w * 0.04
        ya = y0 + (y1 - y0) * 0.36
        ha = lb * 0.80
        boite(c, xa, ya, xa + lb, ya + ha + w * 0.08, fondu((22, 92, 66) if droite else (44, 60, 54), q), fondu((16, 70, 51) if droite else (30, 42, 37), q), w * 0.05, 2)
        i, *_ = vue(im, 0.56, 0.42, im.width * 0.62, im.width * 0.62 * ha / (lb - w * 0.04), (round((lb - w * 0.04) * c.s), round(ha * c.s)))
        coller(c, i, xa + w * 0.02, ya + w * 0.02, xa + lb - w * 0.02, ya + w * 0.02 + ha, w * 0.04, q)
        return xa, ya, lb, ha


NETTE, ABIMEE = 1600, (420, 22)                             # une réduction volontairement forte, pour que la perte se voie en petit


def scene_perdue(c, t):
    h = f.ou(690, 520)
    l = h / 2.1
    y = Y(0) + h / 2
    xg, xd = f.X0 + l / 2 + f.ou(24, 60), f.X1 - l / 2 - f.ou(24, 60)
    arr = p(t, quand(0, "De l'autre côté"), 0.4)
    c.telephone(xg, y, h, contenu=lambda *e: discussion_photo(c, *e, "Awa", reduite(NETTE), True))
    c.telephone(xd, y, h, contenu=lambda *e: discussion_photo(c, *e, "Toi", reduite(*ABIMEE), False, arr, arr > 0))
    q = p(t, quand(0, "elle arrive moins"), 0.5)
    if q:                                                   # deux loupes sur le même œil
        R = f.ou(188, 142)
        for x, im, coul in ((xg, reduite(NETTE), GREEN), (xd, reduite(*ABIMEE), RED)):
            cy = Y(1) - R
            for s in (-1, 1):
                trait(c, [(x + s * l * 0.10, y + h * 0.03), (x + s * R * 0.72, cy - R * 0.70)], fondu(coul, q * 0.6), 3)
            i, *_ = vue(im, *OEIL, im.width * 0.115, im.width * 0.115, (round(2 * R * c.s), round(2 * R * c.s)), net=im.width < 900)
            coller(c, i, x - R, cy - R, x + R, cy + R, q=q, bord=coul, larg=7, rond=True)
    z = p(t, quand(0, "Où sont"), 0.3)
    if z:
        mot(c, f.W / 2, Y(1) - f.ou(188, 142), "?", f.ou(150, 120), AMBRE, z, display=True)


def scene_pixels(c, t):
    """Une plongée continue, jusqu'à voir les points."""
    a, b = DEBUTS[1] - 0.1, quand(1, "les pixels") - 0.1
    u = min(1.0, max(0.0, (t - a - 0.3) / (b - a - 0.3)))
    u = u * u * (3 - 2 * u)
    im = photo()
    l = im.width * (26 / im.width) ** u                     # de toute la photo à 26 points de large
    W, H = f.X1 - f.X0, f.ou(860, 640)
    large = max(l, 1)
    haut = large * H / W
    if haut > im.height:
        haut, large = im.height, im.height * W / H
    cx, cy = entre(0.56, OEIL[0] - 0.0112, min(1, u * 1.6)), entre(0.5, OEIL[1] - 0.001, min(1, u * 1.6))
    i, x, y = vue(im, cx, cy, large, haut, (round(W * c.s), round(H * c.s)), net=large < 260)
    y0 = Y(0)
    coller(c, i, f.X0, y0, f.X1, y0 + H, 22, bord=CLAIR)
    q = p(t, b + 0.05, 0.4)
    if q and large < 60:                                    # le quadrillage : un point = un carré
        k = W / large
        x1 = (math.ceil(x) - x) * k
        while x1 < W:
            trait(c, [(f.X0 + x1, y0 + 4), (f.X0 + x1, y0 + H - 4)], mix((60, 60, 60), (12, 12, 12), q), 2)
            x1 += k
        y1 = (math.ceil(y) - y) * k
        while y1 < H:
            trait(c, [(f.X0 + 4, y0 + y1), (f.X1 - 4, y0 + y1)], mix((60, 60, 60), (12, 12, 12), q), 2)
            y1 += k
        n = math.ceil(x) + int(large * 0.30), math.ceil(y) + int(haut * 0.34)
        xa, ya = f.X0 + (n[0] - x) * k, y0 + (n[1] - y) * k
        boite(c, xa, ya, xa + k, ya + k, fondu(GREEN, q), tuple(im.getpixel(n)), 2, 6)
        mot(c, xa + k / 2, ya - 34, "1 pixel", f.ou(38, 33), WHITE, q, fond=NOIR)
    e = p(t, quand(1, "Celle-ci"), 0.4)
    yy = y0 + H + f.ou(84, 62)
    mot(c, f.X0, yy, "30 000 000", f.ou(88, 70), GREEN, e, "lm", display=True)
    mot(c, f.X0, yy + f.ou(74, 56), "de points dans cette photo", f.ou(32, 28), MUTED, e, "lm")
    g = p(t, quand(1, "mais c'est lourd"), 0.4)
    mot(c, f.X1, yy, "5,6 Mo", f.ou(88, 70), AMBRE, g, "rm", display=True)


def scene_moins(c, t):
    """Quatre points voisins deviennent un seul, sur de vrais pixels."""
    n = 24
    W = f.ou(770, 560)
    x0, y0 = f.W / 2 - W / 2, Y(0)
    k = W / n
    base = reduite(1000)
    X, Yy = int(OEIL[0] * base.width) - n // 2, int(OEIL[1] * base.height) - n // 2
    pix = np.asarray(base.crop((X, Yy, X + n, Yy + n)), float)
    d = quand(2, "plusieurs voisins")
    moy = pix.reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3))
    for i in range(n // 2):
        for j in range(n // 2):
            q = p(t, d - 0.1 + (i + j) * 0.038, 0.35)
            g = k * 0.06
            for a in range(2):
                for b in range(2):
                    coul = mix(tuple(pix[i * 2 + a, j * 2 + b]), tuple(moy[i, j]), q)
                    xa, ya = x0 + (j * 2 + b) * k, y0 + (i * 2 + a) * k
                    gd, gb = (g, g) if q < 1 else (g if b else -1, g if a else -1)
                    c.d.rectangle(c._p(xa + (g if not b else g * (1 - q)), ya + (g if not a else g * (1 - q)), xa + k - (g if b else g * (1 - q)), ya + k - (g if a else g * (1 - q))), fill=coul)
    m = 7                                                   # un groupe suivi de près
    q = p(t, d - 0.5, 0.4)
    boite_x, boite_y = x0 + (m * 2) * k, y0 + 4 * k
    c.d.rounded_rectangle(c._p(boite_x - 3, boite_y - 3, boite_x + 2 * k + 3, boite_y + 2 * k + 3), radius=8 * c.s, outline=GREEN, width=round(7 * q * c.s) or 1) if q > 0.1 else None
    yy = y0 + W + f.ou(120, 96)
    fait = p(t, d + 0.3, 0.6)
    s = f.ou(66, 52)
    X0 = f.W / 2 - s * 3.6
    for a in range(2):                                      # le schéma : quatre points, puis un
        for b in range(2):
            coul = tuple(int(v) for v in pix[4 + a, m * 2 + b])
            c.d.rectangle(c._p(X0 + b * (s + 5), yy - s - 2 + a * (s + 5), X0 + b * (s + 5) + s, yy - 2 + a * (s + 5)), fill=fondu(coul, q))
    fleche(c, X0 + s * 2.6, yy + 2, X0 + s * 4.3, yy + 2, fondu(WHITE, fait), 8, 24)
    c.d.rectangle(c._p(X0 + s * 5.0, yy - s, X0 + s * 7.0 + 5, yy + s + 5), fill=fondu(tuple(int(v) for v in moy[2, m]), fait))


def scene_carres(c, t):
    """La photo se découpe ; un carré sort, et grandit."""
    im = reduite(1000)
    W, H = f.X1 - f.X0, f.ou(608, 450)
    y0 = Y(0)
    n = 128                                                 # la partie montrée : 128 points de large, 16 carrés
    h = n * H / W
    X = (int(OEIL[0] * im.width) - 60) // 8 * 8
    Yy = (int(OEIL[1] * im.height) - 44) // 8 * 8
    z = p(t, DEBUTS[3] - 0.2, 0.9)
    i = im.transform((round(W * c.s), round(H * c.s)), Image.EXTENT, (X, Yy, X + n, Yy + h), Image.NEAREST)
    coller(c, i, f.X0, y0, f.X1, y0 + H, 4)
    k = W / n
    g = p(t, quand(3, "est découpée"), 0.9)
    for a in range(1, 16):
        q = min(1, max(0, g * 2 - a / 16))
        if q:
            trait(c, [(f.X0 + a * 8 * k, y0), (f.X0 + a * 8 * k, y0 + H * q)], GREEN, 3)
    for a in range(1, int(h / 8) + 1):
        q = min(1, max(0, g * 2 - a / 11))
        if q:
            trait(c, [(f.X0, y0 + a * 8 * k), (f.X0 + W * q, y0 + a * 8 * k)], GREEN, 3)
    u = p(t, quand(3, "de huit points"), 0.8)
    if u:
        bx, by = (CARRE[0] - X) / 8, (CARRE[1] - Yy) / 8
        T = f.ou(392, 300)
        xa, ya = entre(f.X0 + bx * 8 * k, f.W / 2 - T / 2, u), entre(y0 + by * 8 * k, Y(1) - T - f.ou(20, 6), u)
        s = entre(8 * k, T, u)
        b = im.crop((X + bx * 8, Yy + by * 8, X + bx * 8 + 8, Yy + by * 8 + 8))
        c.d.rectangle(c._p(f.X0 + bx * 8 * k, y0 + by * 8 * k, f.X0 + (bx + 1) * 8 * k, y0 + (by + 1) * 8 * k), outline=AMBRE, width=6 * c.s)
        coller(c, b.resize((round(s * c.s), round(s * c.s)), Image.NEAREST), xa, ya, xa + s, ya + s, 4, bord=AMBRE, larg=6)
        e = p(t, quand(3, "de huit points") + 0.8, 0.3)
        if e:
            for a in range(1, 8):
                trait(c, [(xa + a * s / 8, ya + 4), (xa + a * s / 8, ya + s - 4)], mix((90, 80, 50), (20, 20, 20), e), 2)
                trait(c, [(xa + 4, ya + a * s / 8), (xa + s - 4, ya + a * s / 8)], mix((90, 80, 50), (20, 20, 20), e), 2)
            mot(c, f.W / 2, ya - f.ou(38, 30), "8", f.ou(52, 44), AMBRE, e, display=True, fond=NOIR)
            mot(c, xa - f.ou(44, 38), ya + s / 2, "8", f.ou(52, 44), AMBRE, e, display=True)


def scene_motifs(c, t):
    """Les 64 motifs de la compression JPEG : on jette les plus fins, et le carré reste reconnaissable."""
    garde = 64
    j0 = quand(4, "et on jette")
    if t > j0:
        garde = 64 - round(min(1.0, (t - j0) / 2.2) * 51)
    W = f.ou(610, 470)
    x0, y0 = f.W / 2 - W / 2, Y(0) + f.ou(10, 2)
    s = W / 8
    simple = p(t, quand(4, "des plus simples"), 0.4)
    rang = {a: n for n, a in enumerate(ZIGZAG)}
    q0 = p(t, DEBUTS[4] + 0.1, 0.6)
    for u in range(8):
        for v in range(8):
            n = rang[(u, v)]
            q = min(1, max(0, q0 * 2 - n / 64))
            if q <= 0:
                continue
            jete = n >= garde
            i = motif(u, v).resize((round((s - 8) * c.s),) * 2, Image.NEAREST)
            xa, ya = x0 + v * s + 4, y0 + u * s + 4
            coller(c, i, xa, ya, xa + s - 8, ya + s - 8, 5, q * (0.13 if jete else 1.0), bord=GREEN if not jete and t > j0 else TRAIT, larg=3)
    mot(c, x0 - 14, y0 + s * 0.5, "simples", f.ou(29, 25), GREEN, simple, "rm")
    mot(c, x0 + W + 14, y0 + W - s * 0.5, "fins", f.ou(29, 25), AMBRE, p(t, quand(4, "aux plus fins"), 0.4), "lm")
    T = f.ou(300, 226)
    ya = Y(1) - T - f.ou(56, 40)
    e = p(t, quand(4, "On garde"), 0.4)
    coul, _ = carre()
    av = Image.fromarray(coul.astype("uint8"), "YCbCr").convert("RGB")
    for x, im, nom in ((f.W / 2 - T - f.ou(60, 50), av, "avant"), (f.W / 2 + f.ou(60, 50), refait(garde), f"avec {garde} motifs sur 64")):
        coller(c, im.resize((round(T * c.s),) * 2, Image.NEAREST), x, ya, x + T, ya + T, 4, e, bord=CLAIR)
        mot(c, x + T / 2, ya + T + f.ou(36, 28), nom, f.ou(29, 25), WHITE, e)
    if e:
        fleche(c, f.W / 2 - f.ou(44, 36), ya + T / 2, f.W / 2 + f.ou(24, 20), ya + T / 2, fondu(WHITE, e), 8, 24)


def scene_trop(c, t):
    """Le curseur descend : la même photo, vraiment compressée de plus en plus fort."""
    a = quand(5, "Mais si on en jette") + 0.3
    u = min(1.0, max(0.0, (t - a) / 2.6))
    crans = [90, 70, 50, 35, 24, 16, 10, 6]
    q = crans[min(7, int(u * 8))]
    r = quand(5, "À chaque nouvel")
    W, H = f.X1 - f.X0, f.ou(720, 590)
    y0 = Y(0)
    im = reduite(900, q)
    zoom = entre(0.62, 0.30, p(t, a + 0.4, 2.6))
    i, *_ = vue(im, OEIL[0] - 0.02, OEIL[1] + 0.02, im.width * zoom, im.width * zoom * H / W, (round(W * c.s), round(H * c.s)), net=True)
    coller(c, i, f.X0, y0, f.X1, y0 + H, 22, bord=CLAIR)
    yb = y0 + H + f.ou(116, 88)
    xa, xb = f.X0 + 20, f.X1 - 20
    trait(c, [(xa, yb), (xb, yb)], (44, 66, 58), 12)
    x = entre(xa + 40, xb - 10, u)
    trait(c, [(xa, yb), (x, yb)], mix(GREEN, RED, u), 12)
    c.d.ellipse(c._p(x - 26, yb - 26, x + 26, yb + 26), fill=WHITE)
    mot(c, xa, yb - f.ou(58, 46), "détails jetés", f.ou(32, 28), MUTED, 1, "lm")
    mot(c, xb, yb - f.ou(58, 46), "peu" if u < 0.35 else "beaucoup" if u < 0.8 else "trop", f.ou(38, 33), mix(GREEN, RED, u), 1, "rm")
    z = p(t, r, 0.4)
    if z:                                                   # la copie de la copie : la même zone, de plus en plus abîmée
        T = f.ou(200, 0)
        if T:
            for k, (l, ql) in enumerate(((900, 60), (760, 34), (560, 22), (420, 12))):
                qz = p(t, r + k * 0.55, 0.35)
                im2 = reduite(l, ql)
                x = f.X0 + k * (W - T) / 3
                i, *_ = vue(im2, *OEIL, im2.width * 0.12, im2.width * 0.12, (round(T * c.s),) * 2, net=True)
                coller(c, i, x, Y(1) - T + 28, x + T, Y(1) + 28, 14, qz, bord=mix(GREEN, RED, k / 3))


def scene_hd(c, t):
    """L'écran d'envoi : le bouton HD, puis l'envoi comme document."""
    h = f.ou(1010, 800)
    l = h / 2.1
    y = Y(0) + h / 2
    x = f.X0 + l / 2 + 12
    hd, doc = quand(6, "touche HD"), quand(6, "envoie-la comme")
    on = t > hd + 0.35
    im = reduite(1600) if on else reduite(560, 30)
    menu = p(t, quand(6, "Et pour envoyer"), 0.4)

    def ecran(x0, y0, x1, y1):
        w, hh = x1 - x0, y1 - y0
        if True:
            i, *_ = vue(im, OEIL[0] - 0.04, 0.45, im.height * 0.72 * w / (hh * 0.62), im.height * 0.72, (round(w * c.s), round(hh * 0.62 * c.s)), net=not on)
            coller(c, i, x0, y0 + hh * 0.16, x1, y0 + hh * 0.78, 2)
            croix(c, x0 + w * 0.10, y0 + hh * 0.065, w * 0.03, WHITE, 5)
            xb, yb, r = x1 - w * 0.17, y0 + hh * 0.065, w * 0.085
            c.d.rounded_rectangle(c._p(xb - r * 1.3, yb - r, xb + r * 1.3, yb + r), radius=r * 0.5 * c.s, fill=GREEN if on else (28, 40, 35), outline=WHITE, width=3 * c.s)
            mot(c, xb, yb, "HD", w * 0.085, NOIR if on else WHITE, 1, display=True)
            d = p(t, hd - 0.1, 0.25) * (1 - p(t, hd + 0.6, 0.3))
            if d:
                R = r * entre(2.4, 1.9, p(t, hd + 0.1, 0.2))
                c.d.ellipse(c._p(xb - R, yb - R, xb + R, yb + R), outline=fondu(AMBRE, d), width=8 * c.s)
            c.d.rounded_rectangle(c._p(x0 + w * 0.05, y0 + hh * 0.85, x1 - w * 0.24, y0 + hh * 0.93), radius=w * 0.08 * c.s, fill=(24, 36, 31))
            R = w * 0.085
            c.d.ellipse(c._p(x1 - w * 0.12 - R, y0 + hh * 0.89 - R, x1 - w * 0.12 + R, y0 + hh * 0.89 + R), fill=GREEN)
            poly(c, [(x1 - w * 0.12 + a * R, y0 + hh * 0.89 + b * R) for a, b in ((-0.42, -0.42), (0.55, 0), (-0.42, 0.42), (-0.24, 0))], NOIR)
        if menu:                                            # le menu des pièces jointes
            yt = y1 + w * 0.05 - (hh * 0.52) * menu
            c.d.rounded_rectangle(c._p(x0, yt, x1, y1 + w * 0.05), radius=w * 0.09 * c.s, fill=(20, 32, 27))
            for k, (nom, coul) in enumerate((("Photos", (70, 120, 220)), ("Appareil photo", (220, 80, 110)), ("Document", (120, 96, 230)))):
                yy = yt + hh * (0.10 + 0.145 * k)
                v = k == 2 and t > doc
                if v:
                    c.d.rounded_rectangle(c._p(x0 + w * 0.04, yy - w * 0.12, x1 - w * 0.04, yy + w * 0.12), radius=w * 0.05 * c.s, fill=(24, 74, 56), outline=GREEN, width=4 * c.s)
                R = w * 0.075
                c.d.ellipse(c._p(x0 + w * 0.15 - R, yy - R, x0 + w * 0.15 + R, yy + R), fill=coul)
                if k == 2:
                    c.d.rectangle(c._p(x0 + w * 0.15 - R * 0.38, yy - R * 0.5, x0 + w * 0.15 + R * 0.38, yy + R * 0.5), fill=WHITE)
                elif k == 0:
                    poly(c, [(x0 + w * 0.15 - R * 0.55, yy + R * 0.4), (x0 + w * 0.15 - R * 0.1, yy - R * 0.35), (x0 + w * 0.15 + R * 0.55, yy + R * 0.4)], WHITE)
                else:
                    c.d.ellipse(c._p(x0 + w * 0.15 - R * 0.4, yy - R * 0.4, x0 + w * 0.15 + R * 0.4, yy + R * 0.4), outline=WHITE, width=5 * c.s)
                mot(c, x0 + w * 0.28, yy, nom, w * 0.078, WHITE, 1, "lm")

    c.telephone(x, y, h, contenu=ecran)
    xa, xb = x + l / 2 + f.ou(34, 40), f.X1
    R = (xb - xa) / 2
    for k, (q, im2, nom, sous, coul) in enumerate(((p(t, hd + 0.5), reduite(1100, 76), "HD", "plus de détails", GREEN), (p(t, doc + 0.2), photo(), "document", "le fichier intact", AMBRE))):
        r = min(R, f.ou(180, 138))
        cy = Y(0) + r + k * f.ou(560, 420)
        i, *_ = vue(im2, *OEIL, im2.width * 0.075, im2.width * 0.075, (round(2 * r * c.s),) * 2)
        coller(c, i, xa + R - r, cy - r, xa + R + r, cy + r, q=q, bord=coul, larg=7, rond=True)
        mot(c, xa + R, cy + r + f.ou(50, 38), nom, f.ou(48, 40), coul, q, display=True)
        mot(c, xa + R, cy + r + f.ou(98, 76), sous, f.ou(29, 25), MUTED, q)


f.scenes = [scene_perdue, scene_pixels, scene_moins, scene_carres, scene_motifs, scene_trop, scene_hd]
f.instants = [(0, None, 0.3), (0, "détails ?", 0.3), (1, "Elle est faite", 0.0), (1, "lourd", 0.4), (2, "plusieurs", -0.1), (2, "plusieurs", 0.8), (2, "un seul", 0.6), (3, "découpée", 0.5),
              (3, "travaillé", 0.2), (4, "simples aux", 0.3), (4, "jette une", 0.9), (4, "presque", 0.3), (5, "en jette", 0.0), (5, "ne revient", 0.6), (5, "encore un peu", 0.7), (6, "touche HD", 0.0), (6, "tu gardes", 0.8), (6, "document", 0.7)]

def bande_son(son):
    """Ambiance « la chambre noire » : un piano électrique sur un vieux disque, et un appareil photo."""
    q = quand
    e = [(q(0, "une belle photo"), son.declencheur() * 1.3), (q(0, "De l'autre côté"), son.ping(79)), (q(0, "elle arrive moins"), son.descente(3)), (q(0, "Où sont"), son.blip(62, 0.14))]
    e += [(DEBUTS[1] + 0.2, son.balayage(max(1.5, q(1, "les pixels") - DEBUTS[1] - 0.3), 260, 1500)), (q(1, "les pixels"), son.ping(84)), (q(1, "mais c'est lourd"), son.lame(son.note(45), 0.8, 5) * 0.9)]
    e += [(q(2, "plusieurs voisins") + 0.075 * i, son.tic(i) * 1.5) for i in range(20)] + [(q(2, "deviennent un seul"), son.ping(76))]
    e += [(q(3, "est découpée") + 0.055 * i, son.clic_souris(i) * 0.7) for i in range(15)] + [(q(3, "de huit points"), son.souffle(0.7, 3) * 0.7), (q(3, "de huit points") + 0.8, son.ping(81))]
    e += [(q(4, "et on jette") + 0.11 * i, son.papier(i, 0.16) * 0.8) for i in range(18)]
    a = q(5, "Mais si on en jette") + 0.3
    e += [(a + 0.325 * i, son.glitch(0.12, i) * (0.3 + 0.1 * i)) for i in range(8)] + [(q(5, "ne revient jamais"), son.blip(50, 0.25))]
    e += [(q(5, "À chaque nouvel") + 0.55 * k, son.declencheur() * (1 - 0.18 * k)) for k in range(4)]
    e += [(q(6, "touche HD") + 0.2, son.touche(4) * 2.2), (q(6, "touche HD") + 0.35, son.reussite()), (q(6, "Et pour envoyer"), son.souffle(0.5, 6) * 0.6), (q(6, "envoie-la comme"), son.touche(6) * 2.2), (f.DUREE - 1.9, son.reussite())]
    return son.musique_vinyle(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
