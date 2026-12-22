"""« Le saviez-vous » : comment ton téléphone sait où tu es (le GPS), en carrousel.

    python modeles/saviez_vous_gps.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-23-saviez-vous-gps/.
Remplace la vidéo avec voix prévue le 23/12 (pas eu le temps de valider images et voix avant Noël ;
Siméon, 22/12 : « combler 23 et 25 » avec des posts sans voix). Mise en page « schéma » : un dessin par idée.
Faits (gps.gov, page « Space Segment », archive officielle) : 31 satellites en service (le minimum garanti est 24),
orbite d'environ 20 200 km (31 en service au 3 juillet 2023), deux tours de la Terre par jour, horloges atomiques à bord ; il faut au moins
4 satellites (3 pour la position ; précision d'un téléphone : environ 4,9 m en plein air, page « Accuracy », 1 de plus pour corriger l'horloge du téléphone). Calculs : à 300 000 km/s,
le signal met environ 0,07 s pour arriver ; une erreur d'un millionième de seconde fait 300 m.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-23-saviez-vous-gps"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
BLEU = (88, 166, 255)
SOURCE = "Source : gps.gov (gouvernement des États-Unis)."


def nb(s):
    for a, b in ((" :", "\u00a0:"), (" ?", "\u00a0?"), (" !", "\u00a0!"), ("« ", "«\u00a0"), (" »", "\u00a0»"),
                 (" km", "\u00a0km"), (" m ", "\u00a0m "), (" s.", "\u00a0s."), ("20 200", "20\u00a0200"),
                 ("300 000", "300\u00a0000")):
        s = s.replace(a, b)
    return s


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · GPS", f"{i:02d}/{TOTAL:02d}")
    return c


def titre(c, balise, texte, y=170, taille=62):
    c.tag((c.m, y), balise)
    return c.para((c.m, y + 56), nb(texte), c.display(taille), fill=WHITE, leading=1.12, glitch=True, slice=0,
                  width=W - 2 * c.m)


def texte(c, y, s, couleur=TEXT, taille=27, poids=400):
    return c.para((c.m, y), nb(s), c.mono(taille, poids), fill=couleur, width=W - 2 * c.m)


def terre(c, cx, cy, r):
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=(8, 34, 26), outline=GREEN, width=3 * c.s)
    for k in (-0.5, 0, 0.5):  # parallèles
        h = r * math.sqrt(1 - k * k)
        c.d.ellipse(c._p(cx - h, cy + k * r - h * 0.18, cx + h, cy + k * r + h * 0.18), outline=(24, 90, 66), width=2 * c.s)
    c.d.ellipse(c._p(cx - r * 0.35, cy - r, cx + r * 0.35, cy + r), outline=(24, 90, 66), width=2 * c.s)
    c.protect(cx - r, cy - r, cx + r, cy + r, pad=4)


def satellite(c, x, y, k=1.0, couleur=WHITE):
    """Un satellite : un corps et deux panneaux solaires."""
    c.d.rectangle(c._p(x - 10 * k, y - 10 * k, x + 10 * k, y + 10 * k), fill=couleur)
    for sgn in (-1, 1):
        x0 = x + sgn * 14 * k
        x1 = x + sgn * 44 * k
        c.d.rectangle(c._p(min(x0, x1), y - 7 * k, max(x0, x1), y + 7 * k), fill=BLEU)
        c.d.line(c._p(x + sgn * 10 * k, y, x0, y), fill=couleur, width=2 * c.s)


def telephone_point(c, x, y, k=1.0):
    c.d.rounded_rectangle(c._p(x - 12 * k, y - 22 * k, x + 12 * k, y + 22 * k), radius=int(5 * k * c.s), fill=(10, 16, 13),
                          outline=WHITE, width=2 * c.s)
    c.d.ellipse(c._p(x - 5 * k, y - 5 * k, x + 5 * k, y + 5 * k), fill=BLEU)


def couverture(c):
    y = titre(c, "le_saviez_vous", "Ton téléphone n'envoie rien aux satellites GPS. Il les écoute.", taille=60) + 20
    texte(c, y, "Pas de message, pas de forfait : juste une radio qui écoute le ciel, et un calcul. Voici lequel.", MUTED)
    cx, cy = W / 2, 900
    terre(c, cx, cy + 190, 140)
    telephone_point(c, cx, cy - 30, 1.6)
    for ang, d in ((-62, 330), (-90, 360), (-118, 330)):
        a = math.radians(ang)
        sx, sy = cx + d * math.cos(a), cy + 0 + d * math.sin(a)
        satellite(c, sx, sy, 1.1)
        for t in (0.35, 0.55, 0.75):  # ondes qui descendent vers le téléphone
            px, py = sx + (cx - sx) * t, sy + (cy - 60 - sy) * t
            c.d.arc(c._p(px - 26, py - 26, px + 26, py + 26), ang + 180 - 30, ang + 180 + 30, fill=GREEN, width=3 * c.s)


def constellation(c):
    y = titre(c, "dans_le_ciel", "Une trentaine de satellites, à 20 200 km.") + 24
    y = texte(c, y, "Le GPS américain en compte 31 en service (chiffre de 2023 ; 24 au minimum garanti). Chacun fait deux fois le tour de la Terre par jour, avec des horloges atomiques à bord.") + 30
    cx, cy, r = W / 2, 870, 100
    terre(c, cx, cy, r)
    # orbites inclinées dessinées point par point
    for rot in (-25, 25, 75):
        a0 = math.radians(rot)
        pts = []
        for k in range(121):
            t = 2 * math.pi * k / 120
            x, yy = 280 * math.cos(t), 95 * math.sin(t)
            pts.append((cx + x * math.cos(a0) - yy * math.sin(a0), cy + x * math.sin(a0) + yy * math.cos(a0)))
        c.d.line([tuple(v * c.s for v in p) for p in pts], fill=(36, 96, 74), width=2 * c.s)
        for t in (0.4, 2.3, 4.4):
            x, yy = 280 * math.cos(t), 95 * math.sin(t)
            satellite(c, cx + x * math.cos(a0) - yy * math.sin(a0), cy + x * math.sin(a0) + yy * math.cos(a0), 0.6)
    c.para((c.m, 1205), SOURCE, c.mono(19), fill=FAINT)


def message(c):
    y = titre(c, "le_message", "« Je suis ici, et il est telle heure. »") + 24
    y = texte(c, y, "C'est tout ce que dit un satellite, en boucle. Le message voyage à la vitesse de la lumière, 300 000 km par seconde : il met environ 0,07 s pour arriver.") + 40
    # le chronomètre : départ et arrivée
    for i, (lab, heure, coul) in enumerate((("parti du satellite à", "12:00:00,000 000", MUTED), ("arrivé dans ton téléphone à", "12:00:00,067 000", GREEN))):
        yy = y + i * 130
        c.box(c.m, yy, W - c.m, yy + 104, fill=SURFACE, outline=LINE)
        c.text((c.m + 30, yy + 32), lab, c.mono(22), MUTED, anchor="lm")
        c.text((c.m + 30, yy + 72), heure, c.mono(34, 500), coul, anchor="lm")
        c.protect(c.m, yy, W - c.m, yy + 104, pad=4)
    y += 290
    y = texte(c, y, "Retard × vitesse de la lumière = la distance jusqu'au satellite.", WHITE, 28, 500) + 24
    texte(c, y, "D'où l'importance de l'heure exacte : une erreur d'un millionième de seconde, c'est 300 m d'écart.", AMBRE, 27, 500)
    c.para((c.m, 1150), "Les heures sont un exemple ; le calcul est le vrai.", c.mono(19), fill=FAINT)


def cercles(c):
    y = titre(c, "le_calcul", "Trois distances, un seul point.") + 24
    texte(c, y, "Une distance ne suffit pas : tu peux être n'importe où sur un cercle. Avec trois, un seul endroit colle.")
    cx, cy = W / 2, 760
    centres = ((cx - 130, cy - 70, 0, RED), (cx + 160, cy - 30, 0, BLEU), (cx + 10, cy + 140, 0, AMBRE))
    ix, iy = cx + 40, cy + 5     # le point commun (dessiné pour passer près des trois cercles)
    for x, yy, _, coul in centres:
        r = math.hypot(ix - x, iy - yy)
        c.d.ellipse(c._p(x - r, yy - r, x + r, yy + r), outline=coul, width=3 * c.s)
        satellite(c, x, yy, 0.7, couleur=coul)
    c.d.ellipse(c._p(ix - 16, iy - 16, ix + 16, iy + 16), fill=GREEN)
    c.text((ix + 28, iy), "toi", c.mono(30, 500), GREEN, anchor="lm")
    texte(c, 1110, "Et un 4e satellite pour corriger l'horloge du téléphone, bien moins précise : il en faut au moins 4.", WHITE, 26, 500)
    c.para((c.m, 1210), "Schéma à plat ; en vrai, ce sont des sphères dans l'espace.", c.mono(19), fill=FAINT)


def limites(c):
    y = titre(c, "et_en_ville", "Pourquoi le point bleu saute parfois.") + 24
    lignes = (
        ("Entre les immeubles", "le signal rebondit sur les murs et arrive en retard : la distance calculée est fausse."),
        ("Dans une maison", "le toit et les murs bloquent une partie des signaux, déjà très faibles."),
        ("En plein air", "un téléphone se place à environ 5 m près ; près des immeubles, des ponts et des arbres, c'est moins bon."),
        ("Ce qui aide", "le téléphone s'aide aussi du Wi-Fi et des antennes du réseau pour se placer plus vite."),
    )
    for t, d in lignes:
        c.text((c.m, y), nb(t), c.mono(30, 500), AMBRE)
        y = c.para((c.m, y + 44), nb(d), c.mono(25), fill=TEXT, width=W - 2 * c.m) + 22
    y += 6
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE)
    c.bar(c.m, y, y + 150)
    c.para((c.m + 36, y + 30), nb("Bonus : les banques, les réseaux de téléphone et l'électricité utilisent aussi le GPS… pour avoir l'heure exacte."),
           c.mono(26, 500), fill=GREEN, width=W - 2 * c.m - 72)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.para((c.m, 1205), SOURCE, c.mono(19), fill=FAINT)


SLIDES = [couverture, constellation, message, cercles, limites]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
