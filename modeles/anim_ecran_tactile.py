"""Illustration animée avec voix : comment l'écran tactile sait où tu touches.

    python modeles/anim_ecran_tactile.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_ecran_tactile.py apercu     # quelques images fixes par format
    python modeles/anim_ecran_tactile.py son        # refait seulement le son

Sortie dans calendrier/2026-11-29-anim-ecran-tactile/ (environ 40 s) : tactile-voix-4x5.mp4
(1080 × 1350) et tactile-voix-9x16.mp4 (1080 × 1920, reel Instagram).

La vidéo suit la voix (voix-tactile.wav, outils/voix.py, un seul appel ; texte dans voix-tactile.txt).
Style « plan-séquence en coupe » : une seule scène, la caméra plonge à travers le verre jusqu'à la
grille, suit le doigt, puis ressort sur le téléphone entier. Ambiance sonore « reseau » (pas utilisée
depuis le 11/11 ; la vidéo d'avant, l'IA, est en « studio »).
Faits (Analog Devices, « Projected-Capacitive Touch Systems from the Controller Point of View ») :
sous le verre, une grille de lignes et de colonnes conductrices ; à chaque croisement, une capacité ;
un doigt qui approche en attire une partie, la mesure baisse ; le contrôleur mesure tous les
croisements et repère celui qui a changé. Le tissu d'un gant ordinaire ne conduit pas.
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-29-anim-ecran-tactile"
NOM = "tactile-voix"
VOIX = OUT / "voix-tactile.wav"
AMBRE = (242, 184, 75)
PEAU = (196, 150, 118)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=300, bas=980, legende=1010,
                dechirures=(300, 990), nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=520, bas=1400, legende=1440,
                 dechirures=(520, 1400), nom_px=46, texte_px=29),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Sous le verre, une grille", "Des lignes et des colonnes, transparentes. Une petite charge à chaque croisement."),
    ("Ton doigt attire la charge", "Il conduit un peu l'électricité : au croisement le plus proche, la mesure baisse."),
    ("Le téléphone mesure tout", "Chaque croisement, sans arrêt. Il trouve celui qui a changé : tu as touché là."),
    ("Et avec des gants ?", "Le tissu ne conduit pas l'électricité. Ton doigt fait partie du circuit."),
]

# Calage sur la voix. Fins de paragraphes : voix.decouper, la 3e corrigée à la main d'après les
# silences (24,97 et non 23,74 : « la mesure baisse » finit à 24,65).
DECALAGE = 0.5
PAUSES = [7.32, 16.33, 24.97, 31.04]
FIN_VOIX = 37.86
MOTS = dict(touche=0.0, sait=1.49, bouton=3.54, comment=6.02, plonge=7.84, grille=9.28, lignes=11.33,
            colonnes=12.32, croisement=13.92, charge=14.97, doigt=16.63, approche=19.18, attire=20.79,
            justela=23.04, baisse=24.01, mesure=25.29, trouve=28.17, touchela=29.9,
            gants=31.46, tissu=33.67, circuit=36.18)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}

# Le téléphone dans le monde (coordonnées « monde », en pixels du format 4:5 à zoom 1)
COLS, LIGNES = 6, 11
CIBLE = (3, 6)            # le croisement touché (colonne, ligne)
ZOOM = 4.2


def _glitchs(n=3, graine=29):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(INTRO + 1.0, DUREE - 1.5)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 4.0 for g in sortie):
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


class Scene:
    """La vue de la caméra : un calque de la taille de la zone d'image, avec un zoom et un point visé."""

    def __init__(self, c, t):
        self.c, self.s = c, c.s
        self.x0, self.y0, self.x1, self.y1 = 0, F["haut"], W, F["bas"]
        self.img = Image.new("RGB", (W * c.s, (self.y1 - self.y0) * c.s), (0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        # le téléphone, centré dans la zone
        hz = self.y1 - self.y0
        self.ph = min(hz - 60, 760)
        self.pw = self.ph * 0.5
        self.pcx, self.pcy = W / 2, hz / 2
        self.ecran = (self.pcx - self.pw / 2 + 18, self.pcy - self.ph / 2 + 50, self.pcx + self.pw / 2 - 18, self.pcy + self.ph / 2 - 50)
        # la caméra : plonge au début de l'étape 1, ressort sur « circuit »
        entre = adoucir((t - CUES["plonge"]) / 2.2)
        sort = adoucir((t - CUES["circuit"]) / 1.4)
        self.k = entre * (1 - sort)
        self.z = 1 + (ZOOM - 1) * self.k
        cx, cy = self.croisement(*CIBLE, monde=True)
        self.fx = self.pcx + (cx - self.pcx) * self.k
        self.fy = self.pcy + (cy - self.pcy) * self.k

    def croisement(self, i, j, monde=False):
        x0, y0, x1, y1 = self.ecran
        x = x0 + (i + 0.5) * (x1 - x0) / COLS
        y = y0 + (j + 0.5) * (y1 - y0) / LIGNES
        return (x, y) if monde else self.p(x, y)

    def p(self, x, y):
        """Monde → pixels du calque (sur-échantillonnés)."""
        hz = self.y1 - self.y0
        return ((W / 2 + (x - self.fx) * self.z) * self.s, (hz / 2 + (y - self.fy) * self.z) * self.s)

    def l(self, v):
        return max(1, int(v * self.s * (1 + (self.z - 1) * 0.35)))

    def coller(self):
        self.c.img.paste(self.img, (0, self.y0 * self.s))
        self.c.protect(0, self.y0, W, self.y1, pad=0)


def telephone(sc, t):
    x0, y0 = sc.p(sc.pcx - sc.pw / 2, sc.pcy - sc.ph / 2)
    x1, y1 = sc.p(sc.pcx + sc.pw / 2, sc.pcy + sc.ph / 2)
    sc.d.rounded_rectangle((x0, y0, x1, y1), radius=int(46 * sc.s * sc.z), fill=(10, 16, 13), outline=MUTED, width=sc.l(4))
    ex0, ey0 = sc.p(sc.ecran[0], sc.ecran[1])
    ex1, ey1 = sc.p(sc.ecran[2], sc.ecran[3])
    # le verre, puis la grille dessous (visible quand on plonge)
    sc.d.rectangle((ex0, ey0, ex1, ey1), fill=(6, 20, 14))
    g = sc.k
    for j in range(LIGNES):
        a, b = sc.croisement(0, j), sc.croisement(COLS - 1, j)
        sc.d.line((ex0, a[1], ex1, b[1]), fill=apparait(GREEN, 0.15 + 0.6 * g), width=sc.l(1.5))
    for i in range(COLS):
        a, b = sc.croisement(i, 0), sc.croisement(i, LIGNES - 1)
        sc.d.line((a[0], ey0, b[0], ey1), fill=apparait(VIOLET_SOFT, 0.15 + 0.6 * g), width=sc.l(1.5))
    return ex0, ey0, ex1, ey1


def charges(sc, t, niveaux):
    """Une petite charge à chaque croisement : un point dont la taille dit la mesure."""
    q = depuis(t, "croisement", 0.6) if t < CUES["circuit"] else 1 - adoucir((t - CUES["circuit"]) / 1.0)
    if q <= 0:
        return
    for i in range(COLS):
        for j in range(LIGNES):
            n = niveaux.get((i, j), 1.0)
            x, y = sc.croisement(i, j)
            r = 5 * sc.s * sc.z * (0.5 + 0.5 * n) * q
            col = GREEN if n > 0.9 else melange(AMBRE, RED, (0.9 - n) / 0.3)
            sc.d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def doigt(sc, t, gant=False):
    """Le bout du doigt, vu de dessus, qui s'approche du croisement visé."""
    if t < CUES["doigt"] - 0.3:
        return 0.0
    if not gant and t >= DEBUTS[3]:
        return 0.0
    if gant:
        approche = adoucir((t - CUES["gants"] - 0.3) / 1.2)
    else:
        approche = adoucir((t - CUES["approche"]) / 1.4)
    cx, cy = sc.croisement(*CIBLE, monde=True)
    # il arrive d'en bas à droite, et grossit un peu en approchant (vu de dessus)
    dx = (1 - approche) * 70
    dy = (1 - approche) * 110
    x, y = sc.p(cx + dx + 6, cy + dy + 10)
    rx, ry = 20 * sc.s * sc.z, 27 * sc.s * sc.z
    couleur = (70, 76, 92) if gant else PEAU
    sc.d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=couleur, outline=(30, 34, 40) if gant else (120, 84, 60), width=sc.l(2))
    if gant:  # le tissu : de petites mailles
        for k in range(-3, 4):
            sc.d.line((x - rx * 0.8, y + k * ry / 4, x + rx * 0.8, y + k * ry / 4), fill=(52, 58, 72), width=sc.l(1))
    else:  # l'ongle
        sc.d.rounded_rectangle((x - rx * 0.45, y - ry * 0.75, x + rx * 0.45, y - ry * 0.1), radius=int(rx * 0.3), fill=(226, 190, 166))
    return approche


def champ(sc, t, force):
    """Les lignes de champ du croisement qui partent vers le doigt."""
    if force <= 0:
        return
    x, y = sc.croisement(*CIBLE)
    rnd = random.Random(int(t * 12))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.32
        longueur = (40 + 26 * force) * sc.s * sc.z / 4
        mx, my = x + math.cos(a) * longueur * 0.5 + 8 * sc.s, y + math.sin(a) * longueur * 0.5 + 14 * sc.s
        fx, fy = x + 6 * sc.s * sc.z + rnd.uniform(-2, 2) * sc.s, y + 10 * sc.s * sc.z
        sc.d.line((x, y, mx, my, fx, fy), fill=apparait(AMBRE, 0.7 * force), width=sc.l(1.2))


def repere(sc, t, etape, baisse):
    """Le croisement visé, dessiné par-dessus le doigt : on voit sa charge baisser, puis il est trouvé."""
    if not (2 <= etape <= 4) or t >= CUES["circuit"]:
        return
    x, y = sc.croisement(*CIBLE)
    r = 5 * sc.s * sc.z * (0.5 + 0.5 * (1 - 0.45 * baisse))
    col = GREEN if baisse < 0.1 else melange(AMBRE, RED, baisse)
    sc.d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    anneau = 14 * sc.s * sc.z
    couleur = AMBRE if etape == 2 else (WHITE if etape == 4 else (RED if t >= CUES["trouve"] else MUTED))
    if etape == 3 and t >= CUES["trouve"]:
        anneau *= 1 + 0.15 * math.sin((t - CUES["trouve"]) * 8)
    sc.d.ellipse((x - anneau, y - anneau, x + anneau, y + anneau), outline=couleur, width=sc.l(2.5))


def onde(sc, t, q):
    """Le point touché et l'onde qui en part (au début, et à la fin quand la caméra est ressortie)."""
    if q <= 0:
        return
    x, y = sc.croisement(*CIBLE)
    r = (20 + 160 * ((t * 0.7) % 1)) * sc.s
    sc.d.ellipse((x - r, y - r, x + r, y + r), outline=apparait(GREEN, q * (1 - (t * 0.7) % 1)), width=3 * sc.s)
    sc.d.ellipse((x - 26 * sc.s, y - 26 * sc.s, x + 26 * sc.s, y + 26 * sc.s), fill=apparait(PEAU, q))


def balayage(sc, t):
    """Le téléphone mesure chaque croisement : une ligne qui descend, et le croisement qui a changé s'allume."""
    p = (t - CUES["mesure"]) / 2.4
    if p < 0:
        return
    ex0, _, ex1, _ = [*sc.p(sc.ecran[0], sc.ecran[1]), *sc.p(sc.ecran[2], sc.ecran[3])]
    tour = p % 1.0
    j = tour * LIGNES
    _, y = sc.croisement(0, min(LIGNES - 1, j))
    sc.d.rectangle((ex0, y - 4 * sc.s, ex1, y + 4 * sc.s), fill=apparait(VIOLET, 0.8))


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/04" if etape else "")
    c.tag((c.m, F["tag"]), "écran_tactile")
    c.para((c.m, F["titre"]), "Comment l'écran sent ton doigt", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)

    sc = Scene(c, t)
    telephone(sc, t)
    # la charge du croisement visé baisse quand le doigt arrive (pas avec le gant)
    baisse = depuis(t, "attire", 1.6) if DEBUTS[1] <= t < DEBUTS[3] + 0.2 else 0.0
    if t >= DEBUTS[3]:
        baisse = max(0.0, 1 - (t - DEBUTS[3]) / 0.5)
    charges(sc, t, {CIBLE: 1 - 0.45 * baisse})
    if etape == 0:  # l'intro : un doigt touche l'écran, une onde part du point touché
        onde(sc, t, adoucir(t / 0.6))
    if etape == 4 and t >= CUES["circuit"] + 1.2:  # la caméra est ressortie : on retouche l'écran
        onde(sc, t, adoucir((t - CUES["circuit"] - 1.2) / 0.5))
    if etape == 2:
        champ(sc, t, baisse)
    if etape >= 2 and etape < 4:
        doigt(sc, t)
    if etape == 3:
        balayage(sc, t)
    if etape == 4 and t < CUES["circuit"] + 0.3:
        doigt(sc, t, gant=True)
    repere(sc, t, etape, baisse)
    sc.coller()

    # les étiquettes, en surimpression (hors calque, nettes)
    y_info = F["bas"] - 70
    if etape == 1 and t >= CUES["grille"]:
        c.text((c.m, F["haut"] + 30), "lignes", c.mono(F["texte_px"], 500), apparait(GREEN, depuis(t, "lignes", 0.4)))
        c.text((W - c.m, F["haut"] + 30), "colonnes", c.mono(F["texte_px"], 500), apparait(VIOLET_SOFT, depuis(t, "colonnes", 0.4)), anchor="ra")
    if etape == 2:
        q = depuis(t, "baisse", 0.4)
        valeur = round(100 - 45 * baisse)
        texte = f"mesure au croisement : {valeur} %"
        largeur = c.d.textlength("mesure au croisement : 100 %", font=c.mono(F["texte_px"] - 1, 500)) / c.s + 48
        c.box(c.m, y_info - 10, c.m + largeur, y_info + 56, fill=SURFACE, outline=AMBRE if baisse > 0.3 else LINE)
        c.text((c.m + 24, y_info + 23), texte, c.mono(F["texte_px"] - 1, 500),
               AMBRE if baisse > 0.3 else TEXT, anchor="lm")
        if q > 0:
            c.text((W - c.m, y_info + 23), "elle baisse", c.mono(F["texte_px"], 500), apparait(RED, q), anchor="rm")
    if etape == 3:
        q = depuis(t, "trouve", 0.4)
        c.box(c.m, y_info - 10, W - c.m, y_info + 56, fill=SURFACE, outline=GREEN if q > 0 else LINE)
        texte = f"trouvé : ligne {CIBLE[1] + 1}, colonne {CIBLE[0] + 1}" if q > 0 else "mesure de chaque croisement…"
        c.text((c.m + 24, y_info + 23), texte, c.mono(F["texte_px"] - 1, 500), GREEN if q > 0 else TEXT, anchor="lm")
        if t >= CUES["touchela"]:
            c.text((W - c.m - 24, y_info + 23), "tu as touché là", c.mono(F["texte_px"] - 1, 500),
                   apparait(WHITE, depuis(t, "touchela", 0.3)), anchor="rm")
    if etape == 4 and t < CUES["circuit"]:
        q = depuis(t, "tissu", 0.4)
        c.box(c.m, y_info - 10, W - c.m, y_info + 56, fill=SURFACE, outline=LINE)
        c.text((c.m + 24, y_info + 23), "avec un gant : mesure 100 %, rien ne change", c.mono(F["texte_px"] - 1, 500),
               apparait(AMBRE, max(0.35, q)), anchor="lm")

    if etape == 0:
        c.para((c.m, F["legende"] + 10), "Aucun bouton sous ton doigt. Pourtant, il sait exactement où tu as touché.",
               c.display(34, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        nom, detail = ETAPES[etape - 1]
        y = F["legende"]
        c.text((c.m, y), f"0{etape}", c.display(48), apparait(VIOLET, u / 0.3))
        c.text((c.m + 96, y + 4), nom, c.display(F["nom_px"]), apparait(WHITE, u / 0.3))
        c.para((c.m + 96, y + 20 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
               width=W - 2 * c.m - 96, fill=apparait(TEXT, (u - 0.15) / 0.35))
    for g in GLITCHS:
        if 0 <= t - g < 0.12:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="partage-le à tes proches" if etape == 4 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « reseau » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(k["touche"] + 0.2, son.tic(graine=1)), (k["plonge"], son.souffle(1.2, graine=5)),
               (k["croisement"], son.blip(84)), (k["attire"], son.souffle(0.6, graine=6, monte=False)),
               (k["baisse"], son.blip(60, 0.2)), (k["trouve"], son.ping(88, 0.5)),
               (k["tissu"], son.blip(52, 0.2)), (k["circuit"], son.souffle(1.0, graine=7, monte=False))]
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
            instants = [0.3, CUES["plonge"] + 1.0, CUES["colonnes"] + 0.8, CUES["charge"] + 0.8, CUES["attire"] + 0.8,
                        CUES["baisse"] + 0.5, CUES["mesure"] + 1.0, CUES["touchela"] + 0.5, CUES["tissu"] + 0.8, DUREE - 0.8]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
