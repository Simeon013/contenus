"""Post léger du samedi : la coupure juste avant d'envoyer (BD en 3 cases, dans la DA du site).

    python modeles/humour_coupure_avant_envoi.py

Sortie : calendrier/2026-12-12-humour-coupure-avant-envoi/visuel.png (1080 × 1350).
Retours de Siméon : l'ancien gabarit « tête ronde + faux écran plein de texte » était illisible et répétitif,
et des personnages dessinés cassent la DA. Le héros est donc le curseur de la souris, et tout reste en traits
verts et violets sur fond noir, avec une bulle courte par case :
1. le formulaire est rempli (12 / 12), le curseur sur « Envoyer » : « Plus qu'à cliquer ! » ;
2. CLIC, et tout s'éteint ;
3. la lumière revient : « Page expirée », page 1 sur 12, et le curseur : « … ».
On parle de coupure, sans dire laquelle (courant ou réseau) ni accuser personne.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-12-humour-coupure-avant-envoi"
W, H = 1080, 1350
TRAIT = (24, 120, 86)
BARRE = (20, 60, 45)


def case(c, x0, y0, x1, y1, numero, fond=SURFACE):
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=fond, outline=LINE, width=2 * c.s)
    c.text((x0 + 18, y0 + 14), f"0{numero}", c.mono(20, 500), FAINT)


def fenetre(c, x0, y0, x1, y1, couleur=TRAIT):
    """Une fenêtre de navigateur en traits : barre du haut, trois points, barre d'adresse."""
    s = c.s
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * s, outline=couleur, width=3 * s)
    c.d.line(c._p(x0, y0 + 44, x1, y0 + 44), fill=couleur, width=3 * s)
    for k in range(3):
        c.d.ellipse(c._p(x0 + 20 + k * 22, y0 + 16, x0 + 32 + k * 22, y0 + 28), outline=couleur, width=2 * s)
    c.d.rounded_rectangle(c._p(x0 + 100, y0 + 12, x1 - 20, y0 + 32), radius=10 * s, outline=couleur, width=2 * s)


def progression(c, x0, x1, y, fraction, couleur, etiquette):
    s = c.s
    c.d.rounded_rectangle(c._p(x0, y, x1, y + 14), radius=7 * s, fill=BARRE)
    c.d.rounded_rectangle(c._p(x0, y, x0 + max(14, (x1 - x0) * fraction), y + 14), radius=7 * s, fill=couleur)
    c.text((x1, y - 12), etiquette, c.mono(20, 500), couleur, anchor="rb")


def curseur(c, x, y, k=1.0, couleur=WHITE):
    pts = [(0, 0), (0, 46), (12, 35), (21, 55), (29, 51), (20, 32), (36, 32)]
    c.d.polygon([((x + px * k) * c.s, (y + py * k) * c.s) for px, py in pts], fill=(0, 0, 0), outline=couleur, width=3 * c.s)


def bulle(c, x0, y0, x1, y1, texte, pointe, taille=28, couleur=GREEN):
    """Une bulle dans la DA : contour vert, fond noir, texte mono, pointe vers le curseur."""
    s = c.s
    (ax, ay), (bx, by), (px, py) = pointe
    c.d.polygon([(ax * s, ay * s), (bx * s, by * s), (px * s, py * s)], fill=(0, 0, 0), outline=couleur)
    c.d.line([(ax * s, ay * s), (px * s, py * s), (bx * s, by * s)], fill=couleur, width=3 * s)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=26 * s, fill=(0, 0, 0), outline=couleur, width=3 * s)
    c.d.line(c._p(ax + 3, y1, bx - 3, y1), fill=(0, 0, 0), width=4 * s)
    c.text(((x0 + x1) / 2, (y0 + y1) / 2), texte, c.display(taille, 600), WHITE, anchor="mm")


def recit(c, x0, y0, largeur, numero, lignes, couleur=WHITE):
    """L'encadré qui raconte la case, comme dans une BD : le numéro, puis deux ou trois lignes simples."""
    return c.para((x0, y0 + 34), lignes, c.display(34, 600), fill=couleur, width=largeur, leading=1.2)


def glitch_local(c, x0, y0, x1, y1, graine=7):
    """Un glitch limité à une zone : des bandes décalées, teintées vert ou violet, et quelques traits parasites."""
    import random
    from PIL import Image
    rnd = random.Random(graine)
    S = c.s
    y = y0
    while y < y1:
        h = rnd.choice((4, 6, 8, 12, 16))
        if rnd.random() < 0.3:
            boite = (int(x0 * S), int(y * S), int(x1 * S), int(min(y + h, y1) * S))
            bande = c.img.crop(boite)
            if rnd.random() < 0.5:
                bande = Image.blend(bande, Image.new("RGB", bande.size, (0, 0, 0)), 0.0)
            dx = rnd.choice((-1, 1)) * rnd.randint(5, 14)
            c.img.paste((0, 0, 0), boite)
            c.img.paste(bande, (boite[0] + int(dx * S), boite[1]))
        y += h
    for _ in range(3):                                   # des traits parasites horizontaux
        yy = rnd.uniform(y0, y1); xa = rnd.uniform(x0, x1 - 80)
        c.d.line(c._p(xa, yy, xa + rnd.uniform(30, 140), yy), fill=rnd.choice((GREEN, VIOLET)), width=2 * S)


def visuel():
    c = Canvas(W, H, s=3)
    c.header(70, "LA VIE EN LIGNE")
    c.tag((c.m, 160), "juste_avant_d_envoyer")
    c.para((c.m, 210), "Juste avant d'envoyer…", c.display(58), fill=WHITE, leading=1.1, glitch=True,
           slice=0, width=W - 2 * c.m)
    x0, x1, g = c.m, W - c.m, 22
    hc = (1222 - 312 - 2 * g) / 3
    ys = [312 + i * (hc + g) for i in range(3)]
    tx, tl = x0 + 28, 400                   # le texte à gauche
    ex0, ex1 = x0 + 470, x1 - 26            # l'écran à droite

    # 1. deux heures de travail, tout est rempli
    y = ys[0]
    case(c, x0, y, x1, y + hc, 1)
    recit(c, tx, y + 26, tl, 1, "Ça fait 2 heures que tu remplis un dossier en ligne. Dernière page. Tu cliques sur « Envoyer »…")
    fy0, fy1 = y + 24, y + hc - 24
    fenetre(c, ex0, fy0, ex1, fy1)
    for i, l in enumerate((0.7, 0.5)):
        c.d.rounded_rectangle(c._p(ex0 + 26, fy0 + 64 + i * 24, ex0 + 26 + (ex1 - ex0 - 52) * l, fy0 + 76 + i * 24), radius=6 * c.s, fill=BARRE)
    progression(c, ex0 + 26, ex1 - 26, fy0 + 150, 1.0, GREEN, "page 12 / 12")
    bx0, by0, bx1, by1 = ex0 + 110, fy0 + 180, ex1 - 110, fy0 + 222
    c.d.rounded_rectangle(c._p(bx0, by0, bx1, by1), radius=12 * c.s, fill=GREEN)
    c.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "Envoyer", c.display(26, 600), (0, 0, 0), anchor="mm")
    curseur(c, bx1 - 50, by0 + 16)

    # 2. pile à ce moment-là, coupure
    y = ys[1]
    case(c, x0, y, x1, y + hc, 2, fond=(0, 0, 0))
    recit(c, tx, y + 26, tl, 2, "Et pile à ce moment-là : coupure. Le courant ou le réseau lâche.")
    fenetre(c, ex0, y + 24, ex1, y + hc - 24, couleur=(12, 30, 22))          # l'écran éteint, à peine visible
    cy = y + hc / 2 + 18
    c.glitch(((ex0 + ex1) / 2, cy), "CLIC.", c.display(84, 700), WHITE, offset=5, anchor="mm")
    glitch_local(c, ex0 + 90, cy - 44, ex1 - 90, cy + 40, graine=3)

    # 3. au retour, tout est perdu
    y = ys[2]
    case(c, x0, y, x1, y + hc, 3)
    recit(c, tx, y + 26, tl, 3, "Quand ça revient, le site a tout oublié. Retour à la page 1.")
    fy0, fy1 = y + 24, y + hc - 24
    fenetre(c, ex0, fy0, ex1, fy1, couleur=(120, 50, 50))
    c.text(((ex0 + ex1) / 2, fy0 + 92), "Page expirée", c.display(40, 600), RED, anchor="mm")
    progression(c, ex0 + 40, ex1 - 40, fy0 + 160, 0.02, RED, "page 1 / 12")
    c.text(((ex0 + ex1) / 2, fy0 + 206), "Tout est effacé.", c.mono(22), MUTED, anchor="mm")

    c.footer(H - 70, right="tag celui à qui c'est arrivé")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
