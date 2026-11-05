"""« Le saviez-vous » : pour tirer au hasard, Cloudflare filme un mur de lampes à lave.

    python modeles/saviez_vous_hasard.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-13-saviez-vous-hasard/.
Mise en page « schéma » : chaque slide dessine le mécanisme (le calcul qui se répète, puis
la chaîne lampes → caméra → photo → mélange → nombre). Lampes redessinées dans la DA.
Faits (blog et centre d'apprentissage de Cloudflare, sources dans le post.yml) : LavaRand,
en production depuis 2017 ; une caméra filme le mur de lampes à lave du hall de San Francisco ;
chaque image est mélangée (hachée) en octets aléatoires, combinés au hasard propre du serveur ;
c'est une source en plus, au cas où les autres auraient un défaut ; les passants devant le mur
ajoutent du hasard ; aussi : pendules doubles à Londres, arcs-en-ciel suspendus à Austin,
machines à vagues à Lisbonne (mars 2025).
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-13-saviez-vous-hasard"
W, H = 1080, 1350
TOTAL = 7
COULEURS = [(255, 92, 92), (242, 184, 75), (30, 242, 160), (140, 111, 216), (255, 120, 190)]


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 05", f"{i:02d}/{TOTAL:02d}")
    return c


def lampe(c, cx, base, h, couleur, rnd):
    """Une lampe à lave : socle conique, flacon qui s'affine vers le haut, bulles de cire."""
    l = h * 0.36
    socle, flacon = h * 0.3, h * 0.62
    yb, yf = base - socle, base - socle - flacon
    metal = (90, 110, 100)
    c.d.polygon([tuple(c._p(*p)) for p in [(cx - l * 0.5, base), (cx + l * 0.5, base), (cx + l * 0.28, yb), (cx - l * 0.28, yb)]], fill=metal)
    verre = [(cx - l * 0.32, yb), (cx + l * 0.32, yb), (cx + l * 0.14, yf), (cx - l * 0.14, yf)]
    fond = tuple(int(v * 0.22) for v in couleur)
    c.d.polygon([tuple(c._p(*p)) for p in verre], fill=fond, outline=tuple(int(v * 0.6) for v in couleur))
    for _ in range(3):
        t = rnd.uniform(0.1, 0.85)
        y = yb - flacon * t
        demi = l * (0.32 - 0.18 * t)
        r = demi * rnd.uniform(0.45, 0.8)
        x = cx + rnd.uniform(-demi + r, demi - r)
        c.d.ellipse(c._p(x - r, y - r * 1.3, x + r, y + r * 1.3), fill=couleur)
    c.d.polygon([tuple(c._p(*p)) for p in [(cx - l * 0.14, yf), (cx + l * 0.14, yf), (cx + l * 0.1, yf - h * 0.08), (cx - l * 0.1, yf - h * 0.08)]], fill=metal)


def mur(c, x0, y0, x1, rangees, par_rangee, h, graine=7):
    rnd = random.Random(graine)
    pas = (x1 - x0) / par_rangee
    for r in range(rangees):
        base = y0 + (r + 1) * (h + 30)
        c.d.rectangle(c._p(x0 - 10, base, x1 + 10, base + 8), fill=LINE)
        for k in range(par_rangee):
            lampe(c, x0 + pas * (k + 0.5), base, h, COULEURS[(k + r * 2) % len(COULEURS)], rnd)
    return y0 + rangees * (h + 30) + 8


def boite(c, x, y, w, h, titre, detail="", couleur=GREEN):
    c.box(x, y, x + w, y + h, fill=SURFACE, outline=couleur)
    c.protect(x, y, x + w, y + h, pad=4)
    c.text((x + w / 2, y + (h / 2 if not detail else 36)), titre, c.display(30, 600), WHITE, anchor="mm")
    if detail:
        c.para((x + w / 2, y + 66), detail, c.mono(19), fill=MUTED, width=w - 30, anchor="ma")


def de(c, cx, cy, t, points, couleur=WHITE):
    """Un dé vu de face, avec `points` (1 à 6)."""
    c.d.rounded_rectangle(c._p(cx - t / 2, cy - t / 2, cx + t / 2, cy + t / 2), radius=int(t * 0.18 * c.s), outline=couleur, width=4 * c.s)
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[points]
    r = t * 0.08
    for x, y in pos:
        px, py = cx + x * t * 0.26, cy + y * t * 0.26
        c.d.ellipse(c._p(px - r, py - r, px + r, py + r), fill=couleur)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Comment un ordinateur tire-t-il au hasard ?", c.display(68),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 20), "Il le fait des milliards de fois par jour. Pourtant, il ne sait pas vraiment le faire.", c.mono(28),
           fill=MUTED, width=W - 2 * c.m)
    for k, (pts, couleur) in enumerate([(3, WHITE), (6, GREEN), (1, VIOLET_SOFT)]):
        de(c, W / 2 - 240 + k * 240, 820, 170, pts, couleur)
    c.text((W / 2, 1000), "?", c.display(120, 700), VIOLET, anchor="mm")
    c.text((W / 2, 1110), "et la réponse finit… devant un mur de lampes à lave", c.mono(23), FAINT, anchor="mm")
    c.tear(640, 12, -24)
    c.tear(1180, 10, 22, color=GREEN, alpha=0.2)


def probleme(c):
    c.tag((c.m, 170), "le_problème")
    y = c.para((c.m, 226), "Un ordinateur ne sait pas tirer au hasard.", c.display(64), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Il calcule. Même point de départ, même calcul : même résultat. À chaque fois.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    # deux lignes identiques : départ → calcul → la même suite de nombres
    for k in range(2):
        yy = y + k * 150
        boite(c, c.m, yy, 200, 100, "départ : 42", "", VIOLET_SOFT)
        c.arrow(c.m + 220, yy + 50, 50, fill=MUTED)
        boite(c, c.m + 290, yy, 200, 100, "calcul")
        c.arrow(c.m + 510, yy + 50, 50, fill=MUTED)
        c.text((c.m + 590, yy + 50), "7  3  9  1  4", c.display(44, 600), WHITE, anchor="lm")
    c.text((W - c.m - 10, y + 125), "identique", c.mono(22, 500), RED, anchor="rm")
    y += 330
    c.box(c.m, y, W - c.m, y + 210, fill=SURFACE, outline=RED)
    c.protect(c.m, y, W - c.m, y + 210, pad=4)
    c.para((c.m + 40, y + 34), "Or ces nombres servent à fabriquer les clés secrètes du cadenas de ton navigateur. Qui devine le point de départ devine la clé.",
           c.mono(26, 500), fill=WHITE, width=W - 2 * c.m - 80)


def graine(c):
    c.tag((c.m, 170), "l_astuce")
    y = c.para((c.m, 226), "Alors il part d'un point de départ imprévisible.", c.display(62), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Ton ordinateur note sans arrêt de minuscules détails que personne ne peut deviner, et les mélange pour fabriquer ce point de départ.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 40
    for k, (titre, detail) in enumerate([("ta souris", "ses moindres mouvements"),
                                         ("ton clavier", "l'instant de chaque touche"),
                                         ("les composants", "leurs infimes variations")]):
        boite(c, c.m, y, 380, 110, titre, detail, VIOLET_SOFT)
        c.arrow(c.m + 400, y + 55, 60, fill=MUTED)
        y += 130
    yy = y - 3 * 130
    c.box(W - c.m - 360, yy + 110, W - c.m, yy + 280, fill=(10, 52, 36), outline=GREEN)
    c.protect(W - c.m - 360, yy + 110, W - c.m, yy + 280, pad=4)
    c.text((W - c.m - 180, yy + 165), "départ", c.display(36, 600), WHITE, anchor="mm")
    c.text((W - c.m - 180, yy + 220), "imprévisible", c.mono(22, 500), GREEN, anchor="mm")
    c.para((c.m, y + 30), "Pour un jeu, ça suffit. Pour les clés secrètes qui protègent Internet, on veut encore plus de hasard.",
           c.mono(25, 500), fill=GREEN, width=W - 2 * c.m)


def cloudflare(c):
    c.tag((c.m, 170), "cloudflare")
    y = c.para((c.m, 226), "Cloudflare, c'est quoi ?", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Une entreprise américaine qui se place entre les visiteurs et les sites web : elle les rend plus rapides et les protège des attaques.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 50
    # visiteurs → Cloudflare → sites
    for k in range(3):
        yy = y + k * 90
        c.d.ellipse(c._p(c.m + 10, yy, c.m + 70, yy + 60), outline=MUTED, width=3 * c.s)
        c.arrow(c.m + 90, yy + 30, 150, fill=MUTED)
        c.d.rectangle(c._p(W - c.m - 180, yy, W - c.m, yy + 60), outline=MUTED, width=3 * c.s)
        c.text((W - c.m - 90, yy + 30), "un site", c.mono(19), MUTED, anchor="mm")
    c.text((c.m + 40, y + 280), "toi", c.mono(20), MUTED, anchor="mm")
    boite(c, W / 2 - 150, y + 40, 260, 160, "Cloudflare", "le passage obligé", GREEN)
    for k in range(3):
        c.arrow(W / 2 + 120, y + k * 90 + 30, 70, fill=GREEN)
    y += 330
    c.text((c.m, y), "1 sur 4", c.display(130, 700), GREEN)
    c.para((c.m, y + 160), "Près d'un site web sur quatre dans le monde passe par Cloudflare (W3Techs, 2026). Leur hasard protège donc une énorme partie du web.",
           c.mono(25, 500), fill=WHITE, width=W - 2 * c.m)


def solution(c):
    c.tag((c.m, 170), "la_solution")
    y = c.para((c.m, 226), "Cloudflare, lui, regarde le monde réel.", c.display(64), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "La cire des lampes ne bouge jamais deux fois pareil. Une caméra la filme.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    # la chaîne, de haut en bas
    rnd = random.Random(3)
    for k in range(3):
        lampe(c, c.m + 60 + k * 90, y + 250, 230, COULEURS[k], rnd)
    cx = c.m + 400
    c.d.rounded_rectangle(c._p(cx, y + 90, cx + 130, y + 170), radius=12 * c.s, fill=(40, 52, 46), outline=MUTED, width=2 * c.s)
    c.d.ellipse(c._p(cx - 26, y + 104, cx + 26, y + 156), fill=(20, 26, 24), outline=MUTED, width=3 * c.s)
    c.text((cx + 65, y + 200), "caméra", c.mono(20), MUTED, anchor="mm")
    c.arrow(cx + 150, y + 130, 50, fill=MUTED)
    # la photo, en pixels
    px = cx + 220
    taille = 14
    prnd = random.Random(9)
    for i in range(12):
        for j in range(12):
            base = COULEURS[prnd.randrange(len(COULEURS))]
            f = prnd.uniform(0.15, 0.9)
            col = tuple(int(v * f) for v in base)
            c.d.rectangle(c._p(px + i * taille, y + 46 + j * taille, px + (i + 1) * taille - 1, y + 46 + (j + 1) * taille - 1), fill=col)
    c.text((px + 84, y + 236), "la photo", c.mono(20), MUTED, anchor="mm")
    y += 270
    c.arrow(W / 2, y, 40, down=True, fill=MUTED)
    y += 56
    boite(c, c.m + 120, y, W - 2 * c.m - 240, 120, "on mélange les pixels", "un seul pixel qui change, et tout le résultat change")
    y += 136
    c.arrow(W / 2, y, 40, down=True, fill=MUTED)
    y += 56
    c.box(c.m + 120, y, W - c.m - 120, y + 110, fill=(10, 52, 36), outline=GREEN)
    c.protect(c.m + 120, y, W - c.m - 120, y + 110, pad=4)
    c.text((W / 2, y + 55), "8f3a 1c9e 77d2 04b5", c.display(42, 600), GREEN, anchor="mm")
    c.text((W / 2, y + 140), "un nombre que personne ne peut prévoir", c.mono(21, 500), GREEN, anchor="mm")


def ailleurs(c):
    c.tag((c.m, 170), "et_ailleurs")
    y = c.para((c.m, 226), "Chaque bureau a son chaos.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m) + 40
    for ville, quoi, detail in [("San Francisco", "des lampes à lave", "le mur d'origine, en service depuis 2017"),
                                ("Londres", "des pendules doubles", "un pendule accroché à un pendule : impossible à prévoir"),
                                ("Austin", "des arcs-en-ciel suspendus", "eux aussi filmés en continu"),
                                ("Lisbonne", "des machines à vagues", "ajoutées en mars 2025")]:
        c.box(c.m, y, W - c.m, y + 150, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 150, pad=4)
        c.bar(c.m, y, y + 150)
        c.text((c.m + 40, y + 28), ville.upper(), c.mono(20, 500), VIOLET_SOFT)
        c.text((c.m + 40, y + 62), quoi, c.display(38, 500), WHITE)
        c.text((c.m + 40, y + 112), detail, c.mono(21), MUTED)
        y += 172
    c.para((c.m, y + 14), "Ce n'est pas la seule source : c'est une sécurité de plus, mélangée au hasard propre de chaque serveur.",
           c.mono(23), fill=TEXT, width=W - 2 * c.m)


def passant(c):
    c.tag((c.m, 170), "le_détail")
    y = c.para((c.m, 226), "Même toi, tu ajouterais du hasard.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Les visiteurs qui passent devant le mur cachent une partie des lampes à la caméra. Une ombre de plus, une image de plus que personne ne peut prévoir.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    fin = mur(c, c.m + 20, y - 30, W - c.m - 20, 1, 7, 200, graine=12)
    # la silhouette d'un passant, devant le mur
    sx, sb = W / 2 + 60, fin
    c.d.ellipse(c._p(sx - 34, sb - 230, sx + 34, sb - 162), fill=(12, 18, 15), outline=MUTED, width=2 * c.s)
    c.d.rounded_rectangle(c._p(sx - 62, sb - 150, sx + 62, sb + 10), radius=40 * c.s, fill=(12, 18, 15), outline=MUTED, width=2 * c.s)
    y = fin + 60
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.para((c.m + 40, y + 34), "La prochaine fois que tu vois une lampe à lave, pense au cadenas de ton navigateur.", c.display(36, 500),
           fill=WHITE, width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, y + 200), "Sources : blog et centre d'apprentissage de Cloudflare.", c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [accroche, probleme, graine, cloudflare, solution, ailleurs, passant]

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
