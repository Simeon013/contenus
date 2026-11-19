"""Illustration animée avec voix : comment l'écran tactile sait où tu touches (version détaillée, 19/11).

    python modeles/anim_ecran_tactile.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_ecran_tactile.py apercu     # quelques images fixes par format
    python modeles/anim_ecran_tactile.py son        # refait seulement le son

Sortie dans calendrier/2026-12-09-anim-ecran-tactile/ (environ 115 s) : tactile-voix-4x5.mp4 (1080 × 1350) et
tactile-voix-9x16.mp4 (1080 × 1920, reel Instagram).

Refaite plus détaillée à la demande de Siméon (18/11 : « la vidéo manque de détails, les visuels ne sont
pas faciles à comprendre, sois plus imaginatif, montre mieux les choses ») : 6 étapes, une scène dessinée
par étape, dont deux vues en coupe :
1. les trois couches, en éclaté (vitre de protection, vitre couverte de fils, contrôleur) ;
2. la grille de fils transparents (on voit les icônes de l'écran au travers), une charge à chaque croisement ;
3. le doigt sur la vitre, vu en coupe : la charge des croisements juste en dessous baisse ;
4. le contrôleur qui mesure les 150 croisements d'une grille de 10 × 15, trouve le centre, envoie la position ;
5. deux doigts, deux zones : le zoom sur une photo ;
6. le gant, en coupe : rien ne bouge ; puis retour sur le téléphone ;
7. d'hier à aujourd'hui : 1994 (IBM Simon : on appuie, au stylet, un seul point, pas de zoom à deux doigts),
   2007 (l'iPhone rend populaire l'écran capacitif : un contact suffit, plusieurs doigts), aujourd'hui (même
   principe, la grille souvent cachée dans l'écran). La vitesse de lecture (120 à 240 fois par seconde) a été
   retirée le 19/11 : un gain de quelques millièmes de seconde, peu parlant.
Toute la voix est générée en un seul appel (19/11 : un recollage de la seule étape 7 avait laissé une phrase
en double et un changement de ton ; ne jamais recoller deux générations différentes).
Revue le 19/11 à la demande de Siméon : préciser que ces trois couches sont celles du tactile (l'écran en a
d'autres) et que la grille est souvent intégrée à l'écran sur les modèles récents ; la puce est reliée par
une nappe (selon le modèle, sur la nappe ou fusionnée avec la puce d'affichage) ; téléphones aux vraies
proportions ; ajout de l'évolution.
La vidéo suit la voix (voix-tactile.wav, un seul appel ; texte dans voix-tactile.txt). Les instants des
phrases viennent d'une transcription horodatée de la voix (gemini-3.7-flash), recalée sur les silences
réels (ses horaires étaient étirés d'environ 10 %).
Ambiance sonore « reseau ».
Faits : MicroTouch, FAQ « Projected Capacitive » (vitre de capteur à lignes et colonnes en oxyde d'indium
et d'étain, transparent et conducteur ; vitre de protection par-dessus ; contrôleur ; le toucher attire
une petite charge ; mesure de chaque croisement, l'exemple 10 × 15 = 150 ; plusieurs doigts à la fois) ;
Analog Devices (le doigt, conducteur, réduit la charge mesurée au croisement) ; Synaptics et Electronic
Design (capteur « on-cell » / « in-cell », puce tactile sur la nappe ou fusionnée avec la puce d'affichage,
TDDI) ; Computer History Museum (IBM Simon, 1994, écran tactile au stylet) ; Apple, communiqué du 9/01/2007
(écran multi-touch) ; Samsung Newsroom (beaucoup d'écrans lisent le doigt jusqu'à 120 fois par seconde,
le Galaxy S20 240 fois ; plus utilisé à l'écran).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import BLACK, FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-09-anim-ecran-tactile"
NOM = "tactile-voix"
VOIX = OUT / "voix-tactile.wav"
AMBRE = (242, 184, 75)
PEAU = (196, 150, 118)
VERRE = (120, 200, 210)
CHARGE = (255, 214, 92)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=290, bas=985, legende=1010,
                dechirures=(290, 990), nom_px=38, texte_px=24),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=510, bas=1400, legende=1440,
                 dechirures=(510, 1400), nom_px=44, texte_px=28),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Trois éléments pour le tactile", "Une vitre de protection, une grille de fils (à part, ou dans l'écran), et une puce reliée par une nappe\u00a0: le contrôleur."),
    ("Une grille de fils transparents", "Oxyde d'indium et d'étain : il conduit l'électricité et reste transparent. Une charge à chaque croisement."),
    ("Ton doigt attire la charge", "Ton corps conduit un peu l'électricité : sous ton doigt, et seulement là, la charge mesurée baisse."),
    ("Le contrôleur mesure tout", "Chaque croisement, un par un, sans arrêt. Il trouve le centre et envoie la position au téléphone."),
    ("Plusieurs doigts à la fois", "Chaque croisement est mesuré à part : deux doigts, deux zones. C'est ce qui permet de zoomer."),
    ("Et avec des gants ?", "Le tissu ne conduit pas l'électricité : la charge ne bouge pas, l'écran ne voit rien."),
    ("D'hier à aujourd'hui", "1994 : on appuie, un seul point. 2007 : un simple contact, plusieurs doigts. Aujourd'hui : même principe, la grille cachée dans l'écran."),
]

DECALAGE = 0.5
PAUSES = [10.65, 32.0, 46.75, 57.65, 70.3, 77.6, 86.44]
FIN_VOIX = 113.23
MOTS = dict(touche=0.0, bouton=4.84, comment=6.58,
            couches=10.65, trois=12.93, vitre=15.32, fils=17.3, aparte=20.48, recents=22.96, puce=25.94, nappe=28.03, calculs=30.11,
            materiau=32.0, transparent=34.02, indium=35.43, grille=37.86, lignes=39.07, colonnes=40.08, croise=41.09, prete=43.52,
            corps=46.75, doigt=48.99, attire=50.72, seulement=53.98, baisse=55.61,
            mesure=57.65, unparun=59.77, cent50=63.35, repere=65.18, centre=67.31, envoie=68.27,
            plusieurs=72.66, ecarter=74.82, zoom=76.37,
            gants=77.6, tissu=79.76, bouge=81.39, rien=82.65, circuit=84.0,
            evolution=86.44, an1994=88.58, simon=89.8, stylet=93.07, appuyer=94.89, unpoint=96.71, impossible=98.98,
            an2007=100.68, iphone=101.5, contact=105.2, plusieurs2=107.3, aujourdhui=109.61, principe=110.5, cachee=111.6)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}

LIGNES, COLONNES = 10, 15
CIBLE = (6.4, 4.3)          # le point touché, en coordonnées de grille (colonne, ligne)


def _glitchs(n=4, graine=53):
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


def etiquette(c, x, y, texte, couleur, q=1.0, anchor="mm", taille=None):
    if q <= 0:
        return
    c.text((x, y), texte, c.mono(taille or (F["texte_px"] - 2), 500), apparait(couleur, q), anchor=anchor)


def poly(c, pts, **kw):
    c.d.polygon([(x * c.s, y * c.s) for x, y in pts], **kw)


# ---------- les dessins communs ----------
PROPORTION = Canvas.TELEPHONE_RATIO      # le téléphone de référence de content_kit (2,1 fois plus haut que large)


def telephone(c, cx, cy, w, h, contenu=None, q=1.0):
    """Le téléphone de référence (content_kit) : seule la hauteur compte, la largeur s'en déduit."""
    return c.telephone(cx, cy, h, contenu, q)


def icones(c, ex0, ey0, ex1, ey1, q=1.0):
    """Les icônes d'un écran d'accueil (redessinées, aucune vraie appli)."""
    couleurs = [GREEN, VIOLET_SOFT, AMBRE, (90, 190, 220), (255, 120, 150), (140, 220, 120)]
    n = 4
    pas = (ex1 - ex0) / n
    for k in range(24):
        i, j = k % n, k // n
        x = ex0 + pas * (i + 0.5)
        y = ey0 + pas * 0.6 + j * pas * 1.15
        if y + pas * 0.3 > ey1:
            break
        r = pas * 0.3
        c.d.rounded_rectangle(c._p(x - r, y - r, x + r, y + r), radius=int(r * 0.4 * c.s), fill=apparait(couleurs[k % 6], q))


def toucher(c, x, y, t, q):
    """Le bout du doigt vu de face, et une onde qui part du point touché."""
    if q <= 0:
        return
    r = 16 + 110 * ((t * 0.8) % 1)
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), outline=apparait(GREEN, q * (1 - (t * 0.8) % 1)), width=3 * c.s)
    c.d.ellipse(c._p(x - 24, y - 24, x + 24, y + 24), fill=apparait(PEAU, q))


# ---------- les scènes ----------
def scene_intro(c, t):
    h0, h1 = zone()
    cx, cy = W / 2, (h0 + h1) / 2 + 10
    hh = (h1 - h0) - 60
    w = hh / PROPORTION
    ex0, ey0, ex1, ey1 = telephone(c, cx, cy, w, hh, lambda a, b, d, e: icones(c, a, b, d, e))
    toucher(c, ex0 + (ex1 - ex0) * 0.62, ey0 + (ey1 - ey0) * 0.45, t, adoucir(t / 0.5))
    etiquette(c, cx + w / 2 + 30, cy - 40, "aucun bouton", MUTED, depuis(t, "bouton", 0.4), anchor="la")
    etiquette(c, cx + w / 2 + 30, cy - 6, "sous le doigt…", MUTED, depuis(t, "bouton", 0.4), anchor="la")
    q = depuis(t, "comment", 0.4)
    if q > 0:
        c.text((cx - w / 2 - 50, cy), "?", c.display(140), apparait(VIOLET, q), anchor="rm")


def couche(c, cx, cy, w, h, dy, couleur, contour, q, contenu=None):
    """Une couche vue en perspective (un losange épais) ; renvoie ses 4 coins (gauche, haut, droite, bas)."""
    pts = [(cx - w / 2, cy + dy), (cx, cy - h / 2 + dy), (cx + w / 2, cy + dy), (cx, cy + h / 2 + dy)]
    epais = 12
    bas = [(x, y + epais) for x, y in pts]
    poly(c, [pts[0], pts[3], bas[3], bas[0]], fill=apparait(melange(couleur, (0, 0, 0), 0.4), q))
    poly(c, [pts[3], pts[2], bas[2], bas[3]], fill=apparait(melange(couleur, (0, 0, 0), 0.55), q))
    poly(c, pts, fill=apparait(couleur, q), outline=apparait(contour, q), width=2 * c.s)
    if contenu:
        contenu(pts)
    return pts


def scene_couches(c, t):
    h0, h1 = zone()
    w, h = W * 0.48, (h1 - h0) * 0.3
    cx, cy = c.m + w / 2, (h0 + h1) / 2 - 10
    ecart = (h1 - h0) * 0.16 * adoucir((t - CUES["trois"]) / 1.4)
    # « sur beaucoup de modèles récents, elle est directement dans l'écran » : la grille descend dans l'écran,
    # puis remonte quand on passe à la puce
    dedans = adoucir((t - CUES["recents"]) / 0.9) * (1 - adoucir((t - CUES["puce"]) / 0.9))
    q1, q2, q3 = depuis(t, "couches", 0.6), depuis(t, "fils", 0.5), depuis(t, "puce", 0.5)

    def grille(pts):
        (lx, ly), (tx, ty), (rx, ry), (bx, by) = pts
        for k in range(1, 10):
            a = k / 10
            c.d.line([(lx + (tx - lx) * a) * c.s, (ly + (ty - ly) * a) * c.s, (bx + (rx - bx) * a) * c.s, (by + (ry - by) * a) * c.s],
                     fill=apparait(GREEN, q2 * 0.8), width=2 * c.s)
            c.d.line([(lx + (bx - lx) * a) * c.s, (ly + (by - ly) * a) * c.s, (tx + (rx - tx) * a) * c.s, (ty + (ry - ty) * a) * c.s],
                     fill=apparait(VIOLET_SOFT, q2 * 0.8), width=2 * c.s)

    def ecran(pts):
        (lx, ly), (tx, ty), (rx, ry), (bx, by) = pts
        for k in range(6):                          # quelques taches de couleur : l'image affichée
            a, b = 0.2 + 0.12 * (k % 3), 0.25 + 0.25 * (k // 3)
            x = lx + (tx - lx) * a + (bx - lx) * b
            y = ly + (ty - ly) * a + (by - ly) * b
            c.d.ellipse(c._p(x - 14, y - 8, x + 14, y + 8), fill=apparait([GREEN, VIOLET_SOFT, AMBRE][k % 3], q1 * 0.7))

    # sous l'écran : ses propres couches, en traits fins (on ne les détaille pas, elles ne servent pas au tactile)
    for k in (2, 1, 0):
        couche(c, cx, cy, w, h, ecart + 26 + 14 * k, (10, 20, 16), (30, 50, 40), q1 * 0.6)
    couche(c, cx, cy, w, h, ecart, (14, 40, 30), LINE, q1, ecran)
    dy_fils = ecart * dedans * 0.92
    pts_fils = couche(c, cx, cy, w, h, dy_fils, (20, 30, 34) if dedans < 0.5 else (14, 40, 30), LINE,
                      max(q1, q2), grille if q2 > 0 else None)
    couche(c, cx, cy, w, h, -ecart, (60, 110, 120), VERRE, q1 * 0.55)
    xe = cx + w / 2 + 64
    etiquette(c, c.m, h0 + 16, "pour le tactile, trois éléments comptent", WHITE, depuis(t, "trois", 0.4), anchor="la")
    etiquette(c, xe, cy - ecart, "vitre de protection", VERRE, depuis(t, "vitre", 0.4), anchor="lm")
    if dedans < 0.5:
        etiquette(c, xe, cy + dy_fils, "grille de fils", GREEN, q2, anchor="lm")
        etiquette(c, xe, cy + dy_fils + 30, "sur une vitre à part", MUTED, depuis(t, "aparte", 0.4), anchor="lm")
    else:
        etiquette(c, xe, cy + ecart - 96, "modèles récents :", GREEN, 1, anchor="lm")
        etiquette(c, xe, cy + ecart - 66, "la grille est", GREEN, 1, anchor="lm")
        etiquette(c, xe, cy + ecart - 36, "dans l'écran", GREEN, 1, anchor="lm")
    etiquette(c, xe, cy + ecart + 6, "l'écran (l'image)", MUTED, q1, anchor="lm")
    etiquette(c, xe, cy + ecart + 36, "+ ses propres couches", FAINT, q1, anchor="lm")
    if q3 > 0:                                         # le contrôleur, relié par une nappe souple
        px, py = W - c.m - 90, h1 - 70
        rx, ry = pts_fils[2]                           # la nappe part du bord de la grille
        xv = rx + 34
        nap = (196, 120, 50)                           # une nappe : un ruban plat, souvent cuivré
        qn = max(0.35, q3 * depuis(t, "nappe", 0.6))
        c.d.line([(x * c.s, y * c.s) for x, y in [(rx - 6, ry + 6), (xv, ry + 6), (xv, py), (px - 70, py)]],
                 fill=apparait(nap, qn), width=26 * c.s, joint="curve")
        for o in (-7, 0, 7):                           # les pistes de la nappe
            c.d.line([(x * c.s, y * c.s) for x, y in [(rx - 6, ry + 6 + o), (xv - o, ry + 6 + o), (xv - o, py + o), (px - 70, py + o)]],
                     fill=apparait((240, 190, 120), qn), width=1 * c.s)
        c.d.rounded_rectangle(c._p(px - 70, py - 46, px + 70, py + 46), radius=10 * c.s, fill=apparait((24, 28, 26), q3), outline=apparait(GREEN, q3), width=3 * c.s)
        for k in range(5):
            for sens in (-1, 1):
                c.d.line(c._p(px - 50 + k * 25, py + sens * 46, px - 50 + k * 25, py + sens * 60), fill=apparait(MUTED, q3), width=3 * c.s)
        c.text((px, py), "puce", c.mono(20, 500), apparait(GREEN, q3), anchor="mm")
        etiquette(c, px, py - 84, "le contrôleur", GREEN, q3)
        etiquette(c, (xv + px - 70) / 2, py + 36, "nappe souple", nap, depuis(t, "nappe", 0.4))
        q = depuis(t, "calculs", 0.5)
        for n, ligne in enumerate(["selon le modèle :", "la puce est sur la", "nappe, ou fusionnée", "avec la puce", "de l'affichage"]):
            etiquette(c, c.m, h1 - 128 + n * 28, ligne, FAINT, q, anchor="la")
    c.protect(c.m, h0, W - c.m, h1, pad=0)


def grille_plate(c, x0, y0, x1, y1, q_l, q_c, q_x, q_ch, niveaux=None, balaye=None, charge_q=1.0):
    """La grille vue de dessus : lignes (vert), colonnes (violet), une charge à chaque croisement."""
    pl, pc = (y1 - y0) / LIGNES, (x1 - x0) / COLONNES
    for j in range(LIGNES):
        y = y0 + pl * (j + 0.5)
        if q_l > 0:
            c.d.line(c._p(x0, y, x0 + (x1 - x0) * q_l, y), fill=apparait(GREEN, 0.75), width=3 * c.s)
    for i in range(COLONNES):
        x = x0 + pc * (i + 0.5)
        if q_c > 0:
            c.d.line(c._p(x, y0, x, y0 + (y1 - y0) * q_c), fill=apparait(VIOLET_SOFT, 0.75), width=3 * c.s)
    if q_x <= 0:
        return pl, pc
    for j in range(LIGNES):
        for i in range(COLONNES):
            x, y = x0 + pc * (i + 0.5), y0 + pl * (j + 0.5)
            n = niveaux(i, j) if niveaux else 1.0
            r = 4 + 5 * n * q_ch
            col = melange(RED, CHARGE, (n - 0.5) / 0.5) if n < 0.95 else apparait(CHARGE, 0.4 + 0.6 * q_ch)
            if balaye and balaye == (i, j):
                c.d.rectangle(c._p(x - pc / 2, y - pl / 2, x + pc / 2, y + pl / 2), outline=WHITE, width=3 * c.s)
            c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=apparait(col, q_x * charge_q))
    return pl, pc


def niveau_doigt(i, j, centres, force):
    n = 1.0
    for cxg, cyg in centres:
        d = math.hypot(i - cxg, j - cyg)
        n -= force * max(0.0, 1 - d / 1.6) * 0.55
    return max(0.3, n)


def scene_grille(c, t):
    h0, h1 = zone()
    x0, x1 = c.m, W - c.m
    y0, y1 = h0 + 90, h1 - 60
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=(6, 22, 15))
    icones(c, x0 + 60, y0, x1 - 60, y1, q=0.3)        # l'écran au travers : la grille ne cache rien
    grille_plate(c, x0, y0, x1, y1, depuis(t, "lignes", 0.9), depuis(t, "colonnes", 0.9), depuis(t, "croise", 0.5),
                 depuis(t, "prete", 0.6))
    c.protect(x0, y0, x1, y1, pad=4)
    etiquette(c, x0, h0 + 16, "oxyde d'indium et d'étain", WHITE, depuis(t, "indium", 0.4), anchor="la")
    etiquette(c, x0, h0 + 50, "conduit l'électricité · reste transparent", MUTED, depuis(t, "transparent", 0.4), anchor="la")
    etiquette(c, x0, y1 + 30, "lignes", GREEN, depuis(t, "lignes", 0.4), anchor="la")
    etiquette(c, x1, y1 + 30, "colonnes", VIOLET_SOFT, depuis(t, "colonnes", 0.4), anchor="ra")
    etiquette(c, W / 2, y1 + 30, "une charge à chaque croisement", CHARGE, depuis(t, "prete", 0.4))


def coupe(c, t, gant=False):
    """Vue en coupe : la vitre de protection, la vitre à fils (les croisements), le doigt qui se pose dessus."""
    h0, h1 = zone()
    x0, x1 = c.m, W - c.m
    yv = h0 + (h1 - h0) * 0.42                     # dessus de la vitre
    ep = 46
    yf = yv + ep + 10
    yb_bar = h1 - 40
    cle = "gants" if gant else "doigt"
    pose = adoucir((t - CUES[cle]) / 1.2)
    cx = W / 2
    larg = 130
    course = min(200, yv - 4 - (h0 + 110 + larg))     # le doigt descend sans jamais sortir de la zone
    yb = yv - 4 - (1 - pose) * course                # bas du doigt
    couleur = (70, 76, 92) if gant else PEAU
    c.d.rounded_rectangle(c._p(cx - larg / 2, h0 + 110, cx + larg / 2, yb), radius=int(larg / 2 * c.s), fill=couleur,
                          outline=(30, 34, 40) if gant else (120, 84, 60), width=2 * c.s)
    if gant:
        yy = yb - 24
        while yy > h0 + 130:
            c.d.line(c._p(cx - larg / 2 + 10, yy, cx + larg / 2 - 10, yy), fill=(52, 58, 72), width=2 * c.s)
            yy -= 24
    else:
        c.d.rounded_rectangle(c._p(cx - 36, yb - 94, cx + 36, yb - 32), radius=14 * c.s, fill=(226, 190, 166))
    etiquette(c, cx + larg / 2 + 20, h0 + 150, "un doigt avec un gant" if gant else "ton doigt", (150, 160, 180) if gant else PEAU, anchor="la")
    c.d.rectangle(c._p(x0, yv, x1, yv + ep), fill=(30, 70, 80), outline=VERRE, width=2 * c.s)
    etiquette(c, x0 + 14, yv + ep / 2, "vitre de protection", VERRE, anchor="lm")
    c.d.rectangle(c._p(x0, yf, x1, yf + 34), fill=(20, 30, 34), outline=LINE, width=2 * c.s)
    etiquette(c, x0 + 14, yf + 58, "les fils et leurs croisements", GREEN, anchor="la")
    n = 13
    attire = 0.0 if gant else depuis(t, "attire", 1.4) * pose
    for k in range(n):
        x = x0 + 30 + k * (x1 - x0 - 60) / (n - 1)
        proche = max(0.0, 1 - abs(x - cx) / 130)
        niveau = 1 - attire * proche * 0.6
        col = melange(RED, CHARGE, (niveau - 0.4) / 0.6)
        c.d.ellipse(c._p(x - 9, yf + 8, x + 9, yf + 26), fill=col)
        hb = (yb_bar - yf - 110) * niveau
        c.d.rectangle(c._p(x - 11, yb_bar - hb, x + 11, yb_bar), fill=col)
        if attire > 0.05 and proche > 0.2:             # la charge qui « monte » vers le doigt
            for m in range(3):
                u = (t * 0.9 + m / 3 + k * 0.07) % 1.0
                yy = yf + 10 - u * (yf + 10 - yb - 4)
                xx = x + (cx - x) * u * 0.6
                c.d.ellipse(c._p(xx - 8, yy - 8, xx + 8, yy + 8), fill=apparait(CHARGE, attire * proche * (1 - u)))
    c.d.line(c._p(x0, yb_bar, x1, yb_bar), fill=LINE, width=2 * c.s)
    etiquette(c, x1, yb_bar + 24, "la charge mesurée, croisement par croisement", MUTED, anchor="ra")
    c.protect(x0, h0, x1, h1, pad=0)


def scene_doigt(c, t):
    coupe(c, t)
    h0, _ = zone()
    etiquette(c, c.m, h0 + 16, "ton corps conduit un peu l'électricité", WHITE, depuis(t, "corps", 0.4), anchor="la")
    q = depuis(t, "seulement", 0.4)
    if q > 0:
        etiquette(c, c.m, h0 + 50, "sous le doigt, et seulement là : la charge baisse", RED, q, anchor="la")


def scene_balayage(c, t):
    h0, h1 = zone()
    x0, x1 = c.m, W - c.m - 220
    y0, y1 = h0 + 70, h1 - 50
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=(6, 22, 15))
    total = LIGNES * COLONNES
    u = max(0.0, (t - CUES["unparun"]) / 7.0)
    k = int(u * total) % total if t >= CUES["unparun"] else -1
    balaye = (k % COLONNES, k // COLONNES) if k >= 0 else None
    pl, pc = grille_plate(c, x0, y0, x1, y1, 1, 1, 1, 1, niveaux=lambda i, j: niveau_doigt(i, j, [CIBLE], 1.0), balaye=balaye)
    c.protect(x0, y0, x1, y1, pad=4)
    etiquette(c, x0, h0 + 16, "10 lignes × 15 colonnes = 150 croisements", WHITE, depuis(t, "cent50", 0.4) if t >= CUES["cent50"] else 0, anchor="la")
    if k >= 0:
        c.text((x1 + 30, y0 + 10), "mesure", c.mono(F["texte_px"] - 2, 500), MUTED)
        c.text((x1 + 30, y0 + 44), f"{k + 1}", c.display(48, 600), WHITE)
        c.text((x1 + 30, y0 + 104), "/ 150", c.mono(F["texte_px"], 500), MUTED)
    q = depuis(t, "repere", 0.4)
    if q > 0:
        etiquette(c, x1 + 30, y0 + 170, "charge basse", RED, q, anchor="la")
        etiquette(c, x1 + 30, y0 + 200, "repérée", RED, q, anchor="la")
    q = depuis(t, "centre", 0.4)
    if q > 0:                                           # le centre calculé
        x = x0 + pc * (CIBLE[0] + 0.5)
        y = y0 + pl * (CIBLE[1] + 0.5)
        c.d.line(c._p(x - 34, y, x + 34, y), fill=apparait(WHITE, q), width=3 * c.s)
        c.d.line(c._p(x, y - 34, x, y + 34), fill=apparait(WHITE, q), width=3 * c.s)
        c.d.ellipse(c._p(x - 22, y - 22, x + 22, y + 22), outline=apparait(WHITE, q), width=3 * c.s)
        etiquette(c, x, y - 52, "le centre", WHITE, q)
    q = depuis(t, "envoie", 0.5)
    if q > 0:                                           # la position envoyée au téléphone
        tx, ty = x1 + 110, y1 - 130
        ex0, ey0, ex1, ey1 = telephone(c, tx, ty, 130, 130 * PROPORTION, lambda a, b, d, e: icones(c, a, b, d, e, q=0.6), q=q)
        toucher(c, ex0 + (ex1 - ex0) * 0.62, ey0 + (ey1 - ey0) * 0.45, t, q)
        etiquette(c, tx, ty + 65 * PROPORTION + 26, "position reçue", GREEN, q)


def scene_multi(c, t):
    h0, h1 = zone()
    x0, x1 = c.m, W - c.m
    y0, y1 = h0 + 60, h1 - 40
    ecarte = adoucir((t - CUES["ecarter"]) / 2.6)
    zoom = 1 + 0.8 * ecarte
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=(20, 40, 70))          # la photo (un paysage redessiné)
    sx, sy = cx + 160 * zoom, cy - 120 * zoom
    c.d.ellipse(c._p(sx - 50 * zoom, sy - 50 * zoom, sx + 50 * zoom, sy + 50 * zoom), fill=AMBRE)
    sol = cy + 160
    poly(c, [(cx - 380 * zoom, sol), (cx - 80 * zoom, cy - 110 * zoom), (cx + 220 * zoom, sol)], fill=(40, 90, 70))
    poly(c, [(cx - 60 * zoom, sol), (cx + 200 * zoom, cy - 40 * zoom), (cx + 460 * zoom, sol)], fill=(30, 70, 55))
    c.d.rectangle(c._p(x0, sol, x1, y1), fill=(24, 54, 44))
    c.d.rectangle(c._p(0, y0 - 4, x0, y1 + 4), fill=BLACK)          # rien ne dépasse du cadre de la photo
    c.d.rectangle(c._p(x1, y0 - 4, W, y1 + 4), fill=BLACK)
    c.d.rectangle(c._p(x0, y0, x1, y1), outline=MUTED, width=2 * c.s)
    c1 = (CIBLE[0] - 1.2 - 2.2 * ecarte, CIBLE[1] + 0.8 + 1.0 * ecarte)
    c2 = (CIBLE[0] + 1.2 + 2.2 * ecarte, CIBLE[1] - 0.8 - 1.0 * ecarte)
    pl, pc = grille_plate(c, x0, y0, x1, y1, 1, 1, 1, 1, niveaux=lambda i, j: niveau_doigt(i, j, [c1, c2], 1.0), charge_q=0.85)
    for g in (c1, c2):
        x, y = x0 + pc * (g[0] + 0.5), y0 + pl * (g[1] + 0.5)
        c.d.ellipse(c._p(x - 30, y - 30, x + 30, y + 30), outline=WHITE, width=3 * c.s)
        c.d.ellipse(c._p(x - 20, y - 20, x + 20, y + 20), fill=PEAU)        # le bout du doigt posé
    c.protect(x0, y0, x1, y1, pad=4)
    etiquette(c, x0, h0 + 16, "deux doigts = deux zones de charge", WHITE, depuis(t, "plusieurs", 0.4), anchor="la")
    etiquette(c, x1, y1 + 24, "les doigts s'écartent : la photo grossit", GREEN, depuis(t, "ecarter", 0.4), anchor="ra")


def scene_gant(c, t):
    h0, h1 = zone()
    if t < CUES["circuit"]:
        coupe(c, t, gant=True)
        etiquette(c, c.m, h0 + 16, "le tissu ne conduit pas l'électricité", WHITE, depuis(t, "tissu", 0.4), anchor="la")
        etiquette(c, c.m, h0 + 50, "la charge ne bouge pas : l'écran ne voit rien", RED, depuis(t, "bouge", 0.4), anchor="la")
        return
    q = depuis(t, "circuit", 0.6)                    # la fin : retour sur le téléphone, le doigt nu qui touche
    hh = (h1 - h0) - 60
    cx, cy = W / 2 - 80, (h0 + h1) / 2 + 10
    ex0, ey0, ex1, ey1 = telephone(c, cx, cy, hh / PROPORTION, hh, lambda a, b, d, e: icones(c, a, b, d, e), q=q)
    toucher(c, ex0 + (ex1 - ex0) * 0.62, ey0 + (ey1 - ey0) * 0.45, t, q)
    etiquette(c, cx + hh / PROPORTION / 2 + 30, cy - 20, "ton doigt fait partie", GREEN, q, anchor="la")
    etiquette(c, cx + hh / PROPORTION / 2 + 30, cy + 14, "du circuit", GREEN, q, anchor="la")


def echelle():
    """Les dessins de l'évolution grandissent avec la place disponible (plus haute en 9:16)."""
    h0, h1 = zone()
    return (h1 - h0) / 695


def ancien_telephone(c, cx, cy, q, t):
    """Un téléphone des années 1990 (dessin générique) : épais, écran monochrome, un stylet qui appuie."""
    w, hh = 120 * echelle(), 270 * echelle()
    c.d.rounded_rectangle(c._p(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2), radius=14 * c.s,
                          fill=apparait((40, 44, 42), q), outline=apparait(MUTED, q), width=3 * c.s)
    c.d.rectangle(c._p(cx - 22, cy - hh / 2 - 34, cx - 6, cy - hh / 2), fill=apparait((40, 44, 42), q))   # l'antenne
    ex0, ey0, ex1, ey1 = cx - w / 2 + 14, cy - hh / 2 + 30, cx + w / 2 - 14, cy + hh / 2 - 40
    c.d.rectangle(c._p(ex0, ey0, ex1, ey1), fill=apparait((120, 140, 100), q))
    for k in range(5):
        c.d.line(c._p(ex0 + 10, ey0 + 18 + k * 30, ex1 - 10 - (k % 2) * 20, ey0 + 18 + k * 30), fill=apparait((60, 72, 52), q), width=4 * c.s)
    qs = depuis(t, "stylet", 0.6) if t >= CUES["stylet"] else 0
    if qs > 0:                                          # le stylet, qui appuie en un seul point
        x, y = ex0 + (ex1 - ex0) * 0.55, ey0 + (ey1 - ey0) * 0.5
        appui = 6 * abs(math.sin(t * 3))
        c.d.line(c._p(x + 110, y - 150, x + 3, y - 3 + appui), fill=apparait((200, 200, 205), qs), width=8 * c.s)
        r = 10
        c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=apparait(RED, depuis(t, "unpoint", 0.4) if t >= CUES["unpoint"] else 0))


def telephone_2007(c, cx, cy, q, t):
    """Un téléphone tout écran (dessin générique), deux doigts posés."""
    w = 120 * echelle()
    ex0, ey0, ex1, ey1 = telephone(c, cx, cy, w, w * PROPORTION, lambda a, b, d, e: icones(c, a, b, d, e, q=0.8 * q), q=q)
    if t >= CUES["contact"]:
        toucher(c, ex0 + (ex1 - ex0) * 0.7, ey0 + (ey1 - ey0) * 0.35, t + 0.4, depuis(t, "contact", 0.5))
    if t >= CUES["plusieurs2"]:
        toucher(c, ex0 + (ex1 - ex0) * 0.3, ey0 + (ey1 - ey0) * 0.6, t, depuis(t, "plusieurs2", 0.4))


def telephone_recent(c, cx, cy, q, t):
    """Un téléphone d'aujourd'hui : la même grille, qui se fond dans l'écran (« cachée directement dans l'écran »)."""
    w = 120 * echelle()
    ex0, ey0, ex1, ey1 = telephone(c, cx, cy, w, w * PROPORTION, lambda a, b, d, e: icones(c, a, b, d, e, q=0.8 * q), q=q)
    fond = adoucir((t - CUES["cachee"]) / 1.2) if t >= CUES["cachee"] else 0
    g = q * (1 - 0.8 * fond)
    for k in range(1, 6):
        c.d.line(c._p(ex0 + (ex1 - ex0) * k / 6, ey0, ex0 + (ex1 - ex0) * k / 6, ey1), fill=apparait(VIOLET_SOFT, 0.7 * g), width=2 * c.s)
    for k in range(1, 12):
        c.d.line(c._p(ex0, ey0 + (ey1 - ey0) * k / 12, ex1, ey0 + (ey1 - ey0) * k / 12), fill=apparait(GREEN, 0.7 * g), width=2 * c.s)


def scene_evolution(c, t):
    h0, h1 = zone()
    largeur = (W - 2 * c.m) / 3
    centres = [c.m + largeur * (k + 0.5) for k in range(3)]
    cy = (h0 + h1) / 2 - 10
    etiquette(c, c.m, h0 + 16, "ça n'a pas toujours été comme ça", WHITE, depuis(t, "evolution", 0.4), anchor="la")
    colonnes = [("1994", "an1994", ancien_telephone, [("IBM Simon", "simon"), ("on appuie", "appuyer"), ("1 seul point", "unpoint"), ("pas de zoom", "impossible")]),
                ("2007", "an2007", telephone_2007, [("l'iPhone", "iphone"), ("un contact", "contact"), ("plusieurs doigts", "plusieurs2"), ("le zoom", "plusieurs2")]),
                ("aujourd'hui", "aujourdhui", telephone_recent, [("même principe", "principe"), ("grille cachée", "cachee"), ("dans l'écran", "cachee")])]
    for (an, cle, dessin, lignes), x in zip(colonnes, centres):
        if t < CUES[cle]:
            continue
        q = depuis(t, cle, 0.5)
        c.text((x, h0 + 90), an, c.display(F["nom_px"], 600), apparait(GREEN if an == "aujourd'hui" else VIOLET_SOFT, q), anchor="mm")
        dessin(c, x, cy, q, t)
        for n, (texte, k) in enumerate(lignes):
            if t >= CUES[k]:
                y = cy + 150 * echelle() + 40 + n * F["texte_px"] * 1.3
                etiquette(c, x, y, texte, TEXT if n == 0 else (RED if texte == "pas de zoom" else (GREEN if texte == "le zoom" else MUTED)),
                          depuis(t, k, 0.4), taille=F["texte_px"] - 4)
    for k, cle in enumerate(["an2007", "aujourdhui"]):    # les flèches du temps
        if t >= CUES[cle]:
            x, y, col = c.m + largeur * (k + 1), cy, apparait(FAINT, depuis(t, cle, 0.4))
            c.d.line(c._p(x - 18, y, x + 14, y), fill=col, width=3 * c.s)
            poly(c, [(x + 20, y), (x + 8, y - 9), (x + 8, y + 9)], fill=col)


SCENES = [scene_couches, scene_grille, scene_doigt, scene_balayage, scene_multi, scene_gant, scene_evolution]


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/07" if etape else "")
    c.tag((c.m, F["tag"]), "écran_tactile")
    c.para((c.m, F["titre"]), "Comment l'écran sent ton doigt", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        scene_intro(c, t)
        c.para((c.m, F["legende"] + 10), "Aucun bouton sous ton doigt. Pourtant, il sait exactement où tu as touché.",
               c.display(32, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        SCENES[etape - 1](c, t)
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
    c.footer(H - 70, right="partage-le à tes proches" if etape == 7 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « reseau » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(k["touche"] + 0.2, son.tic(graine=1)), (k["trois"], son.souffle(1.0, graine=5)), (k["puce"], son.blip(84)),
               (k["croise"], son.blip(80)), (k["prete"], son.ping(88, 0.4)), (k["attire"], son.souffle(0.6, graine=6, monte=False)),
               (k["baisse"], son.blip(58, 0.2)), (k["centre"], son.ping(88, 0.5)), (k["envoie"], son.reussite()),
               (k["ecarter"], son.souffle(0.8, graine=7)), (k["bouge"], son.blip(52, 0.25)), (k["circuit"], son.reussite()),
               (k["recents"], son.souffle(0.6, graine=8, monte=False)), (k["nappe"], son.blip(76)),
               (k["an1994"], son.tic(graine=30)), (k["an2007"], son.tic(graine=31)), (k["aujourdhui"], son.tic(graine=32)),
               (k["cachee"], son.ping(91, 0.4))]
    for n in range(12):                                   # le balayage : de petits tics réguliers
        effets.append((k["unparun"] + n * 0.4, son.tic(graine=10 + n) * 0.5))
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="reseau"), effets)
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
            instants = [5.0, CUES["fils"] + 1.2, CUES["recents"] + 1.6, CUES["calculs"] + 1.0, CUES["prete"] + 1.0,
                        CUES["baisse"] + 0.8, CUES["envoie"] + 0.8, CUES["zoom"] + 1.0, CUES["rien"] + 0.6,
                        CUES["impossible"] + 1.0, CUES["plusieurs2"] + 1.5, DUREE - 0.8]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
