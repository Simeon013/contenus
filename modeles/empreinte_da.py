"""Une empreinte digitale pour la DA : inventée (elle n'est à personne), mais avec la vraie structure d'une empreinte.

    python modeles/empreinte_da.py sortie.png      # voir l'empreinte et ses repères

Méthode connue (SFinGe) : on fixe la direction des crêtes en chaque point (une boucle : un centre et un delta), puis on
fait pousser les lignes en filtrant du bruit dans cette direction. Les fins de ligne et les fourches apparaissent
toutes seules, comme sur un vrai doigt ; on les retrouve ensuite sur les lignes amincies.
"""

import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageFilter

L, H = 360, 480                      # la taille de calcul
PERIODE = 11.5                       # la distance entre deux crêtes


def _direction():
    y, x = np.mgrid[0:H, 0:L].astype(float)
    coeur, delta = (182, 205), (300, 400)
    a = lambda c: np.arctan2(-(y - c[1]), x - c[0])
    return 0.5 * (a(coeur) - a(delta)) + 0.12 + np.pi / 2 * 0


def _forme():
    """Le bout du doigt : un ovale plus plat en bas (0 dehors, 1 dedans, bord doux)."""
    y, x = np.mgrid[0:H, 0:L].astype(float)
    r = (np.abs((x - L / 2) / (L * 0.47)) ** 2.3 + np.abs((y - H / 2) / (H * 0.48)) ** 2.5)
    return r < 1


@lru_cache(maxsize=1)
def cretes():
    """L'empreinte en niveaux de gris (0 creux, 1 crête), et la forme du doigt."""
    theta = _direction()
    n = 24
    fy, fx = np.meshgrid(np.fft.fftfreq(H), np.fft.fftfreq(L), indexing="ij")
    filtres = []
    for i in range(n):
        a = np.pi * i / n
        # la crête suit a ; l'ondulation est perpendiculaire
        ux, uy = np.sin(a), np.cos(a)
        g = 0
        for s in (1, -1):
            d2 = (fx - s * ux / PERIODE) ** 2 + (fy - s * uy / PERIODE) ** 2
            g = g + np.exp(-d2 / (2 * 0.021 ** 2))
        filtres.append(g)
    k = np.round((theta % np.pi) / (np.pi / n)).astype(int) % n
    im = np.random.default_rng(12).normal(size=(H, L))
    for _ in range(45):
        f = np.fft.fft2(im)
        sorties = np.stack([np.fft.ifft2(f * g).real for g in filtres])
        im = np.take_along_axis(sorties, k[None], 0)[0]
        im = np.tanh(im / (np.abs(im).mean() + 1e-9) * 1.1)
    return (im + 1) / 2, _forme()


def _amincir(b):
    """Lignes d'un pixel (Zhang-Suen)."""
    b = b.astype(np.uint8)
    while True:
        change = 0
        for pas in (0, 1):
            v = [np.roll(b, s, (0, 1)) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]
            nb = sum(v)
            tr = sum((v[i] == 0) & (v[(i + 1) % 8] == 1) for i in range(8))
            if pas == 0:
                c = (v[0] * v[2] * v[4] == 0) & (v[2] * v[4] * v[6] == 0)
            else:
                c = (v[0] * v[2] * v[6] == 0) & (v[0] * v[4] * v[6] == 0)
            m = (b == 1) & (nb >= 2) & (nb <= 6) & (tr == 1) & c
            b[m] = 0
            change += int(m.sum())
        if not change:
            return b


@lru_cache(maxsize=1)
def reperes():
    """[(x, y, "fin" ou "fourche", direction)], en proportions de l'image, loin des bords."""
    g, forme = cretes()
    b = _amincir((g > 0.5))
    v = [np.roll(b, s, (0, 1)).astype(int) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]
    cn = sum(np.abs(v[i] - v[(i + 1) % 8]) for i in range(8)) // 2
    y, x = np.mgrid[0:H, 0:L].astype(float)
    dedans = (np.abs((x - L / 2) / (L * 0.47)) ** 2.3 + np.abs((y - H / 2) / (H * 0.48)) ** 2.5) < 0.74
    th = _direction()
    pts = []
    for genre, val in (("fin", 1), ("fourche", 3)):
        for py, px in zip(*np.where((b == 1) & (cn == val) & dedans)):
            pts.append((px, py, genre, float(th[py, px])))
    seuls = [p for p in pts if all(q is p or (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 14 ** 2 for q in pts)]
    return [(px / L, py / H, genre, d) for px, py, genre, d in seuls]


@lru_cache(maxsize=8)
def masque(largeur):
    """Le dessin des crêtes, en masque (« L ») de la largeur voulue : nettes, bords lissés."""
    g, forme = cretes()
    z = 3
    im = Image.fromarray((g * 255).astype("uint8")).resize((L * z, H * z), Image.BICUBIC)
    a = np.clip((np.asarray(im).astype(float) / 255 - 0.5) * 7 + 0.5, 0, 1)
    f = Image.fromarray((forme * 255).astype("uint8")).resize((L * z, H * z), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))
    a = a * np.asarray(f) / 255
    return Image.fromarray((a * 255).astype("uint8")).resize((largeur, round(largeur * H / L)), Image.LANCZOS)


if __name__ == "__main__":
    from PIL import ImageDraw
    m = masque(720)
    im = Image.new("RGB", m.size, (4, 10, 8))
    im.paste(Image.new("RGB", m.size, (24, 245, 160)), (0, 0), m)
    d = ImageDraw.Draw(im)
    for x, y, genre, _ in reperes():
        X, Y = x * m.width, y * m.height
        d.ellipse((X - 13, Y - 13, X + 13, Y + 13), outline=(242, 184, 75) if genre == "fin" else (190, 150, 255), width=4)
    print(len(reperes()), [g for *_, g, _ in reperes()])
    im.save(sys.argv[1])
