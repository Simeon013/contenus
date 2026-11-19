"""Illustration animée avec voix : la batterie de ton téléphone, en détail (version longue, 18/11).

    python modeles/anim_batterie.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_batterie.py apercu     # quelques images fixes par format
    python modeles/anim_batterie.py son        # refait seulement le son

Sortie dans calendrier/2026-12-02-anim-batterie/ (environ 92 s) : batterie-voix-4x5.mp4 (1080 × 1350)
et batterie-voix-9x16.mp4 (1080 × 1920, reel Instagram).

Refaite plus détaillée à la demande de Siméon (18/11 : « on a le temps, sois plus détaillé, explique
en quoi ça contient l'électricité ») : 6 étapes au lieu de 4, une scène dessinée par étape.
La vidéo suit la voix (voix-batterie.wav, un seul appel ; texte dans voix-batterie.txt).
Style « compteur » : le pourcentage revient pendant la décharge et la charge, et chaque étape a son
schéma : l'atome de lithium qui lâche son électron ; les deux côtés et le liquide ; le circuit qui
passe par le téléphone (le courant) ; la charge et sa courbe (rapide jusqu'à 80 %, puis lente) ;
les cycles (75 % + 25 % = 1 cycle), la jauge de capacité et la chaleur ; le mythe du 0 % et les
bons gestes. Ambiance sonore « jeu ».
Faits : prix Nobel de chimie 2019 (le lithium lâche facilement son électron et devient un ion ; les
électrons vont du côté négatif au côté positif ; les ions font l'aller-retour à travers l'électrolyte ;
côté négatif en carbone, côté positif en oxyde de métal) ; Apple, « Why Lithium-ion? » et
« Maximizing Performance » (charge rapide jusqu'à 80 % puis lente ; cycles, exemple 75 % + 25 % ;
capacité qui baisse un peu à chaque cycle ; au-delà de 35 °C la perte est définitive ; pas besoin de
vider la batterie ; la charge optimisée retarde la fin de charge). La jauge de capacité et la courbe
de charge n'ont pas de chiffres précis : ce sont des illustrations.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-02-anim-batterie"
NOM = "batterie-voix"
VOIX = OUT / "voix-batterie.wav"
AMBRE = (242, 184, 75)
ELECTRON = (255, 214, 92)
CARBONE = (22, 34, 60)
OXYDE = (52, 28, 70)
LIQUIDE = (10, 40, 48)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=290, bas=985, legende=1010,
                dechirures=(290, 990), nom_px=38, texte_px=24),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=440, bas=1400, legende=1440,
                 dechirures=(440, 1400), nom_px=44, texte_px=28),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Le lithium lâche un électron", "Le plus léger des métaux. En perdant un électron, il devient un ion lithium."),
    ("Deux côtés, un liquide", "Carbone d'un côté, oxyde de métal de l'autre. Les ions traversent le liquide, pas les électrons."),
    ("Le courant, c'est le détour", "Les électrons font le tour par ton téléphone : c'est ce flot qui le fait marcher."),
    ("La charge, c'est le retour", "Le chargeur renvoie tout du côté carbone. Vite jusqu'à 80 %, puis doucement."),
    ("Les cycles, et la chaleur", "Chaque cycle use un tout petit peu. La chaleur bien plus : au-delà de 35 °C, c'est définitif."),
    ("Le mythe, et les vrais gestes", "Pas besoin de la vider. Ni soleil, ni oreiller en charge, et la charge optimisée."),
]

# Calage sur la voix. Fins de paragraphes : voix.decouper, la 3e et la 4e corrigées à la main d'après
# les silences (32,70 et non 29,14 : « mais pas les électrons » finit à 32,39 ; 47,13 et non 45,63 :
# « c'est ça, le courant » finit à 46,70).
DECALAGE = 0.5
PAUSES = [7.36, 21.01, 32.70, 47.13, 59.88, 75.85]
FIN_VOIX = 90.17
MOTS = dict(vingt=0.2, branche=2.0, regarder=5.95,
            lithium=9.34, leger=10.25, electron=13.49, ion=18.6,
            deux_cotes=21.35, carbone=24.34, oxygene=26.85, traversent=29.5, pas_electrons=31.3,
            utilises=33.02, tour=38.3, telephone=41.17, ecran=42.91, courant=45.81,
            chargeur=47.56, renvoie=49.87, remplit=52.5, quatre_vingts=56.3, ralentit=57.95,
            cycle=60.34, jour1=63.8, lendemain=65.2, capacite=67.43, chaleur=71.8, trente_cinq=73.29,
            vider=76.27, anciennes=79.3, quand_tu_veux=81.04, gestes=82.53, soleil=83.85, oreiller=84.89,
            optimisee=86.2, merci=88.26)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}


def _glitchs(n=4, graine=41):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(INTRO + 1.0, DUREE - 1.5)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 6.0 for g in sortie):
            sortie.append(round(t, 2))
    return sorted(sortie)


GLITCHS = _glitchs()


def apparait(couleur, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(c * p) for c in couleur)


def melange(a, b, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(x + (y - x) * p) for x, y in zip(a, b))


def depuis(t, cle, duree=0.5):
    return adoucir((t - CUES[cle]) / duree)


def zone():
    return F["haut"], F["bas"]


# ---------- le pourcentage, pendant la décharge et la charge ----------
def charge(t):
    if t < DEBUTS[3]:
        return 100 - 45 * adoucir((t - CUES["utilises"]) / 12)
    u = (t - CUES["renvoie"]) / 8.0                  # la charge : vite jusqu'à 80, puis lentement
    if u <= 0:
        return 55.0
    return 55 + 25 * min(1, u / 0.45) + 20 * max(0.0, min(1, (u - 0.45) / 0.55)) ** 1.6


def compteur(c, t, etape):
    if etape not in (3, 4):
        return
    pct = charge(t)
    couleur = RED if pct < 25 else (AMBRE if pct < 60 else GREEN)
    c.text((W - c.m, F["haut"] + 10), f"{round(pct)} %", c.display(64), couleur, anchor="ra")
    c.protect(W - c.m - 260, F["haut"] + 10, W - c.m, F["haut"] + 90, pad=4)


# ---------- les dessins ----------
def atome(c, cx, cy, r, t, perd):
    """L'atome de lithium, vu de très près : un noyau, 2 électrons proches, 1 électron sur l'orbite extérieure."""
    c.d.ellipse(c._p(cx - r * 0.95, cy - r * 0.95, cx + r * 0.95, cy + r * 0.95), outline=LINE, width=2 * c.s)
    c.d.ellipse(c._p(cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5), outline=LINE, width=2 * c.s)
    c.d.ellipse(c._p(cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), fill=VIOLET, outline=VIOLET_SOFT, width=2 * c.s)
    signe = "Li+" if perd > 0.6 else "Li"
    c.text((cx, cy), signe, c.display(int(r * 0.22)), WHITE, anchor="mm")
    for k in range(2):
        a = t * 1.6 + k * math.pi
        ex, ey = cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5
        c.d.ellipse(c._p(ex - 10, ey - 10, ex + 10, ey + 10), fill=ELECTRON)
    a = t * 0.9
    ex, ey = cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95
    if perd > 0:
        ex += perd * r * 1.6
        ey -= perd * r * 0.9
    c.d.ellipse(c._p(ex - 14, ey - 14, ex + 14, ey + 14), fill=ELECTRON, outline=WHITE, width=2 * c.s)
    return ex, ey


def batterie(c, x0, y0, x1, y1, ions_gauche=1.0, q=1.0, t=0.0):
    """La batterie en coupe : carbone (côté −) | liquide | oxyde de métal (côté +). ions_gauche : part des ions côté carbone."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * c.s, fill=SURFACE, outline=apparait(MUTED, q), width=3 * c.s)
    w = x1 - x0
    gx1, dx0 = x0 + w * 0.36, x0 + w * 0.64
    c.d.rectangle(c._p(x0 + 14, y0 + 14, gx1, y1 - 14), fill=apparait(CARBONE, q))
    c.d.rectangle(c._p(dx0, y0 + 14, x1 - 14, y1 - 14), fill=apparait(OXYDE, q))
    c.d.rectangle(c._p(gx1, y0 + 14, dx0, y1 - 14), fill=apparait(LIQUIDE, q))
    for yy in range(int(y0 + 30), int(y1 - 20), 34):          # le carbone : des feuillets d'hexagones (graphite)
        for xx in range(int(x0 + 30), int(gx1 - 14), 30):
            c.d.regular_polygon((xx * c.s, yy * c.s, 12 * c.s), 6, outline=apparait((60, 90, 140), q), width=1 * c.s)
    for yy in range(int(y0 + 28), int(y1 - 14), 28):          # l'oxyde de métal : une grille
        c.d.line(c._p(dx0 + 6, yy, x1 - 20, yy), fill=apparait((90, 60, 120), q), width=1 * c.s)
    for yy in range(int(y0 + 40), int(y1 - 20), 46):          # le liquide : quelques vagues
        pts = [(gx1 + 8 + k * 10, yy + 5 * math.sin(k * 0.8 + t * 2)) for k in range(int((dx0 - gx1 - 16) / 10) + 1)]
        c.d.line([(x * c.s, y * c.s) for x, y in pts], fill=apparait((40, 110, 120), q), width=1 * c.s)
    n = 10                                                    # les ions : 10 places de chaque côté
    for k in range(n):
        ligne, col = k % 5, k // 5
        yi = y0 + 40 + ligne * (y1 - y0 - 80) / 4
        xa = x0 + 44 + col * 56
        xb = dx0 + 34 + col * 56
        f = max(0.0, min(1.0, (ions_gauche - k / n) * n / 2.5))
        x = xb + (xa - xb) * f
        c.d.ellipse(c._p(x - 12, yi - 12, x + 12, yi + 12), fill=apparait(GREEN, q))
        c.text((x, yi), "+", c.mono(14, 500), apparait((0, 40, 20), q), anchor="mm")
    c.protect(x0, y0, x1, y1, pad=6)
    return gx1, dx0


def etiquette(c, x, y, texte, couleur, q=1.0, anchor="mm"):
    if q <= 0:
        return
    c.text((x, y), texte, c.mono(F["texte_px"] - 2, 500), apparait(couleur, q), anchor=anchor)


def fil(c, points, couleur, largeur=6):
    c.d.line([(x * c.s, y * c.s) for x, y in points], fill=couleur, width=largeur * c.s, joint="curve")


def le_long(points, u):
    """Un point à la fraction u (0 à 1) d'une ligne brisée."""
    longueurs = [math.dist(points[k], points[k + 1]) for k in range(len(points) - 1)]
    d = (u % 1.0) * sum(longueurs)
    for k, l in enumerate(longueurs):
        if d <= l:
            a = d / l if l else 0
            return points[k][0] + (points[k + 1][0] - points[k][0]) * a, points[k][1] + (points[k + 1][1] - points[k][1]) * a
        d -= l
    return points[-1]


def telephone_mini(c, cx, cy, w, h, allume):
    c.d.rounded_rectangle(c._p(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=22 * c.s, fill=(10, 16, 13), outline=MUTED, width=3 * c.s)
    c.d.rectangle(c._p(cx - w / 2 + 12, cy - h / 2 + 24, cx + w / 2 - 12, cy + h / 2 - 20), fill=melange((6, 14, 10), (30, 120, 90), allume))
    if allume > 0.3:
        for k in range(3):
            yy = cy - h / 2 + 50 + k * 30
            c.d.rounded_rectangle(c._p(cx - w / 2 + 26, yy, cx + w / 2 - 26 - k * 20, yy + 12), radius=6 * c.s, fill=apparait(WHITE, allume * 0.7))


def chargeur(c, cx, cy, w):
    c.d.rounded_rectangle(c._p(cx - w / 2, cy - w * 0.45, cx + w / 2, cy + w * 0.45), radius=14 * c.s, fill=(30, 36, 34), outline=MUTED, width=3 * c.s)
    c.d.rectangle(c._p(cx - w * 0.2, cy - w * 0.75, cx - w * 0.1, cy - w * 0.45), fill=MUTED)
    c.d.rectangle(c._p(cx + w * 0.1, cy - w * 0.75, cx + w * 0.2, cy - w * 0.45), fill=MUTED)
    pts = [(cx + 6, cy - 34), (cx - 16, cy + 4), (cx, cy + 4), (cx - 6, cy + 34), (cx + 16, cy - 4), (cx, cy - 4)]
    c.d.polygon([(x * c.s, y * c.s) for x, y in pts], fill=AMBRE)


# ---------- les scènes ----------
def scene_intro(c, t):
    h0, h1 = zone()
    cy = (h0 + h1) / 2
    c.text((W / 2, h0 + 90), "20 %", c.display(150), RED, anchor="mm")
    telephone_mini(c, W / 2, cy + 110, 200, 330, 0.25)
    c.protect(W / 2 - 110, cy - 60, W / 2 + 110, cy + 290, pad=4)
    q = depuis(t, "branche", 0.4)
    if q > 0:
        fil(c, [(W / 2, cy + 275), (W / 2, cy + 275 + 60 * q)], apparait(MUTED, q), 8)
        etiquette(c, W / 2 + 170, cy + 110, "branché…", GREEN, q)


def scene_lithium(c, t):
    h0, h1 = zone()
    r = (h1 - h0) * 0.28
    cx, cy = W / 2 - 80, h0 + (h1 - h0) * 0.44
    perd = adoucir((t - CUES["ion"]) / 1.4)
    ex, ey = atome(c, cx, cy, r, t, perd)
    c.protect(cx - r, cy - r, cx + r, cy + r, pad=8)
    etiquette(c, cx, cy + r + 34, "le lithium, vu de très près", MUTED, depuis(t, "lithium", 0.4))
    etiquette(c, c.m, h0 + 20, "le plus léger de tous les métaux", VIOLET_SOFT, depuis(t, "leger", 0.4), anchor="la")
    q = depuis(t, "electron", 0.4)
    if q > 0 and perd < 0.2:
        etiquette(c, ex + 26, ey - 40, "un électron", ELECTRON, q, anchor="la")
    if perd > 0:
        etiquette(c, min(ex + 26, W - c.m), ey - 34, "parti !", ELECTRON, perd, anchor="ra" if ex + 160 > W - c.m else "la")
        c.box(c.m, h1 - 110, W - c.m, h1 - 24, fill=SURFACE, outline=apparait(GREEN, perd))
        c.text((c.m + 30, h1 - 67), "lithium − 1 électron = ion lithium (Li+)", c.mono(F["texte_px"], 500), apparait(GREEN, perd), anchor="lm")
        c.protect(c.m, h1 - 110, W - c.m, h1 - 24, pad=4)


def scene_cotes(c, t):
    h0, h1 = zone()
    x0, x1 = c.m, W - c.m
    y0 = h0 + 70
    y1 = y0 + (h1 - h0) * 0.52
    gx1, dx0 = batterie(c, x0, y0, x1, y1, ions_gauche=1.0, q=depuis(t, "deux_cotes", 0.6), t=t)
    etiquette(c, (x0 + gx1) / 2, y0 - 30, "carbone (−)", (120, 160, 230), depuis(t, "carbone", 0.4))
    etiquette(c, (dx0 + x1) / 2, y0 - 30, "oxyde de métal (+)", VIOLET_SOFT, depuis(t, "oxygene", 0.4))
    etiquette(c, (gx1 + dx0) / 2, y1 + 30, "liquide", (90, 190, 200), depuis(t, "deux_cotes", 0.6))
    yy = (y0 + y1) / 2
    p = adoucir((t - CUES["traversent"]) / 1.6)
    if 0 < p < 1:
        x = gx1 - 30 + (dx0 - gx1 + 60) * p
        c.d.ellipse(c._p(x - 14, yy - 84, x + 14, yy - 56), fill=GREEN, outline=WHITE, width=2 * c.s)
    etiquette(c, (gx1 + dx0) / 2, y1 + 72, "les ions passent", GREEN, depuis(t, "traversent", 0.4))
    q = depuis(t, "pas_electrons", 0.4)
    if q > 0:
        x = gx1 + 20 * min(1, (t - CUES["pas_electrons"]) / 0.6)
        c.d.ellipse(c._p(x - 13, yy + 27, x + 13, yy + 53), fill=ELECTRON)
        c.d.line(c._p(gx1 + 50, yy + 20, gx1 + 90, yy + 60), fill=RED, width=5 * c.s)
        c.d.line(c._p(gx1 + 90, yy + 20, gx1 + 50, yy + 60), fill=RED, width=5 * c.s)
        etiquette(c, (gx1 + dx0) / 2, y1 + 112, "les électrons, non", RED, q)


def circuit(c, t, mode):
    """La batterie en bas ; le fil monte et passe par le téléphone (décharge) ou le chargeur (charge)."""
    h0, h1 = zone()
    x0, x1 = c.m + 40, W - c.m - 40
    y1 = h1 - 40
    y0 = y1 - (h1 - h0) * 0.36
    if mode == "decharge":
        ions = 1 - 0.55 * adoucir((t - CUES["utilises"]) / 12)
    else:
        ions = 0.45 + 0.55 * adoucir((t - CUES["renvoie"]) / 8)
    gx1, dx0 = batterie(c, x0, y0, x1, y1, ions_gauche=ions, t=t)
    yf = h0 + 240
    gauche = [(x0 + 60, y0), (x0 + 60, yf), (W / 2 - 110, yf)]
    droite = [(W / 2 + 110, yf), (x1 - 60, yf), (x1 - 60, y0)]
    fil(c, gauche, LINE)
    fil(c, droite, LINE)
    etiquette(c, x0 + 60, y0 + 30, "−", WHITE)
    etiquette(c, x1 - 60, y0 + 30, "+", WHITE)
    chemin = gauche + droite if mode == "decharge" else list(reversed(droite)) + list(reversed(gauche))
    debut = CUES["tour"] if mode == "decharge" else CUES["renvoie"]
    q = adoucir((t - debut) / 0.8)
    if q > 0:                                                # les électrons, en jaune, dans le fil
        for k in range(10):
            x, y = le_long(chemin, k / 10 + (t - debut) * 0.18)
            c.d.ellipse(c._p(x - 10, y - 10, x + 10, y + 10), fill=apparait(ELECTRON, q))
    yy = (y0 + y1) / 2                                        # les ions, à travers le liquide
    for k in range(3):
        u = (t * 0.5 + k / 3) % 1.0
        if mode == "charge":
            u = 1 - u
        x = gx1 + (dx0 - gx1) * u
        c.d.ellipse(c._p(x - 11, yy - 11 + (k - 1) * 34, x + 11, yy + 11 + (k - 1) * 34), fill=GREEN)
    return yf


def scene_decharge(c, t):
    yf = circuit(c, t, "decharge")
    telephone_mini(c, W / 2, yf, 180, 240, depuis(t, "ecran", 0.5))
    c.protect(W / 2 - 100, yf - 130, W / 2 + 100, yf + 130, pad=4)
    etiquette(c, W / 2, yf + 146, "ton téléphone", MUTED, depuis(t, "telephone", 0.4))
    if t >= CUES["tour"]:
        texte = "ce flot d'électrons = le courant" if t >= CUES["courant"] else "les électrons font le détour"
        c.box(c.m, F["haut"] + 10, c.m + 480, F["haut"] + 80, fill=SURFACE, outline=ELECTRON)
        c.text((c.m + 24, F["haut"] + 45), texte, c.mono(F["texte_px"] - 2, 500), ELECTRON, anchor="lm")
        c.protect(c.m, F["haut"] + 10, c.m + 480, F["haut"] + 80, pad=4)


def courbe(c, x0, y0, x1, y1, t):
    """La courbe de charge (illustration) : elle monte vite jusqu'à 80 %, puis lentement."""
    c.d.line(c._p(x0, y1, x1, y1), fill=LINE, width=2 * c.s)
    c.d.line(c._p(x0, y0, x0, y1), fill=LINE, width=2 * c.s)
    y80 = y1 - (y1 - y0) * 0.8
    c.d.line(c._p(x0, y80, x1, y80), fill=apparait(AMBRE, 0.5), width=1 * c.s)
    c.text((x0 - 10, y80), "80 %", c.mono(18, 500), AMBRE, anchor="rm")
    c.text((x0 - 10, y0), "100 %", c.mono(18, 500), MUTED, anchor="rm")
    c.text((x1, y1 + 10), "temps", c.mono(18), MUTED, anchor="ra")
    u = max(0.0, min(1.0, (t - CUES["renvoie"]) / 8.0))
    pts = []
    for k in range(int(u * 60) + 1):
        v = k / 60
        niveau = 0.55 + 0.25 * min(1, v / 0.45) + 0.2 * max(0.0, min(1, (v - 0.45) / 0.55)) ** 1.6
        pts.append((x0 + (x1 - x0) * v, y1 - (y1 - y0) * niveau))
    if len(pts) > 1:
        c.d.line([(x * c.s, y * c.s) for x, y in pts], fill=GREEN, width=4 * c.s)
    c.protect(x0 - 70, y0 - 10, x1, y1 + 30, pad=4)


def scene_charge(c, t):
    yf = circuit(c, t, "charge")
    chargeur(c, W / 2, yf, 140)
    c.protect(W / 2 - 80, yf - 110, W / 2 + 80, yf + 80, pad=4)
    etiquette(c, W / 2, yf + 110, "le chargeur pousse dans l'autre sens", MUTED, depuis(t, "chargeur", 0.4))
    if t >= CUES["remplit"]:
        x0 = c.m + 80
        courbe(c, x0, F["haut"] + 14, x0 + 300, F["haut"] + 130, t)
        etiquette(c, x0 + 316, F["haut"] + 50, "vite…", GREEN, depuis(t, "quatre_vingts", 0.4), anchor="la")
        etiquette(c, x0 + 316, F["haut"] + 90, "puis doucement", AMBRE, depuis(t, "ralentit", 0.4), anchor="la")


def scene_cycles(c, t):
    h0, h1 = zone()
    y = h0 + 20
    c.text((c.m, y), "un cycle = 100 % utilisés, pas forcément d'un coup", c.mono(F["texte_px"], 500), WHITE)
    y += 60
    larg = W - 2 * c.m
    for k, (cle, part, label) in enumerate((("jour1", 0.75, "jour 1 : 75 %"), ("lendemain", 0.25, "jour 2 : 25 %"))):
        q = depuis(t, cle, 0.6)
        yy = y + k * 80
        c.d.rounded_rectangle(c._p(c.m, yy, c.m + larg, yy + 44), radius=10 * c.s, fill=(8, 22, 15), outline=LINE, width=2 * c.s)
        x_debut = c.m + (larg * 0.75 if k else 0)
        if q > 0:
            c.d.rounded_rectangle(c._p(x_debut, yy, x_debut + larg * part * q, yy + 44), radius=10 * c.s, fill=VIOLET_SOFT if k else GREEN)
            c.text((c.m + 16, yy + 22), label, c.mono(F["texte_px"] - 2, 500), (0, 0, 0) if not k else WHITE, anchor="lm")
    c.protect(c.m, y, W - c.m, y + 124, pad=4)
    q = depuis(t, "lendemain", 0.8)
    if q > 0:
        c.text((c.m, y + 140), "= 1 cycle", c.display(46, 600), apparait(WHITE, q))
    y += 250
    cap = 1.0 - 0.05 * adoucir((t - CUES["capacite"]) / 3) - 0.15 * adoucir((t - CUES["trente_cinq"]) / 1.5)
    c.text((c.m, y), "capacité de la batterie (illustration)", c.mono(F["texte_px"] - 2, 500), MUTED)
    jx1 = W - c.m - 200
    c.d.rounded_rectangle(c._p(c.m, y + 44, jx1, y + 84), radius=20 * c.s, fill=(8, 22, 15), outline=LINE, width=2 * c.s)
    c.d.rounded_rectangle(c._p(c.m, y + 44, c.m + (jx1 - c.m) * cap, y + 84), radius=20 * c.s, fill=melange(GREEN, AMBRE, (1 - cap) / 0.2))
    c.protect(c.m, y, jx1, y + 84, pad=4)
    q = depuis(t, "chaleur", 0.5)
    if q > 0:
        tx = W - c.m - 90
        c.d.rounded_rectangle(c._p(tx - 16, y - 40, tx + 16, y + 90), radius=16 * c.s, outline=apparait(RED, q), width=3 * c.s)
        c.d.ellipse(c._p(tx - 30, y + 80, tx + 30, y + 140), fill=apparait(RED, q))
        niveau = 120 * (0.2 + 0.75 * depuis(t, "trente_cinq", 1.2))
        c.d.rectangle(c._p(tx - 8, y + 90 - niveau, tx + 8, y + 100), fill=apparait(RED, q))
        c.protect(tx - 40, y - 50, tx + 40, y + 150, pad=4)
        if t >= CUES["trente_cinq"]:
            etiquette(c, W - c.m, y + 180, "au-delà de 35 °C : perte définitive", RED, depuis(t, "trente_cinq", 0.4), anchor="ra")


def scene_gestes(c, t):
    from conseil_site_telephone import case_a_cocher
    h0, h1 = zone()
    y = h0 + 20
    x0, x1 = c.m, W - c.m
    c.box(x0, y, x1, y + 110, fill=SURFACE, outline=LINE)
    c.para((x0 + 30, y + 32), "« Vide-la à 0 % avant de recharger. »", c.display(34, 600), fill=WHITE, width=x1 - x0 - 60)
    c.protect(x0, y, x1, y + 110, pad=4)
    q = depuis(t, "anciennes", 0.4)
    if q > 0:
        c.d.line(c._p(x0 + 20, y + 92, x0 + 20 + (x1 - x0 - 40) * q, y + 20), fill=RED, width=7 * c.s)
        etiquette(c, x1, y + 136, "valable pour les anciennes batteries", RED, q, anchor="ra")
    q = depuis(t, "quand_tu_veux", 0.4)
    if q > 0:
        c.text((x0, y + 176), "recharge-la quand tu veux", c.mono(F["texte_px"] + 2, 500), apparait(GREEN, q))
    y += 236
    for k, (cle, texte) in enumerate((("soleil", "Pas de téléphone au soleil"),
                                      ("oreiller", "Pas sous l'oreiller pendant la charge"),
                                      ("optimisee", "La charge optimisée activée"))):
        q = depuis(t, cle, 0.4)
        yy = y + k * 100
        c.box(x0, yy, x1, yy + 86, fill=SURFACE, outline=apparait(GREEN, q) if q > 0 else LINE)
        case_a_cocher(c, x0 + 24, yy + 20, taille=46, cochee=q > 0.5)
        c.para((x0 + 96, yy + 24), texte, c.mono(F["texte_px"], 500), fill=WHITE if q > 0 else MUTED, width=x1 - x0 - 120)
        c.protect(x0, yy, x1, yy + 86, pad=4)
    q = depuis(t, "merci", 0.5)
    if q > 0:
        c.para((x0, y + 3 * 100 + 10), "Ta batterie te dira merci.", c.display(40, 600), fill=apparait(GREEN, q))


SCENES = [scene_lithium, scene_cotes, scene_decharge, scene_charge, scene_cycles, scene_gestes]


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "batterie")
    c.para((c.m, F["titre"]), "Ta batterie, de l'intérieur", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        scene_intro(c, t)
        c.para((c.m, F["legende"] + 10), "Tu la branches tous les jours. Prenons le temps de regarder dedans.",
               c.display(32, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        SCENES[etape - 1](c, t)
        compteur(c, t, etape)
        nom, detail = ETAPES[etape - 1]
        y = F["legende"]
        c.text((c.m, y), f"0{etape}", c.display(46), apparait(VIOLET, u / 0.3))
        c.text((c.m + 90, y + 4), nom, c.display(F["nom_px"]), apparait(WHITE, u / 0.3))
        c.para((c.m + 90, y + 18 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
               width=W - 2 * c.m - 90, fill=apparait(TEXT, (u - 0.15) / 0.35))
    for g in GLITCHS:
        if 0 <= t - g < 0.12:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="enregistre-le" if etape == 6 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « jeu » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(k["branche"], son.blip(72)), (k["ion"], son.ping(88, 0.4)), (k["traversent"], son.blip(80)),
               (k["pas_electrons"], son.blip(52, 0.2)), (k["ecran"], son.souffle(0.6, graine=8)), (k["courant"], son.reussite()),
               (k["renvoie"], son.souffle(0.8, graine=9, monte=False)), (k["quatre_vingts"], son.blip(84)),
               (k["lendemain"], son.ping(86, 0.4)), (k["trente_cinq"], son.blip(56, 0.25)),
               (k["anciennes"], son.glitch(duree=0.14, graine=11)), (k["quand_tu_veux"], son.ping(88, 0.5)),
               (k["soleil"], son.tic(graine=1)), (k["oreiller"], son.tic(graine=2)), (k["optimisee"], son.tic(graine=3)),
               (k["merci"], son.reussite())]
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="jeu"), effets)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)
    return sortie


def sonoriser():
    import son
    wav = bande_son(OUT / "bande-son.wav")
    for nom in FORMATS:
        son.ajouter_son(OUT / f"{NOM}-{nom}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1:]
    if mode == ["son"]:
        sonoriser()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if mode == ["apercu"]:
            instants = [3.0, CUES["electron"] + 1.0, CUES["ion"] + 1.6, CUES["oxygene"] + 0.8, CUES["pas_electrons"] + 0.9,
                        CUES["ecran"] + 1.0, CUES["courant"] + 0.8, CUES["ralentit"] + 1.0, CUES["lendemain"] + 1.0,
                        CUES["trente_cinq"] + 1.2, CUES["quand_tu_veux"] + 0.6, DUREE - 0.8]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
