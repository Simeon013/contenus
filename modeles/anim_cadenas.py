"""Illustration animée : le cadenas de ton navigateur, qui le donne et ce qu'il garantit.

    python modeles/anim_cadenas.py            # les deux vidéos
    python modeles/anim_cadenas.py apercu     # une image fixe par étape et par format
    python modeles/anim_cadenas.py son        # refait seulement le son
    python modeles/anim_cadenas.py voix       # la version avec voix (cadenas-voix-*.mp4), calée sur voix-cadenas.wav

Sortie dans calendrier/2026-11-11-anim-cadenas/ (42 s) : cadenas-4x5.mp4 (1080 × 1350,
LinkedIn) et cadenas-9x16.mp4 (1080 × 1920, reel Instagram ; rien d'important dans le bas).

Style « écran partagé » : à gauche le vrai site, à droite un faux, à la même adresse. On
suit la carte d'identité du site (le certificat), sa signature par une autorité, la
vérification du navigateur, puis le cas eMudhra. Ambiance sonore « reseau » (la vidéo
précédente, le 4/11, était en « marimba »).
Faits eMudhra (blog sécurité de Mozilla, 20/10/2026, et notre post du 23/10) : des clés
secrètes d'une autorité de certification étaient devinables (l'une valait 4) ; Firefox,
Chrome, Apple et Microsoft ont bloqué les certificats concernés. On reste au principe :
aucun détail qui aiderait une attaque. « boutique-awa.com » est une adresse inventée.
"""

import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-11-anim-cadenas"
NOM = "cadenas"
ADRESSE = "boutique-awa.com"
ROUGE_FOND = (44, 10, 12)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=400, bas=900, legende=990,
                dechirures=(360, 960), nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=280, titre=330, titre_px=62, haut=650, bas=1250, legende=1350,
                 dechirures=(520, 1260), nom_px=46, texte_px=29),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Lequel est le vrai\u00a0?", "Même adresse, même page. Sur un Wi-Fi piégé, un faux site peut se faire passer pour le vrai."),
    ("Derrière le cadenas\u00a0: une carte", "Chaque site présente sa carte d'identité, le certificat\u00a0: « je suis bien " + ADRESSE + "\u00a0». Le faux peut en fabriquer une."),
    ("Une autorité la signe", "Une autorité de certification vérifie le site, puis signe sa carte avec sa clé secrète. Le faux n'a pas cette clé."),
    ("Ton navigateur vérifie", "Signature valable\u00a0: cadenas. Signature fausse\u00a0: page bloquée, avant que tu tapes quoi que ce soit."),
    ("Octobre 2026\u00a0: l'affaire eMudhra", "La clé secrète d'une autorité valait… 4. Un faux site aurait pu avoir un vrai cadenas. Firefox, Chrome, Apple et Microsoft ont bloqué ces certificats."),
    ("Ce que garantit le cadenas", "Que tu parles bien à ce site, sans que personne n'écoute. Pas que le site soit honnête."),
]
INTRO = 2.5
DUREES = [6.0, 6.5, 7.0, 6.5, 8.5, 6.5]
# Instants des événements, en secondes depuis le début de leur étape.
CUES = dict(s1_q=2.0, s2_g=0.8, s2_d=2.4, s3_g=0.6, s3_d=3.0, s4_g=0.8, s4_d=2.2,
            s5_sceau=0.5, s5_ok=3.2, s5_bloque=5.2, s6_lignes=(0.4, 0.9, 1.4))

# Version avec voix (voix-cadenas.wav, Gemini TTS, voix « Puck », un seul appel) : la vidéo
# suit la voix. Les fins de paragraphes (pauses repérées dans le fichier) donnent le début de
# chaque étape ; les événements tombent sur les mots qui les décrivent.
VOIX = OUT / "voix-cadenas.wav"
VOIX_DECALAGE = 0.5
VOIX_PAUSES = [4.64, 12.36, 22.47, 33.52, 42.92, 58.37]   # fin de l'intro, puis de chaque étape
VOIX_FIN = 65.2
VOIX_CUES = dict(s1_q=2.96, s2_g=2.2, s2_d=8.1, s3_g=4.9, s3_d=8.7, s4_g=3.9, s4_d=5.6,
                 s5_sceau=6.6, s5_ok=9.9, s5_bloque=13.1, s6_lignes=(1.4, 3.1, 5.1))
AVEC_VOIX = "voix" in sys.argv[1:]
if AVEC_VOIX:
    debuts = [b + VOIX_DECALAGE for b in VOIX_PAUSES]
    INTRO = debuts[0]
    DUREES = [b - a for a, b in zip(debuts, debuts[1:])] + [VOIX_FIN + VOIX_DECALAGE + 1.8 - debuts[-1]]
    CUES = VOIX_CUES
    NOM = "cadenas-voix"
DEBUTS = [INTRO + sum(DUREES[:k]) for k in range(len(DUREES))]
DUREE = DEBUTS[-1] + DUREES[-1]


# Glitchs : quelques-uns, courts, à des moments tirés au hasard, loin des changements d'étape.
def _glitchs(n=4, graine=23):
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


def panneau(cote):
    """Coordonnées de la fenêtre de navigateur, à gauche ou à droite."""
    milieu = W / 2
    x0, x1 = (84, milieu - 20) if cote == "g" else (milieu + 20, W - 84)
    return x0, F["haut"], x1, F["bas"]


def cadenas(c, cx, cy, e, couleur, barre=False):
    """Un cadenas dessiné : anse en arc, corps arrondi ; `barre` le raye en rouge."""
    c.d.arc(c._p(cx - 7 * e, cy - 16 * e, cx + 7 * e, cy - 2 * e), start=180, end=360, fill=couleur, width=max(2, int(3 * e)) * c.s)
    c.d.line(c._p(cx - 7 * e, cy - 9 * e, cx - 7 * e, cy - 3 * e), fill=couleur, width=max(2, int(3 * e)) * c.s)
    c.d.line(c._p(cx + 7 * e, cy - 9 * e, cx + 7 * e, cy - 3 * e), fill=couleur, width=max(2, int(3 * e)) * c.s)
    c.d.rounded_rectangle(c._p(cx - 10 * e, cy - 4 * e, cx + 10 * e, cy + 10 * e), radius=int(3 * e * c.s), fill=couleur)
    if barre:
        c.d.line(c._p(cx - 13 * e, cy + 12 * e, cx + 13 * e, cy - 16 * e), fill=RED, width=max(2, int(3 * e)) * c.s)


def fenetre(c, cote, p, verrou):
    """La fenêtre : barre d'adresse (cadenas + adresse) et une petite boutique.
    `verrou` : None (pas encore), "gris", "vert", "rouge"."""
    x0, y0, x1, y1 = panneau(cote)
    col = lambda couleur: apparait(couleur, p)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=18 * c.s, fill=apparait(SURFACE, p), outline=col(LINE), width=2 * c.s)
    c.protect(x0, y0, x1, y1, pad=8)
    for k in range(3):
        c.d.ellipse(c._p(x0 + 18 + k * 18, y0 + 16, x0 + 28 + k * 18, y0 + 26), fill=col(FAINT))
    bx0, by0, bx1, by1 = x0 + 16, y0 + 40, x1 - 16, y0 + 86
    c.d.rounded_rectangle(c._p(bx0, by0, bx1, by1), radius=23 * c.s, fill=col((8, 28, 20)), outline=col(LINE), width=2 * c.s)
    if verrou:
        couleur = {"gris": MUTED, "vert": GREEN, "rouge": RED}[verrou]
        cadenas(c, bx0 + 30, (by0 + by1) / 2 + 2, 1.2, col(couleur), barre=verrou == "rouge")
    c.text((bx0 + 56, (by0 + by1) / 2), ADRESSE, c.mono(21, 500), col(WHITE), anchor="lm")
    # la boutique : bandeau, deux produits, un bouton
    yy = by1 + 24
    c.d.rectangle(c._p(x0 + 24, yy, x1 - 24, yy + 70), fill=col((14, 52, 38)))
    c.text((x0 + 44, yy + 35), "Boutique Awa", c.display(26, 600), col(WHITE), anchor="lm")
    pw = (x1 - x0 - 72) / 2
    for k in range(2):
        px = x0 + 24 + k * (pw + 24)
        c.d.rectangle(c._p(px, yy + 94, px + pw, yy + 94 + pw * 0.8), fill=col((20, 40, 32)))
        c.d.rounded_rectangle(c._p(px, yy + 110 + pw * 0.8, px + pw * 0.7, yy + 122 + pw * 0.8), radius=6 * c.s, fill=col(FAINT))
    by = yy + 150 + pw * 0.8
    c.d.rounded_rectangle(c._p(x0 + 24, by, x1 - 24, by + 54), radius=12 * c.s, outline=col(GREEN), width=3 * c.s)
    c.text(((x0 + x1) / 2, by + 27), "Payer", c.mono(22, 500), col(GREEN), anchor="mm")


def carte(c, cote, p, signe=None):
    """Le certificat posé sur la page : « je suis bien boutique-awa.com », et sa signature.
    `signe` : None, "vraie", "fausse", "devinee" (signée avec la clé « 4 »)."""
    if p <= 0:
        return
    x0, y0, x1, y1 = panneau(cote)
    cx0, cx1 = x0 + 30, x1 - 30
    cy0 = y0 + 130 + (1 - adoucir(p)) * 40
    cy1 = cy0 + 270
    c.d.rounded_rectangle(c._p(cx0, cy0, cx1, cy1), radius=16 * c.s, fill=apparait((12, 20, 30), p),
                          outline=apparait(VIOLET_SOFT, p), width=3 * c.s)
    c.text((cx0 + 22, cy0 + 22), "CERTIFICAT", c.mono(18, 500), apparait(VIOLET_SOFT, p))
    c.text((cx0 + 22, cy0 + 58), "je suis bien :", c.mono(18), apparait(MUTED, p))
    c.text((cx0 + 22, cy0 + 84), ADRESSE, c.mono(21, 500), apparait(WHITE, p))
    c.text((cx0 + 22, cy0 + 130), "signé par :", c.mono(18), apparait(MUTED, p))
    if signe:
        sx, sy, r = cx1 - 70, cy1 - 70, 46
        vraie = signe in ("vraie", "devinee")
        couleur = GREEN if vraie else RED
        c.d.ellipse(c._p(sx - r, sy - r, sx + r, sy + r), outline=couleur, width=4 * c.s)
        c.d.ellipse(c._p(sx - r + 9, sy - r + 9, sx + r - 9, sy + r - 9), outline=couleur, width=2 * c.s)
        c.text((sx, sy), "4" if signe == "devinee" else ("OK" if vraie else "?"), c.display(30, 700), couleur, anchor="mm")
        texte = {"vraie": "l'autorité", "fausse": "lui-même", "devinee": "« l'autorité »"}[signe]
        c.text((cx0 + 22, cy0 + 158), texte, c.mono(21, 500), couleur)
    c.protect(cx0, cy0, cx1, cy1, pad=6)


def alerte(c, cote, p):
    """La page bloquée par le navigateur."""
    if p <= 0:
        return
    x0, y0, x1, y1 = panneau(cote)
    voile = Image.new("RGBA", (int((x1 - x0 - 4) * c.s), int((y1 - y0 - 92) * c.s)), ROUGE_FOND + (int(245 * adoucir(p)),))
    c.img.paste(voile, (int((x0 + 2) * c.s), int((y0 + 90) * c.s)), voile)
    cx, cy = (x0 + x1) / 2, y0 + 220
    c.d.polygon(c._p(cx, cy - 60, cx + 66, cy + 52, cx - 66, cy + 52), outline=apparait(RED, p), width=5 * c.s)
    c.text((cx, cy + 14), "!", c.display(64, 700), apparait(RED, p), anchor="mm")
    c.para((x0 + 30, cy + 90), "Attention : ce site n'est peut-être pas celui qu'il prétend être.", c.mono(21, 500),
           fill=apparait(WHITE, p), width=x1 - x0 - 60, leading=1.35)
    c.protect(x0, y0, x1, y1, pad=6)


def etiquette(c, cote, texte, couleur, p):
    x0, y0, x1, y1 = panneau(cote)
    c.text(((x0 + x1) / 2, y1 + 26), texte, c.mono(21, 500), apparait(couleur, p), anchor="mm")


def sceau(c, cote, p, couleur, texte):
    """L'autorité qui appose son tampon : il descend sur la carte."""
    if p <= 0 or p >= 1:
        return
    x0, y0, x1, y1 = panneau(cote)
    # la face du tampon arrive pile sur l'emplacement de la signature (voir carte())
    sx, sy = x1 - 100, y0 + 330 - (1 - adoucir(p)) * 120
    c.d.rounded_rectangle(c._p(sx - 30, sy - 90, sx + 30, sy - 20), radius=10 * c.s, fill=(60, 70, 66))
    c.d.rectangle(c._p(sx - 54, sy - 20, sx + 54, sy + 20), fill=couleur)
    c.text((sx, sy), texte, c.mono(16, 500), (0, 0, 0), anchor="mm")


def scene(c, etape, u):
    """L'écran partagé à l'étape `etape` (0 = miniature, 1 à 6), `u` secondes après son début."""
    gauche_p = 1 if etape else 1
    droite_p = 1 if etape != 1 else adoucir((u - 0.6) / 0.8)
    if etape == 1:
        gauche_p = adoucir(u / 0.8)
    verrou_g = verrou_d = "gris" if etape in (0, 2, 3) or (etape == 1 and u > 1.6) else None
    if etape == 4:
        verrou_g = "vert" if u > CUES["s4_g"] else "gris"
        verrou_d = "rouge" if u > CUES["s4_d"] else "gris"
    if etape == 5:
        verrou_g = "vert"
        verrou_d = "vert" if u > CUES["s5_ok"] else "gris"
    if etape == 6:
        verrou_g = verrou_d = "vert"
    fenetre(c, "g", gauche_p, verrou_g)
    fenetre(c, "d", droite_p, verrou_d)

    if etape == 0 or etape == 1:
        # le point d'interrogation entre les deux fenêtres
        p = 1 if etape == 0 else adoucir((u - CUES["s1_q"]) / 0.6)
        if p > 0:
            r = 46
            c.d.ellipse(c._p(W / 2 - r, (F["haut"] + F["bas"]) / 2 - r, W / 2 + r, (F["haut"] + F["bas"]) / 2 + r),
                        fill=apparait(VIOLET, p))
            c.text((W / 2, (F["haut"] + F["bas"]) / 2), "?", c.display(56, 700), apparait(WHITE, p), anchor="mm")
        return

    etiquette(c, "g", "le vrai site", GREEN, 1)
    etiquette(c, "d", "un faux", RED, 1)
    if etape == 2:
        carte(c, "g", (u - CUES["s2_g"]) / 0.7)
        carte(c, "d", (u - CUES["s2_d"]) / 0.7)
    elif etape == 3:
        carte(c, "g", 1, "vraie" if u > CUES["s3_g"] + 1.4 else None)
        carte(c, "d", 1, "fausse" if u > CUES["s3_d"] + 1.4 else None)
        sceau(c, "g", (u - CUES["s3_g"]) / 1.4, GREEN, "autorité")
        sceau(c, "d", (u - CUES["s3_d"]) / 1.4, RED, "lui-même")
    elif etape == 4:
        carte(c, "g", 1 - (u - CUES["s4_g"]) / 0.4, "vraie")
        if u <= CUES["s4_d"]:
            carte(c, "d", 1, "fausse")
        alerte(c, "d", (u - CUES["s4_d"]) / 0.5)
        if u > CUES["s4_g"]:
            x0, y0, x1, y1 = panneau("g")
            c.check(x1 - 70, y0 + 120, 34)
    elif etape == 5:
        carte(c, "g", 1 - u / 0.3, "vraie")
        ok = CUES["s5_ok"]
        carte(c, "d", 1 if u < ok else 1 - (u - ok) / 0.4, "devinee" if u > CUES["s5_sceau"] + 1.4 else None)
        sceau(c, "d", (u - CUES["s5_sceau"]) / 1.4, GREEN, "clé : 4")
        if u > ok:
            for cote in ("g", "d"):
                x0, y0, x1, y1 = panneau(cote)
                c.check(x1 - 70, y0 + 120, 34)
        if u > CUES["s5_bloque"]:  # les navigateurs coupent la confiance : la droite repasse en alerte
            alerte(c, "d", (u - CUES["s5_bloque"]) / 0.5)


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "le_cadenas")
    c.para((c.m, F["titre"]), "Le cadenas de ton navigateur : qui le donne, et ce qu'il garantit", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    scene(c, etape, u)
    if etape == 0:
        c.para((c.m, F["legende"] + 10), "Deux sites identiques, deux cadenas. Un seul est le vrai.", c.display(36, 500),
               fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        if etape == 6:  # tout s'efface derrière le message à retenir
            voile = Image.new("RGBA", (c.w * c.s, c.h * c.s), (0, 0, 0, int(205 * adoucir(u / 0.6))))
            c.img.paste(voile, (0, 0), voile)
            c.header(70, "COMMENT ÇA MARCHE", "06/06")
            yy = F["haut"] + 30
            c.box(c.m, yy, W - c.m, yy + 360, fill=(3, 16, 10), outline=VIOLET)
            lignes = [(True, "Tu parles bien à ce site."), (True, "Personne n'écoute en chemin."),
                      (False, "Le site est honnête : ça, le cadenas ne le dit pas.")]
            for k, (ok, texte) in enumerate(lignes):
                p = (u - CUES["s6_lignes"][k]) / 0.4
                ly = yy + 50 + k * 100
                if p > 0:
                    (c.check if ok else c.cross)(c.m + 40, ly + 4, 26, fill=apparait(GREEN if ok else RED, p))
                c.para((c.m + 90, ly), texte, c.display(32, 500), fill=apparait(WHITE, p), width=W - 2 * c.m - 130, leading=1.2)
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
    """Ambiance « reseau » en fond + effets calés sur l'image (mêmes temps que scene())."""
    import son
    d = DEBUTS
    effets = [(g, son.glitch(duree=0.12, graine=k) * 0.6) for k, g in enumerate(GLITCHS, 1)]
    k = CUES
    effets += [(d[0] + 0.1, son.blip(76)), (d[0] + 0.7, son.blip(76)), (d[0] + k["s1_q"], son.ping(81, 0.4))]  # fenêtres, « ? »
    effets += [(d[1] + k["s2_g"], son.souffle(0.5, graine=1)), (d[1] + k["s2_d"], son.souffle(0.5, graine=2))]  # les cartes
    effets += [(d[2] + k["s3_g"] + 1.4, son.touche(graine=3) * 1.6), (d[2] + k["s3_d"] + 1.4, son.touche(graine=4) * 1.6)]  # tampons
    effets += [(d[3] + k["s4_g"], son.reussite()), (d[3] + k["s4_d"], son.blip(60, 0.25))]                  # vérifié / bloqué
    effets += [(d[4] + k["s5_sceau"] + 1.4, son.touche(graine=5) * 1.6), (d[4] + k["s5_ok"], son.blip(84, 0.12)),
               (d[4] + k["s5_bloque"], son.blip(60, 0.25))]
    effets.append((d[5] + 0.1, son.ping(84, 0.7)))
    musique_db = son.MUSIQUE_DB
    if AVEC_VOIX:  # la musique passe sous la voix, les effets aussi
        import numpy as np
        import wave
        with wave.open(str(VOIX)) as w:
            taux, brut = w.getframerate(), w.readframes(w.getnframes())
        voix = np.frombuffer(brut, dtype=np.int16).astype(np.float64) / 32768
        voix = np.interp(np.arange(int(len(voix) * son.TAUX / taux)) * taux / son.TAUX, np.arange(len(voix)), voix)
        voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
        effets = [(t, e * 0.5) for t, e in effets] + [(VOIX_DECALAGE, voix)]
        son.MUSIQUE_DB = musique_db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="reseau"), effets)
    son.MUSIQUE_DB = musique_db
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
    mode = [a for a in sys.argv[1:] if a != "voix"]   # « voix » : la version calée sur la voix
    if mode == ["son"]:
        sonoriser()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if mode == ["apercu"]:
            instants = [0, DEBUTS[0] + 3, DEBUTS[1] + 3.5, DEBUTS[2] + 1.2, DEBUTS[2] + 5.5, DEBUTS[3] + 4,
                        DEBUTS[4] + 1.0, DEBUTS[4] + 4.2, DEBUTS[4] + 7, DEBUTS[5] + 4]
            for k, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{NOM}-{nom}-{k}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE} s)")
    if mode != ["apercu"]:
        sonoriser()
