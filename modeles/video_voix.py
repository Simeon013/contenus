"""La mécanique commune aux vidéos avec voix : le calage sur la voix, les formats, l'habillage, la maquette, le rendu.

Une vidéo = un `Film` (le texte parlé, les titres) et une fonction par scène. Le style reste propre à chaque vidéo
(règle « jamais deux vidéos pareilles » de docs/ton.md) ; seule la mécanique est ici.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import voix as _voix  # noqa: E402
from animation import adoucir, video  # noqa: E402
from content_kit import MUTED, ROOT, WHITE, Canvas  # noqa: E402

AMBRE = (242, 184, 75)
AVANT, PAUSE = 0.5, 0.75
FORMATS = {"4x5": dict(W=1080, H=1350, tag=140, titre=186, px=58, haut=350, bas=1190),
           "9x16": dict(W=1080, H=1920, tag=250, titre=300, px=70, haut=540, bas=1640)}


def p(t, debut, duree=0.45):
    """0 avant `debut`, 1 après `debut + duree`, en douceur."""
    return adoucir((t - debut) / duree) if t > debut else 0.0


def fondu(c, q):
    return tuple(int(v * max(0.0, min(1.0, q))) for v in c)


def mix(a, b, q):
    q = max(0.0, min(1.0, q))
    return tuple(int(x + (y - x) * q) for x, y in zip(a, b))


def entre(a, b, q):
    return a + (b - a) * q


def poly(c, pts, coul):
    c.d.polygon([tuple(v * c.s for v in a) for a in pts], fill=coul)


def trait(c, pts, coul, larg=4):
    c.d.line([tuple(v * c.s for v in a) for a in pts], fill=coul, width=max(1, round(larg * c.s)), joint="curve")


def fleche(c, x0, y0, x1, y1, coul, larg=7, tete=20):
    if not any(coul):                                       # pas encore apparue
        return
    a = math.atan2(y1 - y0, x1 - x0)
    trait(c, [(x0, y0), (x1 - tete * 0.4 * math.cos(a), y1 - tete * 0.4 * math.sin(a))], coul, larg)
    poly(c, [(x1 + (tete if not b else tete * 0.9) * math.cos(a + b) - tete * 0.6 * math.cos(a), y1 + (tete if not b else tete * 0.9) * math.sin(a + b) - tete * 0.6 * math.sin(a)) for b in (0, 2.3, -2.3)], coul)


def croix(c, x, y, r, coul, larg=12):
    if not any(coul):                                       # pas encore apparue
        return
    trait(c, [(x - r, y - r), (x + r, y + r)], coul, larg)
    trait(c, [(x - r, y + r), (x + r, y - r)], coul, larg)


def coche(c, x, y, r, coul, larg=10):
    if not any(coul):                                       # pas encore apparue
        return
    trait(c, [(x - r, y), (x - r * 0.25, y + r * 0.7), (x + r, y - r * 0.7)], coul, larg)


def boite(c, x0, y0, x1, y1, coul=(52, 128, 98), fond=(6, 22, 16), r=18, larg=3):
    if not any(coul):
        return
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=r * c.s, fill=fond, outline=coul, width=larg * c.s)


def mot(c, x, y, texte, taille=30, coul=WHITE, q=1.0, anchor="mm", display=False, fond=None):
    """Un mot posé sur le dessin ; `fond` : une plaque sombre derrière, pour rester lisible."""
    if q <= 0:
        return
    f = c.display(taille) if display else c.mono(taille, 500)
    texte = texte.replace(" ?", "\u00a0?").replace(" !", "\u00a0!").replace(" :", "\u00a0:")
    if fond is not None:
        l = c.length(texte, f)
        x0 = x - l / 2 if anchor[0] == "m" else x - l if anchor[0] == "r" else x
        c.d.rounded_rectangle(c._p(x0 - 14, y - taille * 0.78, x0 + l + 14, y + taille * 0.78), radius=10 * c.s, fill=fondu(fond, q))
    c.text((x, y), texte, f, fondu(coul, q), anchor=anchor)


class Film:
    def __init__(self, dossier, cle, tag, textes, titres, entete="LE SAVIEZ-VOUS"):
        self.OUT = ROOT / "calendrier" / dossier
        self.cle, self.tag, self.VOIX, self.TITRES, self.entete = cle, tag, textes, titres, entete
        self.WAV, self.MOTS = self.OUT / f"voix-{cle}.wav", self.OUT / f"voix-{cle}-mots.json"
        self.scenes, self.bande_son, self.instants, self.m = [], None, [], 84
        if self.MOTS.exists():
            self._I = _voix.instants(textes, json.loads(self.MOTS.read_text(encoding="utf-8")))
            self.DUREE = AVANT + _voix.duree(self.WAV) + 2.0
        else:                                               # avant la voix : environ 17 caractères par seconde
            d = [len(t) / 17 + 0.5 for t in textes]
            self._I = [(lambda x, d0=sum(d[:k]) + PAUSE * k, k=k: d0 + x / len(textes[k]) * d[k]) for k in range(len(textes))]
            self.DUREE = AVANT + sum(d) + PAUSE * len(textes) + 1.5
        self.DEBUTS = [AVANT + f(0) for f in self._I]
        self.regler("9x16")

    def regler(self, nom):
        self.nom, self.F = nom, FORMATS[nom]
        self.W, self.H = self.F["W"], self.F["H"]
        self.X0, self.X1 = self.m, self.W - self.m
        self.grand = self.H > 1400
        self.h = self.F["bas"] - self.F["haut"]

    def quand(self, k, extrait):
        return AVANT + self._I[k](self.VOIX[k].index(extrait))

    def Y(self, v):
        """Une hauteur dans la zone de dessin : 0 en haut, 1 en bas."""
        return self.F["haut"] + v * self.h

    def ou(self, a, b):
        """Une valeur pour le 9:16, une autre pour le 4:5."""
        return a if self.grand else b

    def image(self, t, sous_titre=False):
        k = max([0] + [i for i, d in enumerate(self.DEBUTS) if t >= d - PAUSE / 2])
        c = Canvas(self.W, self.H, s=1 if sous_titre else 2)
        c.header(70, self.entete, f"{k + 1:02d}/{len(self.VOIX):02d}")
        self.scenes[k](c, t)
        c.tag((c.m, self.F["tag"]), self.tag)
        c.para((c.m, self.F["titre"]), self.TITRES[k].replace(" ?", "\u00a0?").replace(" :", "\u00a0:"), c.display(self.F["px"]), fill=WHITE, leading=1.1, glitch=True, slice=0, width=self.W - 2 * c.m)
        if sous_titre:
            c.d.rectangle(c._p(0, 1668, self.W, 1880), fill=(0, 0, 0))
            c.para((c.m, 1688), "voix : " + self.VOIX[k], c.mono(25), fill=AMBRE, width=self.W - 2 * c.m, leading=1.35)
            return c.render()
        c.footer(self.H - 70, right="voix générée par IA" if k == len(self.VOIX) - 1 else "")
        return c.render()

    def lancer(self, args):
        """`planche sortie.png [4x5]`, `maquette sortie.mp4`, `son`, ou rien (les deux vidéos)."""
        if args[:1] == ["planche"]:
            self.regler(args[2] if len(args) > 2 else "9x16")
            h, col = 405 * self.H // self.W, 4
            im = Image.new("RGB", (405 * col, h * math.ceil(len(self.instants) / col)))
            for i, (k, extrait, plus) in enumerate(self.instants):
                t = plus if extrait is None else self.quand(k, extrait) + plus
                im.paste(self.image(t).resize((405, h)), (405 * (i % col), h * (i // col)))
            im.save(args[1])
        elif args[:1] == ["maquette"]:
            video(lambda t: self.image(t, True).resize((720, 1280)), self.DUREE, Path(args[1]), fps=15)
            print(f"{self.DUREE:.0f} s")
        else:
            import son
            seul = args[:1] == ["son"]
            for nom in args[seul:] or list(FORMATS):
                self.regler(nom)
                sortie, wav = self.OUT / f"{self.cle}-voix-{nom}.mp4", self.OUT / f"bande-{nom}.wav"
                if not seul:
                    video(self.image, self.DUREE, sortie)
                musique, effets = self.bande_son(son)
                v = _voix.charger(self.WAV, son.TAUX)
                e = [(a, x * 0.45) for a, x in effets] + [(AVANT, v * 0.8 / (np.abs(v).max() or 1) / son.EFFETS)]
                db, son.MUSIQUE_DB = son.MUSIQUE_DB, son.MUSIQUE_DB - 9
                piste = son.mixer(self.DUREE, musique, e)
                son.MUSIQUE_DB = db
                son.ecrire_wav(wav, piste)
                son.ajouter_son(sortie, wav)
                wav.unlink()
                print(f"{sortie.relative_to(ROOT)} ({self.DUREE:.0f} s)")


# ---------- incliner un dessin à plat ----------
def incliner(c, dessin, l, h, coins, q=1.0, net=1.5):
    """Dessine à plat avec `dessin(canvas)` sur une feuille de l × h, puis la pose en perspective sur `coins`
    (haut gauche, haut droit, bas droit, bas gauche). `dessin` renvoie le masque (« L ») de ce qui est opaque, ou None."""
    s = max(1, round(c.s * net))
    f = Canvas(2, 2, s=1)
    f.s = s
    f.img = Image.new("RGB", (round(l * s), round(h * s)))
    from PIL import ImageDraw
    f.d = ImageDraw.Draw(f.img)
    m = dessin(f) or Image.new("L", f.img.size, 255)
    xs, ys = [a * c.s for a, _ in coins], [b * c.s for _, b in coins]
    x0, y0, x1, y1 = math.floor(min(xs)), math.floor(min(ys)), math.ceil(max(xs)), math.ceil(max(ys))
    src = [(0, 0), (f.img.width, 0), (f.img.width, f.img.height), (0, f.img.height)]
    A, B = [], []
    for (u, v), (x, y) in zip(src, zip(xs, ys)):
        x, y = x - x0, y - y0
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        B += [u, v]
    k = np.linalg.solve(np.array(A, float), np.array(B, float))
    t = (x1 - x0, y1 - y0)
    im = f.img.transform(t, Image.PERSPECTIVE, k, Image.BICUBIC)
    m = m.transform(t, Image.PERSPECTIVE, k, Image.BICUBIC)
    if q < 1:
        m = m.point(lambda v: int(v * q))
    c.img.paste(im, (x0, y0), m)
