"""Humour du samedi 9/1/2027 : la coupure de courant juste avant d'enregistrer.

    python modeles/humour_coupure_99.py          # vidéo 9:16 + son
    python modeles/humour_coupure_99.py apercu   # une image par étape

Reel court (environ 18 s), sans voix : musique et sons. Style « écran qui s'éteint » (nouveau) :
un document de travail, la barre « Enregistrement… » qui avance jusqu'à 99 %, puis noir et silence ;
le PC redémarre et propose « la version d'hier, 18 h 02 ». Fausse interface dans la DA, aucun logo.
Pas de personnage (règle de l'humour) ; on parle de coupure, sans accuser personne (docs/ton.md).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-09-humour-coupure-99"
NOM = "coupure-99-9x16"
W, H = 1080, 1920
AMBRE = (242, 184, 75)
FENETRE = (84, 420, W - 84, 1440)

DEBUT_SAUVE = 2.4     # la barre d'enregistrement apparaît
NOIR = 7.2            # coupure (à 99 %)
REVEIL = 9.6          # le PC redémarre
DIALOGUE = 11.4       # la fenêtre de récupération
FIN = 15.2            # la phrase de fin
DUREE = 18.5


def pourcentage(t):
    if t < DEBUT_SAUVE:
        return None
    p = adoucir(min(1, (t - DEBUT_SAUVE) / 3.6)) * 97
    if t > DEBUT_SAUVE + 3.8:
        p = 98 if t < DEBUT_SAUVE + 4.3 else 99
    return int(p)


def document(c, t):
    x0, y0, x1, y1 = FENETRE
    c.d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=SURFACE, outline=LINE, width=3)
    c.d.rectangle([x0, y0, x1, y0 + 64], fill=(18, 30, 24))
    for i, col in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
        c.d.ellipse([x0 + 24 + i * 30, y0 + 24, x0 + 40 + i * 30, y0 + 40], fill=col)
    c.text((x0 + 140, y0 + 32), "Proposition_client_v7_FINAL.docx", c.mono(24, 500), WHITE, anchor="lm")
    c.text((x1 - 24, y0 + 32), "• non enregistré", c.mono(20), AMBRE, anchor="rm")
    # des lignes de texte : 3 h de travail
    y = y0 + 110
    c.text((x0 + 40, y), "Proposition commerciale", c.display(40), WHITE)
    y += 80
    for k in range(14):
        larg = (x1 - x0 - 80) * (0.95 if k % 4 else 0.6)
        c.d.rounded_rectangle([x0 + 40, y, x0 + 40 + larg, y + 14], radius=7, fill=(40, 70, 58))
        y += 36
        if k % 5 == 4:
            y += 24
    c.text((x0 + 40, y1 - 50), "3 h de travail · 2 847 mots", c.mono(22), MUTED)


def barre(c, p):
    x0, y0, x1, y1 = 160, 1180, W - 160, 1320
    c.d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(6, 22, 15), outline=GREEN, width=3)
    c.text((x0 + 30, y0 + 40), "Enregistrement…", c.mono(30, 500), WHITE, anchor="lm")
    c.text((x1 - 30, y0 + 40), f"{p} %", c.display(40), AMBRE if p >= 97 else GREEN, anchor="rm")
    c.d.rounded_rectangle([x0 + 30, y0 + 84, x1 - 30, y0 + 108], radius=12, fill=(20, 40, 32))
    c.d.rounded_rectangle([x0 + 30, y0 + 84, x0 + 30 + (x1 - x0 - 60) * p / 100, y0 + 108], radius=12, fill=GREEN)


def dialogue(c, q):
    x0, y0, x1, y1 = 120, 760, W - 120, 1260
    c.d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=SURFACE, outline=AMBRE, width=3)
    c.text((x0 + 44, y0 + 60), "Récupération de document", c.display(42), WHITE)
    c.para((x0 + 44, y0 + 140), "Une version de « Proposition_client_v7_FINAL » a été retrouvée.",
           c.mono(28), fill=TEXT, width=x1 - x0 - 88)
    c.text((x0 + 44, y0 + 270), "Dernier enregistrement :", c.mono(26), MUTED)
    c.text((x0 + 44, y0 + 314), "hier, 18:02", c.display(52), RED)
    for i, (lab, coul) in enumerate((("Récupérer", GREEN), ("Ignorer", MUTED))):
        bx = x0 + 44 + i * 300
        c.d.rounded_rectangle([bx, y1 - 100, bx + 260, y1 - 40], radius=30, outline=coul, width=3)
        c.text((bx + 130, y1 - 70), lab, c.mono(26, 500), coul, anchor="mm")


def image(t):
    c = Canvas(W, H, s=1)
    if NOIR <= t < REVEIL:
        c.d.rectangle([0, 0, W, H], fill=(0, 0, 0))
        return c.img
    c.text((c.m, 150), "</SD>", c.mono(26), GREEN)
    c.text((c.w - c.m, 150), "VIE DE DEV", c.mono(24), MUTED, anchor="ra")
    if t < NOIR:
        document(c, t)
        p = pourcentage(t)
        if p is not None:
            barre(c, p)
        c.text((c.m, 300), "vendredi, 21:47", c.mono(30), MUTED)
    elif t < DIALOGUE:
        q = min(1, (t - REVEIL) / 0.6)
        c.text((W / 2, H / 2 - 40), "Redémarrage…", c.display(56), tuple(int(v * q) for v in WHITE), anchor="mm")
        c.text((W / 2, H / 2 + 40), "le courant est revenu", c.mono(28), tuple(int(v * q) for v in MUTED), anchor="mm")
    else:
        c.text((c.m, 300), "vendredi, 21:51", c.mono(30), MUTED)
        dialogue(c, 1)
        if t >= FIN:
            c.para((c.m, 1380), "Depuis, j'appuie sur Ctrl + S toutes les 30 secondes.", c.mono(36, 500), fill=AMBRE, width=W - 2 * c.m)
    c.text((c.m, H - 160), "simeon013.github.io", c.mono(26), GREEN)
    c.d.rectangle([0, 0, int(W * t / DUREE), 8], fill=GREEN)
    return c.img


def sonoriser():
    import son
    effets = [(DEBUT_SAUVE + 0.1 * i, son.tic(graine=i)) for i in range(0, 40, 4)]
    effets += [(NOIR, son.glitch(0.25, graine=5)), (REVEIL + 0.2, son.souffle(0.8, graine=2, monte=True)),
               (DIALOGUE, son.ping(80, 0.5)), (FIN, son.blip(64, 0.2))]
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="reseau"), effets)
    a, b = int((NOIR + 0.15) * son.TAUX), int((REVEIL + 0.1) * son.TAUX)
    piste[a:b] = 0  # le silence de la coupure
    wav = OUT / f"{NOM}.wav"
    son.ecrire_wav(wav, piste)
    son.ajouter_son(OUT / f"{NOM}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["apercu"]:
        instants = [0.5, 4.0, 6.8, 8.0, 10.5, 16.0]
        vues = [image(t).resize((360, 640)) for t in instants]
        planche = Image.new("RGB", (360 * 3, 640 * 2))
        for i, v in enumerate(vues):
            planche.paste(v, ((i % 3) * 360, (i // 3) * 640))
        planche.save(OUT / "apercu.png")
        print(OUT / "apercu.png")
    else:
        video(image, DUREE, OUT / f"{NOM}.mp4")
        sonoriser()
        print(f"{NOM}.mp4 dans {OUT.relative_to(ROOT)}")
