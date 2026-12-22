"""De vraies photos dans la DA : poser une image détourée, une lueur derrière, une étiquette qui la nomme.

    from photos_da import poser, lueur, etiquette
    lueur(c, 540, 800, 420, (31, 242, 160))          # un halo, pour qu'un objet sombre se détache du noir
    poser(c, "telephone-1951", 540, 800, 760)        # centre (x, y), largeur ; angle en degrés si besoin
    etiquette(c, 540, 1100, "satellite GPS")

Siméon, 22/12/2026 : « le téléphone, on dirait même pas que c'est un téléphone… utilise des images et mets à
notre DA ». Un objet réel (satellite, Terre, vieux téléphone…) se montre avec une vraie photo libre de droits,
et porte toujours son nom à l'écran. Les fichiers et leurs licences : modeles/photos/LISEZMOI.md.
"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

PHOTOS = Path(__file__).resolve().parent / "photos"


@lru_cache(maxsize=None)
def _photo(nom):
    return Image.open(PHOTOS / f"{nom}.png").convert("RGBA")


def poser(c, nom, cx, cy, largeur, angle=0, protege=True):
    im = _photo(nom)
    w = int(largeur * c.s)
    im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = int(cx * c.s - im.width / 2), int(cy * c.s - im.height / 2)
    c.img.paste(im, (x, y), im)
    if protege:
        c.protect(x / c.s, y / c.s, (x + im.width) / c.s, (y + im.height) / c.s, pad=4)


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
