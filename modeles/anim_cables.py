"""Illustration animée avec voix : Internet passe sous la mer (le câble de 1858, et Cotonou aujourd'hui).

    python modeles/anim_cables.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_cables.py apercu     # une image fixe par étape et par format
    python modeles/anim_cables.py son        # refait seulement le son

Sortie dans calendrier/2026-11-20-anim-cables-sous-la-mer/ (51 s) : cables-voix-4x5.mp4
(1080 × 1350, LinkedIn) et cables-voix-9x16.mp4 (1080 × 1920, reel Instagram).

La vidéo suit la voix (voix-cables.wav, outils/voix.py, un seul appel ; texte dans voix-cables.txt).
Style « gravure » (nouveau) : navires, mer en coupe, ruban du télégraphe, sur de vraies cartes
(outils/carte.py, Natural Earth) : l'Atlantique nord en 1858, le monde et ses principaux câbles
(tracés simplifiés, d'après la carte de TeleGeography), le golfe de Guinée et Cotonou.
Pas d'étape « à retenir » à la fin : la vidéo se termine sur Cotonou (demande de Siméon, 5/11). Ambiance « marimba » (après
« reseau » pour le cadenas et « jeu » pour le hasard).
Faits : câble de 1858 entre l'Irlande et Terre-Neuve, message de la reine Victoria au président
Buchanan le 16 août 1858 (98 mots, environ 16 h), câble muet au bout d'environ trois semaines,
liaison durable en 1866 (The Henry Ford) ; câbles « de la taille d'un tuyau d'arrosage »
qui portent l'essentiel du trafic international (TeleGeography) ; SAT-3/WASC à Cotonou depuis
2002, ACE ensuite, 2Africa en préparation (Conseil des ministres du 23/12/2020, La Nation).
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from carte import Carte, Globe  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-20-anim-cables-sous-la-mer"
NOM = "cables-voix"
VOIX = OUT / "voix-cables.wav"
AMBRE = (242, 184, 75)
MER = (6, 26, 40)
TERRE = (24, 44, 34)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=360, bas=930, legende=1000,
                dechirures=(360, 980), nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=280, titre=330, titre_px=62, haut=600, bas=1250, legende=1350,
                 dechirures=(520, 1300), nom_px=46, texte_px=29),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("1858\u00a0: un câble sous l'Atlantique", "Deux navires le déroulent au fond de l'océan, entre l'Irlande et Terre-Neuve."),
    ("Le premier message", "98 mots de la reine Victoria au président des États-Unis. Environ 16 heures pour passer."),
    ("Le câble se tait", "Au bout de trois semaines. La première liaison durable arrive en 1866."),
    ("Aujourd'hui", "Des câbles en fibre optique relient tous les continents. Ils portent l'essentiel d'Internet."),
    ("Et le Bénin\u00a0?", "SAT-3 (depuis 2002) et ACE arrivent à Cotonou. 2Africa est en préparation."),
]

DECALAGE = 0.5
# fins de paragraphes (voix.decouper ; la 3e corrigée à l'écoute des pauses : 22,2 s et non 23,85)
PAUSES = [6.46, 13.67, 22.2, 28.94, 37.8]
FIN_VOIX = 48.36
MOTS = dict(mer=5.0, navires=9.2, message=14.2, mots=18.6, heures=19.9, tait=24.1, a1866=26.5,
            fibre=29.4, tuyau=31.5, continents=33.6, cotonou=40.3, sat3=41.7, ace=42.8, deux_africa=44.0)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 2.5
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}


def _glitchs(n=3, graine=41):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(INTRO + 1.0, DUREE - 1.0)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 4.0 for g in sortie):
            sortie.append(round(t, 2))
    return sorted(sortie)


GLITCHS = _glitchs()


def apparait(couleur, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(c * p) for c in couleur)


def depuis(t, cle, duree=0.6):
    return adoucir((t - CUES[cle]) / duree)


# ---------- dessins ----------
def hachures(c, x0, y0, x1, y1, couleur, pas=14):
    """Des hachures obliques, comme sur une gravure."""
    for k in range(int((x1 - x0 + y1 - y0) / pas)):
        a = x0 + k * pas
        c.d.line(c._p(max(x0, a - (y1 - y0)), min(y1, y0 + a - x0), min(a, x1), max(y0, y0 + a - x1)), fill=couleur, width=1 * c.s)


def vagues(c, x0, x1, y, t, couleur=VIOLET_SOFT, amp=8):
    pts = [(x, y + amp * math.sin(x / 38 + t * 2)) for x in range(int(x0), int(x1) + 1, 8)]
    c.d.line([tuple(c._p(*q)) for q in pts], fill=couleur, width=3 * c.s)


def navire(c, x, y, e, couleur=WHITE, sens=1):
    """Un navire du XIXe : coque, trois mâts, voiles carrées, une cheminée."""
    coque = [(x - 70 * e, y), (x + 70 * e, y), (x + 55 * e, y + 22 * e), (x - 58 * e, y + 22 * e)]
    c.d.polygon([tuple(c._p(*p)) for p in coque], fill=(14, 22, 20), outline=couleur)
    for dx in (-40, 0, 40):
        c.d.line(c._p(x + dx * e, y, x + dx * e, y - 70 * e), fill=couleur, width=max(1, int(2 * e)) * c.s)
        for k in range(2):
            yy = y - 62 * e + k * 26 * e
            c.d.rectangle(c._p(x + dx * e - 14 * e, yy, x + dx * e + 14 * e, yy + 18 * e), outline=couleur, width=1 * c.s)
    a, b = sorted((x + 18 * e * sens, x + 26 * e * sens))
    c.d.rectangle(c._p(a, y - 34 * e, b, y), fill=couleur)


# ---------- les scènes ----------
def intro(c, t):
    x0, x1, y0, y1 = c.m, W - c.m, F["haut"] + 20, F["bas"] - 40
    surface = y0 + 140
    c.d.rectangle(c._p(x0, surface, x1, y1), fill=MER)
    vagues(c, x0, x1, surface, t)
    hachures(c, x0, y1 - 60, x1, y1, (40, 60, 52), 12)  # le fond de la mer
    # le téléphone, à la surface
    c.d.rounded_rectangle(c._p(x0 + 40, y0, x0 + 110, y0 + 120), radius=12 * c.s, outline=WHITE, width=3 * c.s)
    # la demande descend, puis court le long du câble
    fond = y1 - 70
    c.d.line(c._p(x0 + 75, y0 + 125, x0 + 75, fond, x1 - 40, fond), fill=(60, 90, 80), width=4 * c.s)
    p = depuis(t, "mer", 1.6) if t > 0 else 0.6
    longueur = (fond - y0 - 125) + (x1 - 115 - x0)
    d = p * longueur
    px, py = (x0 + 75, y0 + 125 + d) if d < fond - y0 - 125 else (x0 + 75 + d - (fond - y0 - 125), fond)
    c.d.ellipse(c._p(px - 11, py - 11, px + 11, py + 11), fill=GREEN)
    c.text((x1 - 40, fond - 40), "un serveur, loin", c.mono(20), MUTED, anchor="rm")


def carte_1858(c, t):
    x0, x1, y0, y1 = c.m, W - c.m, F["haut"] + 20, F["bas"] - 60
    k = Carte(c, (-68, 38, 2, 62), (x0, y0, x1, y1))
    k.mer(MER)
    k.terres(TERRE)
    terre_neuve, valentia, milieu = (-53.4, 47.9), (-10.3, 51.9), (-32.0, 52.4)
    for (lo, la), nom, ancre in [(terre_neuve, "Terre-Neuve", "ra"), (valentia, "Irlande", "la")]:
        x, y = k.xy(lo, la)
        c.d.ellipse(c._p(x - 7, y - 7, x + 7, y + 7), fill=AMBRE)
        c.text((x + (-14 if ancre == "ra" else 14), y + 12), nom, c.mono(21, 500), WHITE, anchor=ancre)
    x, y = k.xy(-35, 42)
    c.text((x, y), "océan Atlantique", c.mono(20), FAINT, anchor="mm")
    c.text((x1 - 20, y0 + 20), "1858", c.display(80, 700), apparait(AMBRE, (t - DEBUTS[0]) / 0.5), anchor="ra")
    # les deux navires se retrouvent au milieu de l'océan, raccordent le câble, et repartent chacun vers sa côte
    p = depuis(t, "navires", 3.5)
    g = k.ligne([milieu, (-45, 50.5), terre_neuve], GREEN, 4, p)
    d = k.ligne([milieu, (-20, 52.6), valentia], GREEN, 4, p)
    navire(c, g[0], g[1] - 6, 0.55, WHITE, sens=-1)
    navire(c, d[0], d[1] - 6, 0.55, WHITE, sens=1)


def telegraphe(c, t):
    x0, x1, y0 = c.m, W - c.m, F["haut"] + 30
    # le ruban qui défile, en points et traits
    c.d.rectangle(c._p(x0, y0, x1, y0 + 90), fill=(230, 220, 190))
    rnd = random.Random(7)
    motif = [rnd.choice((1, 3)) for _ in range(200)]
    x = x0 + 20 - ((t * 60) % 40)
    for k, m in enumerate(motif):
        if x > x1 - 20:
            break
        if x > x0 + 10:
            c.d.rounded_rectangle(c._p(x, y0 + 38, x + m * 10, y0 + 52), radius=6 * c.s, fill=(30, 30, 30))
        x += m * 10 + 14
    c.text((x0, y0 + 110), "Le message de la reine Victoria, 16 août 1858", c.mono(20), MUTED)
    p = depuis(t, "mots", 0.5)
    if p > 0:
        c.text((x0, y0 + 190), "98", c.display(130, 700), apparait(GREEN, p))
        c.text((x0 + 200, y0 + 260), "mots", c.display(44, 600), apparait(WHITE, p))
    q = depuis(t, "heures", 0.5)
    if q > 0:  # l'horloge dont l'aiguille tourne vite
        cx, cy, r = x1 - 150, y0 + 270, 110
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=apparait(AMBRE, q), width=4 * c.s)
        a = (t - CUES["heures"]) * 4
        c.d.line(c._p(cx, cy, cx + r * 0.8 * math.sin(a), cy - r * 0.8 * math.cos(a)), fill=apparait(AMBRE, q), width=4 * c.s)
        c.text((cx, cy + r + 40), "environ 16 h", c.display(36, 600), apparait(WHITE, q), anchor="mm")


def silence(c, t):
    x0, x1, y0 = c.m, W - c.m, F["haut"] + 40
    yc = y0 + 150
    p = depuis(t, "tait", 1.2)
    # le câble clignote puis s'éteint
    vivant = p < 1 and int(t * 10) % 2 == 0
    c.d.line(c._p(x0, yc, x1, yc), fill=GREEN if vivant else (50, 60, 56), width=6 * c.s)
    c.text((W / 2, yc - 60), "3 semaines plus tard", c.display(40, 600), apparait(WHITE, p), anchor="mm")
    if p >= 1:
        c.cross(W / 2 - 26, yc - 26, 52)
    q = depuis(t, "a1866", 0.5)
    if q > 0:
        c.box(W / 2 - 220, yc + 120, W / 2 + 220, yc + 300, fill=SURFACE, outline=apparait(GREEN, q))
        c.text((W / 2, yc + 185), "1866", c.display(80, 700), apparait(GREEN, q), anchor="mm")
        c.text((W / 2, yc + 255), "la liaison qui tient", c.mono(22, 500), apparait(WHITE, q), anchor="mm")


# Grands axes de câbles sous-marins (tracés simplifiés, longitude, latitude), d'après la carte de TeleGeography.
CABLES = [
    [(-74.0, 40.5), (-50, 44), (-25, 49), (-5.5, 50.1)],                                  # États-Unis – Royaume-Uni
    [(-76.0, 36.8), (-45, 39), (-20, 42), (-3.0, 43.4)],                                  # États-Unis – Espagne
    [(-80.1, 26.0), (-65, 18), (-48, 10), (-38.5, -3.7)],                                 # Floride – Brésil
    [(-38.5, -3.7), (-15, -6), (13.2, -8.8)],                                             # Brésil – Angola
    [(-9.2, 38.7), (-16, 28), (-20, 14), (-12, 4), (0, 3.5), (2.4, 6.35), (6, 2), (9, -4),
     (11, -16), (15, -30), (18.4, -33.9)],                                                # Europe – Afrique de l'Ouest – Le Cap
    [(18.4, -33.9), (32, -36), (42, -24), (42, -10), (39.7, -4.0), (50, 8), (43.1, 11.6)],  # Afrique de l'Est
    [(5.4, 43.3), (15, 37), (28, 33.5), (32.5, 29.8), (38, 20), (43.3, 12.6), (55, 13), (72.8, 19.0),
     (78, 6), (92, 6), (103.8, 1.3), (110, 10), (114.2, 22.3), (125, 28), (139.8, 35.0)],  # Europe – Asie
    [(103.8, 1.3), (108, -9), (115.9, -31.9)],                                            # Singapour – Australie
    [(139.8, 35.0), (165, 42), (190, 43)],                                                # Japon – Pacifique
    [(-170, 43), (-145, 42), (-122.4, 37.7)],                                             # Pacifique – Californie
    [(151.2, -33.9), (172, -20), (190, -2)],                                              # Australie – Pacifique
    [(-170, -2), (-157.9, 21.3), (-122.4, 37.7)],                                         # Hawaï – Californie
    [(-80.1, 26.0), (-78, 18), (-79.5, 9.0), (-82, -2), (-77.0, -12.0), (-71.6, -33.0)],  # Floride – Panama – Chili
]


def aujourd_hui(c, t):
    """Le globe qui tourne lentement, de l'Atlantique vers l'Asie, et les câbles qui s'y dessinent."""
    r = (F["bas"] - F["haut"]) / 2 - 50
    cx, cy = W / 2, F["haut"] + 10 + r
    g = Globe(c, cx, cy, r, lon0=-45 + (t - DEBUTS[3]) * 9, lat0=18)
    g.fond()
    p = depuis(t, "fibre", 4.5)
    n = len(CABLES)
    for i, trace in enumerate(CABLES):
        q = max(0.0, min(1.0, p * n - i * 0.6))
        if q > 0:
            g.ligne(trace, GREEN, 2, q)
    c.protect(cx - r, cy - r, cx + r, cy + r, pad=6)
    c.text((W - c.m, cy + r + 18), "tracés simplifiés", c.mono(17), FAINT, anchor="ra")
    q = depuis(t, "tuyau", 0.5)
    if q > 0:  # la coupe d'un câble
        x, y = c.m + 36, cy + r + 30
        for rr, col in [(32, (60, 70, 66)), (25, AMBRE), (17, (40, 60, 52)), (7, GREEN)]:
            c.d.ellipse(c._p(x - rr, y - rr, x + rr, y + rr), fill=apparait(col, q))
        c.text((x + 50, y), "à peine plus épais qu'un tuyau d'arrosage", c.mono(22, 500), apparait(WHITE, q), anchor="lm")


def benin(c, t):
    x0, x1, y0, y1 = c.m, W - c.m, F["haut"] + 20, F["bas"] - 50
    k = Carte(c, (-4.5, 0.5, 9.5, 11.5), (x0, y0, x1, y1))
    k.mer(MER)
    k.terres(TERRE)
    k.frontieres()
    for nom, lo, la in [("Ghana", -1.2, 8.0), ("Togo", 1.0, 8.6), ("Bénin", 2.3, 9.6), ("Nigeria", 7.0, 9.0)]:
        x, y = k.xy(lo, la)
        c.text((x, y), nom, c.mono(21, 500), MUTED, anchor="mm")
    cotonou = (2.43, 6.36)
    vx, vy = k.xy(*cotonou)
    p = depuis(t, "cotonou", 0.5)
    c.d.ellipse(c._p(vx - 10, vy - 10, vx + 10, vy + 10), fill=apparait(AMBRE, p))
    c.text((vx + 16, vy - 34), "Cotonou", c.display(30, 600), apparait(WHITE, p))
    # les câbles longent la côte au large, et une branche remonte jusqu'à Cotonou (tracés simplifiés)
    for cle, nom, trace, couleur, pointille, etiquette in [
            ("sat3", "SAT-3 · 2002", [(-4.5, 3.6), (0.5, 4.4), (2.43, 4.6), (2.43, 6.3), (2.43, 4.6), (6, 3.2), (9.5, 2.2)], GREEN, False, (-2.6, 3.5)),
            ("ace", "ACE", [(-4.5, 2.6), (1.0, 3.5), (2.3, 3.9), (2.38, 6.3)], VIOLET_SOFT, False, (-2.6, 2.4)),
            ("deux_africa", "2Africa · en préparation", [(9.5, 1.2), (5.0, 2.6), (2.5, 3.2), (2.47, 6.3)], AMBRE, True, (5.6, 1.35))]:
        q = depuis(t, cle, 1.2)
        if q <= 0:
            continue
        k.ligne(trace, couleur, 4, q, pointille=pointille)
        ex, ey = k.xy(*etiquette)
        c.text((ex, ey), nom, c.mono(21, 500), apparait(couleur, q), anchor="mm")
    c.text((x1 - 10, y1 + 14), "tracés simplifiés", c.mono(17), FAINT, anchor="ra")


SCENES = [carte_1858, telegraphe, silence, aujourd_hui, benin]


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS", f"{etape:02d}/05" if etape else "")
    c.tag((c.m, F["tag"]), "sous_la_mer")
    c.para((c.m, F["titre"]), "Internet passe sous la mer.", c.display(F["titre_px"]), fill=WHITE, leading=1.1,
           glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        intro(c, t)
        c.para((c.m, F["legende"] + 10), "Quand tu ouvres un site hébergé loin, ta demande traverse l'océan.", c.display(34, 500),
               fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        SCENES[etape - 1](c, t)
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
    c.footer(H - 70, right="partage-le à tes proches" if etape == 5 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « marimba » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(k["mer"], son.souffle(1.2, graine=1)), (k["navires"], son.souffle(0.8, graine=2))]
    effets += [(k["message"] + j * 0.22, son.blip(84 if j % 3 else 79, 0.06)) for j in range(14)]  # le télégraphe
    effets += [(k["mots"], son.ping(86, 0.4)), (k["tait"] + 1.2, son.blip(55, 0.3)), (k["a1866"], son.reussite())]
    effets += [(k["continents"], son.ping(88, 0.5)), (k["cotonou"], son.ping(84, 0.4)), (k["deux_africa"] + 1.5, son.ping(84, 0.7))]
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="marimba"), effets)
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
            instants = [0, 4.5, CUES["navires"] + 2, CUES["heures"] + 1, CUES["a1866"] + 1, CUES["tuyau"] + 1.5,
                        CUES["continents"] + 3, CUES["deux_africa"] + 1.5, DUREE - 1]
            for k, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{k:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
