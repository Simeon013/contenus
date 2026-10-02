"""Illustration animée : comment ton téléphone lit un QR code, en 6 étapes.

    python modeles/anim_qr_lecture.py            # les deux vidéos
    python modeles/anim_qr_lecture.py apercu     # 7 images fixes par format, une par étape

Sortie dans calendrier/2026-10-19-qr-lecture/ (37,5 s, avec habillage sonore : `python modeles/anim_qr_lecture.py son` refait seulement le son) :
qr-lecture-4x5.mp4 (1080 × 1350, LinkedIn) et qr-lecture-9x16.mp4 (1080 × 1920, reel
Instagram et Threads ; titre et code dans la zone centrale 3:4 de la grille Instagram,
rien d'important dans le bas, caché par l'interface des reels).

Le QR code est un vrai code (version 4, correction H) vers le portfolio ; l'ordre de lecture
en zigzag, les motifs repères, d'alignement et de synchronisation sont ceux de la norme
(ISO/IEC 18004), calculés, pas dessinés à la main. La tache de l'étape 5 est vérifiée :
le code taché se décode encore (OpenCV), sinon le script s'arrête.
Sources : Denso Wave, qrcode.com (structure du code, niveaux de correction jusqu'à 30 %).
"""

import random
import sys
from pathlib import Path

import numpy as np
import qrcode
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, brouiller, video  # noqa: E402
from content_kit import BLACK, FAINT, GREEN, MUTED, ROOT, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-19-qr-lecture"
URL = "https://simeon013.github.io"

# --- le code et sa structure -------------------------------------------------
_q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, border=0)
_q.add_data(URL)
_q.make(fit=True)
M = np.array(_q.modules, dtype=bool)
N = len(M)
ALIGN = 26 if _q.version == 4 else None  # centre du motif d'alignement (version 4)
assert _q.version == 4, "les positions ci-dessous supposent un code de version 4"

FONCTION = np.zeros((N, N), dtype=bool)  # cases qui ne portent pas de données
for r0, c0 in [(0, 0), (0, N - 8), (N - 8, 0)]:
    FONCTION[r0:r0 + 8, c0:c0 + 8] = True  # repères + séparateurs
FONCTION[6, :] = FONCTION[:, 6] = True  # synchronisation
FONCTION[8, :9] = FONCTION[:9, 8] = True  # informations de format
FONCTION[8, N - 8:] = FONCTION[N - 8:, 8] = True
FONCTION[ALIGN - 2:ALIGN + 3, ALIGN - 2:ALIGN + 3] = True

ORDRE = []  # ordre de lecture : colonnes de 2, en zigzag, depuis le coin bas droit
col, monte = N - 1, True
while col > 0:
    if col == 6:
        col -= 1
    for r in (range(N - 1, -1, -1) if monte else range(N)):
        for cc in (col, col - 1):
            if not FONCTION[r, cc]:
                ORDRE.append((r, cc))
    monte, col = not monte, col - 2

TACHE = (13, 13, 21, 22)  # lignes 13-20, colonnes 13-21 : une zone de données

# --- mise en page --------------------------------------------------------------
MOD = 30  # taille d'une case dans le calque, en pixels du rendu (échelle 2)
MARGE = 2  # zone blanche autour du code, en cases
COTE = (N + 2 * MARGE) * MOD
# Mise en page par format : position du code (centre, côté), du titre, de la légende,
# de la ligne d'info (bits, « toujours lisible ») et bande où tombent les déchirures.
FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=56, cy=690, taille=540, legende=1030, info=990, dechirures=(360, 1000), nom_px=40, texte_px=25, info_px=22),
    "9x16": dict(W=1080, H=1920, tag=280, titre=330, titre_px=64, cy=930, taille=640, legende=1340, info=1290, dechirures=(500, 1450), nom_px=46, texte_px=30, info_px=26),
}


def regler(nom):
    """Choisit le format : toutes les fonctions de dessin lisent ces valeurs."""
    global F, W, H, CX, CY, TAILLE, PLAT, BIAIS
    F = FORMATS[nom]
    W, H, CY, TAILLE = F["W"], F["H"], F["cy"], F["taille"]
    CX = W / 2
    PLAT = [(CX - TAILLE / 2, CY - TAILLE / 2), (CX + TAILLE / 2, CY - TAILLE / 2),
            (CX + TAILLE / 2, CY + TAILLE / 2), (CX - TAILLE / 2, CY + TAILLE / 2)]
    k = TAILLE / 540  # le biais est dessiné pour un code de 540 px
    BIAIS = [(CX - 230 * k, CY - 250 * k), (CX + 290 * k, CY - 205 * k), (CX + 250 * k, CY + 285 * k), (CX - 285 * k, CY + 235 * k)]


regler("4x5")

ETAPES = [
    ("Repérer", "Les 3 grands carrés des coins disent où est le code, sa taille et dans quel sens il est."),
    ("Redresser", "Le petit carré aide à corriger l'angle quand le code est pris de biais."),
    ("Quadriller", "Les lignes en pointillés donnent la grille : chaque case vaut 1 (noire) ou 0 (claire)."),
    ("Lire", "Case par case, deux colonnes à la fois, en zigzag depuis le coin en bas à droite."),
    ("Réparer", "Des cases de secours permettent de retrouver jusqu'à 30 % des données abîmées."),
    ("Ouvrir", "Les 1 et les 0 deviennent du texte : ici, l'adresse de mon portfolio."),
]
# Rythme : chaque étape reste 5,5 s à l'écran. Le texte apparaît en 0,6 s puis ne bouge plus
# (au moins 4,5 s pour lire ~90 caractères) ; l'animation du code se joue sur les ~4 premières
# secondes (ses temps internes, pensés pour 3 s, sont étirés par LENTEUR).
INTRO, PAS, LENTEUR = 3.0, 5.5, 1.3
DEBUTS = [INTRO + i * PAS for i in range(len(ETAPES))]
DUREE = DEBUTS[-1] + 7.0  # la dernière étape (l'adresse) reste plus longtemps


def case(r, c):
    x, y = (c + MARGE) * MOD, (r + MARGE) * MOD
    return [x, y, x + MOD - 1, y + MOD - 1]


def zone(r0, c0, r1, c1, pad=0.3):
    """Rectangle couvrant les cases [r0, r1) × [c0, c1), un peu élargi."""
    p = pad * MOD
    return [(c0 + MARGE) * MOD - p, (r0 + MARGE) * MOD - p, (c1 + MARGE) * MOD + p, (r1 + MARGE) * MOD + p]


def calque(etape, u, t):
    """Le code (fond vert, cases noires) et ce que l'étape `etape` y montre, `u` secondes après son début."""
    im = Image.new("RGBA", (COTE, COTE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, COTE - 1, COTE - 1], radius=MOD, fill=GREEN)
    tache = etape == 5
    for r in range(N):
        for c in range(N):
            if M[r, c]:
                d.rectangle(case(r, c), fill=BLACK)
    trait = 5

    if etape in (1, 2):
        # les 3 repères s'allument l'un après l'autre
        for i, (r0, c0) in enumerate([(0, 0), (0, N - 7), (N - 7, 0)]):
            if etape == 2 or u >= 0.25 + i * 0.3:
                if etape == 1:
                    d.rectangle(zone(r0, c0, r0 + 7, c0 + 7, pad=0.6), outline=WHITE, width=trait + 4)
                d.rectangle(zone(r0, c0, r0 + 7, c0 + 7), outline=VIOLET if etape == 1 else (70, 40, 130), width=trait + 3)
    if etape == 2 and u >= 0.2:
        d.rectangle(zone(ALIGN - 2, ALIGN - 2, ALIGN + 3, ALIGN + 3, pad=0.6), outline=WHITE, width=trait + 4)
        d.rectangle(zone(ALIGN - 2, ALIGN - 2, ALIGN + 3, ALIGN + 3), outline=VIOLET, width=trait + 3)

    if etape == 3:
        p = adoucir(u / 1.0)
        for i in range(8, N - 8):
            if i - 8 < p * (N - 16):
                for r, c in [(6, i), (i, 6)]:
                    if M[r, c]:
                        d.rectangle(case(r, c), fill=VIOLET)
        g = adoucir((u - 0.9) / 1.4)
        if g > 0:
            couleur = (0, 0, 0, 90)
            voile = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dv = ImageDraw.Draw(voile)
            fin = MARGE * MOD + g * N * MOD
            for k in range(N + 1):
                a = (k + MARGE) * MOD
                dv.line([(a, MARGE * MOD), (a, fin)], fill=couleur, width=2)
                dv.line([(MARGE * MOD, a), (fin, a)], fill=couleur, width=2)
            im = Image.alpha_composite(im, voile)
            d = ImageDraw.Draw(im)

    if etape == 4:
        n = int(adoucir((u - 0.2) / 2.6) * len(ORDRE))
        for r, c in ORDRE[:n]:
            d.rectangle(case(r, c), fill=VIOLET if M[r, c] else (170, 255, 222))
        for r, c in ORDRE[max(0, n - 2):n]:
            d.rectangle(case(r, c), outline=WHITE, width=4)

    if tache:
        r0, c0, r1, c1 = TACHE
        x0, y0, x1, y1 = zone(r0, c0, r1, c1, pad=0)
        if u < 1.2:
            d.rounded_rectangle([x0, y0, x1, y1], radius=MOD * 0.8, fill=(3, 16, 10))
            rnd = random.Random(7)
            for _ in range(14):  # bords déchirés
                cx, cy = rnd.uniform(x0, x1), rnd.choice([y0, y1])
                d.ellipse([cx - 14, cy - 10, cx + 14, cy + 10], fill=(3, 16, 10))
        else:
            v = adoucir((u - 1.2) / 1.0)
            for r in range(r0, r1):
                for c in range(c0, c1):
                    k = r - r0 + c - c0
                    if k <= v * ((r1 - r0) + (c1 - c0)):
                        d.rectangle(case(r, c), fill=VIOLET if M[r, c] else (170, 255, 222))
                    else:
                        d.rectangle(case(r, c), fill=(3, 16, 10))
            d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], outline=VIOLET, width=trait)

    if etape == 6:
        voile = Image.new("RGBA", im.size, (0, 0, 0, int(150 * adoucir(u / 0.5))))
        im = Image.alpha_composite(im, voile)
    return im


def perspective(depuis, vers):
    """Coefficients PIL qui envoient le quadrilatère `vers` (sortie) sur `depuis` (entrée)."""
    a = []
    for (x, y), (u, v) in zip(vers, depuis):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    b = np.array(depuis, dtype=float).reshape(8)
    return np.linalg.solve(np.array(a, dtype=float), b)


def poser(c, im, quad):
    s = c.s
    quad_s = [(x * s, y * s) for x, y in quad]
    source = [(0, 0), (COTE, 0), (COTE, COTE), (0, COTE)]
    coef = perspective(source, quad_s)
    plan = im.transform((c.w * s, c.h * s), Image.PERSPECTIVE, coef, Image.BICUBIC)
    c.img.paste(plan, (0, 0), plan)
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    c.protect(min(xs), min(ys), max(xs), max(ys), pad=10)


def melange(a, b, p):
    return [(ax + (bx - ax) * p, ay + (by - ay) * p) for (ax, ay), (bx, by) in zip(a, b)]


def image(t):
    etape = max([0] + [i + 1 for i, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    ua = u / LENTEUR  # temps de l'animation du code, plus lent que celui du texte
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "comment_ça_marche")
    c.para((c.m, F["titre"]), "Comment ton téléphone lit un\u00a0QR\u00a0code", c.display(F["titre_px"]), fill=WHITE,
           leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)

    if etape < 2:
        quad = BIAIS
    elif etape == 2:
        quad = melange(BIAIS, PLAT, adoucir((ua - 0.5) / 1.3))
    else:
        quad = PLAT
    poser(c, calque(etape, ua, t), quad)

    y = F["legende"]
    if etape == 0:
        c.para((c.m, y + 20), "Ce que fait ton téléphone en un instant, étape\u00a0par\u00a0étape.", c.display(36, 500),
               fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        nom, detail = ETAPES[etape - 1]
        p = u / 0.4
        c.text((c.m, y), f"0{etape}", c.display(48), VIOLET)
        c.text((c.m + 96, y + 4), brouiller(nom, p, i), c.display(F["nom_px"]), WHITE)
        c.para((c.m + 96, y + 20 + F["nom_px"] * 1.1), brouiller(detail, (u - 0.1) / 0.5, i + 1), c.mono(F["texte_px"]), width=W - 2 * c.m - 96, fill=TEXT)
        if etape == 4:
            n = int(adoucir((ua - 0.2) / 2.6) * len(ORDRE))
            bits = "".join("1" if M[r, cc] else "0" for r, cc in ORDRE[max(0, n - 32):n])
            bits = " ".join(bits[k:k + 8] for k in range(0, len(bits), 8))
            c.text((W / 2, F["info"]), bits, c.mono(F["info_px"]), MUTED, anchor="mm")
        if etape == 5 and ua >= 2.3:
            c.check(W / 2 - 110, F["info"] - 12, 20)
            c.text((W / 2 - 80, F["info"]), "toujours lisible", c.mono(F["info_px"], 500), GREEN, anchor="lm")
        if etape == 6:
            c.box(CX - 250, CY - 50, CX + 250, CY + 50, outline=GREEN, fill=(3, 16, 10))
            c.glitch((CX, CY), "simeon013.github.io", c.display(44), fill=GREEN, anchor="mm")

    # glitch fort de 0,15 s aux changements d'étape
    for d0 in DEBUTS:
        if 0 <= t - d0 < 0.15:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="enregistre pour plus tard")
    return c.render()


def bande_son(sortie):
    """Musique douce en fond + effets calés sur l'image (mêmes temps que image())."""
    import son
    effets = []
    for k, d in enumerate(DEBUTS, 1):
        effets.append((d, son.glitch(graine=k)))  # transition
        effets += [(d + 0.06 + j * 0.045, son.tic(graine=k * 100 + j)) for j in range(12)]  # le texte s'écrit
        if k == 1:  # les 3 repères s'allument
            effets += [(d + (0.25 + i * 0.3) * LENTEUR, son.blip(n)) for i, n in enumerate((79, 83, 86))]
        elif k == 2:  # le petit carré
            effets.append((d + 0.2 * LENTEUR, son.blip(88)))
        elif k == 3:  # la grille
            effets.append((d + 0.9 * LENTEUR, son.blip(76, 0.15)))
        elif k == 4:  # lecture case par case : cliquetis très discret
            effets += [(d + (0.2 + j * 0.13) * LENTEUR, son.tic(graine=900 + j) * 0.6) for j in range(20)]
        elif k == 5:  # la tache, puis la réparation qui monte, puis « toujours lisible »
            effets += [(d + (1.2 + j * 0.25) * LENTEUR, son.blip(n, 0.08)) for j, n in enumerate((72, 76, 79, 84))]
            effets.append((d + 2.3 * LENTEUR, son.blip(91, 0.12)))
        elif k == 6:  # l'adresse apparaît
            effets.append((d + 0.3, son.reussite()))
    piste = son.mixer(DUREE, son.musique(DUREE), effets)
    son.ecrire_wav(sortie, piste)
    return sortie


def verifier_tache():
    """Le code taché doit rester lisible : sinon on ne montre pas cette étape."""
    import cv2
    im = calque(5, 0.5, 0).convert("RGB")
    fond = Image.new("RGB", (COTE + 200, COTE + 200), (255, 255, 255))
    fond.paste(im, (100, 100))
    gris = np.array(fond.convert("L"))
    texte, _, _ = cv2.QRCodeDetector().detectAndDecode(gris)
    assert texte == URL, f"le code taché ne se lit plus ({texte!r}) : réduire la tache"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    verifier_tache()
    if sys.argv[1:] == ["son"]:  # refaire seulement le son des vidéos existantes
        import son
        wav = bande_son(OUT / "bande-son.wav")
        for nom in FORMATS:
            son.ajouter_son(OUT / f"qr-lecture-{nom}.mp4", wav)
        wav.unlink()
        print("son ajouté aux deux vidéos")
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if sys.argv[1:] == ["apercu"]:
            for k, t in enumerate([0] + [d + 2.4 for d in DEBUTS]):
                image(t).save(OUT / f"apercu-{nom}-{k}.png")
        else:
            video(image, DUREE, OUT / f"qr-lecture-{nom}.mp4")
            print(f"{(OUT / f'qr-lecture-{nom}.mp4').relative_to(ROOT)} ({DUREE} s)")
    if sys.argv[1:] != ["apercu"]:
        import son
        wav = bande_son(OUT / "bande-son.wav")
        for nom in FORMATS:
            son.ajouter_son(OUT / f"qr-lecture-{nom}.mp4", wav)
        wav.unlink()
