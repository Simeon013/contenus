"""Illustration animée avec voix : la batterie de ton téléphone (ce qui se passe en charge, pourquoi elle s'use, les vrais gestes).

    python modeles/anim_batterie.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_batterie.py apercu     # quelques images fixes par format
    python modeles/anim_batterie.py son        # refait seulement le son

Sortie dans calendrier/2026-12-02-anim-batterie/ (environ 46 s) : batterie-voix-4x5.mp4 (1080 × 1350)
et batterie-voix-9x16.mp4 (1080 × 1920, reel Instagram).

La vidéo suit la voix (voix-batterie.wav, outils/voix.py, un seul appel ; texte dans voix-batterie.txt).
Style « compteur » : un grand pourcentage de charge qui monte et descend, la batterie en coupe avec
les ions qui font l'aller-retour, un compteur de cycles et une jauge de capacité. Ambiance sonore
« jeu » (pas utilisée depuis le 13/11 ; les deux vidéos d'avant sont en « studio » et « reseau »).
Faits : prix Nobel de chimie 2019 (les ions lithium font l'aller-retour entre les électrodes, la
batterie se recharge des centaines de fois) ; Apple, « Why Lithium-ion? » et « Maximizing
Performance » (cycles de charge, capacité qui baisse un peu à chaque cycle, pas besoin de vider la
batterie, au-delà de 35 °C la capacité est abîmée de façon permanente, charger au chaud l'abîme
davantage, charge optimisée). La jauge de capacité n'a pas de chiffre : c'est une illustration.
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

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=300, bas=980, legende=1010,
                dechirures=(300, 990), nom_px=40, texte_px=25, chiffre_px=150),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=520, bas=1400, legende=1440,
                 dechirures=(520, 1400), nom_px=46, texte_px=29, chiffre_px=190),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Deux côtés, des ions qui voyagent", "En charge, les ions lithium passent d'un côté à l'autre. En usage, ils reviennent."),
    ("Chaque cycle use un peu", "Et la chaleur l'use bien plus vite : au-delà de 35 °C, la perte est définitive."),
    ("Le mythe du 0 %", "Pas besoin de la vider avant de recharger : tu peux la brancher quand tu veux."),
    ("Les vrais bons gestes", "Ni soleil, ni oreiller pendant la charge, et la charge optimisée activée."),
]

# Calage sur la voix (voix.decouper, vérifié sur les silences).
DECALAGE = 0.5
PAUSES = [6.32, 17.8, 27.99, 35.75]
FIN_VOIX = 44.05
MOTS = dict(vingt=0.2, branche=2.06, interieur=2.94, deux_cotes=6.77, charges=9.70, inverse=15.27,
            cycle=18.14, capacite=20.24, chaleur=26.4, vieux=28.45, anciennes=31.64, quand_tu_veux=33.17,
            gestes=36.22, soleil=37.63, oreiller=39.0, optimisee=40.9, merci=43.10)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}
N_IONS = 14


def _glitchs(n=3, graine=37):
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


# ---------- l'état de la batterie à l'instant t ----------
def charge(t):
    """Le pourcentage affiché : 20 % au début, monte en charge, redescend en usage."""
    if t < CUES["charges"]:
        return 20.0
    if t < CUES["inverse"]:
        return 20 + 80 * adoucir((t - CUES["charges"]) / 4.5)
    if t < DEBUTS[1]:
        return 100 - 70 * adoucir((t - CUES["inverse"]) / 2.2)
    # ensuite, des cycles rapides : la charge oscille
    if t < DEBUTS[2]:
        return 65 + 30 * math.sin((t - DEBUTS[1]) * 2.4)
    return 80.0


def position_ions(t):
    """0 = tous du côté + (batterie vide), 1 = tous du côté − (batterie pleine)."""
    return (charge(t) - 0) / 100


def cycles(t):
    if t < CUES["cycle"]:
        return 0
    u = t - CUES["cycle"]
    return 1 + int(u * 0.8 + max(0.0, u - 2.5) ** 2 * 1.6)


def capacite(t):
    """La jauge de capacité (illustration, sans chiffre) : elle baisse un peu à chaque cycle, plus vite avec la chaleur."""
    if t < CUES["capacite"]:
        return 1.0
    p = 1 - 0.06 * adoucir((t - CUES["capacite"]) / 5.5)
    if t >= CUES["chaleur"]:
        p -= 0.14 * adoucir((t - CUES["chaleur"]) / 1.8)
    return p


# ---------- dessins ----------
def batterie_coupe(c, x0, y0, x1, y1, t, q=1.0):
    """La batterie vue en coupe : côté − (à gauche), côté + (à droite), les ions entre les deux."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=18 * c.s, fill=SURFACE, outline=apparait(MUTED, q), width=3 * c.s)
    c.d.rounded_rectangle(c._p(x1, (y0 + y1) / 2 - 24, x1 + 18, (y0 + y1) / 2 + 24), radius=6 * c.s, fill=apparait(MUTED, q))
    largeur = x1 - x0
    gx0, gx1 = x0 + 20, x0 + largeur * 0.32
    dx0, dx1 = x0 + largeur * 0.68, x1 - 20
    c.d.rectangle(c._p(gx0, y0 + 20, gx1, y1 - 20), fill=apparait((22, 34, 60), q))
    c.d.rectangle(c._p(dx0, y0 + 20, dx1, y1 - 20), fill=apparait((52, 28, 70), q))
    c.text(((gx0 + gx1) / 2, y1 + 30), "côté −", c.mono(F["texte_px"] - 2, 500), apparait(VIOLET_SOFT, q), anchor="mm")
    c.text(((dx0 + dx1) / 2, y1 + 30), "côté +", c.mono(F["texte_px"] - 2, 500), apparait(VIOLET_SOFT, q), anchor="mm")
    # la séparation au milieu, en pointillé
    mx = (x0 + x1) / 2
    yy = y0 + 24
    while yy < y1 - 24:
        c.d.line(c._p(mx, yy, mx, yy + 12), fill=apparait(LINE, q), width=2 * c.s)
        yy += 24
    # les ions : chacun a sa place des deux côtés ; p dit où ils en sont (avec un léger décalage chacun)
    p = position_ions(t)
    rnd = random.Random(5)
    for k in range(N_IONS):
        ligne = k % 7
        yi = y0 + 40 + ligne * (y1 - y0 - 80) / 6
        xa = gx0 + 22 + (k // 7) * 42 + rnd.uniform(-4, 4)        # place côté −
        xb = dx0 + 22 + (k // 7) * 42 + rnd.uniform(-4, 4)        # place côté +
        seuil = k / N_IONS
        f = max(0.0, min(1.0, (p - seuil) * N_IONS / 3))           # ce ion est-il déjà passé ?
        x = xb + (xa - xb) * adoucir(f)
        enchemin = 0.05 < f < 0.95
        r = 11 if enchemin else 9
        c.d.ellipse(c._p(x - r, yi - r, x + r, yi + r), fill=apparait(GREEN if enchemin else (120, 230, 190), q))
    c.protect(x0, y0, x1 + 20, y1 + 50, pad=6)


def jauge(c, x0, y, x1, p, couleur, label):
    c.text((x0, y), label, c.mono(F["texte_px"] - 2, 500), MUTED)
    yb = y + 40
    c.d.rounded_rectangle(c._p(x0, yb, x1, yb + 30), radius=15 * c.s, fill=(8, 22, 15), outline=LINE, width=2 * c.s)
    if p > 0.02:
        c.d.rounded_rectangle(c._p(x0, yb, x0 + (x1 - x0) * p, yb + 30), radius=15 * c.s, fill=couleur)
    c.protect(x0, y, x1, yb + 30, pad=4)
    return yb + 30


def thermometre(c, x, y, h, t):
    q = depuis(t, "chaleur", 0.5)
    if q <= 0:
        return
    c.d.rounded_rectangle(c._p(x - 14, y, x + 14, y + h), radius=14 * c.s, outline=apparait(RED, q), width=3 * c.s)
    c.d.ellipse(c._p(x - 26, y + h - 10, x + 26, y + h + 42), fill=apparait(RED, q))
    niveau = h * (0.25 + 0.65 * adoucir((t - CUES["chaleur"]) / 1.6))
    c.d.rectangle(c._p(x - 7, y + h - niveau, x + 7, y + h + 10), fill=apparait(RED, q))
    c.text((x + 40, y + h - niveau), "35 °C", c.mono(F["texte_px"], 500), apparait(RED, q), anchor="lm")


def scene_batterie(c, t, etape):
    y = F["haut"] + 10
    # le grand pourcentage (le « compteur »)
    pct = charge(t)
    couleur = RED if pct < 25 else (AMBRE if pct < 50 else GREEN)
    c.text((W / 2, y + F["chiffre_px"] * 0.55), f"{round(pct)} %", c.display(F["chiffre_px"]), couleur, anchor="mm")
    if t >= CUES["charges"] and t < CUES["inverse"]:
        c.text((W / 2, y + F["chiffre_px"] * 1.15), "en charge", c.mono(F["texte_px"], 500), GREEN, anchor="mm")
    elif CUES["inverse"] <= t < DEBUTS[1]:
        c.text((W / 2, y + F["chiffre_px"] * 1.15), "en usage", c.mono(F["texte_px"], 500), AMBRE, anchor="mm")
    elif etape == 0 and t >= CUES["branche"]:
        c.text((W / 2, y + F["chiffre_px"] * 1.15), "branché…", c.mono(F["texte_px"], 500), apparait(GREEN, depuis(t, "branche", 0.4)), anchor="mm")
    c.protect(c.m, y, W - c.m, y + F["chiffre_px"] * 1.3, pad=4)
    y += F["chiffre_px"] * 1.35
    hb = (F["bas"] - y) * (0.55 if etape <= 1 else 0.5)
    q = 1.0
    if q > 0:
        batterie_coupe(c, c.m + 40, y, W - c.m - 60, y + hb, t, q)
    y += hb + 70
    if etape >= 2:
        # le compteur de cycles et la jauge de capacité
        c.text((c.m, y), f"cycles : {cycles(t)}", c.mono(F["texte_px"] + 2, 500), WHITE)
        cap = capacite(t)
        jauge(c, c.m, y + 50, W - c.m - 230, cap, melange(GREEN, AMBRE, (1 - cap) / 0.2), "capacité (illustration)")
        thermometre(c, W - c.m - 150, y - 10, 100, t)


def scene_mythe(c, t):
    y = F["haut"] + 40
    x0, x1 = c.m, W - c.m
    c.box(x0, y, x1, y + 180, fill=SURFACE, outline=LINE)
    c.text((x0 + 36, y + 30), "le vieux conseil", c.mono(F["texte_px"] - 2, 500), MUTED)
    c.para((x0 + 36, y + 76), "« Vide-la à 0 % avant de la recharger. »", c.display(44, 600), fill=WHITE, width=x1 - x0 - 72)
    c.protect(x0, y, x1, y + 180, pad=4)
    q = depuis(t, "anciennes", 0.4)
    if q > 0:  # barré
        c.d.line(c._p(x0 + 20, y + 150, x0 + 20 + (x1 - x0 - 40) * q, y + 40), fill=RED, width=8 * c.s)
        c.text((x1, y + 210), "valable pour les anciennes batteries", c.mono(F["texte_px"] - 2, 500), apparait(RED, q), anchor="ra")
    y += 300
    q = depuis(t, "quand_tu_veux", 0.5)
    if q > 0:
        c.box(x0, y, x1, y + 200, fill=(4, 30, 20), outline=apparait(GREEN, q))
        c.text((x0 + 36, y + 34), "aujourd'hui", c.mono(F["texte_px"] - 2, 500), apparait(GREEN, q))
        c.para((x0 + 36, y + 80), "Branche-la quand tu veux. À 20 %, à 60 %… peu importe.", c.display(40, 600),
               fill=apparait(WHITE, q), width=x1 - x0 - 72)
        c.protect(x0, y, x1, y + 200, pad=4)


def scene_gestes(c, t):
    from conseil_site_telephone import case_a_cocher
    y = F["haut"] + 40
    for k, (cle, texte) in enumerate((("soleil", "Pas de téléphone au soleil, ni dans une voiture en plein jour"),
                                      ("oreiller", "Pas sous l'oreiller pendant qu'il charge"),
                                      ("optimisee", "La charge optimisée activée (dans les réglages de la batterie)"))):
        q = depuis(t, cle, 0.4)
        yy = y + k * 170
        c.box(c.m, yy, W - c.m, yy + 140, fill=SURFACE, outline=apparait(GREEN, q) if q > 0 else LINE)
        case_a_cocher(c, c.m + 30, yy + 44, taille=52, cochee=q > 0.5)
        c.para((c.m + 110, yy + 36), texte, c.mono(F["texte_px"] + 1, 500), fill=WHITE if q > 0 else MUTED,
               width=W - 2 * c.m - 140, leading=1.3)
        c.protect(c.m, yy, W - c.m, yy + 140, pad=4)
    q = depuis(t, "merci", 0.5)
    if q > 0:
        c.para((c.m, y + 3 * 170 + 20), "Ta batterie te dira merci.", c.display(48, 600), fill=apparait(GREEN, q))


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/04" if etape else "")
    c.tag((c.m, F["tag"]), "batterie")
    c.para((c.m, F["titre"]), "Ta batterie, de l'intérieur", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape <= 2:
        scene_batterie(c, t, etape)
    elif etape == 3:
        scene_mythe(c, t)
    else:
        scene_gestes(c, t)
    if etape == 0:
        c.para((c.m, F["legende"] + 10), "Tu la branches tous les jours. Voici ce qui se passe dedans.",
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
    c.footer(H - 70, right="enregistre-le" if etape == 4 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « jeu » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(k["branche"], son.blip(72)), (k["charges"], son.souffle(1.0, graine=8)), (k["charges"] + 4.5, son.reussite()),
               (k["inverse"], son.souffle(0.8, graine=9, monte=False)), (k["cycle"], son.blip(84)),
               (k["chaleur"], son.blip(56, 0.25)), (k["anciennes"], son.glitch(duree=0.14, graine=11)),
               (k["quand_tu_veux"], son.ping(88, 0.5)), (k["soleil"], son.tic(graine=1)),
               (k["oreiller"], son.tic(graine=2)), (k["optimisee"], son.tic(graine=3)), (k["merci"], son.reussite())]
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
            instants = [0.3, CUES["interieur"] + 1.5, CUES["charges"] + 2.0, CUES["inverse"] + 1.0, CUES["cycle"] + 4.0,
                        CUES["chaleur"] + 1.2, CUES["anciennes"] + 0.8, CUES["quand_tu_veux"] + 1.0, CUES["optimisee"] + 0.6,
                        DUREE - 0.8]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
