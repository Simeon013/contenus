"""Vidéo avec voix du 1er janvier 2027 : le bug de l'an 2000, et pourquoi presque rien n'a planté.

    python modeles/anim_an_2000.py planche sortie.png [4x5]   # une image par moment clé
    python modeles/anim_an_2000.py                            # les deux vidéos (ou un format : 4x5, 9x16)

Style « une ville, une horloge » (nouveau) : la même ville la nuit et la même horloge à volets du début à la fin ;
entre les deux, une carte perforée, un calcul d'âge, une frise où le temps repart en arrière, un mur de code corrigé.
La vidéo suit la voix : chaque événement est accroché à un extrait du texte (fonction `quand`). Les instants
viennent de la voix elle-même (voix-an-2000-mots.json, voix.transcrire). Ambiance sonore « horloge » (nouvelle).
Faits : rapport final de la commission spéciale du Sénat américain sur l'an 2000 (GPO-CPRT-106sprt10 : environ
100 milliards de dollars dépensés aux États-Unis, « bien dépensés » ; peu de pannes graves) ; années sur deux chiffres
pour économiser une mémoire chère ; 2038 : un compteur de secondes sur 32 bits, parti du 1er janvier 1970, déborde le
19 janvier 2038 à 03:14:07 UTC (Wikipédia). Remplace le carrousel du même sujet (Siméon, 22/12 : plus de vidéos avec voix).
La carte perforée de 80 colonnes est le format standard d'IBM. L'exemple d'âge est inventé.
"""

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import voix as _voix  # noqa: E402
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-01-saviez-vous-an-2000"
AMBRE = (242, 184, 75)

VOIX = [
    "Trente et un décembre 1999, vingt-trois heures cinquante-neuf. Tout le monde fait la fête… sauf beaucoup d'informaticiens. Eux, ils attendent minuit devant leurs écrans.",
    "Pour comprendre, il faut remonter aux années soixante. La mémoire coûte très cher : chaque caractère compte. Alors on n'écrit pas 1975… mais juste 75. Et le programme ajoute 19 devant.",
    "Pendant trente ans, ça marche très bien. On est en 99, tu es né en 75 : 99 moins 75… tu as vingt-quatre ans.",
    "Mais après 99… il y a zéro zéro. Et pour la machine, zéro zéro, ce n'est pas l'an 2000 : c'est 1900. Ton âge ? Moins soixante-quinze ans.",
    "Et ces vieux programmes tournent partout : dans les banques, dans l'électricité, dans les transports. À minuit… tout pourrait s'arrêter.",
    "Alors, pendant des années, des milliers de développeurs relisent le code, ligne par ligne, et corrigent les dates. Rien qu'aux États-Unis, ça coûte environ cent milliards de dollars.",
    "Minuit sonne. Et là… presque rien. Quelques pannes, aucune catastrophe. Certains ont dit : tout ça pour rien. Mais un bug évité… ça ne se voit pas.",
    "Le prochain rendez-vous est déjà pris : le 19 janvier 2038. Mais ça, c'est une autre histoire.",
]
TITRES = ["Le soir où le monde a eu peur de minuit", "Deux chiffres pour gagner de la place", "Pendant 30 ans, ça marche",
          "Et après 99 ?", "Ces programmes sont partout", "Alors, on corrige tout", "Un bug évité, ça ne se voit pas", "Prochain rendez-vous : 2038"]
WAV, MOTS = OUT / "voix-an-2000.wav", OUT / "voix-an-2000-mots.json"
AVANT, PAUSE = 0.5, 0.75                         # la voix commence à 0,5 s ; la scène change un peu avant la phrase
_INSTANTS = _voix.instants(VOIX, json.loads(MOTS.read_text(encoding="utf-8")))
DEBUTS = [AVANT + f(0) for f in _INSTANTS]
DUREE = AVANT + _voix.duree(WAV) + 2.0

FORMATS = {"4x5": dict(W=1080, H=1350, tag=140, titre=186, px=58, haut=350, bas=1190),
           "9x16": dict(W=1080, H=1920, tag=250, titre=300, px=70, haut=530, bas=1650)}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("9x16")


def quand(k, extrait):
    """L'instant où la voix dit `extrait` dans le paragraphe k."""
    return AVANT + _INSTANTS[k](VOIX[k].index(extrait))


def p(t, debut, duree=0.45):
    return adoucir((t - debut) / duree) if t > debut else 0.0


def fondu(couleur, q):
    return tuple(int(v * max(0.0, min(1.0, q))) for v in couleur)


def mix(a, b, q):
    return tuple(int(x + (y - x) * q) for x, y in zip(a, b))


def Y(v):
    """0 = haut de la zone de dessin, 1 = bas."""
    return F["haut"] + v * (F["bas"] - F["haut"])


def centre(hauteur):
    """Le haut d'un bloc de cette hauteur, un peu au-dessus du milieu de la zone."""
    return F["haut"] + max(0.0, F["bas"] - F["haut"] - hauteur) * 0.42


def nb(s):
    return s.replace(" ?", "\u00a0?").replace(" :", "\u00a0:")


# ---------- l'horloge à volets ----------
def volet(c, x, y, w, h, ch, avant=None, q=1.0, couleur=WHITE):
    """Un volet d'horloge ; `avant` → `ch` pendant que q va de 0 à 1 (la moitié haute tombe)."""
    c.d.rounded_rectangle(c._p(x, y, x + w, y + h), radius=int(w * 0.1) * c.s, fill=(8, 30, 21), outline=(34, 110, 80), width=2 * c.s)
    f = c.display(int(h * 0.74))
    montre = ch if avant is None or q >= 0.5 else avant
    c.text((x + w / 2, y + h * 0.52), montre, f, couleur, anchor="mm")
    if avant is not None and 0 < q < 1:                     # le volet qui bascule
        e = abs(math.cos(q * math.pi)) * h / 2
        haut = (y + h / 2 - e, y + h / 2) if q < 0.5 else (y + h / 2, y + h / 2 + e)
        c.d.rectangle(c._p(x + 3, haut[0], x + w - 3, haut[1]), fill=(16, 62, 44), outline=(60, 170, 124), width=c.s)
    c.d.line(c._p(x, y + h / 2, x + w, y + h / 2), fill=(0, 0, 0), width=max(2, int(h * 0.02)) * c.s)


def horloge(c, cx, y, w, texte, avant=None, q=1.0, couleur=WHITE):
    """Une ligne de volets, centrée ; les séparateurs (/ et :) sont posés entre eux."""
    ecart = w * 0.12
    larg = [w * 0.42 if ch in "/: " else w for ch in texte]
    x = cx - (sum(larg) + ecart * (len(texte) - 1)) / 2
    h = w * 1.45
    for i, ch in enumerate(texte):
        if ch in "/: ":
            c.text((x + larg[i] / 2, y + h * 0.5), ch, c.display(int(h * 0.55)), MUTED, anchor="mm")
        else:
            a = avant[i] if avant and avant[i] != ch else None
            volet(c, x, y, w, h, ch, a, q, couleur)
        x += larg[i] + ecart
    return y + h


# ---------- la ville ----------
_r = random.Random(12)
IMMEUBLES, _x = [], -10
while _x < 1090:
    _w = _r.choice([96, 120, 144, 168])
    IMMEUBLES.append((_x, _w, _r.uniform(0.30, 1.0), _r.random()))
    _x += _w + 6
SPECIAUX = {}


def ville(c, sol, haut, t, eteint=None, teinte=AMBRE):
    """Des immeubles la nuit, fenêtres allumées ; `eteint(x)` (0 à 1) coupe la lumière de gauche à droite."""
    for n, (x, w, k, g) in enumerate(IMMEUBLES):
        h = haut * k
        c.d.rectangle(c._p(x, sol - h, x + w, sol), fill=(5, 24, 17), outline=(26, 92, 67), width=2 * c.s)
        if g > 0.7:
            c.d.line(c._p(x + w / 2, sol - h, x + w / 2, sol - h - 40), fill=(26, 92, 67), width=2 * c.s)
            if int(t * 1.5 + n) % 2:
                c.d.ellipse(c._p(x + w / 2 - 4, sol - h - 46, x + w / 2 + 4, sol - h - 38), fill=RED)
        rnd = random.Random(n * 31)
        noir = eteint(x + w / 2) if eteint else 0.0
        yy = sol - h + 18
        while yy < sol - 34:
            for i in range(int(w // 24)):
                if rnd.random() < 0.52:
                    coul = mix(mix(teinte, (120, 90, 40), rnd.random() * 0.6), (9, 38, 27), noir)
                else:
                    coul = (9, 38, 27)
                    rnd.random()
                c.d.rectangle(c._p(x + 9 + i * 24, yy, x + 22 + i * 24, yy + 15), fill=coul)
            yy += 30
    c.d.line(c._p(0, sol, W, sol), fill=GREEN, width=3 * c.s)


def confettis(c, t, depuis, y0, y1, n=46):
    rnd = random.Random(5)
    for i in range(n):
        x, v, d, coul = rnd.uniform(0, W), rnd.uniform(90, 190), rnd.uniform(0, 1.2), rnd.choice([GREEN, VIOLET_SOFT, AMBRE, WHITE])
        u = t - depuis - d
        y = y0 + v * u
        if u > 0 and y < y1:
            x += 14 * math.sin(u * 3 + i)
            c.d.rectangle(c._p(x, y, x + 9, y + 4 + 9 * abs(math.sin(u * 5 + i))), fill=coul)


# ---------- les scènes ----------
def scene_reveillon(c, t):
    s = int(max(0, t) // 1) % 60
    sec = min(59, 44 + s)
    q = min(1.0, (t % 1) / 0.3) if t >= 1 else 1.0
    y = horloge(c, W / 2, Y(0.03), 104, "31/12/99")
    horloge(c, W / 2, y + 34, 104, f"23:59:{sec:02d}", f"23:59:{max(44, sec - 1):02d}", q, AMBRE)
    ville(c, Y(1.0), (Y(1) - Y(0)) * 0.5, t)
    e = p(t, quand(0, "sauf beaucoup"))
    if e:                                                    # la fenêtre de l'informaticien : un écran resté allumé
        x, w, h = W / 2, 330, 210
        y0 = Y(1.0) - 18 - h - (1 - e) * 30
        c.d.rounded_rectangle(c._p(x - w / 2, y0, x + w / 2, y0 + h), radius=14 * c.s, fill=(2, 12, 8), outline=fondu(GREEN, e), width=4 * c.s)
        c.text((x - w / 2 + 24, y0 + 24), "> surveillance", c.mono(24, 500), fondu(GREEN, e))
        c.text((x - w / 2 + 24, y0 + 66), f"minuit dans {60 - sec} s", c.mono(26, 500), fondu(WHITE, e))
        if int(t * 2) % 2:
            c.d.rectangle(c._p(x - w / 2 + 24, y0 + 112, x - w / 2 + 40, y0 + 138), fill=fondu(GREEN, e))
        c.d.rectangle(c._p(x - 30, y0 + h, x + 30, y0 + h + 18), fill=fondu((34, 110, 80), e))


def carte_perforee(c, x, y, w, h, q=1.0):
    ligne = fondu((178, 214, 194), q)
    pts = [(x + 46, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + 46)]
    c.d.polygon([tuple(v * c.s for v in a) for a in pts], fill=fondu((20, 54, 40), q))
    c.d.line([tuple(v * c.s for v in a) for a in pts + pts[:2]], fill=ligne, width=3 * c.s)


def scene_carte(c, t):
    x, w = c.m, W - 2 * c.m
    y, h = centre(720), 330
    carte_perforee(c, x, y, w, h, p(t, DEBUTS[1]))
    rnd, n = random.Random(8), 80
    pas = (w - 60) / n
    for i in range(n):                                       # les trous, qui se percent de gauche à droite
        if t < DEBUTS[1] + 0.3 + i * 0.025:
            break
        for r in range(10):
            xx, yy = x + 30 + i * pas, y + 44 + r * 27
            troue = r in rnd.sample(range(10), 2)
            c.d.rectangle(c._p(xx + 2, yy, xx + pas - 3, yy + 17), fill=(0, 0, 0) if troue else (28, 72, 54))
    c.text((x, y + h + 16), "carte perforée : 80 caractères par carte, pas un de plus", c.mono(25), MUTED)
    e = p(t, quand(1, "on n'écrit pas 1975"))
    if not e:
        return
    # l'année : 4 cases, puis 2
    cw, y2 = 150, y + h + 92
    x0 = W / 2 - 2 * cw - 18
    b, a = p(t, quand(1, "mais juste 75"), 0.6), p(t, quand(1, "Et le programme"), 0.6)
    for i, ch in enumerate("1975"):
        xx = x0 + i * (cw + 12)
        ote = i < 2 and b > 0
        fond, trait, encre = (8, 30, 21), GREEN, WHITE
        if ote:
            fond, trait, encre = mix(fond, (0, 0, 0), b), mix(trait, (70, 40, 40), b), mix(encre, (90, 50, 50), b)
            if a:
                trait, encre = mix(trait, AMBRE, a), mix(encre, AMBRE, a)
        c.d.rounded_rectangle(c._p(xx, y2, xx + cw, y2 + 190), radius=16 * c.s, fill=fondu(fond, e), outline=fondu(trait, e), width=4 * c.s)
        c.text((xx + cw / 2, y2 + 98), ch, c.display(140), fondu(encre, e), anchor="mm")
    if b and not a:
        c.d.line(c._p(x0 - 10, y2 + 170, x0 - 10 + (2 * cw + 32) * b, y2 + 20), fill=RED, width=8 * c.s)
    if a:
        c.text((x0 + cw, y2 + 216), "ajouté par le programme", c.mono(25, 500), fondu(AMBRE, a), anchor="ma")
        c.text((x0 + 3 * cw + 24, y2 + 216), "enregistré", c.mono(25, 500), fondu(GREEN, a), anchor="ma")
    elif b:
        c.text((W / 2, y2 + 216), "2 caractères gagnés, sur chaque date", c.mono(27, 500), fondu(GREEN, b), anchor="ma")


def calcul(c, y, lignes, resultat, couleur, qs):
    """Une fiche « ton âge » : les deux années à droite, la soustraction posée, le résultat."""
    x0, x1 = c.m, W - c.m
    c.box(x0, y, x1, y + 560, fill=SURFACE, outline=(34, 110, 80))
    c.text((x0 + 36, y + 34), "CALCUL DE L'ÂGE", c.mono(26, 500), MUTED)
    for i, ((lab, val), q) in enumerate(zip(lignes, qs)):
        yy = y + 100 + i * 130
        c.text((x0 + 36, yy + 56), lab, c.mono(34), fondu(TEXT, q), anchor="lm")
        c.text((x1 - 40, yy + 56), val, c.display(120), fondu(WHITE, q), anchor="rm")
    if qs[1]:
        c.d.line(c._p(x1 - 40 - 330 * qs[1], y + 366, x1 - 40, y + 366), fill=MUTED, width=4 * c.s)
    q = qs[2]
    if q:
        c.text((x0 + 36, y + 460), "ton âge", c.mono(34), fondu(TEXT, q), anchor="lm")
        c.text((x1 - 40, y + 460), resultat, c.display(130), fondu(couleur, q), anchor="rm")


def scene_calcul(c, t):
    d = DEBUTS[2]
    calcul(c, centre(680), (("on est en", "99"), ("tu es né en", "- 75")), "24 ans", GREEN,
           (p(t, quand(2, "On est en 99")), p(t, quand(2, "tu es né en 75")), p(t, quand(2, "tu as vingt-quatre"))))
    q = p(t, quand(2, "tu as vingt-quatre") + 0.5)
    if q:
        c.check(c.m + 40, centre(680) + 620, 34)
        c.text((c.m + 100, centre(680) + 618), "Deux chiffres suffisent.", c.mono(34, 500), fondu(GREEN, q))


def scene_minuit(c, t):
    """Le compteur passe à 00, puis la frise : le programme devait avancer vers 2000, il repart à 1900."""
    b = quand(3, "il y a zéro")
    q = min(1.0, max(0.0, (t - b) / 0.5))
    w = 190
    volet_y = centre(900)
    if q <= 0:
        horloge(c, W / 2, volet_y, w, "99")
    else:
        horloge(c, W / 2, volet_y, w, "00", "99", q, RED if t > quand(3, "c'est 1900") else AMBRE)
    y = volet_y + w * 1.45 + 215
    x0, x1 = c.m + 40, W - c.m - 40
    X = lambda an: x0 + (an - 1900) / 100 * (x1 - x0)
    e = p(t, quand(3, "Et pour la machine"), 0.6)
    if not e:
        return
    c.d.line(c._p(x0, y, x0 + (x1 - x0) * e, y), fill=(60, 170, 124), width=5 * c.s)
    for an in range(1900, 2001, 10):
        if X(an) <= x0 + (x1 - x0) * e + 1:
            c.d.line(c._p(X(an), y - (16 if an % 50 else 26), X(an), y + (16 if an % 50 else 26)), fill=(60, 170, 124), width=3 * c.s)
    for an, coul in ((1900, RED), (1975, GREEN), (2000, MUTED)):
        c.text((X(an), y + 46), str(an), c.display(46), fondu(coul, e), anchor="ma")
    c.text((X(1975), y + 104), "ta naissance", c.mono(24, 500), fondu(GREEN, e), anchor="ma")
    n, r = p(t, quand(3, "ce n'est pas l'an 2000"), 0.4), p(t, quand(3, "c'est 1900"), 1.1)
    if n:
        c.cross(X(2000) - 20, y - 20, 40)
    # le curseur « aujourd'hui » : il était à 1999, il saute en arrière par un grand arc
    an = 1999 - 99 * r
    haut = 150 * math.sin(math.pi * r)
    x, yy = X(an), y - 34 - haut
    if r:
        pts = [(X(1999 - 99 * r * k / 40), y - 34 - 150 * math.sin(math.pi * r * k / 40)) for k in range(41)]
        c.d.line([tuple(v * c.s for v in a) for a in pts], fill=RED, width=4 * c.s)
    c.d.polygon([tuple(v * c.s for v in a) for a in ((x, yy + 24), (x - 20, yy - 8), (x + 20, yy - 8))], fill=RED if r > 0.5 else AMBRE)
    f = c.mono(26, 500)
    lx = min(max(x, c.m + 92), W - c.m - 92)
    c.d.rectangle(c._p(lx - 96, yy - 54, lx + 96, yy - 14), fill=(0, 0, 0))
    c.text((lx, yy - 20), "aujourd'hui", f, RED if r > 0.5 else AMBRE, anchor="mb")
    a = p(t, quand(3, "Ton âge"))
    if a:
        c.box(c.m, y + 170, W - c.m, y + 340, fill=(28, 6, 8), outline=RED)
        c.text((c.m + 36, y + 255), "ton âge", c.mono(34), TEXT, anchor="lm")
        if t > quand(3, "Moins soixante"):
            c.text((W - c.m - 36, y + 255), "-75 ans", c.display(112), RED, anchor="rm")


def banque(c, x, y, k, coul):
    P = lambda *pts: [((x + a * k) * c.s, (y + b * k) * c.s) for a, b in pts]
    c.d.polygon(P((-90, -60), (0, -112), (90, -60)), fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    for i in range(4):
        c.d.rectangle(c._p(x + (-72 + i * 42) * k, y - 48 * k, x + (-54 + i * 42) * k, y + 44 * k), fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)
    c.d.rectangle(c._p(x - 96 * k, y + 50 * k, x + 96 * k, y + 70 * k), fill=fondu(coul, 0.25), outline=coul, width=3 * c.s)


def pylone(c, x, y, k, coul):
    L = lambda *pts: c.d.line([((x + a * k) * c.s, (y + b * k) * c.s) for a, b in pts], fill=coul, width=4 * c.s, joint="curve")
    L((-46, 70), (-14, -60), (0, -112), (14, -60), (46, 70))
    for a, b, d, e in ((-46, 70, 26, -10), (46, 70, -26, -10), (-26, -10, 14, -60), (26, -10, -14, -60)):
        L((a, b), (d, e))
    for yy, l in ((-66, 62), (-34, 82)):
        L((-l, yy), (l, yy)); L((-l, yy), (-l, yy + 16)); L((l, yy), (l, yy + 16))


def avion(c, x, y, k, coul):
    P = lambda *pts: [((x + a * k) * c.s, (y + b * k) * c.s) for a, b in pts]
    f = fondu(coul, 0.25)
    c.d.polygon(P((-12, -20), (-96, 28), (-96, 44), (-12, 22), (12, 22), (96, 44), (96, 28), (12, -20)), fill=f, outline=coul, width=3 * c.s)
    c.d.polygon(P((-8, 48), (-38, 70), (-38, 80), (0, 70), (38, 80), (38, 70), (8, 48)), fill=f, outline=coul, width=3 * c.s)
    c.d.polygon(P((0, -112), (11, -92), (13, -20), (12, 40), (4, 74), (-4, 74), (-12, 40), (-13, -20), (-11, -92)), fill=f, outline=coul, width=3 * c.s)


def scene_partout(c, t):
    objets = ((banque, "banques", "dans les banques"), (pylone, "électricité", "dans l'électricité"), (avion, "transports", "dans les transports"))
    for i, (dessin, nom, mot) in enumerate(objets):
        q = p(t, quand(4, mot))
        x = W / 2 + (i - 1) * 310
        y = Y(0.16) + (1 - q) * 24
        if q:
            dessin(c, x, y, 1.15, fondu(GREEN, q))
            c.text((x, y + 110), nom, c.mono(30, 500), fondu(WHITE, q), anchor="ma")
            if t > quand(4, mot) + 0.6:
                c.d.rounded_rectangle(c._p(x - 92, y + 164, x + 92, y + 216), radius=8 * c.s, fill=(34, 24, 6), outline=AMBRE, width=2 * c.s)
                c.text((x, y + 190), "01/01/00 ?", c.mono(26, 500), AMBRE if int(t * 3) % 3 else FAINT, anchor="mm")
    # la ville s'éteint : c'est la peur, pas ce qui est arrivé
    b = quand(4, "tout pourrait") - 0.2
    ville(c, Y(1.0), (Y(1) - Y(0)) * 0.5, t, eteint=lambda x: p(t, b + x / W * 0.9, 0.25))
    q = p(t, b + 0.5)
    if q:
        c.d.rounded_rectangle(c._p(W / 2 - 240, Y(0.78) - 34, W / 2 + 240, Y(0.78) + 34), radius=8 * c.s, fill=(0, 0, 0), outline=fondu(RED, q), width=3 * c.s)
        c.text((W / 2, Y(0.78)), "ce que tout le monde craint", c.mono(27, 500), fondu(RED, q), anchor="mm")


_r2 = random.Random(21)
_CHAMPS = ["naissance", "echeance", "livraison", "contrat", "facture", "depart", "paiement", "inscription", "garantie", "retour"]
CODE = [(_r2.choice(_CHAMPS), _r2.randint(1, 28), _r2.randint(1, 12), _r2.randint(61, 99)) for _ in range(60)]


def scene_code(c, t):
    y0, y1 = Y(0.0), Y(0.70)
    c.box(c.m, y0, W - c.m, y1, fill=(3, 14, 10), outline=(34, 110, 80))
    c.d.rectangle(c._p(c.m + 2, y0 + 2, W - c.m - 2, y0 + 54), fill=(10, 34, 25))
    c.text((c.m + 28, y0 + 28), "programme de 1974", c.mono(24), MUTED, anchor="lm")
    debut = quand(5, "relisent le code")
    n = max(0.0, (t - debut) / 0.32)
    n = n if n < 6 else 6 + (n - 6) * 1.7                     # d'abord lentement, puis on enchaîne
    pas, nb = 56, int((y1 - y0 - 80) / 56)
    haut = max(0.0, n - nb * 0.6)
    corrige = 0
    for k in range(int(haut), min(len(CODE), int(haut) + nb + 1)):
        y = y0 + 74 + (k - haut) * pas
        if y < y0 + 60 or y + 40 > y1:
            continue
        nom, j, m, a = CODE[k]
        fait = k < int(n)
        ici = k == int(n) and t > debut
        if ici:
            c.d.rectangle(c._p(c.m + 3, y - 8, W - c.m - 3, y + 42), fill=(18, 60, 43))
        c.text((c.m + 28, y), f"{k + 1:>4}", c.mono(28), FAINT)
        c.text((c.m + 120, y), f"{nom} =", c.mono(30), TEXT)
        xx = c.m + 390
        c.text((xx, y), f"{j:02d}/{m:02d}/", c.mono(30), TEXT)
        c.text((xx + c.length("00/00/", c.mono(30)), y), f"19{a}" if fait else f"{a}", c.mono(30, 500), GREEN if fait else RED)
        if fait:
            c.check(W - c.m - 60, y + 6, 22)
    q = p(t, quand(5, "Rien qu'aux"))
    if q:
        y = Y(0.75)
        v = int(100 * p(t, quand(5, "Rien qu'aux") + 0.2, 1.8))
        c.text((c.m, y), f"{v} milliards de $", c.display(100), fondu(AMBRE, q))
        c.text((c.m, y + 124), "aux États-Unis seulement (environ)", c.mono(29), fondu(MUTED, q))


def scene_apres(c, t):
    b = quand(6, "Minuit sonne") + 0.35
    q = min(1.0, max(0.0, (t - b) / 0.5))
    y = horloge(c, W / 2, Y(0.03), 104, "01/01/00" if q else "31/12/99", "31/12/99", q, GREEN if q else WHITE)
    s = max(0, int(t - b))
    horloge(c, W / 2, y + 34, 104, f"00:00:{min(59, s):02d}" if q else "23:59:59", "23:59:59" if s < 1 else f"00:00:{s - 1:02d}",
            q if s < 1 else min(1.0, ((t - b) % 1) / 0.3), GREEN if q else AMBRE)
    ville(c, Y(1.0), (Y(1) - Y(0)) * 0.5, t)
    if q:
        confettis(c, t, b, Y(0.0) - 60, Y(1.0) - 10)
    e = p(t, quand(6, "Mais un bug"))
    if e:
        yy = Y(0.84)
        c.d.rounded_rectangle(c._p(W / 2 - 400, yy - 62, W / 2 + 400, yy + 62), radius=14 * c.s, fill=(2, 12, 8), outline=fondu(GREEN, e), width=4 * c.s)
        c.text((W / 2, yy), "La lumière est restée allumée.", c.display(48), fondu(WHITE, e), anchor="mm")


def scene_2038(c, t):
    q = p(t, DEBUTS[7])
    y = centre(640)
    c.para((c.m, y), "Beaucoup de vieux systèmes comptent les secondes depuis 1970. Leur compteur s'arrête à ce nombre.", c.mono(33), fill=fondu(TEXT, q), width=W - 2 * c.m)
    k = p(t, DEBUTS[7] + 0.4, 2.6)
    v = int(2147483647 - (1 - k) * 90000000)
    c.text((W / 2, y + 260), f"{v:,}".replace(",", "\u00a0"), c.display(128), fondu(AMBRE if k < 1 else RED, q), anchor="mm")
    e = p(t, quand(7, "le 19 janvier"))
    if e:
        horloge(c, W / 2, y + 400, 104, "19/01/38", couleur=fondu(WHITE, e))
        c.text((W / 2, y + 590), "à 03:14:07 (temps universel)", c.mono(30, 500), fondu(MUTED, e), anchor="ma")


SCENES = [scene_reveillon, scene_carte, scene_calcul, scene_minuit, scene_partout, scene_code, scene_apres, scene_2038]


def image(t):
    k = max([0] + [i for i, d in enumerate(DEBUTS) if t >= d - PAUSE / 2])
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS", f"{k + 1:02d}/{len(VOIX):02d}")
    c.tag((c.m, F["tag"]), "an_2000")
    c.para((c.m, F["titre"]), nb(TITRES[k]), c.display(F["px"]), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    SCENES[k](c, t)
    c.footer(H - 70, right="voix générée par IA" if k == len(VOIX) - 1 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « horloge » : le tic-tac jusqu'à minuit, puis les cloches et une nappe claire."""
    import numpy as np
    import son
    minuit = quand(6, "Minuit sonne") + 0.35
    e = [(float(s), son.volet_tombe(s) * 0.7) for s in range(1, 11)]                                     # les secondes qui tombent
    e += [(DEBUTS[1] + 0.3 + i * 0.08, son.tic(i) * 0.9) for i in range(25)]                              # la carte se perfore
    e += [(quand(1, "mais juste 75"), son.glitch(0.3, 1)), (quand(1, "Et le programme"), son.blip(76, 0.12))]
    e += [(quand(2, "On est en 99"), son.touche(1)), (quand(2, "tu es né en 75"), son.touche(2)), (quand(2, "tu as vingt-quatre"), son.ping(84, 0.6))]
    e += [(quand(3, "il y a zéro"), son.volet_tombe(3) * 1.8), (quand(3, "c'est 1900"), son.souffle(1.1, 4, monte=False) * 1.4),
          (quand(3, "Moins soixante"), son.blip(41, 0.5) * 0.7)]
    e += [(quand(4, m), son.blip(n, 0.10)) for m, n in (("dans les banques", 64), ("dans l'électricité", 67), ("dans les transports", 71))]
    e += [(quand(4, "tout pourrait") - 0.2, son.extinction() * 0.4)]
    e += [(quand(5, "relisent le code") + 0.32 * i, son.touche(20 + i)) for i in range(6)]
    e += [(quand(5, "relisent le code") + 1.92 + 0.19 * i, son.touche(30 + i) * 0.7) for i in range(18)]
    e += [(quand(5, "Rien qu'aux") + 0.2 + 0.1 * i, son.tic(60 + i)) for i in range(18)]
    e += [(minuit + 0.9 * i, son.cloche(64) * (0.7 - 0.2 * i)) for i in range(3)]
    e += [(minuit + 1.0, son.feu_artifice(1)), (minuit + 2.3, son.feu_artifice(2) * 0.7), (minuit + 4.4, son.feu_artifice(3) * 0.5)]
    e += [(quand(6, "Mais un bug"), son.ping(79, 0.8)), (quand(7, "le 19 janvier"), son.volet_tombe(9) * 1.5), (DUREE - 2.2, son.cloche(57) * 0.5)]
    e = [(t, x * 0.55) for t, x in e]
    v = _voix.charger(WAV, son.TAUX)
    e.append((AVANT, v * 0.8 / (np.abs(v).max() or 1) / son.EFFETS))
    db, son.MUSIQUE_DB = son.MUSIQUE_DB, son.MUSIQUE_DB - 9
    piste = son.mixer(DUREE, son.musique_horloge(DUREE, minuit), e)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)


INSTANTS = [(0, None, 0.0), (0, "Eux", 1.5), (1, "Alors on", -0.3), (1, "mais juste 75", 1.0), (1, "19 devant", 0.8), (2, "ans.", 0.2),
            (3, "il y a zéro", 0.25), (3, "c'est 1900", 0.6), (3, "ans.", 0.2), (4, "dans les transports", 1.0), (4, "arrêter", 0.6),
            (5, "ligne par", 0.6), (5, "de dollars", 0.6), (6, "là…", 1.0), (6, "voit pas", 0.5), (7, "Mais ça", 0.8)]

if __name__ == "__main__":
    mode = sys.argv[1:]
    if mode[:1] == ["planche"]:
        regler(mode[2] if len(mode) > 2 else "9x16")
        h = 540 * H // W
        planche = Image.new("RGB", (540 * 4, h * 4))
        for i, (k, mot, plus) in enumerate(INSTANTS):
            t = 0 if mot is None else quand(k, mot) + plus
            planche.paste(image(t).resize((540, h)), (540 * (i % 4), h * (i // 4)))
        planche.save(mode[1])
    else:                                        # un format (« 4x5 » ou « 9x16 »), ou les deux
        import son
        seul = mode[:1] == ["son"]                  # « son » : refait seulement la bande-son
        for nom in mode[seul:] or list(FORMATS):
            regler(nom)
            sortie, wav = OUT / f"an-2000-voix-{nom}.mp4", OUT / f"bande-{nom}.wav"
            if not seul:
                video(image, DUREE, sortie)
            bande_son(wav)
            son.ajouter_son(sortie, wav)
            wav.unlink()
            print(f"{sortie.relative_to(ROOT)} ({DUREE:.0f} s)")
