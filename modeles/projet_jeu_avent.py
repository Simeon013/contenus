"""Projet du lundi 7 décembre : le jeu de l'Avent, comment je l'ai construit (4 choix, 4 leçons).

    python modeles/projet_jeu_avent.py

Sortie : calendrier/2026-12-07-projet-jeu-avent/ (5 slides 1080 × 1350 et carrousel.pdf).
Sujet accepté dans la proposition de la semaine du 07/12 (« lun »). Le journal de bord (24 au 30/11) a raconté la
construction épisode par épisode, surtout sur Instagram et Threads ; ici, le récit complet pour LinkedIn, après une
semaine en ligne, avec ce que chaque choix m'a appris, et une nouveauté : ce qui tourne tout seul chaque jour.
Les grilles dessinées sont les grilles de démonstration (assets/avent/grilles-demo.json), jamais celles du jeu.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avent_coulisses import OR, ROUGE_BOULE, capture_dans_telephone, charger_grilles, grille  # noqa: E402
from content_kit import GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-07-projet-jeu-avent"
CAPTURE = ROOT / "calendrier" / "2026-11-24-avent-chantier" / "capture-jeu.png"
W, H = 1080, 1350
N = 5


def cadre(n, tag, titre, taille=60):
    c = Canvas(W, H, s=3)
    c.header(70, "PROJET · LE JEU DE L'AVENT", f"{n:02d}/{N:02d}")
    c.tag((c.m, 160), tag)
    y = c.para((c.m, 214), titre, c.display(taille), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    return c, y


def lecon(c, y, texte):
    """La leçon, en bas de chaque slide : la même forme partout."""
    c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 150), radius=14 * c.s, fill=SURFACE, outline=GREEN, width=2 * c.s)
    c.text((c.m + 28, y + 24), "CE QUE ÇA M'A APPRIS", c.mono(19, 500), GREEN)
    c.para((c.m + 28, y + 62), texte, c.mono(25), fill=WHITE, width=W - 2 * c.m - 56, leading=1.35)


def slide1():
    c, y = cadre(1, "projet", "Mon jeu de l'Avent : comment je l'ai construit", 64)
    c.para((c.m, y + 22), "Un jeu de réflexion en ligne : une grille par jour, du 1er au 24 décembre. Une semaine après l'ouverture, les 4 choix qui comptent.",
           c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    capture_dans_telephone(c, W - c.m - 170, 900, 600, CAPTURE)
    points = [("1", "une règle simple"), ("2", "des grilles justes"), ("3", "un jeu qu'on ne triche pas"), ("4", "un quotidien automatique")]
    yy = 700
    for k, (n, t) in enumerate(points):
        c.text((c.m, yy + k * 70), n, c.display(40, 700), OR)
        c.text((c.m + 50, yy + k * 70 + 8), t, c.mono(25, 500), WHITE)
    c.footer(H - 70, right="glisse", arrow=True)
    return c


def slide2():
    G = charger_grilles()
    c, y = cadre(2, "choix_1", "Une règle qui se comprend tout de suite")
    c.para((c.m, y + 18), "Ma première version avait des numéros à suivre dans l'ordre : trop proche d'un jeu qui existe déjà. J'ai inventé la mienne.",
           c.mono(24), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    niv = G[3]
    sol = [tuple(p) for p in niv["solution"]]
    numeros = {sol[int(len(sol) * f)]: k + 1 for k, f in enumerate([0.2, 0.45, 0.7])}
    y0, taille = 560, 400
    for k, (titre, sous, couleur) in enumerate([("Avant", "des numéros", MUTED), ("Après", "des boules de Noël", GREEN)]):
        x0 = c.m + k * (W - 2 * c.m - taille)
        c.text((x0, y0 - 70), titre, c.display(32, 700), couleur)
        c.text((x0, y0 - 30), sous, c.mono(21), MUTED)
        if k == 0:
            grille(c, x0, y0, taille, niv, numeros=numeros, boules=False)
        else:
            grille(c, x0, y0, taille, niv)
    yl = y0 + taille + 24
    for i, (rond, texte) in enumerate([(ROUGE_BOULE, "rouge : le fil tourne"), (OR, "dorée : le fil va tout droit")]):
        x = c.m + i * 460
        c.d.ellipse(c._p(x, yl + 4, x + 24, yl + 28), fill=rond)
        c.text((x + 36, yl), texte, c.mono(22), TEXT)
    lecon(c, 1060, "Si une règle demande plus d'une phrase, elle est trop compliquée.")
    c.footer(H - 70)
    return c


def slide3():
    G = charger_grilles()
    c, y = cadre(3, "choix_2", "Chaque grille a une seule solution")
    c.para((c.m, y + 18), "Sans solution, on s'acharne pour rien. Avec plusieurs, le classement devient injuste. Un programme essaie tous les chemins et ne garde que les grilles justes.",
           c.mono(24), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    impossible = {"w": 4, "h": 4, "cases": [[x, yy] for yy in range(4) for x in range(4) if (x, yy) not in {(1, 0), (0, 1)}],
                  "depart": [3, 3], "arrivee": [2, 0], "boules": {}}
    bonne = G[4]
    y0, taille = 600, 380
    for k, (titre, sous, couleur) in enumerate([("Rejetée", "une case est enfermée", RED), ("Gardée", "un seul fil possible", GREEN)]):
        x0 = c.m + k * (W - 2 * c.m - taille)
        c.text((x0, y0 - 70), titre, c.display(32, 700), couleur)
        c.text((x0, y0 - 30), sous, c.mono(21), MUTED)
        if k == 0:
            grille(c, x0, y0, taille, impossible, bloques={"1,0": "cadeau", "0,1": "sapin"}, marquer=(0, 0))
        else:
            grille(c, x0, y0, taille, bonne, chemin=bonne["solution"])
    lecon(c, 1060, "Un programme vérifie en une seconde ce que mes yeux rateraient en une heure.")
    c.footer(H - 70)
    return c


def boite(c, x0, y0, x1, y1, titre, lignes, couleur):
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * c.s, fill=SURFACE, outline=couleur, width=3 * c.s)
    c.text((x0 + 26, y0 + 24), titre, c.display(32, 700), couleur)
    for k, l in enumerate(lignes):
        c.text((x0 + 26, y0 + 82 + k * 40), l, c.mono(22), TEXT)


def slide4():
    c, y = cadre(4, "choix_3", "Le téléphone ne décide de rien")
    c.para((c.m, y + 18), "Un classement public attire les tricheurs. Tout ce qui tourne dans le navigateur peut être modifié par le joueur.",
           c.mono(24), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    y0 = 560
    boite(c, c.m, y0, c.m + 350, y0 + 300, "Le téléphone", ["affiche la grille", "trace le fil", "envoie le fil tracé"], VIOLET_SOFT)
    boite(c, W - c.m - 350, y0, W - c.m, y0 + 300, "Le serveur", ["garde la solution", "mesure le temps", "valide et classe"], GREEN)
    ym = y0 + 150
    x0, x1 = c.m + 366, W - c.m - 366
    c.d.line(c._p(x0, ym - 24, x1, ym - 24), fill=MUTED, width=3 * c.s)
    c.d.polygon([v * c.s for v in (x1, ym - 24, x1 - 14, ym - 32, x1 - 14, ym - 16)], fill=MUTED)
    c.d.line(c._p(x0, ym + 24, x1, ym + 24), fill=MUTED, width=3 * c.s)
    c.d.polygon([v * c.s for v in (x0, ym + 24, x0 + 14, ym + 16, x0 + 14, ym + 32)], fill=MUTED)
    c.text(((x0 + x1) / 2, ym - 52), "le fil", c.mono(20), MUTED, anchor="mm")
    c.text(((x0 + x1) / 2, ym + 56), "le verdict", c.mono(20), MUTED, anchor="mm")
    c.para((c.m, y0 + 340), "La solution n'est jamais envoyée au téléphone : il n'y a rien à copier.", c.mono(24), fill=WHITE, width=W - 2 * c.m, leading=1.4)
    lecon(c, 1060, "Ce qui compte se vérifie côté serveur, jamais seulement à l'écran.")
    c.footer(H - 70)
    return c


def slide5():
    c, y = cadre(5, "choix_4", "Le quotidien tourne tout seul")
    c.para((c.m, y + 18), "24 grilles, 24 posts, 24 soirs à vérifier : à la main, ce serait un second travail. Alors tout ce qui revient chaque jour est automatisé.",
           c.mono(24), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    etapes = [("6 h", "la grille du jour s'ouvre", OR),
              ("6 h 07", "le visuel du jour est fabriqué à partir de la grille", GREEN),
              ("7 h", "il part sur Threads et en story", GREEN),
              ("le soir", "vérification : la grille de demain est prête et juste", VIOLET_SOFT)]
    y0 = 560
    for k, (h, t, couleur) in enumerate(etapes):
        yy = y0 + k * 92
        c.d.ellipse(c._p(c.m + 4, yy + 8, c.m + 28, yy + 32), fill=couleur)
        if k < len(etapes) - 1:
            c.d.line(c._p(c.m + 16, yy + 36, c.m + 16, yy + 92), fill=LINE, width=3 * c.s)
        c.text((c.m + 52, yy + 2), h, c.display(30, 700), couleur)
        c.text((c.m + 210, yy + 8), t, c.mono(22), TEXT)
    lecon(c, 960, "Automatiser ce qui se répète, pour garder mon temps pour ce qui demande de réfléchir.")
    c.text((c.m, 1150), "Joue : simeon013.github.io/avent", c.display(36, 700), OR)
    c.footer(H - 70)
    return c


SLIDES = [("couverture", slide1), ("regle", slide2), ("grilles", slide3), ("serveur", slide4), ("quotidien", slide5)]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for vieux in OUT.glob("0*.png"):
        vieux.unlink()
    pages = []
    for i, (nom, dessiner) in enumerate(SLIDES, 1):
        pages.append(dessiner().save(OUT / f"{i:02d}-{nom}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
