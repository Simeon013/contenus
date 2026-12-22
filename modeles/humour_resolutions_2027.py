"""Humour du samedi 2/1/2027 : « cette année, je relis tout ce que l'IA écrit ».

    python modeles/humour_resolutions_2027.py apercu   # une planche
    python modeles/humour_resolutions_2027.py          # vidéo 9:16 + son

2e version (Siméon, 22/12 : « la vidéo est bizarre, on dirait une vidéo IA standard »). Plus de liste à cocher :
une seule scène, dans une fenêtre d'éditeur. Je demande de passer un bouton en vert ; l'agent modifie
63 fichiers ; je relis… trois lignes ; je clique « Tout accepter ». Et le bouton est toujours bleu.
Pas de personnage. Chaque étape dure DUREES[i] : la voix, une fois validée, donnera ces durées (outils/voix.py).
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-02-humour-resolutions-2027"
NOM = "resolutions-2027-9x16"
W, H = 1080, 1920
AMBRE, BLEU, NOIR = (242, 184, 75), (47, 111, 237), (4, 10, 8)

VOIX = [
    "Deux janvier. Ma résolution de l'année : relire tout ce que l'IA écrit pour moi.",
    "Je lui demande juste… de passer un bouton en vert.",
    "Elle revient, toute fière. Soixante-trois fichiers modifiés. Quatre mille huit cent douze lignes.",
    "Bon. Une résolution, c'est une résolution. On relit. Ligne un… ligne deux… ligne trois…",
    "…Tout accepter.",
    "Durée de ma résolution : une minute cinquante-deux. Et le bouton… est toujours bleu.",
]
TITRES = ["Ma résolution 2027 : relire tout ce que l'IA écrit.", "Je lui demande juste de passer un bouton en vert.",
          "63 fichiers. 4 812 lignes.", "Une résolution, c'est une résolution. On relit.", "…",
          "Résolution tenue : 1 min 52 s."]
DUREES = [4.6, 4.4, 5.2, 6.8, 2.4, 6.2]
DEBUTS = [sum(DUREES[:i]) for i in range(len(DUREES))]
DUREE = sum(DUREES)
X0, Y0, X1, Y1 = 60, 560, W - 60, 1600           # la fenêtre
RELIRE, ACCEPTER = (290, 1490), (735, 1490)      # les deux boutons

rnd = random.Random(4)
NOMS = ["theme", "bouton", "panier", "session", "client", "facture", "menu", "carte", "compte", "stock"]
CODE = ["import { theme } from './theme'", "export const bouton = creerBouton({", "  couleur: theme.primaire,"]
for i in range(150):
    a, b = rnd.choice(NOMS), rnd.choice(NOMS)
    CODE.append(rnd.choice([f"const {a}{b.title()} = await lire('{b}')", f"  if (!{a}) return {b}Defaut", f"export function {a}Vers{b.title()}() {{",
                            f"  {a}.{b} = {{ ...{a}.{b} }}", "}", f"  await enregistrer({a}, '{b}')", f"// {a} : voir {b}", f"import {{ {a} }} from './{b}'"]))


def nb(s):
    return s.replace(" :", "\u00a0:").replace("4 812", "4\u00a0812").replace("1 min 52 s", "1\u00a0min\u00a052\u00a0s")


def bouton(c, cx, cy, w, texte, fond, encre=WHITE, enfonce=0.0, h=92):
    k = 1 - 0.06 * enfonce
    c.d.rounded_rectangle([cx - w / 2 * k, cy - h / 2 * k, cx + w / 2 * k, cy + h / 2 * k], radius=16, fill=fond)
    c.text((cx, cy), texte, c.mono(34, 500), encre, anchor="mm")


def curseur(c, x, y):
    pts = [(0, 0), (0, 58), (14, 45), (24, 68), (35, 63), (25, 41), (44, 41)]
    c.d.polygon([(x + a * 1.25, y + b * 1.25) for a, b in pts], fill=WHITE, outline=NOIR, width=4)


def entre(t, a, b):
    return adoucir((t - a) / (b - a)) if t > a else 0.0


def fenetre(c, nom, heure):
    c.d.rounded_rectangle([X0, Y0, X1, Y1], radius=26, fill=(9, 19, 15), outline=(52, 84, 70), width=3)
    c.d.rounded_rectangle([X0, Y0, X1, Y0 + 80], radius=26, fill=(18, 34, 28))
    c.d.rectangle([X0 + 2, Y0 + 50, X1 - 2, Y0 + 80], fill=(18, 34, 28))
    for i, col in enumerate(((236, 95, 86), (244, 190, 80), (97, 197, 84))):
        c.d.ellipse([X0 + 32 + i * 40, Y0 + 28, X0 + 56 + i * 40, Y0 + 52], fill=col)
    c.text((W / 2, Y0 + 40), nom, c.mono(26), MUTED, anchor="mm")
    c.text((X1 - 30, Y0 + 40), heure, c.mono(28, 500), AMBRE, anchor="rm")


def bulle(c, y, h, moi, q=1.0):
    x0, x1 = (X0 + 180, X1 - 30) if moi else (X0 + 30, X1 - 110)
    y += (1 - q) * 30
    c.d.rounded_rectangle([x0, y, x1, y + h], radius=22, fill=(20, 62, 46) if moi else (20, 34, 30))
    return x0 + 30, y + 26


def image(t):
    c = Canvas(W, H, s=1)
    e = max(i for i, d in enumerate(DEBUTS) if t >= d - 1e-6)
    u = t - DEBUTS[e]
    c.text((60, 150), "</SD>", c.mono(26), GREEN)
    c.text((W - 60, 150), "VIE DE DEV", c.mono(24), MUTED, anchor="ra")
    if e < 5:
        c.para((60, 270), nb(TITRES[e]), c.display(70), fill=WHITE, leading=1.15, width=W - 120)

    if e == 0:
        fenetre(c, "résolutions-2027.md", "9:00")
        c.text((X0 + 50, Y0 + 150), "# Résolution 2027", c.mono(42, 500), GREEN)
        msg = "Relire TOUT ce que l'IA écrit pour moi."
        n = len(msg) if u < 0.05 else int(len(msg) * min(1, (u - 0.05) / 2.2))     # 1re image complète : miniature
        c.para((X0 + 50, Y0 + 270), msg[:n], c.display(84), fill=WHITE, leading=1.2, width=X1 - X0 - 100)
        if u > 2.8:
            q = entre(u, 2.8, 3.2)
            c.text((X0 + 50, Y0 + 720), "Signé : moi.", c.mono(42, 500), tuple(int(v * q) for v in AMBRE))
            c.text((X0 + 50, Y0 + 790), "Cette fois, c'est la bonne.", c.mono(36), tuple(int(v * q) for v in MUTED))
    elif e in (1, 2):
        fenetre(c, "agent", "9:01" if e == 1 else "9:02")
        msg = "Passe ce bouton en vert, stp."
        n = len(msg) if e == 2 else int(len(msg) * min(1, u / 1.5))
        x, y = bulle(c, Y0 + 120, 250, True)
        c.text((x, y), msg[:n] + ("▌" if n < len(msg) else ""), c.mono(36, 500), WHITE)
        bouton(c, x + 175, y + 130, 330, "Acheter", BLEU)
        if e == 1 and u > 2.0:
            x, y = bulle(c, Y0 + 410, 100, False, entre(u, 2.0, 2.3))
            c.text((x, y + 24), "l'agent réfléchit" + "." * (1 + int(u * 3) % 3), c.mono(34), MUTED, anchor="lm")
        if e == 2:
            x, y = bulle(c, Y0 + 410, 350, False, entre(u, 0, 0.3))
            c.text((x, y), "C'est fait !", c.mono(38, 500), GREEN)
            q = entre(u, 0.4, 2.6)
            c.text((x, y + 74), f"{int(63 * q)} fichiers modifiés", c.display(58), WHITE)
            c.text((x, y + 176), f"+{int(4812 * q):,}".replace(",", "\u00a0"), c.display(88), GREEN)
            c.text((x + 330, y + 196), f"-{int(37 * q)}", c.display(66), RED)
            if u > 2.7:
                clic = 1.0 if 4.55 < u < 4.8 else 0.0
                bouton(c, *RELIRE, 330, "Relire", (34, 60, 50), enfonce=clic)
                bouton(c, *ACCEPTER, 400, "Tout accepter", GREEN, NOIR)
                p = entre(u, 3.2, 4.4)
                curseur(c, 900 + (RELIRE[0] - 900) * p, 1780 + (RELIRE[1] + 6 - 1780) * p)
    elif e in (3, 4):
        # la relecture : trois lignes lentement, puis tout défile
        v = u if e == 3 else DUREES[3] + u
        ligne = 0 if v < 2.4 else 1 if v < 3.4 else 2
        defile = max(0.0, min(v, 6.4) - 4.4)
        saut = 95 * (defile / 2.0) ** 2 if defile else 0.0
        fenetre(c, "relecture", "9:02" if v < 4.4 else "9:03" if v < 5.8 else "9:04")
        haut, pas = Y0 + 190, 58
        c.text((X0 + 40, Y0 + 130), f"ligne {ligne + 1 + int(saut)} sur 4\u00a0812", c.mono(36, 500), AMBRE, anchor="lm")
        c.d.rectangle([X0 + 40, Y0 + 164, X1 - 40, Y0 + 170], fill=(34, 54, 46))
        c.d.rectangle([X0 + 40, Y0 + 164, X0 + 40 + max(4, (X1 - X0 - 80) * (ligne + 1 + saut) / 4812), Y0 + 170], fill=AMBRE)
        for i in range(12):
            k = int(saut) + i
            y = haut + (i - (saut % 1)) * pas
            if y < haut - 6 or y > 1400 or k >= len(CODE):
                continue
            lu = k == ligne and saut == 0
            c.d.rectangle([X0 + 3, y, X1 - 3, y + pas - 2], fill=(24, 84, 60) if lu else (10, 36, 27))
            c.text((X0 + 34, y + pas / 2), f"+ {k + 1}", c.mono(26), GREEN, anchor="lm")
            c.text((X0 + 150, y + pas / 2), CODE[k][:44], c.mono(28), WHITE if lu else (150, 178, 164), anchor="lm")
        c.d.rectangle([X0 + 3, 1412, X1 - 3, Y1 - 26], fill=(14, 28, 23))
        clic = 1.0 if e == 4 and 0.95 < u < 1.2 else 0.0
        fait = e == 4 and u >= 1.2
        bouton(c, *RELIRE, 330, "Relire", (34, 60, 50))
        bouton(c, *ACCEPTER, 400, "Accepté" if fait else "Tout accepter", GREEN, NOIR, enfonce=clic)
        # le curseur : posé sur le code, puis il glisse vers « Tout accepter », hésite, clique
        ax, ay, bx, by = 820, 1090, ACCEPTER[0] + 40, ACCEPTER[1] + 4
        p = 0.72 * entre(v, 5.0, 6.6) + 0.28 * entre(v, DUREES[3] + 0.35, DUREES[3] + 0.85)
        curseur(c, ax + (bx - ax) * p + 5 * math.sin(v * 3), ay + (by - ay) * p)
        if fait:
            q = entre(u, 1.2, 1.4)
            c.d.rounded_rectangle([X0 + 90, 960, X1 - 90, 1190], radius=24, fill=(10, 60, 42), outline=GREEN, width=4)
            c.text((W / 2, 1035), "4\u00a0812 lignes acceptées", c.display(56), WHITE, anchor="mm")
            c.text((W / 2, 1120), "3 lignes relues", c.mono(38, 500), AMBRE, anchor="mm")
    else:
        c.text((60, 300), "Résolution tenue :", c.display(64), MUTED)
        c.text((60, 380), "1\u00a0min\u00a052\u00a0s", c.display(150), AMBRE)
        c.d.rectangle([60, 590, W - 60, 606], fill=(30, 48, 41))
        c.d.rectangle([60, 590, 64, 606], fill=AMBRE)
        c.text((60, 630), "2 janvier", c.mono(28), AMBRE)
        c.text((W - 60, 630), "31 décembre", c.mono(28), FAINT, anchor="ra")
        if u > 2.4:
            q = entre(u, 2.4, 2.8)
            y = 830 + (1 - q) * 40
            c.text((60, y), "Et le bouton ?", c.display(76), WHITE)
            c.d.rounded_rectangle([60, y + 130, W - 60, y + 560], radius=26, fill=(236, 240, 238))
            bouton(c, W / 2, y + 345, 560, "Acheter", BLEU, h=160)
        if u > 3.7:
            c.text((60, 1450), "Toujours bleu.", c.display(96), (108, 158, 255))
    c.text((60, H - 170), "simeon013.github.io", c.mono(26), GREEN)
    return c.img


def sonoriser():
    import son
    d = DEBUTS
    effets = [(0.1 + i * 0.13, son.touche(i)) for i in range(17)] + [(d[1] + i * 0.12, son.touche(40 + i)) for i in range(12)]
    effets += [(d[2], son.reussite()), (d[2] + 4.55, son.tic(1)), (d[3] + 2.4, son.tic(2)), (d[3] + 3.4, son.tic(3)),
               (d[3] + 4.4, son.souffle(1.6)), (d[4] + 0.95, son.tic(5)), (d[4] + 1.2, son.reussite()),
               (d[5], son.blip(60, 0.2)), (d[5] + 2.4, son.blip(67, 0.14)), (d[5] + 3.7, son.blip(52, 0.4))]
    wav = OUT / f"{NOM}.wav"
    son.ecrire_wav(wav, son.mixer(DUREE, son.musique(DUREE, ambiance="studio"), effets))
    son.ajouter_son(OUT / f"{NOM}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["apercu"]:
        instants = [0, 3.8, 7.4, 12.0, 13.9, 16.5, 19.5, 22.8, 25.0, 29.0]
        planche = Image.new("RGB", (432 * 5, 768 * 2))
        for i, t in enumerate(instants):
            planche.paste(image(t).resize((432, 768)), ((i % 5) * 432, (i // 5) * 768))
        planche.save(sys.argv[2])
    else:
        video(image, DUREE, OUT / f"{NOM}.mp4")
        sonoriser()
        print(f"{NOM}.mp4 ({DUREE:.1f} s)")
