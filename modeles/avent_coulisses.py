"""Journal de bord du jeu de l'Avent « Les guirlandes » (simeon013.github.io/avent) : une série de 4 épisodes
« je construis en public » avant l'ouverture de la case 1. Même bandeau « JOURNAL DE BORD · n/4 » sur chaque visuel.

    python modeles/avent_coulisses.py

24/11 · épisode 1, je construis un jeu : une capture du jeu sur une grille de démonstration (une ancienne grille
        retirée, qui n'existe ni dans le jeu ni dans l'entraînement), dans le téléphone de référence.
26/11 · épisode 2, la conception : la règle a changé (avant : des numéros, trop proche d'un jeu existant ; après :
        les boules de Noël) et chaque grille a une seule solution (une grille impossible, une grille juste).
28/11 · épisode 3, le confort de jeu : tout tient sur l'écran, le son, les indices, les lutins, la règle.
30/11 · épisode 4, ce qu'on ne voit pas (sécurité, classement juste, statistiques) et l'ouverture le lendemain.
Chaque visuel en 4:5 (fil) et en 9:16 (story Instagram).
Les grilles dessinées sont des grilles de démonstration (assets/avent/grilles-demo.json), jamais celles du jeu.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

CAL = ROOT / "calendrier"
OR = (255, 206, 92)
ROUGE_BOULE = (255, 90, 95)
CASE = (16, 36, 42)
FIL = (63, 191, 134)

# trois vraies grilles du jeu (jour 4 : 5×5 ; jour 6 : 5×5), recopiées ici pour que le modèle tienne seul


def charger_grilles():
    """Les grilles de démonstration : deux anciennes grilles du jeu, retirées quand les grilles ont été refaites
    en secret. Les vraies grilles ne sont jamais dans un dépôt public."""
    import json
    return {int(k): v for k, v in json.loads((ROOT / "assets" / "avent" / "grilles-demo.json").read_text()).items()}


# ---------- dessin d'une grille ----------
def etoile(c, x, y, r, col):
    pts = [(x + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5),
            y + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    c.d.polygon([(a * c.s, b * c.s) for a, b in pts], fill=col)


def eclair(c, x, y, r):
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=OR)
    e = [(0.15, -0.75), (-0.4, 0.1), (-0.02, 0.1), (-0.2, 0.75), (0.42, -0.15), (0.04, -0.15)]
    c.d.polygon([((x + a * r) * c.s, (y + b * r) * c.s) for a, b in e], fill=(58, 36, 5))


def grille(c, x0, y0, taille, niv, chemin=None, numeros=None, boules=True, bloques=None, marquer=None):
    """Dessine une grille de jeu dans un carré ; `chemin` : le fil tracé ; `numeros` : {(x, y): n} ;
    `marquer` : une case entourée de rouge (la case enfermée)."""
    w, h = niv["w"], niv["h"]
    pas = taille / max(w, h)
    ox, oy = x0 + (taille - pas * w) / 2, y0 + (taille - pas * h) / 2
    ctr = lambda p: (ox + (p[0] + 0.5) * pas, oy + (p[1] + 0.5) * pas)  # noqa: E731
    cases = {tuple(p) for p in niv["cases"]}
    for (x, y) in cases:
        c.d.rounded_rectangle(c._p(ox + x * pas + pas * .05, oy + y * pas + pas * .05, ox + (x + 1) * pas - pas * .05, oy + (y + 1) * pas - pas * .05),
                              radius=int(pas * .15 * c.s), fill=CASE)
    for k, sorte in (bloques if bloques is not None else niv.get("bloques", {})).items():
        x, y = map(int, k.split(","))
        cx, cy = ctr((x, y))
        c.d.rounded_rectangle(c._p(ox + x * pas + pas * .05, oy + y * pas + pas * .05, ox + (x + 1) * pas - pas * .05, oy + (y + 1) * pas - pas * .05),
                              radius=int(pas * .15 * c.s), fill=(8, 20, 24))
        if sorte == "cadeau":
            r = pas * .24
            c.d.rounded_rectangle(c._p(cx - r, cy - r * .6, cx + r, cy + r), radius=int(r * .2 * c.s), fill=VIOLET_SOFT)
            c.d.rectangle(c._p(cx - r * .15, cy - r * .6, cx + r * .15, cy + r), fill=OR)
        else:
            r = pas * .3
            c.d.polygon([((cx - r) * c.s, (cy + r * .6) * c.s), ((cx + r) * c.s, (cy + r * .6) * c.s), (cx * c.s, (cy - r) * c.s)], fill=(28, 184, 119))
    if chemin:
        c.d.line([(a * c.s, b * c.s) for a, b in map(ctr, chemin)], fill=FIL, width=int(pas * .14 * c.s), joint="curve")
    if boules:
        for k, sorte in niv.get("boules", {}).items():
            cx, cy = ctr(tuple(map(int, k.split(","))))
            r = pas * .27
            c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=ROUGE_BOULE if sorte == "tourne" else OR)
            c.d.ellipse(c._p(cx - r * .55, cy - r * .6, cx - r * .2, cy - r * .3), fill=(255, 245, 230))
    for (x, y), n in (numeros or {}).items():
        cx, cy = ctr((x, y))
        r = pas * .3
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=CASE, outline=OR, width=max(2, int(pas * .05)) * c.s)
        c.text((cx, cy + 1), str(n), c.display(int(pas * .36), 700), WHITE, anchor="mm")
    eclair(c, *ctr(niv["depart"]), pas * .3)
    etoile(c, *ctr(niv["arrivee"]), pas * .34, OR)
    if marquer:
        cx, cy = ctr(marquer)
        c.d.rounded_rectangle(c._p(cx - pas * .48, cy - pas * .48, cx + pas * .48, cy + pas * .48), radius=int(pas * .15 * c.s), outline=RED, width=4 * c.s)
    c.protect(x0, y0, x0 + taille, y0 + taille, pad=6)


def capture_dans_telephone(c, cx, cy, hauteur, chemin_image):
    """La vraie capture du jeu, posée dans l'écran du téléphone de référence (rognée pour remplir l'écran)."""
    def remplir(ex0, ey0, ex1, ey1):
        im = Image.open(chemin_image).convert("RGB")
        lw, lh = int((ex1 - ex0) * c.s), int((ey1 - ey0) * c.s)
        k = max(lw / im.width, lh / im.height)
        im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
        g = (im.width - lw) // 2
        im = im.crop((g, 0, g + lw, lh))
        masque = Image.new("L", im.size, 0)
        ImageDraw.Draw(masque).rounded_rectangle([0, 0, lw - 1, lh - 1], radius=int((ex1 - ex0) * 0.1 * c.s), fill=255)
        c.img.paste(im, (int(ex0 * c.s), int(ey0 * c.s)), masque)
    # le haut de l'écran sert à la capture entière : on remplit tout l'écran, caméra par-dessus
    c.telephone(cx, cy, hauteur, contenu=None, ecran=(5, 11, 14))
    largeur = hauteur / c.TELEPHONE_RATIO
    bord = largeur * 0.045
    remplir(cx - largeur / 2 + bord, cy - hauteur / 2 + bord, cx + largeur / 2 - bord, cy + hauteur / 2 - bord)
    r = largeur * 0.028
    ey0 = cy - hauteur / 2 + bord
    c.d.ellipse(c._p(cx - r, ey0 + largeur * 0.04, cx + r, ey0 + largeur * 0.04 + 2 * r), fill=(0, 0, 0))


EPISODES = 4  # le journal de bord : 24/11, 27/11, 29/11, 30/11 (veille de la case 1)


def entete(c, episode, titre, sous_titre, y_titre=200, taille_titre=58):
    """Le même bandeau sur chaque épisode, pour qu'on reconnaisse la série d'un coup d'œil."""
    c.header(70, "JOURNAL DE BORD · LE JEU DE L'AVENT", page=f"{episode}/{EPISODES}")
    etiquette = f"épisode {episode}"
    c.tag((c.m, y_titre - 52), etiquette)
    fin = c.para((c.m, y_titre), titre, c.display(taille_titre), fill=WHITE, leading=1.08, glitch=True, slice=0, width=c.w - 2 * c.m)
    if sous_titre:
        c.para((c.m, (fin or y_titre + taille_titre * 1.2) + 18), sous_titre, c.mono(25), fill=MUTED, width=c.w - 2 * c.m)


# ---------- 25/11 : en chantier ----------
def chantier(format_story=False):
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    dy = 130 if format_story else 0
    entete(c, 1, "Je construis un jeu pour décembre", None, y_titre=200 + dy)
    hauteur = 960 if format_story else 840
    cy = 1130 if format_story else 815
    capture_dans_telephone(c, 540, cy, hauteur, CAL / "2026-11-24-avent-chantier" / "capture-jeu.png")
    haut, bas = cy - hauteur * 0.30, cy + hauteur * 0.17
    for k, (texte, couleur) in enumerate([("24 grilles", GREEN), ("une par jour", MUTED)]):
        c.text((c.m, haut + k * 40), texte, c.mono(26, 500), couleur)
    for k, (texte, couleur) in enumerate([("un chrono", GREEN), ("un classement", MUTED)]):
        c.text((c.w - c.m, bas + k * 40), texte, c.mono(26, 500), couleur, anchor="ra")
    c.footer(H - 60, right="en ligne le 30 novembre")
    c.save(CAL / "2026-11-24-avent-chantier" / ("story.png" if format_story else "visuel.png"))


# ---------- 27/11 : une seule solution ----------
def grilles_uniques(format_story=False):
    G = charger_grilles()
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    entete(c, 2, "Chaque grille a une seule solution", "J'ai écrit un programme qui le vérifie, case par case, avant de garder une grille.",
           y_titre=330 if format_story else 200)
    impossible = {"w": 4, "h": 4, "cases": [[x, y] for y in range(4) for x in range(4) if (x, y) not in {(1, 0), (0, 1)}],
                  "depart": [3, 3], "arrivee": [2, 0], "boules": {}}
    bloq = {"1,0": "cadeau", "0,1": "sapin"}
    bonne = G[4]
    y0 = 760 if format_story else 520
    taille = 420
    for k, (titre, sous, couleur) in enumerate([("Impossible", "cette case est enfermée :", RED), ("Une seule solution", "le seul fil qui marche", GREEN)]):
        x0 = c.m + k * (taille + (W - 2 * c.m - 2 * taille))
        c.text((x0, y0 - 74), titre, c.display(34, 700), couleur)
        c.text((x0, y0 - 32), sous, c.mono(21), MUTED)
        if k == 0:
            grille(c, x0, y0, taille, impossible, bloques=bloq, marquer=(0, 0))
        else:
            grille(c, x0, y0, taille, bonne, chemin=bonne["solution"])
    y = y0 + taille + 50
    lignes = ["Sur les 24 grilles, le programme a rejeté", "toutes celles qui avaient 0 ou plusieurs solutions."]
    for i, l in enumerate(lignes):
        c.text((c.m, y + i * 40), l, c.mono(25), TEXT)
    c.footer(H - 60, right="en ligne le 30 novembre")
    c.save(CAL / "2026-11-26-avent-conception" / ("story-2.png" if format_story else "visuel-2.png"))


# ---------- 29/11 : la règle a changé ----------
def regle_boules(format_story=False):
    G = charger_grilles()
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    entete(c, 2, "J'ai changé la règle", "Ma première version ressemblait trop à un jeu qui existe déjà. Alors j'ai inventé la mienne.",
           y_titre=330 if format_story else 200)
    niv = G[3]
    sol = [tuple(p) for p in niv["solution"]]
    numeros = {sol[int(len(sol) * f)]: k + 1 for k, f in enumerate([0.2, 0.45, 0.7])}
    y0 = 800 if format_story else 560
    taille = 420
    for k, (titre, sous, couleur) in enumerate([("Avant", "des numéros à suivre", MUTED), ("Après", "des boules de Noël", GREEN)]):
        x0 = c.m + k * (taille + (W - 2 * c.m - 2 * taille))
        c.text((x0, y0 - 74), titre, c.display(34, 700), couleur)
        c.text((x0, y0 - 32), sous, c.mono(21), MUTED)
        if k == 0:
            grille(c, x0, y0, taille, niv, numeros=numeros, boules=False)
        else:
            grille(c, x0, y0, taille, niv)
    y = y0 + taille + 50
    for i, (rond, texte) in enumerate([(ROUGE_BOULE, "boule rouge : le fil tourne"), (OR, "boule dorée : le fil va tout droit")]):
        c.d.ellipse(c._p(c.m, y + i * 46 + 4, c.m + 26, y + i * 46 + 30), fill=rond)
        c.text((c.m + 44, y + i * 46), texte, c.mono(25), TEXT)
    c.footer(H - 60, right="en ligne le 30 novembre")
    c.save(CAL / "2026-11-26-avent-conception" / ("story.png" if format_story else "visuel.png"))


# ---------- 28/11 : le confort de jeu ----------
def confort(format_story=False):
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    dy = 130 if format_story else 0
    entete(c, 3, "Un jeu agréable sur n'importe quel téléphone", None, y_titre=200 + dy)
    hauteur = 900 if format_story else 760
    cy = 1150 if format_story else 860
    capture_dans_telephone(c, W / 2 + 150, cy, hauteur, CAL / "2026-11-24-avent-chantier" / "capture-jeu.png")
    points = [("Tout tient sur l'écran", "rien à faire défiler"),
              ("Musique et sons", "créés en code, sans fichier"),
              ("Indices illimités", "mais +5 s chacun"),
              ("Les lutins", "un temps à battre"),
              ("La règle", "comprise en 5 secondes")]
    y = cy - hauteur / 2 + 40
    pas = (hauteur - 80) / len(points)
    for k, (t, sous) in enumerate(points):
        c.text((c.m, y + k * pas), t, c.display(30, 700), GREEN)
        c.text((c.m, y + k * pas + 42), sous, c.mono(22), MUTED)
    c.footer(H - 60, right="en ligne le 30 novembre")
    c.save(CAL / "2026-11-28-avent-confort" / ("story.png" if format_story else "visuel.png"))


# ---------- 30/11 : ce qu'on ne voit pas, et le lancement ----------
def invisible(format_story=False):
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    dy = 130 if format_story else 0
    entete(c, 4, "Ce qu'on ne voit pas", "Le travail derrière l'écran, pour un jeu juste et sûr.", y_titre=200 + dy)
    points = [("Les solutions restent secrètes", "elles ne sont jamais envoyées au téléphone"),
              ("Le chrono est vérifié", "c'est le serveur qui mesure le temps, pas le navigateur"),
              ("Un classement juste", "seuls les temps faits le jour même comptent"),
              ("Des pseudos uniques", "personne ne peut prendre le tien"),
              ("Des statistiques anonymes", "pour améliorer le jeu, sans rien de personnel"),
              ("Une vérification chaque soir", "avant que la grille suivante s'ouvre")]
    y = 420 + dy * 2
    pas = 96 if not format_story else 130
    for k, (t, sous) in enumerate(points):
        c.d.rounded_rectangle(c._p(c.m, y + k * pas + 6, c.m + 30, y + k * pas + 36), radius=8 * c.s, fill=GREEN)
        x, yy = c.m, y + k * pas + 6
        c.d.line([((x + 8) * c.s, (yy + 16) * c.s), ((x + 13) * c.s, (yy + 22) * c.s), ((x + 23) * c.s, (yy + 9) * c.s)], fill=(5, 11, 14), width=4 * c.s, joint="curve")
        c.text((c.m + 54, y + k * pas), t, c.display(30, 700), WHITE)
        c.text((c.m + 54, y + k * pas + 42), sous, c.mono(22), MUTED)
    yb = y + len(points) * pas + (10 if not format_story else 30)
    c.para((c.m, yb), "La première grille s'ouvre demain à minuit. Tu peux déjà t'entraîner :", c.mono(25), fill=TEXT, width=W - 2 * c.m)
    c.text((c.m, yb + 80), "simeon013.github.io/avent", c.display(40, 700), OR)
    c.footer(H - 60, right="à demain, minuit")
    c.save(CAL / "2026-11-30-avent-invisible" / ("story.png" if format_story else "visuel.png"))


if __name__ == "__main__":
    chantier(); chantier(True)
    regle_boules(); regle_boules(True)
    grilles_uniques(); grilles_uniques(True)
    confort(); confort(True)
    invisible(); invisible(True)
    print("ok")
