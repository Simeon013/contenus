"""La vidéo de lancement du jeu de l'Avent (LinkedIn, mardi 1er décembre) : les images clés.

    python modeles/avent_lancement.py          # images clés cle-0N.png
    python modeles/avent_lancement.py video    # la vidéo video.mp4 (environ 21 s, 4:5, musique du jeu, sans voix)

Six plans, chacun avec le téléphone de référence et une phrase courte. Les captures viennent du vrai jeu, sur la
grille de démonstration (une ancienne grille retirée, qui n'existe ni dans le jeu ni dans l'entraînement) :
aucune grille du jeu n'est montrée.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from avent_coulisses import OR, capture_dans_telephone  # noqa: E402
from content_kit import GREEN, MUTED, ROOT, WHITE, Canvas  # noqa: E402

DOSSIER = ROOT / "calendrier" / "2026-12-01-avent-lancement-linkedin"
PLANS = [
    ("01-accueil.jpg", "Le jeu de l'Avent est en ligne", "Un petit jeu que j'ai construit pour décembre."),
    ("02-calendrier.jpg", "Une grille par jour", "Du 1er au 24 décembre, chaque nuit à minuit."),
    ("04-milieu.jpg", "Relie l'éclair à l'étoile", "D'un seul fil, en passant par toutes les cases."),
    ("05-guirlande.jpg", "Toute la guirlande s'allume", "Boule rouge : le fil tourne. Dorée : tout droit."),
    ("06-victoire.jpg", "Un classement chaque jour", "Un seul essai compte. Le plus rapide gagne."),
]


def plan(k, capture, titre, sous_titre, sortie=None):
    c = Canvas(1080, 1350)
    c.header(70, "LE JEU DE L'AVENT", page=f"{k}/6")
    c.para((c.m, 150), titre, c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=c.w - 2 * c.m)
    c.text((c.m, 290), sous_titre, c.mono(27), MUTED)
    capture_dans_telephone(c, 540, 820, 860, DOSSIER / capture)
    c.footer(1290, left="simeon013.github.io/avent", right="du 1er au 24 décembre")
    c.save(sortie or DOSSIER / f"cle-{k:02d}.png")


def fin():
    c = Canvas(1080, 1350)
    c.header(70, "LE JEU DE L'AVENT", page="6/6")
    c.para((c.m, 380), "La première grille est ouverte", c.display(72), fill=WHITE, leading=1.05, glitch=True, slice=0, width=c.w - 2 * c.m)
    c.text((c.m, 640), "Joue sur ton téléphone, sans compte :", c.mono(30), MUTED)
    c.text((c.m, 700), "simeon013.github.io/avent", c.display(54, 700), OR)
    c.text((c.m, 820), "Une nouvelle grille chaque matin, jusqu'au 24.", c.mono(30), GREEN)
    c.footer(1290, left="Siméon Daouda", right="développeur web et mobile · Cotonou")
    c.save(DOSSIER / "cle-06.png")


# ---------- la vidéo ----------
# (début, fin, images) : chaque plan est une suite d'images ; le tracé et la guirlande viennent du vrai jeu filmé
# (dossier trace/ : t000…t048 après chaque case, g000…g011 pendant l'animation de victoire, horloge du jeu
# ralentie pour la filmer, puis victoire.png : l'écran de victoire de la même partie).
def video():
    import tempfile
    from PIL import Image
    import numpy as np
    from animation import FPS
    from animation import video as encoder
    import son

    tmp = Path(tempfile.mkdtemp())
    cache = {}

    def rendu(cle, fabrique):
        if cle not in cache:
            chemin = tmp / f"{len(cache):03d}.png"
            fabrique(chemin)
            cache[cle] = Image.open(chemin).convert("RGB").resize((1080, 1350), Image.LANCZOS)
        return cache[cle]

    trace = sorted((DOSSIER / "trace").glob("t*.jpg"))
    guirlande = sorted((DOSSIER / "trace").glob("g*.jpg"))
    T = [("p1", 0.0, 3.2), ("p2", 3.2, 6.2), ("p3", 6.2, 11.4), ("p4", 11.4, 14.2), ("p5", 14.2, 17.4), ("p6", 17.4, 21.5)]
    DUREE, FONDU = T[-1][2], 0.25

    def image_plan(nom, u):
        """u : 0 → 1 dans le plan."""
        if nom == "p1":
            return rendu("p1", lambda c: plan(1, "01-accueil.jpg", *PLANS[0][1:], sortie=c))
        if nom == "p2":
            return rendu("p2", lambda c: plan(2, "02-calendrier.jpg", *PLANS[1][1:], sortie=c))
        if nom == "p3":
            i = min(len(trace) - 1, int(u * 1.08 * len(trace)))
            f = trace[i]
            return rendu(("p3", i), lambda c: plan(3, f"trace/{f.name}", *PLANS[2][1:], sortie=c))
        if nom == "p4":
            i = min(len(guirlande) - 1, int(u * 1.3 * len(guirlande)))
            f = guirlande[i]
            return rendu(("p4", i), lambda c: plan(4, f"trace/{f.name}", *PLANS[3][1:], sortie=c))
        if nom == "p5":
            return rendu("p5", lambda c: plan(5, "trace/victoire.jpg", *PLANS[4][1:], sortie=c))
        return rendu("p6", lambda c: fin_vers(c))

    def fin_vers(chemin):
        fin()
        Image.open(DOSSIER / "cle-06.png").save(chemin)

    def image(t):
        for k, (nom, a, b) in enumerate(T):
            if a <= t < b or k == len(T) - 1:
                courant = image_plan(nom, (t - a) / (b - a))
                if k > 0 and t - a < FONDU:              # fondu enchaîné avec le plan précédent
                    nom0, a0, b0 = T[k - 1]
                    avant = image_plan(nom0, 1.0)
                    return Image.blend(avant, courant, (t - a) / FONDU)
                return courant
        return image_plan("p6", 1.0)

    sortie = DOSSIER / "video.mp4"
    encoder(image, DUREE, sortie, fps=FPS)
    # le son : la musique du jeu, un petit son à chaque case tracée, et la victoire
    # ambiance « boîte à musique », propre au jeu : une clochette de verre par case allumée, de plus en plus
    # aiguë à mesure que la guirlande avance ; une pluie d'étincelles à la victoire ; un grelot sur l'appel final
    gamme = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96]
    effets = [(6.2 + 5.2 * i / (len(trace) * 1.08), son.clochette(gamme[min(len(gamme) - 1, i * len(gamme) // len(trace))], 0.35) * 0.2)
              for i in range(0, len(trace), 2)]
    effets += [(11.4, son.etincelles() * 0.4), (17.4, son.grelot(99, 0.5) * 0.35), (17.45, son.peigne(son.note(84), 1.8) * 0.2)]
    wav = tmp / "son.wav"
    son.ecrire_wav(wav, son.mixer(DUREE, son.musique(DUREE + 1, ambiance="boite_a_musique"), effets))
    son.ajouter_son(sortie, wav)
    print(sortie, len(cache), "images")


if __name__ == "__main__":
    if sys.argv[1:] == ["video"]:
        video()
    else:
        for k, (capture, titre, sous) in enumerate(PLANS, 1):
            plan(k, capture, titre, sous)
        fin()
        print("ok")
