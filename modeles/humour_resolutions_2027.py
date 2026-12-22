"""Humour du samedi 2/1/2027 : mes résolutions de dev pour 2027… au 2 janvier.

    python modeles/humour_resolutions_2027.py          # vidéo 9:16 + son
    python modeles/humour_resolutions_2027.py apercu   # une image par étape

Reel court (environ 19 s), sans voix : contrebasse et un bruitage par idée. Style « liste qui se décoche » (nouveau) :
cinq résolutions cochées, fièrement ; le 2 janvier, elles se décochent une à une, avec l'heure.
Seule reste cochée la plus paresseuse : laisser l'agent IA coder pendant que je dors.
Siméon, 13/12 : « j'aime bien l'idée, mais sois plus actuel avec la manière actuelle de faire du dev » :
les résolutions parlent de l'IA et des agents (relire, ne pas tout accepter, tester avant).
Pas de personnage (règle de l'humour).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from animation import adoucir, video  # noqa: E402
from conseil_site_telephone import case_a_cocher  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-02-humour-resolutions-2027"
NOM = "resolutions-2027-9x16"
W, H = 1080, 1920
AMBRE = (242, 184, 75)

RESOLUTIONS = [
    "Relire chaque ligne que l'IA écrit pour moi",
    "Ne plus cliquer « Tout accepter » sans lire",
    "Écrire les tests avant de lancer l'agent",
    "Ne jamais pousser en prod un vendredi soir",
    "Laisser l'agent coder pendant que je dors",
]
GARDEE = 4                       # la seule qui tient
ENTREE = 0.0                     # la liste est là dès la première image (miniature)
BASCULE = 3.6                    # « 2 janvier »
DECOCHE = [(5.0, "9 h 02"), (7.2, "9 h 47"), (9.4, "11 h 15"), (11.6, "16 h 30")]
FIN = 14.8                       # la phrase de fin
DUREE = 19.0


def etat(i, t):
    """1 = cochée, 0 = décochée, avec un petit fondu ; renvoie aussi l'heure affichée."""
    if i == GARDEE or i >= len(DECOCHE):
        return 1.0, None
    t0, heure = DECOCHE[i]
    if t < t0:
        return 1.0, None
    return 1 - adoucir((t - t0) / 0.25), heure


def image(t):
    c = Canvas(W, H, s=1)
    c.text((c.m, 150), "</SD>", c.mono(26), GREEN)
    c.text((c.w - c.m, 150), "VIE DE DEV", c.mono(24), MUTED, anchor="ra")
    # titre et date
    c.tag((c.m, 330), "résolutions_2027", size=44)
    if t < BASCULE:
        date, couleur = "31 décembre, 23 h 58", MUTED
    else:
        date, couleur = "2 janvier", AMBRE
    c.text((c.m, 410), date, c.display(64), couleur)
    c.d.line([c.m, 510, W - c.m, 510], fill=LINE, width=2)
    # la liste
    y = 580
    for i, texte in enumerate(RESOLUTIONS):
        q, heure = etat(i, t)
        h = 150
        c.box(c.m, y, W - c.m, y + h, fill=SURFACE)
        case_a_cocher(c, c.m + 30, y + 46, taille=58, cochee=q > 0.5, couleur=GREEN if q > 0.5 else MUTED)
        lignes = c.wrap(texte, c.mono(34, 500), W - 2 * c.m - 150)
        for k, ligne in enumerate(lignes):
            c.text((c.m + 120, y + 36 + k * 46), ligne, c.mono(34, 500), WHITE if q > 0.5 else FAINT)
        if heure and q < 0.5:
            # barré, et l'heure de l'abandon
            largeur = c.length(lignes[0], c.mono(34, 500))
            c.strike(c.m + 120, c.m + 120 + largeur, y + 58)
            c.text((W - c.m - 24, y + h - 24), f"abandonnée à {heure}", c.mono(24), RED, anchor="rb")
        if i == GARDEE and t >= FIN - 1.0:
            c.d.rounded_rectangle([c.m - 4, y - 4, W - c.m + 4, y + h + 4], radius=6, outline=AMBRE, width=4)
        y += h + 24
    # le score et la chute
    tenues = sum(1 for i in range(len(RESOLUTIONS)) if etat(i, t)[0] > 0.5)
    c.text((c.m, 1440), f"tenues : {tenues}/5", c.display(56), GREEN if tenues > 2 else AMBRE if tenues > 1 else RED)
    if t >= FIN:
        c.para((c.m, 1540), "La seule qui tient : celle où je ne fais rien.", c.mono(38, 500), fill=AMBRE, width=W - 2 * c.m)
    c.text((c.m, H - 160), "simeon013.github.io", c.mono(26), GREEN)
    c.d.rectangle([0, 0, int(W * t / DUREE), 8], fill=GREEN)
    return c.img


def sonoriser():
    import son
    # un bruit différent par résolution (Siméon, 22/12 : « des effets sonores qui faisaient pareil, toujours la même chose »)
    effets = [(0.35 + 0.42 * i, son.rature(i, 0.16)) for i in range(5)]                     # on coche, au feutre
    effets += [(BASCULE, son.vibre(0.45))]                                                  # le réveil du 2 janvier
    (relire, _), (accepter, _), (tests, _), (vendredi, _) = DECOCHE
    effets += [(relire, son.papier(1))]                                                     # la feuille froissée
    effets += [(accepter + 0.16 * i, son.clic_souris(i)) for i in range(5)]                 # « Tout accepter », cinq fois
    effets += [(tests, son.buzzer())]                                                       # les tests échouent
    effets += [(vendredi, son.fusee())]                                                     # la mise en prod qui retombe
    effets += [(FIN - 0.9, son.ronflement()), (FIN + 1.7, son.ronflement())]                # l'agent code, moi je dors
    musique = son.musique(DUREE, ambiance="contrebasse")
    i0, i1 = int((FIN - 1.1) * son.TAUX), int((FIN - 0.6) * son.TAUX)
    musique[i0:i1] *= np.linspace(1, 0.25, i1 - i0)                                         # la musique s'endort aussi
    musique[i1:] *= 0.25
    piste = son.mixer(DUREE, musique, effets)
    wav = OUT / f"{NOM}.wav"
    son.ecrire_wav(wav, piste)
    son.ajouter_son(OUT / f"{NOM}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["apercu"]:
        instants = [0, 4.2, 8.0, 12.5, 15.5, 18.5]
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
