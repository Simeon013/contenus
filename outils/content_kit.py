"""Boîte à outils des visuels de contenu : la DA du site (couleurs, polices, glitch) en Pillow.

Importée par les modèles (modeles/*.py). Les coordonnées passées aux méthodes
sont en pixels du visuel final ; le dessin se fait en `s` fois plus grand puis
est réduit, pour des traits lissés (s=1 pour la vidéo, où la vitesse compte).

Règles du glitch (c'est l'identité, on l'utilise, mais il ne gêne jamais la lecture) :
- Les captures et le texte courant sont protégés : une déchirure qui les croise
  passe derrière eux (Canvas.protect, automatique pour shot, code, chip et para).
- Les titres portent le glitch : dédoublement violet partout (glitch), et une
  tranche décalée (glitch_slice) sur le titre principal, fine pour rester lisible.
- Une capture ne se glitche que par son cadre (dédoublé vert / violet), jamais l'image.
- Deux ou trois déchirures par visuel, dans les zones vides, sur le globe ou
  derrière une capture. En vidéo, quelques glitchs courts à des moments
  tirés au hasard, jamais systématiquement à chaque transition.
"""

import math
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "polices"
ASSETS = ROOT / "assets"

BLACK = (0, 0, 0)
GREEN = (30, 242, 160)
GREEN_SOFT = (196, 255, 230)
VIOLET = (114, 24, 250)
VIOLET_SOFT = (140, 111, 216)
WHITE = (240, 255, 247)
TEXT = (207, 239, 224)
MUTED = (143, 179, 162)
FAINT = (94, 127, 112)
LINE = (15, 59, 42)
SURFACE = (3, 16, 10)
RED = (255, 92, 92)



# Même projection que le globe du site (src/scripts/globe.ts du portfolio).
def globe_segments(r, cx, cy, spin, tilt_deg=20, step=10):
    tilt = math.radians(tilt_deg)

    def project(lat, lon):
        la, lo = math.radians(lat), math.radians(lon + spin)
        x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
        return (
            cx + r * x,
            cy - r * (y * math.cos(tilt) - z * math.sin(tilt)),
            y * math.sin(tilt) + z * math.cos(tilt),
        )

    front, back = [], []
    for lon in range(0, 360, 20):
        for lat in range(-90, 90, step):
            a, b = project(lat, lon), project(lat + step, lon)
            (front if a[2] + b[2] >= 0 else back).append((a[:2], b[:2]))
    for lat in range(-60, 61, 20):
        for lon in range(0, 360, step):
            a, b = project(lat, lon), project(lat, lon + step)
            (front if a[2] + b[2] >= 0 else back).append((a[:2], b[:2]))
    return front, back, project(6.37, 2.42)


_fonts: dict = {}


class Canvas:
    def __init__(self, w: int, h: int, s: int = 2, margin: int = 84, sortie: int = 1):
        """`sortie` : facteur de la taille du fichier final (2 = deux fois plus de pixels,
        pour les écrans haute densité ; dessiner alors avec s >= 2 * sortie)."""
        self.w, self.h, self.s, self.m, self.sortie = w, h, s, margin, sortie
        self.img = Image.new("RGB", (w * s, h * s), BLACK)
        self.d = ImageDraw.Draw(self.img)
        self.protected: list = []  # zones que les déchirures contournent
        self.tears: list = []  # appliquées au rendu, une fois tout dessiné
        for y in range(0, h * s, 4 * s):
            self.d.line([(0, y), (w * s, y)], fill=(4, 9, 6), width=1)

    # --- polices ---
    def font(self, family: str, weight: int, size: int):
        key = (family, weight, size * self.s)
        if key not in _fonts:
            path = FONTS / f"{family}-latin-{weight}-normal.woff"
            _fonts[key] = ImageFont.truetype(str(path), size * self.s)
        return _fonts[key]

    def display(self, size, weight=600):
        return self.font("chakra-petch", weight, size)

    def mono(self, size, weight=400):
        return self.font("ibm-plex-mono", weight, size)

    def _p(self, *v):
        return [x * self.s for x in v]

    # --- cadre ---
    def header(self, y, label="", page=""):
        f = self.mono(20)
        self.text((self.m, y), "</SD>", f, GREEN, anchor="lm")
        if label:
            self.text((self.w / 2, y), label, self.mono(18), MUTED, anchor="mm")
        if page:
            self.text((self.w - self.m, y), page, f, FAINT, anchor="rm")
        self.hline(y + 34)

    def footer(self, y, left="simeon013.github.io", right="", arrow=False):
        self.hline(y - 38)
        f = self.mono(20)
        self.text((self.m, y), left, f, GREEN, anchor="lm")
        if right:
            self.text((self.w - self.m - (40 if arrow else 0), y), right, f, MUTED, anchor="rm")
        if arrow:
            self.arrow(self.w - self.m - 28, y)

    def hline(self, y, x0=None, x1=None, fill=LINE):
        x0 = self.m if x0 is None else x0
        x1 = self.w - self.m if x1 is None else x1
        self.d.line([tuple(self._p(x0, y)), tuple(self._p(x1, y))], fill=fill, width=2 * self.s)

    # --- texte ---
    def text(self, xy, s, f, fill=TEXT, anchor="la"):
        self.d.text(tuple(self._p(*xy)), s, font=f, fill=fill, anchor=anchor)

    def length(self, s, f):
        return self.d.textlength(s, font=f) / self.s

    def glitch(self, xy, s, f, fill=WHITE, offset=4, anchor="la"):
        """Texte dédoublé vert / violet, comme les titres du site."""
        self.text((xy[0] - offset, xy[1]), s, f, VIOLET, anchor)
        self.text(xy, s, f, fill, anchor)

    def wrap(self, s, f, width):
        lines = []
        for chunk in s.split("\n"):
            line = ""
            # Coupe seulement sur les espaces ordinaires : une espace insécable (\u00a0)
            # garde ensemble « 100 % » ou « couches » et ses guillemets.
            for word in (w for w in chunk.split(" ") if w):
                test = f"{line} {word}".strip()
                if self.length(test, f) <= width:
                    line = test
                else:
                    lines.append(line)
                    line = word
            lines.append(line)
        return lines

    def glitch_slice(self, xy, s, f, dx=14, band=None, fill=WHITE, offset=4, color=GREEN):
        """Titre dédoublé dont une tranche horizontale, recopiée en vert, glisse de côté.
        Par défaut la tranche couvre le haut des majuscules et des hampes, au-dessus
        des minuscules : leur corps reste intact, le mot se lit.
        `band` (fractions de la taille de police) force une autre tranche."""
        self.glitch(xy, s, f, fill, offset)
        size = f.size / self.s
        x0, x1 = xy[0] - offset - 4, xy[0] + self.length(s, f) + 4
        if band:
            y0, y1 = xy[1] + size * band[0], xy[1] + size * band[1]
        else:
            cap_top = f.getbbox("H", anchor="la")[1] / self.s
            x_top = f.getbbox("x", anchor="la")[1] / self.s
            y0, y1 = xy[1] + cap_top + 2, xy[1] + x_top - 3
        box = tuple(int(v * self.s) for v in (x0, y0, x1, y1))
        # Les lettres restent entières : seule une copie verte de la tranche glisse par-dessus.
        mask = self.img.crop(box).convert("L").point(lambda v: 255 if v > 60 else 0)
        self.img.paste(Image.new("RGB", mask.size, color), (box[0] + int(dx * self.s), box[1]), mask)

    def para(self, xy, s, f, width=None, fill=TEXT, leading=1.45, glitch=False, anchor="la", protect=None, slice=None):
        """Paragraphe replié à `width`. Renvoie l'ordonnée sous la dernière ligne.
        Le texte courant (non glitché) est protégé des déchirures par défaut.
        `slice` : numéro de la ligne qui reçoit la tranche décalée (titre principal)."""
        x, y = xy
        width = width or self.w - 2 * self.m
        step = f.size / self.s * leading
        lines = self.wrap(s, f, width)
        for i, line in enumerate(lines):
            if i == slice:
                self.glitch_slice((x, y), line, f, fill=fill)
            else:
                (self.glitch if glitch else self.text)((x, y), line, f, fill, anchor=anchor)
            y += step
        if (not glitch) if protect is None else protect:
            widest = max(self.length(line, f) for line in lines)
            left = x - widest / 2 if anchor[0] == "m" else x - widest if anchor[0] == "r" else x
            self.protect(left, xy[1], left + widest, y)
        return y

    def protect(self, x0, y0, x1, y1, pad=8):
        """Zone que les déchirures contournent : elles passent derrière."""
        self.protected.append(tuple(int(v * self.s) for v in (x0 - pad, y0 - pad, x1 + pad, y1 + pad)))

    def tag(self, xy, s, size=30):
        """Titre écrit comme une balise ouvrante, à la façon du site : <travaux>."""
        self.text(xy, f"<{s}>", self.display(size), GREEN)

    def chip(self, x, y, label, color=GREEN, size=22, fill=None, dot=False):
        f = self.mono(size, 500)
        pad = 18
        tw = self.length(label, f) + (22 if dot else 0)
        h = size * 2.3
        self.box(x, y, x + tw + 2 * pad, y + h, outline=color, fill=fill)
        tx = x + pad
        if dot:
            r = size * 0.28
            self.d.ellipse(self._p(tx, y + h / 2 - r, tx + 2 * r, y + h / 2 + r), fill=color)
            tx += 22
        self.text((tx, y + h / 2), label, f, color, anchor="lm")
        self.protect(x, y, x + tw + 2 * pad, y + h, pad=4)
        return x + tw + 2 * pad

    def box(self, x0, y0, x1, y1, outline=LINE, fill=None, width=2, dashed=False):
        if not dashed:
            self.d.rectangle(self._p(x0, y0, x1, y1), outline=outline, fill=fill, width=width * self.s)
            return
        if fill:
            self.d.rectangle(self._p(x0, y0, x1, y1), fill=fill)
        for a, b, c, d in [(x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)]:
            length = max(abs(c - a), abs(d - b))
            for t in range(0, int(length), 22):
                u, v = t / length, min(t + 12, length) / length
                self.d.line(self._p(a + (c - a) * u, b + (d - b) * u, a + (c - a) * v, b + (d - b) * v), fill=outline, width=width * self.s)

    def bar(self, x, y0, y1, color=GREEN, width=6):
        self.d.rectangle(self._p(x, y0, x + width, y1), fill=color)

    def arrow(self, x, y, length=26, down=False, fill=MUTED):
        """Flèche dessinée : la police mono du site n'a ni → ni ↓."""
        p = self._p
        if down:
            self.d.line(p(x, y, x, y + length), fill=fill, width=2 * self.s)
            self.d.line(p(x - 7, y + length - 8, x, y + length, x + 7, y + length - 8), fill=fill, width=2 * self.s)
        else:
            self.d.line(p(x, y, x + length, y), fill=fill, width=2 * self.s)
            self.d.line(p(x + length - 8, y - 7, x + length, y, x + length - 8, y + 7), fill=fill, width=2 * self.s)

    def cross(self, x, y, size=22, fill=RED):
        self.d.line(self._p(x, y, x + size, y + size), fill=fill, width=3 * self.s)
        self.d.line(self._p(x + size, y, x, y + size), fill=fill, width=3 * self.s)

    def check(self, x, y, size=22, fill=GREEN):
        self.d.line(self._p(x, y + size * 0.55, x + size * 0.38, y + size, x + size, y), fill=fill, width=3 * self.s)

    def strike(self, x0, x1, y, fill=RED):
        self.d.line(self._p(x0, y, x1, y), fill=fill, width=4 * self.s)

    # --- le téléphone (toujours le même dessin, sur tous les visuels) ---
    TELEPHONE_RATIO = 2.1          # hauteur / largeur d'un smartphone d'aujourd'hui (format 19,5:9 environ)

    def telephone(self, cx, cy, hauteur, contenu=None, q=1.0, ecran=(6, 22, 15)):
        """Le smartphone de référence, centré en (cx, cy) : à utiliser pour TOUT téléphone d'aujourd'hui.

        Siméon, 19/11/2026 : « respecte une bonne forme… sois cohérent dans tout ce que tu présentes » ;
        chaque visuel dessinait son propre téléphone, aux proportions différentes. Ici tout se déduit de
        la hauteur : largeur = hauteur / 2,1 ; coins arrondis (14 % de la largeur) ; bordure fine et
        égale tout autour (4,5 % de la largeur) ; écran aux coins arrondis ; une caméra ronde en haut
        au centre ; un bouton sur chaque tranche. `contenu(ex0, ey0, ex1, ey1)` dessine dans l'écran ;
        `q` (0 à 1) fait apparaître le tout. Renvoie le rectangle de l'écran.
        Un vieux téléphone (années 1990, à clapet, à touches) reste un dessin à part : il doit ressembler
        à son époque."""
        def fondu(couleur):
            return tuple(int(v * max(0.0, min(1.0, q))) for v in couleur)

        largeur = hauteur / self.TELEPHONE_RATIO
        x0, y0, x1, y1 = cx - largeur / 2, cy - hauteur / 2, cx + largeur / 2, cy + hauteur / 2
        trait = max(2, round(largeur / 110))
        bouton = max(3, largeur * 0.022)
        # les boutons sur les tranches (sous la coque) : volume à gauche, marche/arrêt à droite
        self.d.rounded_rectangle(self._p(x0 - bouton, y0 + hauteur * 0.2, x0 + 2, y0 + hauteur * 0.3),
                                 radius=int(bouton * self.s / 2), fill=fondu(MUTED))
        self.d.rounded_rectangle(self._p(x1 - 2, y0 + hauteur * 0.24, x1 + bouton, y0 + hauteur * 0.33),
                                 radius=int(bouton * self.s / 2), fill=fondu(MUTED))
        self.d.rounded_rectangle(self._p(x0, y0, x1, y1), radius=int(largeur * 0.14 * self.s),
                                 fill=(10, 16, 13), outline=fondu(MUTED), width=trait * self.s)
        bord = largeur * 0.045
        ex0, ey0, ex1, ey1 = x0 + bord, y0 + bord, x1 - bord, y1 - bord
        self.d.rounded_rectangle(self._p(ex0, ey0, ex1, ey1), radius=int(largeur * 0.1 * self.s), fill=fondu(ecran))
        if contenu:
            contenu(ex0, ey0 + largeur * 0.08, ex1, ey1 - largeur * 0.05)   # sous la caméra, au-dessus du bas arrondi
        r = largeur * 0.028
        self.d.ellipse(self._p(cx - r, ey0 + largeur * 0.04, cx + r, ey0 + largeur * 0.04 + 2 * r), fill=(0, 0, 0))
        self.protect(x0 - bouton, y0, x1 + bouton, y1, pad=6)
        return ex0, ey0 + largeur * 0.08, ex1, ey1 - largeur * 0.05

    # --- l'ordinateur portable (toujours le même dessin, sur tous les visuels) ---
    # (largeur de chaque touche, en unités ; 15 unités par rangée, comme un vrai clavier)
    ORDINATEUR_RANGEES = ((1,) * 13 + (2,), (1.5,) + (1,) * 12 + (1.5,), (1.75,) + (1,) * 11 + (2.25,),
                          (1.25,) + (1,) * 11 + (2.75,), (1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25))
    ORDINATEUR_HAUTEUR = 1.13      # hauteur totale / largeur du capot

    def ordinateur(self, cx, y, largeur, contenu=None, q=1.0, ecran=(6, 22, 15), clavier=True, lettres=("AZERTYUIOP", "QSDFGHJKLM", "WXCVBN")):
        """L'ordinateur portable de référence, vu de face et un peu de haut : à utiliser pour TOUT PC d'aujourd'hui.

        Siméon, 23/12/2026 : « on dirait même pas un PC… fais une modélisation qu'on va garder et qu'on pourra utiliser
        après ». Tout se déduit de la largeur du capot : capot au format 16:10, bordure fine, caméra en haut au
        centre ; charnière ; plateau en perspective, un peu plus large devant ; clavier complet de 5 rangées ; pavé
        tactile ; tranche avant avec son encoche. `y` est le haut du capot ; hauteur totale = largeur × 1,13 ; l'avant
        du plateau dépasse de 6,5 % de chaque côté. `contenu(ex0, ey0, ex1, ey1)` dessine dans l'écran ;
        `clavier=False` laisse le plateau nu (pour montrer l'intérieur) ; `lettres` = les 3 rangées à écrire (None : aucune).
        Renvoie {"ecran": rectangle, "touches": {lettre: (x, y, taille)}, "plateau": (y haut, y bas), "bas": y}."""
        def f(couleur):
            return tuple(int(v * max(0.0, min(1.0, q))) for v in couleur)

        def poly(pts, fond, trait=None, ep=1):
            p = [tuple(self._p(*a)) for a in pts]
            self.d.polygon(p, fill=fond)
            if trait:
                self.d.line(p + p[:2], fill=trait, width=max(1, int(ep * self.s)), joint="curve")

        L, k = largeur, largeur / 860
        ep = max(1.5, 4 * k)
        coque, dessus, metal = (10, 16, 13), (17, 27, 22), (143, 179, 162)
        x0, x1, hc = cx - L / 2, cx + L / 2, L * 0.635
        # le capot et l'écran
        self.d.rounded_rectangle(self._p(x0, y, x1, y + hc), radius=int(L * 0.026 * self.s), fill=coque, outline=f(metal), width=max(1, int(ep * self.s)))
        b, bas = L * 0.020, L * 0.032
        ex0, ey0, ex1, ey1 = x0 + b, y + b * 1.25, x1 - b, y + hc - bas
        self.d.rounded_rectangle(self._p(ex0, ey0, ex1, ey1), radius=int(L * 0.010 * self.s), fill=f(ecran))
        if contenu:
            contenu(ex0, ey0, ex1, ey1)
        r = L * 0.0042
        self.d.ellipse(self._p(cx - r, y + b * 0.62 - r, cx + r, y + b * 0.62 + r), fill=f((90, 120, 106)))
        # la charnière
        yh = y + hc
        self.d.rectangle(self._p(x0 + L * 0.07, yh, x1 - L * 0.07, yh + L * 0.016), fill=f((26, 40, 33)))
        # le plateau
        yt, prof = yh + L * 0.014, L * 0.44
        yb = yt + prof
        demi = lambda v: L * (0.5 + 0.065 * v)
        poly(((cx - demi(0), yt), (cx + demi(0), yt), (cx + demi(1), yb), (cx - demi(1), yb)), f(dessus), f(metal), ep)
        self.d.line(self._p(cx - demi(0) + L * 0.012, yt + ep * 1.4, cx + demi(0) - L * 0.012, yt + ep * 1.4), fill=f((44, 66, 56)), width=max(1, int(1.5 * self.s * k)))
        touches = {}
        if clavier:
            haut, creux = 0.075, 0.585
            v = lambda i: haut + creux * (i / 5) ** 1.06
            X = lambda u, w: cx + (u / 15 * 2 - 1) * demi(w) * 0.925
            m = 0.018
            poly(((X(0, haut) - L * m, yt + prof * (haut - 0.022)), (X(15, haut) + L * m, yt + prof * (haut - 0.022)),
                  (X(15, haut + creux) + L * m, yt + prof * (haut + creux + 0.020)), (X(0, haut + creux) - L * m, yt + prof * (haut + creux + 0.020))), f((5, 10, 8)))
            for i, rangee in enumerate(self.ORDINATEUR_RANGEES):
                w0, w1 = v(i), v(i + 1)
                wm, u = (w0 + w1) / 2, 0
                ya, yz = yt + prof * w0 + L * 0.0045, yt + prof * w1 - L * 0.0045
                for j, large in enumerate(rangee):
                    xa, xz = X(u, wm) + L * 0.0042, X(u + large, wm) - L * 0.0042
                    self.d.rounded_rectangle(self._p(xa, ya, xz, yz), radius=max(1, int(L * 0.007 * self.s)), fill=f((25, 38, 32)), outline=f((58, 82, 71)), width=max(1, int(1.6 * k * self.s)))
                    if lettres and 1 <= i <= 3 and 1 <= j - (i == 3) <= len(lettres[i - 1]):
                        l = lettres[i - 1][j - (i == 3) - 1]
                        touches[l] = ((xa + xz) / 2, (ya + yz) / 2, yz - ya)
                        taille = int((yz - ya) * 0.50)
                        if taille >= 8:
                            self.text(((xa + xz) / 2, (ya + yz) / 2), l, self.display(taille), f((214, 232, 223)), anchor="mm")
                    u += large
        w0, w1 = 0.705, 0.955                                    # le pavé tactile
        poly(((cx - demi(w0) * 0.36, yt + prof * w0), (cx + demi(w0) * 0.36, yt + prof * w0),
              (cx + demi(w1) * 0.37, yt + prof * w1), (cx - demi(w1) * 0.37, yt + prof * w1)), f((22, 34, 28)), f((66, 92, 80)), max(1.2, 2.2 * k))
        # la tranche avant et son encoche
        xa, xz, h = cx - demi(1), cx + demi(1), L * 0.030
        self.d.rounded_rectangle(self._p(xa - ep / 2, yb - ep / 2, xz + ep / 2, yb + h), radius=int(L * 0.014 * self.s), fill=f((30, 46, 38)), outline=f(metal), width=max(1, int(ep * self.s)))
        self.d.rounded_rectangle(self._p(cx - L * 0.075, yb - ep / 2, cx + L * 0.075, yb + h * 0.42), radius=int(L * 0.008 * self.s), fill=f((12, 20, 16)))
        self.protect(xa, y, xz, yb + h, pad=6)
        return {"ecran": (ex0, ey0, ex1, ey1), "touches": touches, "plateau": (yt, yb), "bas": yb + h}

    # --- code ---
    KEYWORDS = r"\b(?:type|interface|const|export|import|from|await|return|function|string|number)\b"

    def code(self, x, y, lines, size=24, width=None, title=None):
        """Bloc de code sur fond sombre, coloration minimale dans la palette du site."""
        f = self.mono(size)
        step = size * 1.6
        width = width or self.w - 2 * self.m
        top = y
        h = len(lines) * step + 56 + (44 if title else 0)
        self.box(x, top, x + width, top + h, fill=SURFACE)
        if title:
            self.text((x + 28, top + 22), title, self.mono(18), FAINT)
            y += 44
        y += 28
        for line in lines:
            cx = x + 28
            if line.lstrip().startswith(("//", "#", "$")):
                color = FAINT if not line.lstrip().startswith("$") else GREEN
                self.text((cx, y), line, f, color)
            else:
                for tok in re.split(rf"('[^']*'|{self.KEYWORDS})", line):
                    if not tok:
                        continue
                    color = GREEN if tok.startswith("'") else VIOLET_SOFT if re.fullmatch(self.KEYWORDS, tok) else TEXT
                    self.text((cx, y), tok, f, color)
                    cx += self.length(tok, f)
            y += step
        self.protect(x, top, x + width, top + h, pad=4)
        return top + h

    # --- images et effets ---
    def shot(self, path, x, y, w, h=None, radius=14, crop_top=0, glitch=True):
        """Capture encadrée, protégée des déchirures. Le glitch touche le cadre, pas l'image."""
        im = Image.open(path).convert("RGB")
        scale = w * self.s / im.width
        im = im.resize((int(w * self.s), int(im.height * scale)), Image.LANCZOS)
        if h is not None:
            top = int(crop_top * self.s)
            im = im.crop((0, top, im.width, top + int(h * self.s)))
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=radius * self.s, fill=255)
        if glitch:
            # Cadre dédoublé : deux contours décalés, violet et vert, derrière la capture.
            for (dx, dy), color in [((-10, 8), VIOLET), ((10, -8), GREEN)]:
                self.d.rounded_rectangle(
                    [(x + dx) * self.s, (y + dy) * self.s, (x + dx) * self.s + im.width, (y + dy) * self.s + im.height],
                    radius=radius * self.s, outline=color, width=2 * self.s,
                )
        self.img.paste(im, (int(x * self.s), int(y * self.s)), mask)
        self.protect(x, y, x + im.width / self.s, y + im.height / self.s, pad=12)
        self.d.rounded_rectangle(
            [x * self.s, y * self.s, x * self.s + im.width, y * self.s + im.height], radius=radius * self.s, outline=LINE, width=3 * self.s
        )
        return y + im.height / self.s

    def tear(self, y, h, dx, color=VIOLET, alpha=0.28):
        """Déchirure : une bande décalée et teintée, comme la couche d'écran du site.
        Appliquée au rendu, derrière les zones protégées."""
        self.tears.append((y, h, dx, color, alpha))

    def _apply_tears(self):
        s = self.s
        saved = [(box, self.img.crop(box)) for box in self.protected]
        for y, h, dx, color, alpha in self.tears:
            box = (0, int(y * s), self.w * s, int((y + h) * s))
            band = self.img.crop(box)
            band = Image.blend(band, Image.new("RGB", band.size, color), alpha)
            self.img.paste(band, (int(dx * s), int(y * s)))
        for box, piece in saved:
            self.img.paste(piece, box[:2])
        self.tears = []

    def globe(self, cx, cy, r, spin=-8, bright=(18, 120, 82), pulse=True):
        s = self.s
        front, back, origin = globe_segments(r * s, cx * s, cy * s, spin=spin)
        for a, b in back:
            self.d.line([a, b], fill=(6, 40, 27), width=1 * s)
        for a, b in front:
            self.d.line([a, b], fill=bright, width=max(1, int(1.4 * s)))
        ox, oy, oz = origin
        if oz > 0 and pulse:
            self.d.ellipse([ox - 8 * s, oy - 8 * s, ox + 8 * s, oy + 8 * s], fill=GREEN)
            for k, rr in enumerate((28, 56, 86)):
                c = tuple(int(v * (1 - k * 0.3)) for v in GREEN)
                self.d.ellipse([ox - rr * s, oy - rr * s, ox + rr * s, oy + rr * s], outline=c, width=2 * s)

    def render(self) -> Image.Image:
        self._apply_tears()
        taille = (self.w * self.sortie, self.h * self.sortie)
        return self.img if self.img.size == taille else self.img.resize(taille, Image.LANCZOS)

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        out = self.render()
        out.save(path, optimize=True)
        return out
