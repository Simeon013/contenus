"""Illustration animée avec voix : une IA n'a pas la réponse, elle la calcule mot par mot (probabilités).

    python modeles/anim_ia_probabilites.py            # les deux vidéos (voix déjà générée)
    python modeles/anim_ia_probabilites.py apercu     # quelques images fixes par format
    python modeles/anim_ia_probabilites.py son        # refait seulement le son

Sortie dans calendrier/2026-11-25-anim-ia-probabilites/ (environ 40 s) : ia-voix-4x5.mp4 (1080 × 1350)
et ia-voix-9x16.mp4 (1080 × 1920, reel Instagram).

La vidéo suit la voix (voix-ia.wav, générée par outils/voix.py en un seul appel, texte dans
voix-ia.txt) : les étapes commencent aux pauses entre paragraphes, les événements tombent sur les
mots qui les disent. Style « barres qui votent » (nouveau) : une discussion avec une IA en haut, et
sous la réponse, des barres de probabilités qui montent pour chaque mot possible ; la plus haute
gagne et le mot s'écrit. Ambiance sonore « studio » (nouvelle ; la vidéo précédente, les câbles,
était en « marimba »).
Les pourcentages sont des exemples, annoncés comme tels à l'écran. En vrai, le modèle découpe le
texte en morceaux de mots (« tokens ») et tire en général parmi les plus probables : c'est dit
simplement (« l'un des plus probables »), sans entrer dans le détail.
"""

import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-25-anim-ia-probabilites"
NOM = "ia-voix"
VOIX = OUT / "voix-ia.wav"
AMBRE = (242, 184, 75)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=330, legende=1010,
                dechirures=(330, 990), nom_px=40, texte_px=25, bulle_px=30, barre_h=46),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=520, legende=1430,
                 dechirures=(520, 1400), nom_px=46, texte_px=29, bulle_px=36, barre_h=60),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Elle note chaque mot possible", "Le mot qui a la meilleure note s'écrit."),
    ("Puis elle recommence", "Avec toute la phrase, elle note le mot suivant. Jusqu'à la fin."),
    ("Quand rien n'est sûr", "Elle choisit quand même… et peut affirmer une chose fausse."),
    ("Elle prédit", "Relis toujours ce qu'une IA écrit."),
]

# Calage sur la voix (secondes dans le fichier voix). Fins de paragraphes : voix.decouper, puis la
# 3e corrigée à la main d'après les silences (24,36 et non 22,69 : « Jusqu'à la fin de sa réponse »
# finit à 24,02).
DECALAGE = 0.5
PAUSES = [6.76, 15.82, 24.36, 32.32]
FIN_VOIX = 37.25
MOTS = dict(question=0.3, calcule=4.6, motparmot=5.93, ciel=8.0, note=10.9, meilleure=12.78, ecrit=14.6,
            recommence=16.34, suivant=18.91, encore1=20.68, encore2=21.76, fin=23.1,
            incertain=24.69, choisit=27.05, faux=29.6, aplomb=31.08,
            sait_pas=32.76, predit=34.49, relit=35.73)
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
INTRO = DEBUTS[0]
CUES = {k: v + DECALAGE for k, v in MOTS.items()}   # instants absolus dans la vidéo

# Les tours de vote : (les barres montent, le gagnant s'allume, le gagnant s'écrit, candidats).
# Le premier candidat de la liste est le gagnant.
TOURS_1 = [(CUES["note"], CUES["meilleure"], CUES["ecrit"], [("bleu", 62), ("gris", 18), ("clair", 11), ("beau", 9)])]
TOURS_2 = [
    (CUES["suivant"], CUES["suivant"] + 0.6, CUES["suivant"] + 0.9, [("car", 48), ("et", 22), ("pendant", 17), ("le", 13)]),
    (CUES["encore1"], CUES["encore1"] + 0.35, CUES["encore1"] + 0.6, [("la", 71), ("le", 14), ("les", 9), ("une", 6)]),
    (CUES["encore2"], CUES["encore2"] + 0.35, CUES["encore2"] + 0.6, [("lumière", 64), ("couleur", 15), ("nuit", 12), ("mer", 9)]),
]
# puis la fin de la phrase, vite, un mot tous les quarts de seconde
RAPIDES = ["bleue", "se", "disperse", "plus", "dans", "l'air."]
T_RAPIDE = CUES["encore2"] + 0.9
for n, mot in enumerate(RAPIDES):
    t0 = T_RAPIDE + n * 0.28
    autres = random.Random(n).sample(["est", "du", "un", "très", "le", "par", "qui", "sur"], 3)
    TOURS_2.append((t0, t0 + 0.12, t0 + 0.2, [(mot, 55 + n * 4)] + [(a, p) for a, p in zip(autres, (20, 14, 11))]))
TOURS_3 = [(CUES["incertain"], CUES["choisit"] - 0.2, CUES["choisit"], [("grand", 26), ("beau", 25), ("chaud", 25), ("très", 24)])]


def _glitchs(n=3, graine=25):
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


def depuis(t, cle, duree=0.5):
    return adoucir((t - CUES[cle]) / duree)


# ---------- dessins ----------
def bulle_question(c, y, texte, p):
    """La question, à droite, comme dans une messagerie."""
    if p <= 0:
        return y
    f = c.mono(F["bulle_px"] - 4, 500)
    largeur = min(W - 2 * c.m - 120, c.d.textlength(texte, font=f) / c.s + 60)
    x1 = W - c.m
    x0 = x1 - largeur
    hauteur = 76 if c.d.textlength(texte, font=f) / c.s + 60 <= W - 2 * c.m - 120 else 120
    c.d.rounded_rectangle(c._p(x0, y, x1, y + hauteur), radius=22 * c.s, fill=(24, 14, 44), outline=apparait(VIOLET, p), width=2 * c.s)
    c.para((x0 + 30, y + 20), texte, f, fill=apparait(WHITE, p), width=largeur - 60, leading=1.3)
    c.protect(x0, y, x1, y + hauteur, pad=4)
    return y + hauteur


def bulle_ia(c, y, mots, t, hauteur, curseur=True):
    """La réponse de l'IA, à gauche : les mots déjà écrits, et un curseur qui clignote."""
    x0, x1 = c.m, W - c.m - 60
    c.d.rounded_rectangle(c._p(x0, y, x1, y + hauteur), radius=22 * c.s, fill=SURFACE, outline=GREEN, width=2 * c.s)
    c.text((x0 + 28, y + 18), "IA", c.mono(20, 500), GREEN)
    texte = " ".join(mots)
    if curseur and int(t * 2.5) % 2 == 0:
        texte += " _"
    c.para((x0 + 28, y + 52), texte or ("_" if int(t * 2.5) % 2 == 0 else " "), c.display(F["bulle_px"], 500),
           fill=WHITE, width=x1 - x0 - 56, leading=1.25)
    c.protect(x0, y, x1, y + hauteur, pad=4)


def barres(c, y, candidats, p, gagne, couleur_gagnant=GREEN):
    """Les mots possibles et leur note : les barres montent (p de 0 à 1), puis le gagnant s'allume."""
    x0, x1 = c.m, W - c.m
    h = F["barre_h"]
    xb = x0 + 230
    maxi = max(v for _, v in candidats)
    for k, (mot, v) in enumerate(candidats):
        yy = y + k * (h + 14)
        gagnant = k == 0 and gagne > 0
        couleur = couleur_gagnant if gagnant else (MUTED if gagne <= 0 else apparait(MUTED, 1 - 0.5 * gagne))
        c.text((xb - 24, yy + h / 2), f"« {mot} »", c.mono(F["texte_px"] + 2, 500), WHITE if gagnant else TEXT, anchor="rm")
        c.d.rectangle(c._p(xb, yy, x1 - 110, yy + h), fill=(8, 22, 15))
        long = (x1 - 110 - xb) * v / max(maxi, 70) * p
        if long > 2:
            c.d.rectangle(c._p(xb, yy, xb + long, yy + h), fill=couleur if gagnant else apparait(VIOLET_SOFT, 0.55 if gagne <= 0 else 0.55 * (1 - 0.5 * gagne)))
        c.text((x1, yy + h / 2), f"{round(v * p)} %", c.mono(F["texte_px"] + 2, 500), couleur if gagnant else TEXT, anchor="rm")
    c.protect(x0, y, x1, y + 4 * (h + 14), pad=4)
    return y + 4 * (h + 14)


def tour_courant(tours, t):
    """Le tour de vote affiché à l'instant t, son avancement et l'état du gagnant."""
    courant = None
    for tour in tours:
        if t >= tour[0]:
            courant = tour
    if courant is None:
        return None, 0, 0
    montee, allume, ecrit, cands = courant
    duree = min(0.9, max(0.1, (allume - montee) * 0.8))
    return cands, adoucir((t - montee) / duree), adoucir((t - allume) / 0.2)


def mots_ecrits(base, tours, t):
    return base + [cands[0][0] for montee, allume, ecrit, cands in tours if t >= ecrit]


def scene_phrase(c, t, etape):
    y = F["haut"]
    y = bulle_question(c, y, "De quelle couleur est le ciel ?", 1.0) + 26
    tours = TOURS_1 + (TOURS_2 if etape >= 2 else [])
    base = ["Le", "ciel", "est"] if t >= CUES["ciel"] else []
    mots = mots_ecrits(base, tours, t)
    h_bulle = 150 if F["W"] / F["H"] > 0.7 else 200
    if etape >= 2 and len(mots) > 6:
        h_bulle += 50
    bulle_ia(c, y, mots, t, h_bulle, curseur=not (etape >= 2 and t > T_RAPIDE + 0.28 * len(RAPIDES)))
    y += h_bulle + 30
    if etape == 0:
        # l'intro : l'IA réfléchit, des nombres défilent sous la bulle
        q = depuis(t, "calcule", 0.5)
        if q > 0:
            rnd = random.Random(int(t * 10))
            for k in range(4):
                ligne = "  ".join(f"0.{rnd.randint(10, 99)}" for _ in range(7))
                c.text((c.m, y + 20 + k * 44), ligne, c.mono(F["texte_px"], 500), apparait(VIOLET_SOFT if k % 2 else GREEN, q * 0.8))
            c.protect(c.m, y, W - c.m, y + 200, pad=4)
            if t >= CUES["motparmot"]:
                c.para((c.m, y + 220), "Elle calcule. Mot par mot.", c.display(40, 600),
                       fill=apparait(WHITE, depuis(t, "motparmot", 0.4)))
        return
    cands, p, gagne = tour_courant(tours, t)
    if cands:
        c.text((c.m, y), "Le mot suivant ? Les notes :", c.mono(F["texte_px"] - 2), MUTED)
        fin = barres(c, y + 44, cands, p, gagne)
        c.text((c.m, fin + 8), "Exemple : chiffres inventés pour l'illustration. En vrai, elle découpe en morceaux de mots.",
               c.mono(17), FAINT)


def scene_incertain(c, t):
    u = t - DEBUTS[2]
    y = F["haut"]
    y = bulle_question(c, y, "Quel temps fera-t-il à Cotonou le 25 décembre 2030 ?", adoucir(u / 0.4)) + 26
    base = ["Il", "fera"] if u > 0.5 else []
    mots = mots_ecrits(base, TOURS_3, t)
    if t >= CUES["choisit"] + 0.5:
        mots.append("soleil,")
    if t >= CUES["choisit"] + 0.9:
        mots += ["31", "°C."]
    h_bulle = 150 if F["W"] / F["H"] > 0.7 else 200
    bulle_ia(c, y, mots, t, h_bulle, curseur=t < CUES["choisit"] + 0.9)
    yb = y
    y += h_bulle + 30
    cands, p, gagne = tour_courant(TOURS_3, t)
    if cands:
        c.text((c.m, y), "Aucun mot ne se détache vraiment :", c.mono(F["texte_px"] - 2), AMBRE)
        fin = barres(c, y + 44, cands, p, gagne, couleur_gagnant=AMBRE)
        if t < CUES["aplomb"]:
            c.text((c.m, fin + 8), "Exemple : chiffres inventés pour l'illustration.", c.mono(17), FAINT)
        else:
            c.para((c.m, fin + 4), "… et pourtant, elle l'affirme avec aplomb.", c.mono(F["texte_px"], 500),
                   fill=apparait(RED, depuis(t, "aplomb", 0.4)))
    # le tampon : personne ne peut savoir… et elle l'affirme
    q = depuis(t, "faux", 0.35)
    if q > 0:
        x1 = W - c.m - 20
        c.d.rounded_rectangle(c._p(x1 - 430, yb + h_bulle - 70, x1, yb + h_bulle + 4), radius=10 * c.s,
                              fill=(40, 6, 10), outline=apparait(RED, q), width=4 * c.s)
        c.text((x1 - 215, yb + h_bulle - 33), "personne ne peut le savoir", c.mono(22, 500), apparait(RED, q), anchor="mm")


def scene_fin(c, t):
    y = F["haut"] + 40
    for k, (cle, texte, couleur, taille) in enumerate((("sait_pas", "Une IA ne sait pas.", WHITE, 84),
                                                      ("predit", "Elle prédit.", GREEN, 84),
                                                      ("relit", "Alors on relit toujours ce qu'elle écrit.", VIOLET_SOFT, 52))):
        q = depuis(t, cle, 0.45)
        if q > 0:
            y = c.para((c.m, y), texte, c.display(taille, 600), fill=apparait(couleur, q), leading=1.15,
                       width=W - 2 * c.m, glitch=k == 1, slice=0) + 40
        else:
            y += taille * 1.3 + 40


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "L'IA EXPLIQUÉE", f"{etape:02d}/04" if etape else "")
    c.tag((c.m, F["tag"]), "ia_generative")
    c.para((c.m, F["titre"]), "Comment une IA écrit sa réponse", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape <= 2:
        scene_phrase(c, t, etape)
    elif etape == 3:
        scene_incertain(c, t)
    else:
        scene_fin(c, t)
    if etape == 0:
        c.para((c.m, F["legende"] + 10), "Elle n'a pas la réponse rangée quelque part. Elle la fabrique.",
               c.display(34, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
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
    c.footer(H - 70, right="enregistre-le" if etape == 4 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « studio » sous la voix, et quelques effets calés sur les mots."""
    import numpy as np
    import son
    import voix as v
    k = CUES
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    for montee, allume, ecrit, _ in TOURS_1 + TOURS_2 + TOURS_3:  # un petit clic quand chaque mot s'écrit
        effets.append((ecrit, son.tic(graine=int(ecrit * 10)) * 0.8))
    effets += [(k["meilleure"], son.blip(84)), (k["fin"] + 0.9, son.reussite())]
    effets += [(k["choisit"], son.blip(76, 0.15)), (k["faux"], son.blip(52, 0.25)), (k["predit"], son.ping(88, 0.6))]
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="studio"), effets)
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
            instants = [0, CUES["motparmot"] + 0.8, CUES["note"] + 1.2, CUES["ecrit"] + 0.6, CUES["encore1"] + 0.5,
                        CUES["fin"] + 0.8, CUES["incertain"] + 1.5, CUES["aplomb"] + 0.6, DUREE - 1]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
