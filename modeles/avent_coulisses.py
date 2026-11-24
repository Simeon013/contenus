"""Coulisses du jeu de l'Avent « Les guirlandes » (simeon013.github.io/avent) : les visuels des posts « je construis
en public » avant le lancement du 30 novembre.

    python modeles/avent_coulisses.py

24/11 · en chantier : la vraie capture du jeu (grille du jour 14, en cours) dans le téléphone de référence.
27/11 · une seule solution : à gauche une grille impossible (une case enfermée), à droite une grille juste et son fil.
29/11 · la règle a changé : avant (des numéros à suivre, trop proche d'un jeu existant, remarqué par Siméon en testant), après (les boules de Noël).
Chaque visuel en 4:5 (fil) ; les 27 et 29 aussi en 9:16 (story Instagram).
Les grilles dessinées sont les vraies grilles du jeu (dépôt du site : src/data/avent-niveaux.json), sauf l'exemple
impossible, construit exprès.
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
JOUR4 = None


def charger_grilles():
    import json
    chemin = Path("/home/user/Simeon013.github.io/src/data/avent-niveaux.json")
    if chemin.exists():
        return {n["jour"]: n for n in json.loads(chemin.read_text())}
    return {int(k): v for k, v in json.loads((CAL / "2026-11-27-avent-grilles-uniques" / "grilles.json").read_text()).items()}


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


def entete(c, etiquette, titre, sous_titre, y_titre=200, taille_titre=58):
    c.header(70, "EN CHANTIER · </AVENT>")
    c.tag((c.m, y_titre - 52), etiquette)
    fin = c.para((c.m, y_titre), titre, c.display(taille_titre), fill=WHITE, leading=1.08, glitch=True, slice=0, width=c.w - 2 * c.m)
    if sous_titre:
        c.para((c.m, (fin or y_titre + taille_titre * 1.2) + 18), sous_titre, c.mono(25), fill=MUTED, width=c.w - 2 * c.m)


# ---------- 25/11 : en chantier ----------
def chantier():
    c = Canvas(1080, 1350)
    entete(c, "projet", "Je construis un jeu pour décembre", None)
    capture_dans_telephone(c, 540, 815, 840, CAL / "2026-11-24-avent-chantier" / "capture-jeu.png")
    for k, (texte, couleur) in enumerate([("24 grilles", GREEN), ("une par jour", MUTED)]):
        c.text((c.m, 560 + k * 40), texte, c.mono(26, 500), couleur)
    for k, (texte, couleur) in enumerate([("un chrono", GREEN), ("un classement", MUTED)]):
        c.text((c.w - c.m, 960 + k * 40), texte, c.mono(26, 500), couleur, anchor="ra")
    c.footer(1290, right="lancement le 30 novembre")
    c.save(CAL / "2026-11-24-avent-chantier" / "visuel.png")


# ---------- 27/11 : une seule solution ----------
def grilles_uniques(format_story=False):
    G = charger_grilles()
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    entete(c, "coulisses", "Chaque grille a une seule solution", "J'ai écrit un programme qui le vérifie, case par case, avant de garder une grille.",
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
    c.footer(H - 60, right="lancement le 30 novembre")
    nom = "story.png" if format_story else "visuel.png"
    c.save(CAL / "2026-11-27-avent-grilles-uniques" / nom)


# ---------- 29/11 : la règle a changé ----------
def regle_boules(format_story=False):
    G = charger_grilles()
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    entete(c, "coulisses", "J'ai changé la règle", "Ma première version ressemblait trop à un jeu qui existe déjà. Alors j'ai inventé la mienne.",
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
    c.footer(H - 60, right="lancement le 30 novembre")
    nom = "story.png" if format_story else "visuel.png"
    c.save(CAL / "2026-11-29-avent-regle-boules" / nom)


if __name__ == "__main__":
    import json
    G = charger_grilles()
    (CAL / "2026-11-27-avent-grilles-uniques").mkdir(parents=True, exist_ok=True)
    (CAL / "2026-11-27-avent-grilles-uniques" / "grilles.json").write_text(json.dumps({str(k): v for k, v in G.items() if k in (3, 4)}, ensure_ascii=False))
    chantier()
    grilles_uniques(); grilles_uniques(True)
    regle_boules(); regle_boules(True)
    print("ok")
