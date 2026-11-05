"""Cartes du monde dans la DA : les terres (Natural Earth) dessinées dans un rectangle de l'image.

    from carte import Carte
    k = Carte(c, (-70, 38, 0, 62), (x0, y0, x1, y1))   # (lon min, lat min, lon max, lat max) → rectangle en px
    k.mer(); k.terres(); k.frontieres()
    x, y = k.xy(-10.3, 51.9)                            # un point (lon, lat) en pixels
    k.ligne([(-53.6, 48.0), (-10.3, 51.9)], GREEN, 4)  # un tracé, éventuellement partiel (p de 0 à 1)

Projection de Mercator (les formes des côtes restent reconnaissables). Les fonds viennent
de assets/carte/ (world-atlas, Natural Earth, domaine public).
"""

import json
import math
from functools import lru_cache
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "carte"


@lru_cache(maxsize=None)
def anneaux(nom="land-50m", objet=None):
    """Les contours (listes de (lon, lat)) d'un fichier TopoJSON."""
    topo = json.loads((ASSETS / f"{nom}.json").read_text())
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def anneau(indices):
        pts = []
        for i in indices:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a[1:] if pts else a)
        return pts

    sortie = []
    objets = topo["objects"]
    geoms = objets[objet or next(iter(objets))]
    geoms = geoms.get("geometries", [geoms])
    for g in geoms:
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]] if g["type"] == "Polygon" else []
        for poly in polys:
            for ring in poly:
                sortie.append(tuple(anneau(ring)))
    return tuple(sortie)


def _merc(lat):
    lat = max(-80.0, min(80.0, lat))
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


class Carte:
    def __init__(self, c, bbox, rect):
        self.c, self.bbox, self.rect = c, bbox, rect
        lon0, lat0, lon1, lat1 = bbox
        x0, y0, x1, y1 = rect
        self.kx = (x1 - x0) / (lon1 - lon0)
        self.ky = (y1 - y0) / (_merc(lat1) - _merc(lat0))

    def xy(self, lon, lat):
        lon0, lat0, lon1, lat1 = self.bbox
        x0, y0, x1, y1 = self.rect
        return x0 + (lon - lon0) * self.kx, y1 - (_merc(lat) - _merc(lat0)) * self.ky

    def _copies(self, ring):
        """Le contour « déplié » (sans saut de 360° à la ligne de changement de date), et ses copies
        décalées d'un tour, pour les terres à cheval sur cette ligne (Russie, Fidji…)."""
        if min(la for _, la in ring) < -60:  # l'Antarctique : hors champ, et son contour fait le tour du globe
            return []
        deplie, decal = [ring[0]], 0.0
        for (a, _), (b, lb) in zip(ring, ring[1:]):
            if b - a > 180:
                decal -= 360
            elif a - b > 180:
                decal += 360
            deplie.append((b + decal, lb))
        return [[(lo + k, la) for lo, la in deplie] for k in (0, -360, 360)]

    def _visible(self, ring):
        lon0, lat0, lon1, lat1 = self.bbox
        return any(lon0 - 5 <= lo <= lon1 + 5 and lat0 - 5 <= la <= lat1 + 5 for lo, la in ring[::4])

    def mer(self, couleur=(6, 26, 40)):
        x0, y0, x1, y1 = self.rect
        self.c.d.rectangle(self.c._p(x0, y0, x1, y1), fill=couleur)

    def terres(self, couleur=(24, 44, 34), contour=(90, 120, 105), largeur=1):
        from PIL import ImageDraw, Image
        c = self.c
        x0, y0, x1, y1 = self.rect
        # dessiné dans un calque découpé au rectangle, pour que rien ne déborde
        calque = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        for brut in anneaux("land-50m"):
            for ring in self._copies(brut):
                if len(ring) > 2 and self._visible(ring):
                    pts = [tuple(v * c.s for v in self.xy(lo, la)) for lo, la in ring]
                    d.polygon(pts, fill=couleur + (255,), outline=contour + (255,), width=largeur * c.s)
        masque = Image.new("L", c.img.size, 0)
        ImageDraw.Draw(masque).rectangle([int(v * c.s) for v in (x0, y0, x1, y1)], fill=255)
        calque.putalpha(Image.composite(calque.getchannel("A"), Image.new("L", c.img.size, 0), masque))
        c.img.paste(calque, (0, 0), calque)

    def frontieres(self, couleur=(60, 84, 72)):
        from PIL import ImageDraw, Image
        c = self.c
        x0, y0, x1, y1 = self.rect
        calque = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        for brut in anneaux("countries-50m", "countries"):
            for ring in self._copies(brut):
                if len(ring) > 2 and self._visible(ring):
                    d.line([tuple(v * c.s for v in self.xy(lo, la)) for lo, la in ring], fill=couleur + (255,), width=c.s)
        masque = Image.new("L", c.img.size, 0)
        ImageDraw.Draw(masque).rectangle([int(v * c.s) for v in (x0, y0, x1, y1)], fill=255)
        calque.putalpha(Image.composite(calque.getchannel("A"), Image.new("L", c.img.size, 0), masque))
        c.img.paste(calque, (0, 0), calque)

    def decoupe(self):
        """Contexte : ce qui est dessiné dedans ne déborde pas du rectangle de la carte.
            with k.decoupe():
                k.ligne(...)"""
        carte = self

        class _Decoupe:
            def __enter__(self_):
                from PIL import ImageDraw, Image
                c = carte.c
                self_.d, self_.calque = c.d, Image.new("RGBA", c.img.size, (0, 0, 0, 0))
                c.d = ImageDraw.Draw(self_.calque)
                return carte

            def __exit__(self_, *exc):
                from PIL import ImageDraw, Image
                c = carte.c
                c.d = self_.d
                x0, y0, x1, y1 = carte.rect
                masque = Image.new("L", c.img.size, 0)
                ImageDraw.Draw(masque).rectangle([int(v * c.s) for v in (x0, y0, x1, y1)], fill=255)
                self_.calque.putalpha(Image.composite(self_.calque.getchannel("A"), Image.new("L", c.img.size, 0), masque))
                c.img.paste(self_.calque, (0, 0), self_.calque)
                return False
        return _Decoupe()

    def ligne(self, points, couleur, largeur=3, p=1.0, pointille=False):
        """Un tracé (lon, lat) dessiné jusqu'à la fraction p de sa longueur ; renvoie le point d'arrivée."""
        xy = [self.xy(*q) for q in points]
        longueurs = [math.dist(a, b) for a, b in zip(xy, xy[1:])]
        reste = sum(longueurs) * max(0.0, min(1.0, p))
        trace = [xy[0]]
        for (a, b), l in zip(zip(xy, xy[1:]), longueurs):
            if reste <= 0:
                break
            f = min(1.0, reste / l) if l else 1.0
            trace.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            reste -= l
        if len(trace) < 2:
            return trace[0]
        if pointille:
            for k, (a, b) in enumerate(zip(trace, trace[1:])):
                n = max(1, int(math.dist(a, b) / 14))
                for j in range(n):
                    if (j + k) % 2 == 0:
                        u, v = j / n, (j + 1) / n
                        self.c.d.line(self.c._p(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u,
                                                a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v), fill=couleur, width=largeur * self.c.s)
        else:
            self.c.d.line([tuple(self.c._p(*q)) for q in trace], fill=couleur, width=largeur * self.c.s, joint="curve")
        return trace[-1]


class Globe:
    """Le globe vu de l'espace (projection orthographique), centré sur (lon0, lat0) : on le fait
    tourner en changeant lon0 d'une image à l'autre. Les terres viennent de land-110m (plus léger)."""

    def __init__(self, c, cx, cy, r, lon0, lat0=15):
        self.c, self.cx, self.cy, self.r = c, cx, cy, r
        self.l0, self.p0 = math.radians(lon0), math.radians(lat0)

    def _3d(self, lon, lat):
        l, p = math.radians(lon) - self.l0, math.radians(lat)
        x = math.cos(p) * math.sin(l)
        y = math.cos(self.p0) * math.sin(p) - math.sin(self.p0) * math.cos(p) * math.cos(l)
        z = math.sin(self.p0) * math.sin(p) + math.cos(self.p0) * math.cos(p) * math.cos(l)
        return x, y, z

    def xy(self, lon, lat, rabattre=True):
        """(x, y) en pixels, et si le point est visible. Un point caché est ramené sur le bord du disque."""
        x, y, z = self._3d(lon, lat)
        if z < 0 and rabattre:
            n = math.hypot(x, y) or 1
            x, y = x / n, y / n
        return (self.cx + self.r * x, self.cy - self.r * y), z >= 0

    def fond(self, mer=(6, 26, 40), terre=(24, 44, 34), contour=(70, 100, 86), bord=(30, 242, 160)):
        from PIL import ImageDraw, Image
        c = self.c
        cx, cy, r = self.cx, self.cy, self.r
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=mer)
        calque = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(calque)
        for ring in anneaux("land-110m"):
            pts, vus = [], 0
            for lo, la in ring:
                (x, y), vu = self.xy(lo, la)
                pts.append((x * c.s, y * c.s))
                vus += vu
            if vus and len(pts) > 2:
                d.polygon(pts, fill=terre + (255,), outline=contour + (255,), width=c.s)
        masque = Image.new("L", c.img.size, 0)
        ImageDraw.Draw(masque).ellipse([int(v * c.s) for v in (cx - r, cy - r, cx + r, cy + r)], fill=255)
        calque.putalpha(Image.composite(calque.getchannel("A"), Image.new("L", c.img.size, 0), masque))
        c.img.paste(calque, (0, 0), calque)
        # un léger ombrage sur le bord, pour le relief
        for k in range(6):
            rr = r - k * 2
            c.d.ellipse(c._p(cx - rr, cy - rr, cx + rr, cy + rr), outline=tuple(int(v * (0.5 - k * 0.07)) for v in bord), width=c.s)

    def ligne(self, points, couleur, largeur=3, p=1.0, pas=1.5):
        """Un tracé (lon, lat), dessiné jusqu'à la fraction p, seulement sur la face visible."""
        dense = []
        for (a, b), (e, f) in zip(points, points[1:]):
            n = max(1, int(max(abs(e - a), abs(f - b)) / pas))
            dense += [(a + (e - a) * i / n, b + (f - b) * i / n) for i in range(n)]
        dense.append(points[-1])
        dense = dense[:max(2, int(len(dense) * max(0.0, min(1.0, p))))]
        morceau = []
        for lo, la in dense:
            (x, y), vu = self.xy(lo, la, rabattre=False)
            if vu:
                morceau.append((x, y))
            elif len(morceau) > 1:
                self.c.d.line([tuple(self.c._p(*q)) for q in morceau], fill=couleur, width=largeur * self.c.s, joint="curve")
                morceau = []
            else:
                morceau = []
        if len(morceau) > 1:
            self.c.d.line([tuple(self.c._p(*q)) for q in morceau], fill=couleur, width=largeur * self.c.s, joint="curve")


@lru_cache(maxsize=None)
def cables():
    """Les câbles sous-marins réels : {id: (nom, [tracés (lon, lat)])}, d'après la carte de TeleGeography
    (submarinecablemap.com, CC BY-SA 4.0 : à créditer sur chaque image qui les montre)."""
    data = json.loads((ASSETS / "cables-telegeography.json").read_text())
    return {c["id"]: (c["nom"], [tuple(map(tuple, t)) for t in c["traces"]]) for c in data["cables"]}
