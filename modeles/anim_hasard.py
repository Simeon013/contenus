"""Illustration animée avec voix : comment un ordinateur tire au hasard (et les lampes à lave de Cloudflare).

    python modeles/anim_hasard.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_hasard.py apercu     # une image fixe par étape et par format
    python modeles/anim_hasard.py son        # refait seulement le son

Sortie dans calendrier/2026-11-13-saviez-vous-hasard/ (67 s) : hasard-voix-4x5.mp4 (1080 × 1350)
et hasard-voix-9x16.mp4 (1080 × 1920, reel Instagram). Le carrousel du même dossier reste pour LinkedIn.

La vidéo suit la voix (voix-hasard.wav, générée par outils/voix.py en un seul appel, texte dans
voix-hasard.txt) : les étapes commencent aux pauses entre paragraphes, les événements tombent sur
les mots qui les disent. Style « terminal » (différent de l'écran partagé du cadenas) : un
terminal où le calcul se tape, puis les sources de hasard, puis le mur de lampes qui bouge.
Ambiance sonore « jeu » (la vidéo précédente, le cadenas, était en « reseau »).
Faits : voir modeles/saviez_vous_hasard.py (Cloudflare : LavaRand ; W3Techs : près d'un site sur quatre).
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-13-saviez-vous-hasard"
NOM = "hasard-voix"
VOIX = OUT / "voix-hasard.wav"
COULEURS = [(255, 92, 92), (242, 184, 75), (30, 242, 160), (140, 111, 216), (255, 120, 190)]
AMBRE = (242, 184, 75)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=400, bas=930, legende=1000,
                dechirures=(360, 980), nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=280, titre=330, titre_px=62, haut=650, bas=1250, legende=1350,
                 dechirures=(520, 1300), nom_px=46, texte_px=29),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Il calcule", "Même point de départ, même calcul : mêmes nombres. À chaque fois."),
    ("Le problème", "Ces nombres fabriquent les clés secrètes de tes connexions. Qui devine le départ devine la clé."),
    ("L'astuce", "Souris, clavier, matériel : des détails imprévisibles, mélangés en un point de départ."),
    ("Cloudflare va plus loin", "Près d'un site sur quatre passe par elle. Elle filme un mur de lampes à lave."),
    ("La cire ne bouge jamais pareil", "Chaque image devient une suite de nombres que personne ne peut prévoir."),
    ("À retenir", "Le cadenas de ton navigateur tient en partie grâce à des lampes à lave."),
]

# Calage sur la voix (secondes dans le fichier voix) : fins de paragraphes (voix.decouper) et mots clés.
DECALAGE = 0.5
PAUSES = [8.07, 15.89, 26.27, 40.75, 50.27, 60.99]
FIN_VOIX = 66.44
MOTS = dict(tape1=10.0, res1=12.4, tape2=13.9, identique=15.6, cle=16.0, clef=20.0, pirate=23.0, devine=25.2,
            souris=31.0, clavier=32.2, materiel=34.2, melange=36.4, depart=38.0,
            cloudflare=43.5, quart=45.0, mur=47.5, image=52.8, passant=57.8,
            retiens=61.9, lampes=64.6)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}   # instants absolus dans la vidéo


def _glitchs(n=4, graine=31):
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


def depuis(t, cle, duree=0.5):
    """Avancement (0 à 1) d'un événement qui commence au mot `cle`."""
    return adoucir((t - CUES[cle]) / duree)


def hexa(rnd, n=4):
    return " ".join("".join(rnd.choice("0123456789abcdef") for _ in range(4)) for _ in range(n))


# ---------- dessins ----------
def de(c, cx, cy, t, points, couleur=WHITE):
    c.d.rounded_rectangle(c._p(cx - t / 2, cy - t / 2, cx + t / 2, cy + t / 2), radius=int(t * 0.18 * c.s), outline=couleur, width=4 * c.s)
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[points]
    r = t * 0.08
    for x, y in pos:
        px, py = cx + x * t * 0.26, cy + y * t * 0.26
        c.d.ellipse(c._p(px - r, py - r, px + r, py + r), fill=couleur)


def terminal(c, x0, y0, x1, y1, titre="terminal"):
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=14 * c.s, fill=(4, 12, 8), outline=LINE, width=2 * c.s)
    c.d.line(c._p(x0, y0 + 40, x1, y0 + 40), fill=LINE, width=2 * c.s)
    for k, col in enumerate([RED, AMBRE, GREEN]):
        c.d.ellipse(c._p(x0 + 18 + k * 22, y0 + 14, x0 + 30 + k * 22, y0 + 26), fill=col)
    c.text(((x0 + x1) / 2, y0 + 20), titre, c.mono(17), FAINT, anchor="mm")
    c.protect(x0, y0, x1, y1, pad=6)


def tape(c, x, y, texte, p, f, couleur=GREEN, curseur=True):
    """Le texte se tape de gauche à droite (p de 0 à 1), avec un curseur."""
    if p <= 0:
        return
    n = int(len(texte) * min(1, p))
    c.text((x, y), texte[:n], f, couleur)
    if curseur and p < 1.2:
        cx = x + c.length(texte[:n], f) + 4
        c.d.rectangle(c._p(cx, y + 4, cx + 12, y + f.size / c.s), fill=couleur)


def cle_dessin(c, x, y, e, couleur):
    """Une clé : anneau, tige, dents."""
    c.d.ellipse(c._p(x - 22 * e, y - 22 * e, x + 22 * e, y + 22 * e), outline=couleur, width=int(5 * e) * c.s)
    c.d.line(c._p(x + 22 * e, y, x + 90 * e, y), fill=couleur, width=int(6 * e) * c.s)
    for dx in (60, 78):
        c.d.line(c._p(x + dx * e, y, x + dx * e, y + 16 * e), fill=couleur, width=int(6 * e) * c.s)


def lampe(c, cx, base, h, couleur, t, graine):
    """Une lampe à lave dont la cire monte et descend doucement (deux bulles, phases différentes)."""
    l = h * 0.36
    socle, flacon = h * 0.3, h * 0.62
    yb, yf = base - socle, base - socle - flacon
    metal = (90, 110, 100)
    c.d.polygon([tuple(c._p(*p)) for p in [(cx - l * 0.5, base), (cx + l * 0.5, base), (cx + l * 0.28, yb), (cx - l * 0.28, yb)]], fill=metal)
    verre = [(cx - l * 0.32, yb), (cx + l * 0.32, yb), (cx + l * 0.14, yf), (cx - l * 0.14, yf)]
    c.d.polygon([tuple(c._p(*p)) for p in verre], fill=tuple(int(v * 0.22) for v in couleur), outline=tuple(int(v * 0.6) for v in couleur))
    rnd = random.Random(graine)
    for k in range(2):
        vitesse, phase = rnd.uniform(0.18, 0.32), rnd.uniform(0, 6.3)
        hauteur = 0.15 + 0.7 * (0.5 + 0.5 * math.sin(t * vitesse * 2 * math.pi + phase))
        y = yb - flacon * hauteur
        demi = l * (0.32 - 0.18 * hauteur)
        r = demi * (0.55 + 0.15 * math.sin(t * 1.3 + phase))
        x = cx + (demi - r) * math.sin(t * 0.7 + phase * 2) * 0.6
        c.d.ellipse(c._p(x - r, y - r * 1.3, x + r, y + r * 1.3), fill=couleur)
    c.d.polygon([tuple(c._p(*p)) for p in [(cx - l * 0.14, yf), (cx + l * 0.14, yf), (cx + l * 0.1, yf - h * 0.08), (cx - l * 0.1, yf - h * 0.08)]], fill=metal)


def boite(c, x, y, w, h, titre, couleur=GREEN, p=1):
    c.d.rectangle(c._p(x, y, x + w, y + h), fill=apparait(SURFACE, p), outline=apparait(couleur, p), width=3 * c.s)
    c.text((x + w / 2, y + h / 2), titre, c.display(30, 600), apparait(WHITE, p), anchor="mm")
    c.protect(x, y, x + w, y + h, pad=4)


# ---------- les étapes ----------
def intro(c, t):
    cy = (F["haut"] + F["bas"]) / 2 - 40
    rnd = random.Random(int(t * 6))  # les dés roulent (la première image reste fixe : la miniature)
    for k, couleur in enumerate([WHITE, GREEN, VIOLET_SOFT]):
        pts = [3, 6, 1][k] if t == 0 else rnd.randint(1, 6)
        de(c, W / 2 - 240 + k * 240, cy, 170, pts, couleur)
    c.text((W / 2, cy + 170), "?", c.display(110, 700), VIOLET, anchor="mm")


def calcule(c, t):
    x0, y0, x1 = c.m, F["haut"] + 10, W - c.m
    terminal(c, x0, y0, x1, y0 + 420)
    f, fr = c.mono(30, 500), c.display(44, 600)
    lignes = [("> tirer(départ = 42)", "tape1", "res1"), ("> tirer(départ = 42)", "tape2", None)]
    y = y0 + 80
    for k, (cmd, quand, _) in enumerate(lignes):
        tape(c, x0 + 36, y, cmd, (t - CUES[quand]) / 0.9, f)
        moment = "res1" if k == 0 else "tape2"
        decal = 0 if k == 0 else 1.0
        if t > CUES[moment] + decal:
            c.text((x0 + 36, y + 56), "7  3  9  1  4", fr, apparait(WHITE, (t - CUES[moment] - decal) / 0.3))
        y += 150
    p = depuis(t, "identique", 0.4)
    if p > 0:
        c.d.line(c._p(x1 - 70, y0 + 150, x1 - 70, y0 + 300), fill=apparait(RED, p), width=4 * c.s)
        c.text((x1 - 90, y0 + 225), "identique", c.mono(24, 500), apparait(RED, p), anchor="rm")


def probleme(c, t):
    y0 = F["haut"] + 30
    rangs = [("toi", "cle", GREEN, VIOLET_SOFT), ("un pirate", "pirate", RED, RED)]
    for k, (qui, quand, couleur, cadre) in enumerate(rangs):
        p = depuis(t, quand, 0.6)
        if p <= 0:
            continue
        y = y0 + k * 220
        c.text((c.m, y + 50), qui, c.mono(24, 500), apparait(couleur, p), anchor="lm")
        boite(c, c.m + 150, y, 230, 100, "départ : 42", cadre, p)
        c.arrow(c.m + 400, y + 50, 70, fill=apparait(MUTED, p))
        boite(c, c.m + 490, y, 200, 100, "calcul", GREEN, p)
        c.arrow(c.m + 710, y + 50, 60, fill=apparait(MUTED, p))
        q = depuis(t, "devine", 0.6) if k else depuis(t, "clef", 0.8)
        cle_dessin(c, c.m + 820, y + 50, 0.9, apparait(couleur, q))
    p = depuis(t, "devine", 0.5)
    if p > 0:
        c.text((W / 2, y0 + 470), "la même clé !", c.display(40, 600), apparait(RED, p), anchor="mm")


def astuce(c, t):
    y0 = F["haut"] + 10
    rnd = random.Random(int(t * 20))
    # 1. la souris : un curseur qui trace une courbe imprévisible
    p = depuis(t, "souris")
    if p > 0:
        bx, by, bw, bh = c.m, y0, 300, 150
        c.d.rectangle(c._p(bx, by, bx + bw, by + bh), outline=apparait(VIOLET_SOFT, p), width=2 * c.s)
        pts = [(bx + 20 + i * 6.5, by + bh / 2 + 45 * math.sin(i * 0.37) * math.cos(i * 0.11 + 1)) for i in range(int(min(40, (t - CUES["souris"]) * 25)))]
        if len(pts) > 1:
            c.d.line([tuple(c._p(*q)) for q in pts], fill=VIOLET_SOFT, width=3 * c.s)
        c.text((bx + bw / 2, by + bh + 26), "ta souris", c.mono(21, 500), apparait(WHITE, p), anchor="mm")
    # 2. le clavier : des touches qui s'allument, avec l'instant exact
    p = depuis(t, "clavier")
    if p > 0:
        bx, by = c.m, y0 + 210
        for k in range(8):
            allumee = int(t * 5 + k * 3) % 7 == 0
            c.d.rectangle(c._p(bx + k * 37, by, bx + k * 37 + 31, by + 31), fill=apparait(GREEN if allumee else (20, 40, 30), p))
        c.text((bx, by + 50), f"12:04:07.{rnd.randint(100000, 999999)}", c.mono(19), apparait(MUTED, p))
        c.text((bx + 150, by + 98), "ton clavier", c.mono(21, 500), apparait(WHITE, p), anchor="mm")
    # 3. le matériel : un petit signal qui tremble
    p = depuis(t, "materiel")
    if p > 0:
        bx, by = c.m, y0 + 380
        pts = [(bx + i * 10, by + 30 + rnd.uniform(-22, 22)) for i in range(31)]
        c.d.line([tuple(c._p(*q)) for q in pts], fill=apparait(AMBRE, p), width=3 * c.s)
        c.text((bx + 150, by + 90), "le matériel", c.mono(21, 500), apparait(WHITE, p), anchor="mm")
    # le mélange, puis le point de départ
    p = depuis(t, "melange")
    if p > 0:
        mx = c.m + 400
        for k in range(3):
            c.arrow(mx, y0 + 75 + k * 190, 60, fill=apparait(MUTED, p))
        bx0, bx1 = mx + 90, W - c.m
        fige = t >= CUES["depart"]
        c.d.rectangle(c._p(bx0, y0 + 140, bx1, y0 + 360), fill=(10, 52, 36) if fige else SURFACE,
                      outline=apparait(GREEN, p), width=3 * c.s)
        c.protect(bx0, y0 + 140, bx1, y0 + 360, pad=4)
        c.text(((bx0 + bx1) / 2, y0 + 185), "départ imprévisible" if fige else "mélange…", c.display(30, 600), WHITE, anchor="mm")
        texte = "8f3a 1c9e\n77d2 04b5" if fige else hexa(rnd, 2) + "\n" + hexa(rnd, 2)
        for k, l in enumerate(texte.split("\n")):
            c.text(((bx0 + bx1) / 2, y0 + 250 + k * 50), l, c.display(38, 600), GREEN if fige else MUTED, anchor="mm")


def cloudflare(c, t):
    y0 = F["haut"] + 10
    p = depuis(t, "cloudflare", 0.6)
    for k in range(3):
        yy = y0 + k * 80
        c.d.ellipse(c._p(c.m + 10, yy, c.m + 64, yy + 54), outline=apparait(MUTED, p), width=3 * c.s)
        c.arrow(c.m + 80, yy + 27, 140, fill=apparait(MUTED, p))
        c.d.rectangle(c._p(W - c.m - 170, yy, W - c.m, yy + 54), outline=apparait(MUTED, p), width=3 * c.s)
        c.text((W - c.m - 85, yy + 27), "un site", c.mono(19), apparait(MUTED, p), anchor="mm")
        c.arrow(W / 2 + 120, yy + 27, 70, fill=apparait(GREEN, p))
    boite(c, W / 2 - 140, y0 + 30, 250, 150, "Cloudflare", GREEN, p)
    q = depuis(t, "quart", 0.6)
    if q > 0:
        c.text((c.m, y0 + 250), "1 sur 4", c.display(84, 700), apparait(GREEN, q))
        c.text((c.m + 330, y0 + 300), "des sites web dans le monde", c.mono(24, 500), apparait(WHITE, q), anchor="lm")
    m = depuis(t, "mur", 0.8)
    if m > 0:
        for k in range(7):
            lampe(c, c.m + 60 + k * 128, F["bas"], 140, apparait(COULEURS[k % 5], m), t, k)


def lampes(c, t):
    y0 = F["haut"] + 10
    base = y0 + 290
    for k in range(6):
        lampe(c, c.m + 70 + k * 150, base, 260, COULEURS[k % 5], t, 10 + k)
    c.d.rectangle(c._p(c.m, base, W - c.m, base + 8), fill=LINE)
    # le passant qui traverse devant le mur
    p = (t - CUES["passant"]) / 3.5
    if 0 < p < 1:
        sx = c.m - 80 + p * (W - 2 * c.m + 160)
        c.d.ellipse(c._p(sx - 30, base - 230, sx + 30, base - 170), fill=(12, 18, 15), outline=MUTED, width=2 * c.s)
        c.d.rounded_rectangle(c._p(sx - 55, base - 160, sx + 55, base + 20), radius=36 * c.s, fill=(12, 18, 15), outline=MUTED, width=2 * c.s)
    # la caméra, la photo en pixels, les nombres
    q = depuis(t, "image", 0.6)
    if q > 0:
        yy = base + 50
        c.d.rounded_rectangle(c._p(c.m, yy, c.m + 120, yy + 70), radius=12 * c.s, fill=(40, 52, 46), outline=apparait(MUTED, q), width=2 * c.s)
        c.d.ellipse(c._p(c.m + 40, yy + 15, c.m + 80, yy + 55), fill=(20, 26, 24), outline=apparait(MUTED, q), width=3 * c.s)
        c.arrow(c.m + 140, yy + 35, 50, fill=apparait(MUTED, q))
        rnd = random.Random(int(t * 8))
        px = c.m + 220
        for i in range(10):
            for j in range(6):
                col = tuple(int(v * rnd.uniform(0.15, 0.9) * q) for v in COULEURS[rnd.randrange(5)])
                c.d.rectangle(c._p(px + i * 13, yy + j * 13, px + i * 13 + 12, yy + j * 13 + 12), fill=col)
        c.arrow(px + 150, yy + 35, 50, fill=apparait(MUTED, q))
        c.text((px + 220, yy + 35), hexa(rnd, 2), c.display(36, 600), apparait(GREEN, q), anchor="lm")


SCENES = [calcule, probleme, astuce, cloudflare, lampes]


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "le_hasard")
    c.para((c.m, F["titre"]), "Comment un ordinateur tire-t-il au hasard ?", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        intro(c, t)
        c.para((c.m, F["legende"] + 10), "Il le fait des milliards de fois par jour. Pourtant, il ne sait pas vraiment le faire.",
               c.display(34, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        if etape <= len(SCENES):
            SCENES[etape - 1](c, t)
        else:  # le message à retenir, sur les lampes qui continuent de bouger
            lampes(c, t)
            voile = Image.new("RGBA", (c.w * c.s, c.h * c.s), (0, 0, 0, int(190 * adoucir(u / 0.6))))
            c.img.paste(voile, (0, 0), voile)
            c.header(70, "LE SAVIEZ-VOUS", "06/06")
            yy = F["haut"] + 80
            c.box(c.m, yy, W - c.m, yy + 250, fill=(3, 16, 10), outline=VIOLET)
            c.para((c.m + 40, yy + 44), "Le cadenas de ton navigateur tient en partie… grâce à des lampes à lave.",
                   c.display(40, 600), fill=apparait(WHITE, (t - CUES["retiens"]) / 0.5), leading=1.25, width=W - 2 * c.m - 80)
        nom, detail = ETAPES[etape - 1]
        y = F["legende"]
        c.text((c.m, y), f"0{etape}", c.display(48), apparait(VIOLET, u / 0.3))
        c.text((c.m + 96, y + 4), nom, c.display(F["nom_px"]), apparait(WHITE, u / 0.3))
        c.para((c.m + 96, y + 20 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
               width=W - 2 * c.m - 96, fill=apparait(TEXT, (u - 0.15) / 0.35))
    for g in GLITCHS:  # quelques glitchs courts, au hasard (pas aux changements d'étape)
        if 0 <= t - g < 0.12:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="partage-le à tes proches" if etape == 6 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « jeu » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    for cle in ("tape1", "tape2"):  # les commandes qui se tapent
        effets += [(k[cle] + j * 0.09, son.touche(graine=j) * 0.8) for j in range(10)]
    effets += [(k["res1"], son.blip(80)), (k["tape2"] + 1.0, son.blip(80)), (k["identique"], son.blip(64, 0.2))]
    effets += [(k["cle"] + 1.2, son.ping(84, 0.4)), (k["devine"], son.blip(60, 0.25))]
    effets += [(k["melange"], son.souffle(0.8, graine=3)), (k["depart"], son.reussite())]
    effets += [(k["quart"], son.ping(88, 0.5)), (k["image"], son.souffle(0.5, graine=4)), (DEBUTS[-1] + 0.1, son.ping(84, 0.7))]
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
            instants = [0, 3, CUES["identique"] + 0.5, CUES["devine"] + 0.6, CUES["depart"] - 0.8, CUES["depart"] + 1,
                        CUES["quart"] + 1, CUES["mur"] + 1.5, CUES["image"] + 1, CUES["passant"] + 1.5, DUREE - 1]
            for k, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{k:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
