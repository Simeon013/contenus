"""Vidéo avec voix du 6 janvier 2027 : pourquoi le clavier commence par A Z E R T Y.

    python modeles/anim_azerty.py                            # les deux vidéos (ou un format : 4x5, 9x16)
    python modeles/anim_azerty.py son                        # refait seulement la bande-son
    python modeles/anim_azerty.py planche sortie.png [4x5]   # une image par moment clé
    python modeles/anim_azerty.py maquette sortie.mp4        # 9:16 muette, le texte de la voix en bas

Style « les touches déménagent » (nouveau) : les 26 mêmes touches du début à la fin ; elles changent de place d'un clavier à
l'autre (téléphone, première machine, QWERTY, AZERTY, téléphone). Au milieu, la mécanique : une tige, puis deux qui se
coincent, puis le morse.
La vidéo suit la voix (voix-azerty-mots.json). Ambiance sonore « saloon » (nouvelle) et bruits de machine à écrire.
Remplace le carrousel du même sujet (Siméon, 22/12 : plus de vidéos avec voix).
La machine est redessinée d'après une gravure d'époque (Siméon, 23/12 : « un peu mal modélisée, on peut mieux faire »).
Faits : Smithsonian Magazine (« Fact or Fiction? The Legend of the QWERTY Keyboard » : brevet de 1868, clavier
alphabétique, Remington en 1874 ; la thèse des tiges coincées est contestée ; Yasuoka, université de Kyoto, 2011 :
l'influence des télégraphistes, le Z du morse américain « ··· · » se confondait avec SE) ; Wikipédia (Sholes and
Glidden, QWERTY : deux rangées N-Z puis A-M en 1868 ; les tiges frappent par-dessous) ; Wikipédia FR (AZERTY : fin du
XIXe siècle, « son auteur et les raisons de sa création sont inconnus ») ; AFNOR, NF Z71-300 (2019).
"""

import json
import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import voix as _voix  # noqa: E402
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-06-saviez-vous-azerty"
AMBRE = (242, 184, 75)
PAPIER = (222, 232, 226)

VOIX = [
    "Regarde ton clavier : A, Z, E, R, T, Y. Pourquoi pas A, B, C, D ? Pour comprendre, il faut remonter cent cinquante ans en arrière.",
    "Fin des années 1860, aux États-Unis. Christopher Sholes invente une machine à écrire. Et sur ses premiers claviers, les lettres se suivent… dans l'ordre de l'alphabet.",
    "Sa mécanique est simple. Tu appuies sur une touche : une tige de métal se lève, avec une lettre au bout. Elle tape sur le papier… et elle retombe.",
    "On raconte souvent que les tiges voisines se coinçaient, quand on tapait trop vite. On aurait donc éloigné certaines lettres. C'est possible… mais des chercheurs en doutent. Leur piste : les télégraphistes. En morse américain, le Z ressemblait à S, E. Alors on aurait mis ces trois touches côte à côte.",
    "Ce qui est sûr, c'est que d'essai en essai, les lettres déménagent. Dans les années 1870, la machine est vendue par Remington. Et son clavier commence par Q, W, E, R, T, Y.",
    "À la fin du siècle, la France l'adapte. Le A et le Z montent. Le Q et le W descendent. Et le M change de ligne. Voilà l'AZERTY. Qui l'a décidé, et pourquoi ? Personne ne le sait.",
    "Puis arrivent les ordinateurs, et les téléphones. Plus de tiges, plus rien à coincer. Mais tout le monde avait déjà cet ordre dans les doigts. Alors on l'a gardé.",
    "En 2019, la France a même publié un AZERTY amélioré, pour taper facilement les majuscules avec accent. Tu ne l'as sans doute jamais vu. Une vieille habitude… ça ne se change pas en un jour.",
]
TITRES = ["Pourquoi pas A B C D ?", "Au début, c'était l'alphabet", "Une touche, une tige", "Des tiges qui se coincent ?",
          "Les lettres déménagent", "La France l'adapte", "Plus de tiges, même clavier", "Et l'AZERTY amélioré ?"]
WAV, MOTS = OUT / "voix-azerty.wav", OUT / "voix-azerty-mots.json"
AVANT, PAUSE = 0.5, 0.75
if MOTS.exists():
    _I = _voix.instants(VOIX, json.loads(MOTS.read_text(encoding="utf-8")))
    DUREE = AVANT + _voix.duree(WAV) + 2.0
else:                                            # avant la voix : environ 16,5 caractères par seconde
    _D = [len(t) / 16.5 + 0.5 for t in VOIX]
    _I = [(lambda x, d0=sum(_D[:k]) + PAUSE * k, k=k: d0 + x / len(VOIX[k]) * _D[k]) for k in range(len(VOIX))]
    DUREE = AVANT + sum(_D) + PAUSE * len(VOIX) + 1.5
DEBUTS = [AVANT + f(0) for f in _I]

FORMATS = {"4x5": dict(W=1080, H=1350, tag=140, titre=186, px=58, haut=330, bas=1200),
           "9x16": dict(W=1080, H=1920, tag=250, titre=300, px=70, haut=500, bas=1640)}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("9x16")


def quand(k, extrait):
    return AVANT + _I[k](VOIX[k].index(extrait))


def p(t, debut, duree=0.45):
    return adoucir((t - debut) / duree) if t > debut else 0.0


def doux(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def fondu(c, q):
    return tuple(int(v * max(0.0, min(1.0, q))) for v in c)


def mix(a, b, q):
    q = max(0.0, min(1.0, q))
    return tuple(int(x + (y - x) * q) for x, y in zip(a, b))


def Y(v):
    return F["haut"] + v * (F["bas"] - F["haut"])


def poly(c, pts, fond, trait=None, l=3):
    q = [tuple(c._p(*a)) for a in pts]
    c.d.polygon(q, fill=fond)
    if trait:
        c.d.line(q + q[:2], fill=trait, width=int(l * c.s), joint="curve")


# ---------- les claviers : pour chaque lettre, (x, y, taille, arrondi) ----------
LETTRES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
AZERTY = ("AZERTYUIOP", "QSDFGHJKLM", "WXCVBN")
QWERTY = ("QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM")


def disposer(rangees, cx, y0, taille, ecart, arrondi, pas_y=None, decale=0.0, centre=True):
    sortie, pas = {}, taille + ecart
    for r, ligne in enumerate(rangees):
        larg = len(ligne) * pas - ecart
        x0 = cx - larg / 2 if centre else cx
        for i, l in enumerate(ligne):
            sortie[l] = (x0 + taille / 2 + i * pas + decale * r, y0 + r * (pas_y or pas), taille, arrondi)
    return sortie


def tel_boite():
    h = min(F["bas"] - F["haut"], 1010)
    return W / 2, F["haut"] + h / 2 + (F["bas"] - F["haut"] - h) * 0.35, h


def clavier_telephone(rangees=AZERTY):
    cx, cy, h = tel_boite()
    l = h / 2.1 * 0.90
    taille = l / 10 * 0.86
    return disposer(rangees, cx, cy + h * 0.205, taille, l / 10 * 0.14, 0.18, pas_y=taille * 1.42)


def machine_y():
    return Y(0.15) if F["H"] > 1400 else Y(0.10)


def echelle():
    """La taille de la machine : plus petite dans le format 4:5, pour laisser la place au texte dessous."""
    return 1.0 if F["H"] > 1400 else 0.80


class Reduit:
    """Le canevas vu à une autre échelle, autour du haut de la machine."""

    def __init__(self, c):
        self.c, self.d, self.s, self.k = c, c.d, c.s, echelle()

    def _p(self, *v):
        y0 = machine_y()
        return [((W / 2 + (x - W / 2) * self.k) if i % 2 == 0 else (y0 + (x - y0) * self.k)) * self.s for i, x in enumerate(v)]


# Les rangées sont centrées et au même pas, comme sur un clavier de téléphone : tout reste aligné.
ESSAI_1870 = ("AEIYUO", "BCDFGHJKLM", "ZXWVTSRQPN")       # les lettres de l'essai d'avril 1870 (Yasuoka, via Wikipédia)


def sur_machine(rangees, y=(488, 556, 624), pas=69, taille=60):
    k, sortie = echelle(), {}
    for r, ligne in enumerate(rangees):
        for i, l in enumerate(ligne):
            sortie[l] = (W / 2 + (i - (len(ligne) - 1) / 2) * pas * k, machine_y() + y[r] * k, taille * k, 0.5)
    return sortie


def clavier_alphabet():
    """Deux rangées, comme un piano : la seconde moitié de l'alphabet en haut, la première en bas."""
    return sur_machine(("NOPQRSTUVWXYZ", "ABCDEFGHIJKLM"), (518, 590), 54, 48)


def clavier_1870():
    return sur_machine(ESSAI_1870)


def clavier_qwerty():
    return sur_machine(QWERTY)


def clavier_azerty():
    return sur_machine(AZERTY)


def ordi_boite():
    """La place de l'ordinateur portable : centre, haut, largeur du capot."""
    return (W / 2, Y(0.06), 820) if F["H"] > 1400 else (W / 2, Y(0.05), 700)


@lru_cache(maxsize=None)
def _touches_ordi(boite):
    return Canvas(W, H, s=1).ordinateur(*boite)["touches"]


def clavier_ordi():
    """Les lettres, posées sur les touches de l'ordinateur de référence (Canvas.ordinateur)."""
    return {l: (x, y, h * 1.06, 0.16) for l, (x, y, h) in _touches_ordi(ordi_boite()).items()}


def clavier_norme():
    return disposer(AZERTY, W / 2 - 18, Y(0.42) if F["H"] > 1400 else Y(0.36), 74, 10, 0.16, decale=20)


def entre(a, b, q):
    """Le même clavier qui glisse d'un endroit à un autre, d'un bloc."""
    g = doux(q)
    return {l: tuple(x + (y - x) * g for x, y in zip(a[l], b[l])) for l in LETTRES}


def balayage(c, a, b, q):
    """D'une disposition à l'autre sans désordre : une ligne de lumière traverse le clavier de la machine ; devant elle,
    l'ancien clavier ; derrière elle, le nouveau, dont les touches se lèvent une à une. Rien ne bouge, rien ne se croise."""
    if q <= 0 or q >= 1:
        return a if q <= 0 else b
    k, sortie = echelle(), []
    front = W / 2 + (-440 + 880 * q) * k
    for clavier, sens in ((a, 1), (b, -1)):
        for l, (x, y, t, r) in clavier.items():
            s = max(0.0, min(1.0, (x - front) * sens / (56 * k)))
            if s > 0.06:
                sortie.append((l, (x, y, t * (s * s * (3 - 2 * s)), r), 1.0))
    y0, d = machine_y(), (front - W / 2) / k
    for larg, f in ((26, 0.10), (12, 0.25), (3, 1.0)):
        haut, bas = 446, 664
        while haut < bas and abs(d) > lit(haut) - 8:             # la ligne reste dans le lit du clavier
            haut += 6
        if haut < bas:
            c.d.rectangle(c._p(front - larg * k / 2, y0 + haut * k, front + larg * k / 2, y0 + bas * k), fill=fondu(GREEN, f))
    return sortie


def touches(c, clavier, vedettes=None, q=1.0, couleur=GREEN, enfonce=None):
    """Dessine les touches. Rondes sur la machine (une pastille bombée, cerclée de métal), carrées ailleurs."""
    vedettes = vedettes or {}
    liste = [(l, g, 1.0) for l, g in clavier.items()] if isinstance(clavier, dict) else clavier
    for l, (x, y, t, r), larg in sorted(liste, key=lambda e: e[0] in vedettes):       # les vedettes par-dessus
        coul, fort, a = vedettes.get(l, couleur), l in vedettes, t / 2
        w = a * larg
        if r > 0.42:
            ep = 0 if enfonce == l else t * 0.15                                     # l'épaisseur visible sous la pastille
            yy = y + (t * 0.12 if enfonce == l else 0)
            c.d.ellipse(c._p(x - w * 1.06, yy - a * 0.80 + ep + t * 0.10, x + w * 1.06, yy + a * 1.02 + ep + t * 0.06), fill=(0, 0, 0))
            c.d.ellipse(c._p(x - w, yy - a * 0.94 + ep, x + w, yy + a * 0.94 + ep), fill=fondu(mix((18, 66, 48), coul, 0.25 if fort else 0), q))
            c.d.ellipse(c._p(x - w, yy - a * 0.94, x + w, yy + a * 0.94), fill=fondu(coul if fort else (112, 206, 166), q))
            b = max(2.2, t * 0.055)
            if w > b * 1.5:
                c.d.ellipse(c._p(x - w + b, yy - a * 0.94 + b, x + w - b, yy + a * 0.94 - b), fill=fondu(mix((8, 34, 24), coul, 0.20 if fort else 0.02), q))
        else:
            yy = y + (6 if enfonce == l else 0)
            c.d.rounded_rectangle(c._p(x - w, yy - a, x + w, yy + a), radius=max(1, int(min(t * r, w) * c.s)), fill=fondu(mix((6, 24, 17), coul, 0.22 if fort else 0.05), q),
                                  outline=fondu(coul if fort else mix((36, 116, 85), coul, 0.25), q), width=max(1, int((3 if fort else 2) * c.s)))
        if larg > 0.55:
            c.text((x, yy), l, c.display(max(10, int(t * 0.52))), fondu(coul if fort else WHITE, q), anchor="mm")


# ---------- la machine à écrire ----------
OR = (196, 158, 84)                              # les filets dorés du coffre


def lit(y):
    """La demi-largeur du clavier à la hauteur y (dans le repère de la machine) : il s'élargit en venant vers nous."""
    return 338 + (y - 440) / 250 * 92


def volute(c, x, y, r, sx, sy, coul):
    """Une volute dorée, comme les décors peints du coffre."""
    pts = []
    for i in range(34):
        a, q = i / 33 * 3.4 * math.pi, 1 - i / 33 * 0.86
        pts.append((x + sx * (r - r * q * math.cos(a)), y + sy * (r - r * q * math.sin(a))))
    c.d.line([v for z in pts for v in c._p(*z)], fill=coul, width=max(1, int(2.4 * c.s)), joint="curve")


def fleur(c, x, y, r, coul, coeur):
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        px, py = x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a)
        c.d.ellipse(c._p(px - r * 0.36, py - r * 0.36, px + r * 0.36, py + r * 0.36), fill=fondu(coul, 0.45), outline=coul, width=max(1, int(1.6 * c.s)))
    c.d.ellipse(c._p(x - r * 0.26, y - r * 0.26, x + r * 0.26, y + r * 0.26), fill=coeur)
    for s in (-1, 1):
        c.d.line(c._p(x + s * r * 1.05, y + r * 0.25, x + s * r * 1.9, y + r * 0.62), fill=coul, width=max(1, int(2 * c.s)))


def machine(c, q=1.0, papier="", tape=None):
    """La machine de Sholes et Glidden (Remington, 1874), redessinée d'après une gravure d'époque (Wikimedia Commons,
    « Sholesglidden2.png », domaine public) : coffre décoré, plateau, feuille tenue par deux griffes, volant à droite,
    clavier qui avance entre deux joues inclinées."""
    vrai, c = c, Reduit(c)
    y0, X = machine_y(), W / 2
    v = lambda coul: fondu(coul, q)
    P = lambda *pts: [(X + a, y0 + b) for a, b in pts]
    B = lambda a, b, d, e: c._p(X + a, y0 + b, X + d, y0 + e)
    trait, vif = v((62, 176, 130)), v((128, 226, 184))
    face, cote, dessus, noir = v((7, 30, 21)), v((4, 18, 13)), v((20, 72, 52)), v((2, 9, 6))
    fin, moyen = max(1, int(2 * c.s)), max(1, int(4 * c.s))

    # --- la feuille, son dossier et ses griffes
    poly(c, P((176, -92), (292, -100), (228, 66), (166, 66)), cote, trait, 3)
    poly(c, P((-196, -84), (184, -92), (170, 66), (-204, 66)), v((34, 50, 43)), v((176, 204, 191)), 3)
    for x in (-112, 74):
        poly(c, P((x - 7, 52), (x + 7, 52), (x + 19, -2), (x + 10, -4)), v((70, 120, 98)), trait, 2)
        c.d.rounded_rectangle(B(x - 22, 40, x + 22, 72), radius=5 * c.s, fill=dessus, outline=trait, width=fin)
    # --- le rouleau et ses molettes, sur le chariot
    c.d.rounded_rectangle(B(-262, 58, 262, 88), radius=14 * c.s, fill=dessus, outline=vif, width=fin)
    for s in (-1, 1):
        c.d.rounded_rectangle(B(s * 282 - 17, 48, s * 282 + 17, 98), radius=7 * c.s, fill=face, outline=vif, width=moyen)
        for i in range(3):
            c.d.line(B(s * 282 - 9 + i * 9, 54, s * 282 - 9 + i * 9, 92), fill=trait, width=fin)
    # --- le rail du chariot, qui dépasse à droite
    c.d.line(B(262, 84, 446, 84), fill=trait, width=moyen)
    c.d.line(B(262, 96, 446, 96), fill=trait, width=fin)
    c.d.rounded_rectangle(B(432, 66, 462, 112), radius=4 * c.s, fill=face, outline=vif, width=moyen)
    # --- le plateau : dessus, puis tranche
    poly(c, P((-352, 98), (404, 98), (446, 116), (404, 126), (-404, 126)), dessus, trait, 3)
    c.d.rounded_rectangle(B(-408, 124, 372, 146), radius=8 * c.s, fill=face, outline=vif, width=moyen)
    # --- le flanc droit du coffre et sa moulure
    poly(c, P((340, 146), (408, 128), (408, 300), (392, 330), (392, 420), (452, 470), (474, 690), (430, 690), (338, 440), (330, 430)), cote, trait, 4)
    c.d.line([z for a in P((352, 160), (352, 262), (362, 286), (396, 292)) for z in c._p(*a)], fill=v((36, 110, 80)), width=moyen, joint="curve")
    # --- la face du coffre : le bandeau du haut, puis le grand panneau
    poly(c, P((-372, 146), (342, 146), (344, 222), (-376, 222)), face, trait, 4)
    poly(c, P((-384, 222), (350, 222), (334, 434), (-346, 434)), v((6, 26, 18)), trait, 4)
    dore = v(OR)
    c.d.line([z for a in P((-352, 160), (322, 160), (324, 208), (-354, 208), (-352, 160)) for z in c._p(*a)], fill=v((92, 76, 42)), width=fin)
    c.d.line([z for a in P((-300, 240), (268, 240), (322, 284), (316, 376), (262, 416), (-276, 416), (-334, 376), (-346, 284), (-300, 240)) for z in c._p(*a)],
             fill=v((120, 98, 54)), width=fin, joint="curve")
    for x, y, sx, sy in ((-366, 234, 1, 1), (334, 234, -1, 1), (-334, 422, 1, -1), (320, 422, -1, -1)):
        volute(c, X + x, y0 + y, 27, sx, sy, dore)
        volute(c, X + x + sx * 34, y0 + y + sy * 2, 15, sx, sy, v((130, 106, 58)))
    fleur(c, X - 14, y0 + 184, 14, dore, v((240, 214, 150)))
    fleur(c, X - 14, y0 + 326, 30, dore, v((240, 214, 150)))
    c.d.ellipse(B(-22, 148, -6, 162), fill=v((210, 226, 218)))
    # --- le volant
    c.d.line(B(440, 330, 440, 560), fill=v((36, 110, 80)), width=fin)
    for r, l, coul in ((1.0, moyen, vif), (0.76, fin, trait)):
        c.d.ellipse(B(436 - 40 * r, 246 - 92 * r, 436 + 40 * r, 246 + 92 * r), fill=v((8, 34, 24)) if r == 1 else noir, outline=coul, width=l)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c.d.line(B(436, 246, 436 + 30 * math.cos(a), 246 + 68 * math.sin(a)), fill=trait, width=moyen)
    c.d.ellipse(B(424, 220, 448, 272), fill=face, outline=vif, width=moyen)
    # --- le clavier : le lit en gradins, les joues, puis le bandeau de devant
    poly(c, P((-338, 440), (334, 440), (428, 690), (-430, 690)), noir, trait, 3)
    for i in range(12):                                       # il s'éclaircit en venant vers nous
        y = 444 + i * 20.5
        poly(c, P((-lit(y) + 5, y), (lit(y) - 5, y), (lit(y + 20.5) - 5, y + 20.5), (-lit(y + 20.5) + 5, y + 20.5)), v(mix((2, 8, 6), (7, 28, 20), i / 11)))
    c.d.rounded_rectangle(B(-206, 668, 206, 688), radius=9 * c.s, fill=v((18, 66, 48)), outline=v((112, 206, 166)), width=fin)
    for s in (-1, 1):
        poly(c, P((s * 352, 424), (s * 334, 440), (s * 428, 690), (s * 474, 690), (s * 460, 640)), v((16, 60, 43)), vif, 3)
    poly(c, P((-478, 690), (478, 690), (478, 752), (-478, 752)), face, vif, 4)
    c.d.rounded_rectangle(B(-438, 704, 438, 738), radius=8 * c.s, outline=v((120, 98, 54)), width=fin)
    for s in (-1, 1):
        volute(c, X + s * 462, y0 + 706, 15, -s, 1, dore)
    c.d.rounded_rectangle(B(-488, 752, 488, 768), radius=5 * c.s, fill=dessus, outline=trait, width=fin)
    vrai.protect(X - 488 * echelle(), y0 - 100 * echelle(), X + 488 * echelle(), y0 + 768 * echelle(), pad=4)


# ---------- les scènes ----------
def ecran_message(c, t, texte, tape):
    """Le téléphone et une messagerie ; renvoie sa géométrie."""
    cx, cy, h = tel_boite()

    def dedans(x0, y0, x1, y1):
        c.d.rectangle(c._p(x0 + 4, cy + h * 0.145, x1 - 4, y1 - 14), fill=(4, 15, 11))
        c.d.line(c._p(x0 + 4, cy + h * 0.145, x1 - 4, cy + h * 0.145), fill=(24, 84, 61), width=2 * c.s)
        for i, (l, moi) in enumerate(((0.62, False), (0.48, True), (0.70, False))):
            w, yy = (x1 - x0) * l, y0 + 34 + i * 74
            xa = x1 - 20 - w if moi else x0 + 20
            c.d.rounded_rectangle(c._p(xa, yy, xa + w, yy + 52), radius=16 * c.s, fill=(16, 60, 44) if moi else (12, 34, 27))
        c.d.rounded_rectangle(c._p(x0 + 18, cy + h * 0.075, x1 - 18, cy + h * 0.128), radius=20 * c.s, outline=(40, 120, 90), width=2 * c.s)
        c.text((x0 + 38, cy + h * 0.1015), texte, c.mono(max(20, int(h * 0.026)), 500), WHITE, anchor="lm")
        if int(t * 2) % 2:
            xc = x0 + 42 + c.length(texte, c.mono(max(20, int(h * 0.026)), 500))
            c.d.rectangle(c._p(xc, cy + h * 0.088, xc + 3, cy + h * 0.115), fill=GREEN)

    c.telephone(cx, cy, h, contenu=dedans)
    return cx, cy, h


def scene_question(c, t):
    k = clavier_telephone()
    noms = "AZERTY"
    tap = [quand(0, x) for x in ("A, Z", "Z, E", "E, R", "R, T", "T, Y", "Y. P")]
    n = sum(t >= x for x in tap) if t > 0.05 else 6           # la première image montre AZERTY (miniature)
    ecran_message(c, t, noms[:n], None)
    b = quand(0, "Pourquoi")
    ved = {l: AMBRE for l in noms[:n]}
    if t > b:
        ved = {l: RED for l in "ABCD"}
    touches(c, k, ved, enfonce=noms[n - 1] if 0 < n and t < tap[min(5, n - 1)] + 0.12 else None)
    q = p(t, b)
    if q:
        cx, cy, h = tel_boite()
        c.d.rounded_rectangle(c._p(cx - 330, cy - h * 0.17, cx + 330, cy - h * 0.17 + 150), radius=18 * c.s, fill=(8, 18, 14), outline=fondu(AMBRE, q), width=4 * c.s)
        c.text((cx, cy - h * 0.17 + 75), "A B C D ?", c.display(92), fondu(AMBRE, q), anchor="mm")


def scene_alphabet(c, t):
    d = DEBUTS[1] - PAUSE / 2
    q = p(t, d, 0.8)
    machine(c, q, "abcdefgh"[:0])
    b = quand(1, "les lettres se suivent")
    k = balayage(c, {}, clavier_alphabet(), (t - d - 0.4) / 1.5)
    ved = {}
    if t > b:                                                  # l'alphabet s'allume, lettre après lettre
        n = int((t - b) / 0.085)
        ved = {l: AMBRE for l in LETTRES[:n]}
    touches(c, k, ved)
    e = p(t, quand(1, "Christopher"))
    if e:
        y = machine_y() + 800 * echelle()
        c.text((W / 2, y), "Christopher Latham Sholes", c.display(46), fondu(WHITE, e), anchor="ma")
        c.text((W / 2, y + 62), "fin des années 1860 (dessin : le modèle de 1874)", c.mono(27), fondu(MUTED, e), anchor="ma")


def tige(c, pivot, longueur, angle, lettre, coul, epais=12):
    """Une tige de métal qui tourne autour de son pivot, une lettre au bout."""
    a = math.radians(angle)
    x, y = pivot[0] + longueur * math.cos(a), pivot[1] - longueur * math.sin(a)
    c.d.line(c._p(*pivot, x, y), fill=coul, width=int(epais * c.s))
    c.d.ellipse(c._p(pivot[0] - 15, pivot[1] - 15, pivot[0] + 15, pivot[1] + 15), fill=(6, 24, 17), outline=coul, width=4 * c.s)
    c.d.rounded_rectangle(c._p(x - 32, y - 32, x + 32, y + 32), radius=8 * c.s, fill=(8, 30, 21), outline=coul, width=4 * c.s)
    c.text((x, y), lettre, c.display(42), coul, anchor="mm")
    return x, y


def rouleau(c, x, y, r):
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=(10, 40, 29), outline=(52, 150, 110), width=4 * c.s)
    c.d.ellipse(c._p(x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3), fill=(52, 150, 110))
    c.d.arc(c._p(x - r - 8, y - r - 8, x + r + 8, y + r + 8), 20, 200, fill=PAPIER, width=7 * c.s)
    c.d.line(c._p(x + (r + 8) * math.cos(math.radians(200)), y + (r + 8) * math.sin(math.radians(200)), x - r - 40, y - r - 90), fill=PAPIER, width=7 * c.s)


def bouton_touche(c, x, y, l, bas, coul):
    c.d.line(c._p(x, y + bas + 40, x, y + 130), fill=(52, 150, 110), width=8 * c.s)
    c.d.ellipse(c._p(x - 52, y - 52 + bas, x + 52, y + 52 + bas), fill=(8, 30, 21), outline=coul, width=5 * c.s)
    c.text((x, y + bas), l, c.display(56), coul, anchor="mm")


def scene_tige(c, t):
    """Vue de côté : la touche, le levier, la tige, le rouleau et sa feuille."""
    a, b, d = quand(2, "Tu appuies"), quand(2, "une tige"), quand(2, "Elle tape")
    r = quand(2, "et elle retombe")
    appui = p(t, a, 0.25) * (1 - p(t, r, 0.3))
    leve = p(t, b, d - b) * (1 - p(t, r, 0.5))
    y0 = Y(0.06)
    k = min(1.0, (Y(1) - Y(0)) / 1140)
    ex, ey = 640, y0 + 190 * k + 20
    rouleau(c, ex, ey, 92)
    pivot = (640, y0 + 660 * k)
    lon = pivot[1] - ey - 92 - 42
    x, y = tige(c, pivot, lon, 178 - 88 * leve, "S", AMBRE if leve > 0.05 else GREEN)
    # la touche et son levier
    tx, ty = 230, y0 + 800 * k
    bouton_touche(c, tx, ty, "S", 34 * appui, AMBRE if appui else GREEN)
    lv = ty + 130
    c.d.line(c._p(tx, lv + 34 * appui, 430, lv), fill=(52, 150, 110), width=10 * c.s)
    c.d.line(c._p(430, lv, pivot[0], lv - 40 * appui), fill=(52, 150, 110), width=10 * c.s)
    c.d.line(c._p(pivot[0], lv - 40 * appui, pivot[0], pivot[1] + 14), fill=(52, 150, 110), width=6 * c.s)
    poly(c, ((430, lv), (412, lv + 34), (448, lv + 34)), (52, 150, 110))
    frappe = p(t, d, 0.15)
    if frappe and t < d + 0.5:
        for i in range(8):
            an = i * math.pi / 4
            c.d.line(c._p(ex + 50 * math.cos(an), ey + 104 + 30 * math.sin(an), ex + 82 * math.cos(an), ey + 104 + 52 * math.sin(an)), fill=AMBRE, width=5 * c.s)
    for lab, x1, y1, q, coul in (("la touche", tx, ty - 92, p(t, a), WHITE), ("la tige", 420, pivot[1] - 60, p(t, b), AMBRE), ("le papier", ex + 220, ey - 20, p(t, d), WHITE)):
        if q:
            c.text((x1, y1), lab, c.mono(34, 500), fondu(coul, q), anchor="mm")
    if frappe:                                                 # le résultat, sur une feuille agrandie
        q = p(t, d + 0.2)
        x0, yb = 800, y0 + 430 * k
        c.d.rectangle(c._p(x0, yb, x0 + 190, yb + 230), fill=fondu((30, 44, 38), q), outline=fondu(PAPIER, q), width=3 * c.s)
        c.text((x0 + 95, yb + 115), "S", c.display(130), fondu(PAPIER, q), anchor="mm")


def scene_coince(c, t):
    b, e = quand(3, "se coinçaient"), quand(3, "On aurait")
    m, n = quand(3, "mais des chercheurs"), quand(3, "Leur piste")
    y0 = Y(0.0) if F["H"] > 1400 else Y(0.05)
    k = min(1.0, (Y(1) - Y(0)) / 1140)
    # les deux tiges voisines montent ensemble et se croisent
    cx, py = W / 2, y0 + 560 * k
    v = p(t, quand(3, "les tiges voisines"), b - quand(3, "les tiges voisines") + 0.1)
    coul = mix(GREEN, RED, p(t, b, 0.2))
    secoue = 5 * math.sin(t * 40) if b < t < b + 0.7 else 0
    ecarte = p(t, e, 0.8)
    if t < n:
        rouleau(c, cx, y0 + 110 * k + 10, 78)
        ang = 34 * (1 - v)
        dx = 60 + 190 * ecarte
        coul2 = mix(coul, GREEN, ecarte)
        lon = py - (y0 + 110 * k + 10) - 78 - 60
        bas = 1 - 0.75 * ecarte
        tige(c, (cx - dx, py), lon * 0.98, 90 + ang * 1.6 - 11 * v * bas + secoue * 0.3 + 34 * ecarte, "T", coul2)
        tige(c, (cx + dx, py), lon * 0.98, 90 - ang * 1.6 + 11 * v * bas + secoue * 0.3 - 34 * ecarte, "H", coul2)
        if b < t < e + 0.1:
            c.text((cx, py + 70), "coincées !", c.display(64), RED, anchor="ma")
        if ecarte:
            c.text((cx, py + 70), "éloignées ?", c.display(64), fondu(GREEN, ecarte), anchor="ma")
    q = p(t, m)
    if q:
        yb = py + max(176, 190 * k) if t < n else y0 + 20
        g = p(t, n, 0.6)
        yb = (py + max(176, 190 * k)) * (1 - g) + (y0 + 10) * g if t >= n else py + max(176, 190 * k)
        c.d.rounded_rectangle(c._p(c.m, yb, W - c.m, yb + 128), radius=14 * c.s, fill=fondu((36, 26, 6), q), outline=fondu(AMBRE, q), width=4 * c.s)
        c.text((W / 2, yb + 64), "Rien de prouvé : ça fait débat", c.display(46), fondu(AMBRE, q), anchor="mm")
    g = p(t, n + 0.3)
    if g and k < 1:
        y0 -= 40
    if g:                                                      # le télégraphiste : un manipulateur et du morse
        yb = y0 + 190
        appui = 1 if int((t - n) * 5) % 5 in (0, 2, 3) else 0
        by = yb + max(250, 270 * k)
        c.d.rounded_rectangle(c._p(200, by, 880, by + 46), radius=8 * c.s, fill=fondu((14, 54, 39), g), outline=fondu((52, 150, 110), g), width=4 * c.s)
        c.d.rectangle(c._p(560, by - 84, 610, by), fill=fondu((14, 54, 39), g), outline=fondu((52, 150, 110), g), width=4 * c.s)
        c.d.line(c._p(300, by - 74 + 26 * appui, 760, by - 92 - 12 * appui), fill=fondu(GREEN, g), width=16 * c.s)
        c.d.ellipse(c._p(250, by - 122 + 26 * appui, 350, by - 80 + 26 * appui), fill=fondu(AMBRE, g))
        c.d.rectangle(c._p(286, by - 24, 314, by), fill=fondu((52, 150, 110), g))
        if appui:
            for i in range(3):
                r = 34 + i * 24
                c.d.arc(c._p(300 - r, by - 12 - r, 300 + r, by - 12 + r), 120, 240, fill=fondu(AMBRE, g * (1 - i * 0.25)), width=4 * c.s)
        c.text((W / 2, yb + (40 if k == 1 else 14)), "le télégraphe", c.display(64), fondu(WHITE, g), anchor="ma")
        yl = by + (100 if k == 1 else 74)                                          # Z et SE, presque pareils en morse américain
        z1, z2, z3 = p(t, quand(3, "le Z ressemblait")), p(t, quand(3, "à S, E")), p(t, quand(3, "Alors on aurait mis"))

        def morse(x, y, code, coul):
            for ch in code:
                if ch == "·":
                    c.d.ellipse(c._p(x, y, x + 20, y + 20), fill=coul)
                    x += 36
                else:
                    x += 26

        for i, (q2, code, l) in enumerate(((z1, "··· ·", "Z"), (z2, "···  ·", "S E"))):
            yy = yl + i * 112 * k
            c.text((330, yy + 36), l, c.display(int(84 * k)), fondu(GREEN if i else AMBRE, q2), anchor="mm")
            c.text((470, yy + 36), "=", c.mono(48, 500), fondu(MUTED, q2), anchor="mm")
            morse(560, yy + 26, code, fondu(GREEN if i else AMBRE, q2))
        if z3:                                                 # les trois touches voisines sur le clavier
            yt = yl + (228 * k if k == 1 else 190)
            for l, dx, dy in (("E", 34, 0), ("S", 0, 84), ("Z", 26, 168)):
                x, y, a = W / 2 - 40 + dx * 1.2, yt + 44 + dy * (1 if k == 1 else 0.62), 38 if k == 1 else 26
                c.d.ellipse(c._p(x - a, y - a, x + a, y + a), fill=fondu((8, 40, 28), z3), outline=fondu(AMBRE if l == "Z" else GREEN, z3), width=4 * c.s)
                c.text((x, y), l, c.display(int(a * 1.05)), fondu(WHITE, z3), anchor="mm")
            c.text((W / 2 + 90, yt + 44 + (84 if k == 1 else 52)), "voisines", c.mono(34, 500), fondu(WHITE, z3), anchor="lm")


def scene_qwerty(c, t):
    d, r = quand(4, "d'essai en essai"), quand(4, "la machine est")
    machine(c, p(t, DEBUTS[4] - PAUSE / 2, 0.5), "")
    k = balayage(c, clavier_alphabet(), clavier_1870(), (t - d) / 1.5) if t < r else balayage(c, clavier_1870(), clavier_qwerty(), (t - r) / 1.5)
    lettres = "QWERTY"
    inst = [quand(4, x) for x in ("Q, W", "W, E", "E, R", "R, T", "T, Y", "Y.")]
    n = sum(t >= x for x in inst)
    touches(c, k, {l: AMBRE for l in lettres[:n]}, enfonce=lettres[n - 1] if n and t < inst[n - 1] + 0.15 else None)
    if n:
        c.text((W / 2 - 112 * echelle(), machine_y() - 78 * echelle()), lettres[:n], c.mono(int(56 * echelle()), 500), PAPIER)
    y = machine_y() + 800 * echelle()                          # la date, sous la machine, change avec le clavier
    for debut, fin, an, lab in ((DEBUTS[4], d + 0.5, "1868", "l'alphabet"), (d + 0.6, r + 0.5, "1870", "un essai parmi d'autres"), (r + 0.6, 1e9, "1874", "Remington la vend")):
        q = p(t, debut) * (1 - p(t, fin, 0.15))
        if q > 0.02:
            c.text((W / 2, y), an, c.display(66), fondu(GREEN if fin > 1e8 else WHITE, q), anchor="ma")
            c.text((W / 2, y + 82), lab, c.mono(32, 500), fondu(TEXT, q), anchor="ma")


def scene_azerty(c, t):
    machine(c, 1.0, "")
    qw, az = clavier_qwerty(), clavier_azerty()
    a, b, d = quand(5, "Le A et le Z"), quand(5, "Le Q et le W"), quand(5, "Et le M")
    f = quand(5, "Voilà")
    # A et Q, puis Z et W, s'échangent en se retournant sur place ; ensuite M s'en va et les rangées se recentrent
    k, paires = [], {"Q": ("A", a), "A": ("Q", a), "W": ("Z", a + 0.45), "Z": ("W", a + 0.45)}
    g, m = p(t, d, 0.7), doux((t - d - 0.2) / 0.8)
    for l in LETTRES:
        vue, larg = l, 1.0
        if l in paires:
            u = max(0.0, min(1.0, (t - paires[l][1]) / 0.5))
            vue, larg = (paires[l][0] if u >= 0.5 else l), max(0.05, abs(math.cos(math.pi * u)))
        x0, y0, t0, r0 = qw[l]
        x1, y1 = az[paires[l][0] if l in paires else l][:2]
        u = m if l == "M" else g
        gros = 1 + 0.15 * math.sin(math.pi * m) if l == "M" else 1
        k.append((vue, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, t0 * gros, r0), larg))
    ved = {}
    if a < t < f:
        ved.update({"A": AMBRE, "Z": AMBRE})
    if b < t < f:
        ved.update({"Q": VIOLET_SOFT, "W": VIOLET_SOFT})
    if d < t < f:
        ved["M"] = RED
    if t > f:
        ved = {l: AMBRE for l in "AZERTY"}
    touches(c, k, ved)
    y = machine_y() + 800 * echelle()
    if t < f:
        for i, (lab, q, coul) in enumerate((("A et Z montent", p(t, a), AMBRE), ("Q et W descendent", p(t, b), VIOLET_SOFT), ("M change de ligne", p(t, d), RED))):
            if q:
                c.text((W / 2, y + i * 54), lab, c.mono(36, 500), fondu(coul, q), anchor="ma")
    else:
        q, g = p(t, f), p(t, quand(5, "Qui l'a"))
        c.text((W / 2, y), "A Z E R T Y", c.display(96), fondu(AMBRE, q * (1 - g)), anchor="ma")
        if g:
            c.text((W / 2, y), "Qui ? Pourquoi ?", c.display(76), fondu(WHITE, g), anchor="ma")
            c.text((W / 2, y + 98), "Personne ne le sait.", c.mono(36, 500), fondu(MUTED, p(t, quand(5, "Personne"))), anchor="ma")
        c.text((W / 2 - 112 * echelle(), machine_y() - 78 * echelle()), "AZERTY", c.mono(int(56 * echelle()), 500), PAPIER)


def portable(c, q, t, lettres):
    """L'ordinateur de référence, avec un texte en cours de frappe."""

    def ecran(x0, y0, x1, y1):
        k = (x1 - x0) / 790
        c.d.rectangle(c._p(x0, y0 + 2, x1, y0 + 44 * k), fill=fondu((14, 32, 24), q))
        for i, coul in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
            c.d.ellipse(c._p(x0 + (22 + i * 26) * k, y0 + 15 * k, x0 + (36 + i * 26) * k, y0 + 29 * k), fill=fondu(coul, q))
        c.text((x0 + 44 * k, y0 + 92 * k), "Bonjour,", c.display(int(44 * k)), fondu(WHITE, q))
        for i, l in enumerate((0.86, 0.80, 0.90, 0.52)):
            c.d.rounded_rectangle(c._p(x0 + 44 * k, y0 + (186 + i * 44) * k, x0 + 44 * k + l * (x1 - x0 - 88 * k), y0 + (198 + i * 44) * k), radius=int(6 * k * c.s), fill=fondu((40, 104, 78), q))
        if int(t * 2) % 2:
            xc = x0 + 44 * k + 0.52 * (x1 - x0 - 88 * k) + 12 * k
            c.d.rectangle(c._p(xc, y0 + 308 * k, xc + 4, y0 + 340 * k), fill=fondu(GREEN, q))

    c.ordinateur(*ordi_boite(), contenu=ecran, q=q, **({} if lettres else {"lettres": None}))


def scene_ordi(c, t):
    a, b = quand(6, "Puis arrivent"), quand(6, "et les téléphones") + 0.45      # le PC reste posé un instant
    g = p(t, quand(6, "Plus de tiges"))
    fin = p(t, b, 0.4)
    u = doux((t - b) / 1.2)
    if u < 0.5:
        portable(c, p(t, a - 0.3, 0.4) * (1 - 2 * u), t, a + 0.35 <= t <= b)
    k = entre(clavier_azerty(), clavier_ordi(), (t - a + 0.3) / 0.65)
    if t > b:
        k = entre(clavier_ordi(), clavier_telephone(), (t - b) / 1.2)
        if u > 0.45:
            msg = "" if t < quand(6, "Mais tout le") else "bonjour"[:int((t - quand(6, "Mais tout le")) * 5)]
            ecran_message(c, t, msg, None)
    doigt = t > quand(6, "Mais tout le")
    lettre = "BONJOUR"[int((t - quand(6, "Mais tout le")) * 5)] if doigt and (t - quand(6, "Mais tout le")) * 5 < 7 else None
    if not a + 0.35 <= t <= b:                                 # posées : ce sont les touches du PC lui-même
        touches(c, k, {lettre: AMBRE} if lettre else {}, enfonce=lettre)
    cx, cy, h = tel_boite()
    if g and u > 0.9:
        for i, (lab, quand_, coul) in enumerate((("0 tige", "Plus de tiges", WHITE), ("rien à coincer", "plus rien", WHITE), ("même clavier", "Alors on l'a", AMBRE))):
            z = p(t, quand(6, quand_))
            if z:
                yy = cy - h * 0.165 + i * 62
                c.d.rounded_rectangle(c._p(cx - 190, yy - 26, cx + 190, yy + 26), radius=10 * c.s, fill=fondu((6, 20, 14), z), outline=fondu(coul if i == 2 else (52, 150, 110), z), width=3 * c.s)
                c.text((cx, yy), lab, c.mono(31, 500), fondu(coul, z), anchor="mm")


def scene_norme(c, t):
    a, b, d = quand(7, "pour taper"), quand(7, "Tu ne l'as"), quand(7, "Une vieille")
    k = entre(clavier_telephone(), clavier_norme(), (t - DEBUTS[7] + 0.35) / 1.3)
    q = p(t, DEBUTS[7])
    c.text((W / 2, Y(0.03)), "2019", c.display(150), fondu(GREEN, q), anchor="ma")
    c.text((W / 2, Y(0.03) + 170), "norme française : l'AZERTY amélioré", c.mono(32, 500), fondu(TEXT, q), anchor="ma")
    gris = p(t, b)
    touches(c, k, {l: GREEN for l in "ECA"} if a < t < b else {}, q=1 - 0.55 * gris)
    y = Y(0.42) + (300 if F["H"] > 1400 else 262)
    for i, ch in enumerate("ÉÈÀÇ«»"):
        z = p(t, a + 0.25 * i)
        if z:
            x = W / 2 + (i - 2.5) * 138
            c.d.rounded_rectangle(c._p(x - 56, y - 56, x + 56, y + 56), radius=14 * c.s, fill=fondu((8, 40, 28), z * (1 - 0.5 * gris)), outline=fondu(GREEN, z * (1 - 0.5 * gris)), width=4 * c.s)
            c.text((x, y), ch, c.display(66), fondu(WHITE, z * (1 - 0.5 * gris)), anchor="mm")
    e = p(t, d)
    if e:
        yb = y + 110
        c.d.rounded_rectangle(c._p(c.m, yb, W - c.m, yb + 170), radius=16 * c.s, fill=(30, 22, 6), outline=fondu(AMBRE, e), width=4 * c.s)
        c.text((W / 2, yb + 56), "150 ans d'habitude", c.display(58), fondu(AMBRE, e), anchor="mm")
        c.text((W / 2, yb + 122), "ça ne se change pas en un jour", c.mono(32, 500), fondu(WHITE, e), anchor="mm")


SCENES = [scene_question, scene_alphabet, scene_tige, scene_coince, scene_qwerty, scene_azerty, scene_ordi, scene_norme]


def image(t, sous_titre=False):
    k = max([0] + [i for i, d in enumerate(DEBUTS) if t >= d - PAUSE / 2])
    c = Canvas(W, H, s=1 if sous_titre else 2)
    c.header(70, "LE SAVIEZ-VOUS", f"{k + 1:02d}/{len(VOIX):02d}")
    c.tag((c.m, F["tag"]), "clavier")
    c.para((c.m, F["titre"]), TITRES[k].replace(" ?", "\u00a0?"), c.display(F["px"]), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    SCENES[k](c, t)
    if sous_titre:
        c.d.rectangle(c._p(0, 1668, W, 1900), fill=(0, 0, 0))
        c.para((c.m, 1684), "voix : " + VOIX[k], c.mono(24), fill=AMBRE, width=W - 2 * c.m, leading=1.33)
        return c.render()
    c.footer(H - 70, right="voix générée par IA" if k == len(VOIX) - 1 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « saloon », et la machine à écrire comme instrument."""
    import numpy as np
    import son
    q = quand
    e = [(q(0, x), son.touche(i) * 1.7) for i, x in enumerate(("A, Z", "Z, E", "E, R", "R, T", "T, Y", "Y. P"))]
    e += [(q(0, "A, B, C"), son.blip(64, 0.14))]
    e += [(DEBUTS[1] + 0.05 + 0.115 * i, son.frappe_machine(i) * 0.7) for i in range(13)]                 # le clavier se pose
    e += [(q(1, "les lettres se suivent") + 0.085 * 2 * i, son.tic(i)) for i in range(13)]
    e += [(q(2, "Tu appuies"), son.touche(7) * 1.6), (q(2, "Elle tape"), son.frappe_machine(3) * 1.6), (q(2, "et elle retombe"), son.touche(9))]
    e += [(q(3, "se coinçaient"), son.metal_coince()), (q(3, "On aurait"), son.souffle(0.8, 2) * 0.6), (q(3, "mais des chercheurs"), son.blip(57, 0.2) * 0.8)]
    e += [(q(3, "le Z ressemblait"), son.morse("... .") * 0.6), (q(3, "à S, E"), son.morse("...  .") * 0.6)]
    e += [(q(3, "Alors on aurait mis") + 0.18 * i, son.frappe_machine(20 + i)) for i in range(3)]
    for debut in (q(4, "d'essai en essai"), q(4, "la machine est")):                                      # les deux balayages
        e += [(debut + 0.12 + 0.13 * i, son.frappe_machine(30 + i) * 0.6) for i in range(10)]
        e += [(debut + 1.5, son.clochette(88) * 0.8)]
    e += [(q(4, x), son.frappe_machine(50 + i)) for i, x in enumerate(("Q, W", "W, E", "E, R", "R, T", "T, Y", "Y."))]
    a, d = q(5, "Le A et le Z"), q(5, "Et le M")
    e += [(a + 0.2, son.frappe_machine(60)), (a + 0.65, son.frappe_machine(61)), (d + 0.1, son.retour_chariot() * 0.65)]
    e += [(q(5, "Voilà"), son.clochette(91)), (q(5, "Qui l'a"), son.blip(62, 0.15) * 0.8)]
    e += [(q(6, "et les téléphones"), son.souffle(1.0, 5) * 0.7)]
    e += [(q(6, "Mais tout le") + 0.2 * i, son.touche(70 + i) * 1.3) for i in range(7)] + [(q(6, "Alors on l'a"), son.ping(81, 0.7))]
    e += [(q(7, "pour taper") + 0.25 * i, son.blip(67 + 2 * i, 0.10) * 0.7) for i in range(6)]
    e += [(q(7, "Une vieille"), son.retour_chariot() * 0.65), (DUREE - 2.0, son.clochette(88))]
    e = [(t, x * 0.5) for t, x in e]
    v = _voix.charger(WAV, son.TAUX)
    e.append((AVANT, v * 0.8 / (np.abs(v).max() or 1) / son.EFFETS))
    db, son.MUSIQUE_DB = son.MUSIQUE_DB, son.MUSIQUE_DB - 9
    piste = son.mixer(DUREE, son.musique_saloon(DUREE), e)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)


INSTANTS = [(0, None, 0), (0, "A, B, C", 0.8), (1, "Fin", 0.7), (1, "de l'alphabet", 0.9), (2, "une tige", 0.5), (2, "Elle tape", 0.35),
            (3, "se coinçaient", 0.4), (3, "éloigné", 0.7), (3, "en doutent", 0.2), (3, "côte à côte", 0.6), (4, "les lettres", 0.4), (4, "Y.", 0.3),
            (5, "descendent", 0.3), (5, "Personne", 0.8), (6, "téléphones", -0.5), (7, "en un jour", 0.5)]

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
            sortie, wav = OUT / f"azerty-voix-{nom}.mp4", OUT / f"bande-{nom}.wav"
            if not seul:
                video(image, DUREE, sortie)
            bande_son(wav)
            son.ajouter_son(sortie, wav)
            wav.unlink()
            print(f"{sortie.relative_to(ROOT)} ({DUREE:.0f} s)")
