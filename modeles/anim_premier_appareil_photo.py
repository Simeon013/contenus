"""Vidéo avec voix : le premier appareil photo numérique (Kodak, 1975).

    python modeles/anim_premier_appareil_photo.py voix     # génère la voix (un seul appel) et affiche les pauses
    python modeles/anim_premier_appareil_photo.py apercu   # quelques images fixes par format
    python modeles/anim_premier_appareil_photo.py          # les deux vidéos, puis le son
    python modeles/anim_premier_appareil_photo.py son      # refait seulement le son

Sortie dans calendrier/2026-12-18-saviez-vous-premier-appareil-photo/ : photo-voix-4x5.mp4 et photo-voix-9x16.mp4.
Remplace le carrousel du 18/12 (Siméon, 03/12 : « convertis mercredi et vendredi »). Style « compteur » : les
grands nombres défilent (points, secondes, kilos, × 5 000) ; ambiance « marimba » (le mercredi est en « studio »).
Faits (Wikipédia, « Steven Sasson », d'après BBC Future, décembre 2025) : appareil portable sur batterie construit
par Steven Sasson chez Kodak en 1975 ; capteur 100 × 100 points (0,01 mégapixel), noir et blanc ; enregistrement
sur cassette, 23 s par image ; 3,6 kg. Un téléphone de 50 mégapixels : 5 000 fois plus de points.
Le dessin de l'appareil est une évocation (une boîte, un objectif), pas une reproduction du prototype.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-18-saviez-vous-premier-appareil-photo"
NOM = "photo-voix"
VOIX = OUT / "voix-photo.wav"
AMBRE = (255, 206, 92)

TEXTES = [
    "Ton téléphone prend une photo en un éclair. Mais la toute première photo numérique… a demandé un peu plus de patience.",
    "En mille neuf cent soixante-quinze, chez Kodak, un jeune ingénieur, Steven Sasson, construit un appareil photo… sans pellicule. Un prototype portable, qui marche sur batterie.",
    "Son capteur fait cent points sur cent. Dix mille points en tout. Soit… zéro virgule zéro un mégapixel. Et en noir et blanc.",
    "Pour enregistrer une seule photo, il faut vingt-trois secondes. L'image est gravée… sur une cassette.",
    "Et l'appareil pèse trois kilos six. Plus lourd que deux grandes bouteilles d'eau.",
    "Aujourd'hui, un téléphone de cinquante mégapixels compte cinq mille fois plus de points. En couleur, en un clin d'œil… et dans ta poche.",
    "Tout a commencé avec dix mille points… et vingt-trois secondes de patience.",
]

ETAPES = [
    ("Kodak, 1975", "Steven Sasson construit un appareil photo sans pellicule, portable, sur batterie."),
    ("0,01 mégapixel", "100 × 100 points, soit 10 000 en tout. En noir et blanc."),
    ("23 secondes", "Pour enregistrer une seule photo, sur une cassette."),
    ("3,6 kilos", "Plus lourd que deux grandes bouteilles d'eau."),
    ("× 5 000", "Un téléphone de 50 mégapixels, en couleur, en un clin d'œil."),
    ("Tout a commencé là", "10 000 points et 23 secondes de patience."),
]

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=300, bas=985, legende=1010, nom_px=38, texte_px=24),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=450, bas=1400, legende=1440, nom_px=44, texte_px=28),
}

# Calage sur la voix : pauses données par voix.decouper (voix générée le 03/12).
DECALAGE = 0.5
PAUSES = [6.95, 17.43, 25.26, 32.38, 38.27, 46.35]
FIN_VOIX = 50.7
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")


def _glitchs(n=3, graine=18):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(DEBUTS[0] + 1.0, DUREE - 2.0)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 8.0 for g in sortie):
            sortie.append(round(t, 2))
    return sorted(sortie)


GLITCHS = _glitchs()


def apparait(couleur, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(c * p) for c in couleur)


def etape_de(t):
    return max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])


def progres(t, etape):
    debut = DEBUTS[etape - 1] if etape else 0.0
    fin = DEBUTS[etape] if etape < len(DEBUTS) else FIN_VOIX + DECALAGE
    return max(0.0, min(1.0, (t - debut) / max(0.1, fin - debut)))


def nombre(n, decimales=0):
    texte = f"{n:,.{decimales}f}".replace(",", " ").replace(".", ",")
    return texte


# ---------- les dessins ----------
def pixels(c, x0, y0, taille, n, q=1.0, graine=3):
    """Une photo très pixelisée : n × n carrés gris (un visage flou), qui apparaissent ligne par ligne (q)."""
    rnd = random.Random(graine)
    p = taille / n
    lignes = int(n * q + 0.999)
    for j in range(n):
        for i in range(n):
            dx, dy = (i - n / 2 + 0.5) / n, (j - n / 2 + 0.3) / n
            v = int(40 + 170 * (1 - min(1, (dx * dx + dy * dy) * 5)) + rnd.randint(-18, 18))
            if j >= lignes:
                continue
            v = max(20, min(235, v))
            c.d.rectangle(c._p(x0 + i * p, y0 + j * p, x0 + (i + 1) * p - 1, y0 + (j + 1) * p - 1), fill=(v, v, v))


def appareil(c, cx, cy, l, q=1.0):
    """Une évocation du prototype : une grosse boîte, un objectif, une cassette sur le côté."""
    s = c.s
    h = l * 0.62
    coul = apparait(MUTED, q)
    c.d.rounded_rectangle(c._p(cx - l / 2, cy - h / 2, cx + l / 2, cy + h / 2), radius=14 * s, fill=SURFACE, outline=coul, width=3 * s)
    for k in range(3):                                   # les cartes électroniques, vues à travers
        y = cy - h / 2 + 24 + k * 26
        c.d.line(c._p(cx - l / 2 + 24, y, cx + l * 0.05, y), fill=apparait(LINE, q), width=6 * s)
    r = l * 0.17
    ox, oy = cx + l * 0.26, cy
    c.d.ellipse(c._p(ox - r, oy - r, ox + r, oy + r), fill=(6, 18, 14), outline=apparait(GREEN, q), width=4 * s)
    c.d.ellipse(c._p(ox - r * 0.55, oy - r * 0.55, ox + r * 0.55, oy + r * 0.55), outline=apparait(GREEN, q), width=2 * s)
    c.d.ellipse(c._p(ox - r * 0.2 - 6, oy - r * 0.2 - 6, ox - r * 0.2 + 2, oy - r * 0.2 + 2), fill=apparait(WHITE, q))


def cassette(c, x0, y0, w, angle):
    s, h = c.s, w * 0.62
    c.d.rounded_rectangle(c._p(x0, y0, x0 + w, y0 + h), radius=14 * s, fill=SURFACE, outline=MUTED, width=3 * s)
    c.d.rounded_rectangle(c._p(x0 + w * 0.12, y0 + h * 0.18, x0 + w * 0.88, y0 + h * 0.62), radius=10 * s, outline=LINE, width=3 * s)
    for k in (0.32, 0.68):
        cx, cy, r = x0 + w * k, y0 + h * 0.4, w * 0.09
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=GREEN, width=4 * s)
        for b in range(3):                               # les dents de la bobine, qui tournent
            a = angle + b * 2 * math.pi / 3
            c.d.line(c._p(cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)), fill=GREEN, width=4 * s)


def grand(c, y, texte, couleur=GREEN, taille=150):
    c.glitch((c.m - 6, y), texte, c.display(taille, 700), couleur, offset=7)


def scene_intro(c, t):
    h0, h1 = F["haut"], F["bas"]
    def viseur(x0, y0, x1, y1):
        pixels(c, x0 + 20, y0 + 60, x1 - x0 - 40, 24, 1.0, graine=9)   # ce que vise l'appareil
        r = (x1 - x0) * 0.12
        cx, cy = (x0 + x1) / 2, y1 - r * 1.6
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=4 * c.s)
        c.d.ellipse(c._p(cx - r * 0.75, cy - r * 0.75, cx + r * 0.75, cy + r * 0.75), fill=WHITE)
    c.telephone(W / 2, (h0 + h1) / 2, h1 - h0 - 40, contenu=viseur)
    if 2.0 < t < 2.35:                                   # le flash du téléphone
        c.d.rectangle(c._p(0, h0, W, h1), fill=(60, 70, 66))


def scene_kodak(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    c.text((c.m, h0 + 10), "1975", c.display(120, 700), apparait(AMBRE, p / 0.15))
    c.text((c.m, h0 + 160), "KODAK · ÉTATS-UNIS", c.mono(22, 500), apparait(MUTED, p / 0.2))
    appareil(c, W / 2, (h0 + h1) / 2 + 120, W * 0.55, adoucir((p - 0.2) / 0.3))
    if p > 0.6:
        q = adoucir((p - 0.6) / 0.2)
        c.text((W / 2, h1 - 20), "sans pellicule · sur batterie", c.mono(F["texte_px"], 500), apparait(GREEN, q), anchor="mm")


def scene_points(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    q = adoucir(p / 0.6)
    grand(c, h0, nombre(10000 * q), taille=130)
    c.text((c.m, h0 + 150), "points en tout", c.display(36, 600), WHITE)
    taille = min(h1 - h0 - 260, W - 2 * c.m - 300)
    pixels(c, c.m, h0 + 230, taille, 20, q)
    c.text((c.m + taille + 30, h0 + 250), "100 × 100", c.mono(26, 500), MUTED)
    if p > 0.65:
        r = adoucir((p - 0.65) / 0.2)
        c.text((c.m + taille + 30, h0 + 300), "0,01 Mpx", c.display(44, 600), apparait(GREEN, r))
        c.text((c.m + taille + 30, h0 + 370), "noir et blanc", c.mono(24), apparait(TEXT, r))


def scene_secondes(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    q = adoucir(p / 0.75)
    grand(c, h0, f"{23 * q:0.1f} s".replace(".", ","), couleur=AMBRE, taille=150)
    c.text((c.m, h0 + 170), "pour UNE photo", c.display(36, 600), WHITE)
    w = min(520, W - 2 * c.m)
    cassette(c, W / 2 - w / 2, h0 + 260, w, t * (6 if q < 1 else 0))
    y = h0 + 260 + w * 0.62 + 40
    c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 22), radius=11 * c.s, fill=(14, 30, 24))
    c.d.rounded_rectangle(c._p(c.m, y, c.m + max(22, (W - 2 * c.m) * q), y + 22), radius=11 * c.s, fill=AMBRE)


def scene_poids(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    q = adoucir(p / 0.5)
    grand(c, h0, nombre(3.6 * q, 1) + " kg", couleur=VIOLET_SOFT, taille=150)
    yb = h1 - 210
    pente = 0.12 * adoucir((p - 0.3) / 0.4)
    x0, x1 = c.m + 60, W - c.m - 60
    xm = (x0 + x1) / 2
    ya, yb2 = yb + (xm - x0) * pente, yb - (x1 - xm) * pente
    c.d.line(c._p(x0, ya, x1, yb2), fill=MUTED, width=5 * c.s)
    c.d.polygon([v * c.s for v in (xm - 30, yb + 90, xm + 30, yb + 90, xm, yb)], fill=LINE)
    c.d.rounded_rectangle(c._p(x0 + 10, ya - 150, x0 + 270, ya - 6), radius=14 * c.s, fill=SURFACE, outline=VIOLET_SOFT, width=3 * c.s)
    c.text((x0 + 140, ya - 78), "1975", c.display(40, 600), VIOLET_SOFT, anchor="mm")
    c.telephone(x1 - 90, yb2 - 76, 140)
    c.text((x1 - 90, yb2 + 26), "~ 200 g", c.mono(22), MUTED, anchor="mm")


def scene_fois(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    q = adoucir(p / 0.6)
    grand(c, h0, "× " + nombre(5000 * q), taille=140)
    c.text((c.m, h0 + 160), "plus de points dans ton téléphone", c.display(34, 600), WHITE)
    y = h0 + 250
    cote = h1 - y - 20
    n = 50                                               # 50 × 100 = 5 000 cases ; une seule pour 1975
    cols, rows = 100, 50
    p_case = min((W - 2 * c.m) / cols, cote / rows)
    visibles = int(cols * rows * q)
    for k in range(visibles):
        i, j = k % cols, k // cols
        teinte = (int(60 + 120 * i / cols), int(90 + 100 * j / rows), int(160 - 60 * i / cols))
        c.d.rectangle(c._p(c.m + i * p_case, y + j * p_case, c.m + (i + 1) * p_case - 0.6, y + (j + 1) * p_case - 0.6), fill=teinte)
    c.d.rectangle(c._p(c.m, y, c.m + p_case, y + p_case), fill=WHITE)
    c.text((c.m, y + rows * p_case + 18), "1 case = l'appareil de 1975", c.mono(20), FAINT)
    del n


def scene_fin(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    pixels(c, W / 2 - 170, h0 + 20, 340, 12, 1.0)
    q = adoucir((p - 0.2) / 0.3)
    c.para((c.m, h0 + 420), "10 000 points…", c.display(56, 600), fill=apparait(WHITE, q), width=W - 2 * c.m)
    r = adoucir((p - 0.5) / 0.3)
    c.para((c.m, h0 + 500), "et 23 secondes de patience.", c.display(56, 600), fill=apparait(AMBRE, r), width=W - 2 * c.m)
    c.text((c.m, h1 - 10), "Sources : Wikipédia (« Steven Sasson ») ; BBC Future, 2025.", c.mono(19), FAINT)


SCENES = [scene_kodak, scene_points, scene_secondes, scene_poids, scene_fois, scene_fin]


def image(t):
    etape = etape_de(t)
    p = progres(t, etape)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 09", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "le_saviez_vous")
    c.para((c.m, F["titre"]), "La toute première photo numérique", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        scene_intro(c, t)
        c.para((c.m, F["legende"] + 10), "Ton téléphone prend une photo en un éclair. En 1975, il fallait un peu plus de patience.",
               c.display(32, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        SCENES[etape - 1](c, t, p)
        nom, detail = ETAPES[etape - 1]
        u = t - DEBUTS[etape - 1]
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
                c.tear(rnd.randint(F["haut"], F["bas"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70)
    return c.render()


def bande_son(sortie):
    import numpy as np
    import son
    import voix as v

    def a(etape, part):
        debut = DEBUTS[etape - 1]
        fin = DEBUTS[etape] if etape < len(DEBUTS) else FIN_VOIX + DECALAGE
        return debut + (fin - debut) * part

    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(2.0 + DECALAGE * 0, son.souffle(0.5, graine=4)), (a(1, 0.25), son.ping(84, 0.4)),
               (a(2, 0.6), son.reussite()), (a(3, 0.75), son.blip(88)), (a(4, 0.5), son.blip(56, 0.25)),
               (a(5, 0.6), son.reussite()), (a(6, 0.5), son.ping(88, 0.5))]
    effets += [(a(3, k / 23 * 0.75), son.tic(graine=k)) for k in range(23)]   # une seconde, un tic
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
    if mode == ["voix"]:
        import voix as v
        (OUT / "voix-photo.txt").write_text("\n\n".join(TEXTES) + "\n", encoding="utf-8")
        v.generer(TEXTES, VOIX)
        print("pauses :", v.decouper(VOIX, TEXTES), "durée :", round(v.duree(VOIX), 2))
        sys.exit()
    if mode == ["son"]:
        sonoriser()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if mode == ["apercu"]:
            instants = [1.0] + [d + (DEBUTS[k + 1] - d if k + 1 < len(DEBUTS) else 6) * 0.9 for k, d in enumerate(DEBUTS)]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
