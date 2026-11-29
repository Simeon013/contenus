"""« Le saviez-vous » : une technique clé du Wi-Fi rapide vient de radioastronomes australiens (CSIRO).

    python modeles/saviez_vous_wifi.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-11-saviez-vous-wifi/.
Version refaite (retour de Siméon : dessins bâclés, on n'y comprenait rien) : une idée par slide, un dessin qui
se comprend sans lire. 1. un vrai radiotélescope ; 2. une maison en coupe, signal direct et échos ; 3. un seul
flot rapide brouillé par les échos, face à plein de flots lents que l'écho ne gêne plus ; 4. la fiche du brevet ;
5. la fin. Aucune photo : la seule photo libre trouvée date de 2013 et sa licence impose le partage à l'identique.
Faits vérifiés : CSIRO, « Our top 10 inventions » (division Radiophysique, savoir-faire venu de la radioastronomie,
transformée de Fourier rapide) ; brevet US 5 487 069 « Wireless LAN », publié le 23 janvier 1996 (Espacenet) ;
équipe : John O'Sullivan, Graham Daniels, Terence Percival, Diethelm Ostry, John Deane ; le problème des échos
(trajets multiples) ; plus de 400 millions de dollars de redevances (arrondi vers le bas : les sources donnent
« plus de 430 millions ») ; d'autres pays revendiquent aussi des briques du Wi-Fi, d'où « une technique clé »,
jamais « l'inventeur du Wi-Fi ».
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, GREEN_SOFT, LINE, MUTED, RED, ROOT, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-11-saviez-vous-wifi"
W, H = 1080, 1350


def melange(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------- 3D minimal ----------
def norm(v):
    l = math.sqrt(sum(x * x for x in v)); return tuple(x / l for x in v)
def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def add(*vs): return tuple(sum(v[i] for v in vs) for i in range(3))
def mul(v, k): return tuple(x * k for x in v)

def radiotelescope(c, cx, sol, taille):
    """Un radiotélescope en trois quarts : parabole à panneaux, trépied et récepteur, berceau, socle."""
    s = c.s
    el = math.radians(18)                          # la caméra regarde un peu d'en haut
    def proj(p):                                   # x à droite, y vers le fond, z vers le haut
        x, y, z = p
        return (cx + x) * s, (sol - (z * math.cos(el) - y * math.sin(el))) * s
    R = taille * 0.5                               # rayon de la parabole
    f = R * 0.62                                   # distance focale
    n = norm((0.55, 0.3, 0.78))                  # l'axe : vers le ciel, un peu à gauche et vers le fond
    u = norm(cross(n, (0, 0, 1))); v = cross(n, u)
    V = (-taille * 0.02, 0, taille * 0.7)                      # le fond de la parabole
    def P(r, phi):
        return add(V, mul(n, r * r / (4 * f)), mul(u, r * math.cos(phi)), mul(v, r * math.sin(phi)))
    d = c.d
    coque, interieur, trait, clair = (10, 44, 32), (6, 26, 19), (24, 120, 86), GREEN
    # le socle : une tour qui s'évase, posée au sol, et qui monte jusque derrière la parabole
    hz = taille * 0.66
    bas_g = proj((-taille * 0.17, 0, 0)); bas_d = proj((taille * 0.17, 0, 0))
    haut_g = proj((-taille * 0.07, 0, hz)); haut_d = proj((taille * 0.07, 0, hz))
    d.polygon([haut_g, haut_d, bas_d, bas_g], fill=(8, 34, 25), outline=trait, width=3 * s)
    for k in (0.2, 0.45):                          # des bandes sur la tour
        zz = hz * k; l = taille * (0.17 - 0.10 * zz / hz)
        d.line([proj((-l, 0, zz)), proj((l, 0, zz))], fill=trait, width=2 * s)
    porte = [proj((-0.035 * taille, 0, 0)), proj((0.035 * taille, 0, 0)), proj((0.035 * taille, 0, 0.09 * taille)), proj((-0.035 * taille, 0, 0.09 * taille))]
    d.polygon(porte, fill=(16, 70, 50))
    # la coque (le dos de la parabole), puis l'intérieur
    pts = [proj(P(r * R, phi)) for r in [i / 12 for i in range(13)] for phi in [j * math.pi / 36 for j in range(72)]]
    from functools import cmp_to_key
    def hull(points):
        points = sorted(set((round(x, 1), round(y, 1)) for x, y in points))
        def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
        lo, hi = [], []
        for p in points:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
            lo.append(p)
        for p in reversed(points):
            while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
            hi.append(p)
        return lo[:-1] + hi[:-1]
    d.polygon(hull(pts), fill=coque, outline=trait, width=3 * s)
    bord = [proj(P(R, j * math.pi / 90)) for j in range(180)]
    masque = Image.new("L", c.img.size, 0); ImageDraw.Draw(masque).polygon(bord, fill=255)
    calque = Image.new("RGB", c.img.size, interieur); dl = ImageDraw.Draw(calque)
    # un léger dégradé : plus clair vers le haut à droite, comme éclairé
    for k in range(10, 0, -1):
        cen = proj(P(R * 0.25, -0.6)); rr = R * k / 10 * 1.3 * s
        dl.ellipse([cen[0] - rr, cen[1] - rr * 0.7, cen[0] + rr, cen[1] + rr * 0.7], fill=melange(interieur, (16, 64, 46), 1 - k / 10))
    for r in (0.3, 0.55, 0.78):                    # les anneaux de panneaux
        dl.line([proj(P(r * R, j * math.pi / 90)) for j in range(181)], fill=(22, 92, 66), width=2 * s)
    for j in range(16):                            # les rayons de panneaux
        phi = j * 2 * math.pi / 16
        dl.line([proj(P(r * R / 20, phi)) for r in range(21)], fill=(22, 92, 66), width=2 * s)
    c.img.paste(calque, (0, 0), masque)
    d.line(bord + [bord[0]], fill=clair, width=4 * s)
    # le trépied et le récepteur, au foyer
    F = add(V, mul(n, f)); pf = proj(F)
    for phi in (math.pi * 0.5, math.pi * (0.5 + 2 / 3), math.pi * (0.5 + 4 / 3)):
        d.line([proj(P(R * 0.97, phi)), pf], fill=(60, 170, 125), width=4 * s)
    bout = proj(add(F, mul(n, R * 0.12)))
    d.line([pf, bout], fill=GREEN_SOFT, width=16 * s)
    d.ellipse([bout[0] - 9 * s, bout[1] - 9 * s, bout[0] + 9 * s, bout[1] + 9 * s], fill=GREEN_SOFT)
    return proj(add(F, mul(n, R * 0.35)))           # un point au-dessus du foyer, d'où viennent les ondes

def ondes_du_ciel(c, x0, y0, x1, y1, couleur=GREEN):
    """Trois ondes sinusoïdales qui descendent d'une source vers la parabole."""
    s = c.s
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
    for k, off in enumerate((-46, 0, 46)):
        pts = []
        for i in range(161):
            t = i / 160
            a = 11 * math.sin(t * L / 22)
            pts.append(((x0 + dx * t + px * (off + a)) * s, (y0 + dy * t + py * (off + a)) * s))
        for i in range(160):
            t = i / 160
            col = melange((10, 40, 30), couleur, min(1, 0.25 + t))
            c.d.line([pts[i], pts[i + 1]], fill=col, width=4 * s)

def etoiles(c, x0, y0, x1, y1, n=60, graine=4):
    import random
    rnd = random.Random(graine); s = c.s
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); r = rnd.choice((1.5, 2, 2, 3))
        col = melange((30, 60, 50), WHITE, rnd.random() * 0.6)
        c.d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=col)

def galaxie(c, cx, cy, r):
    s = c.s
    for k in range(240):
        t = k / 240; ang = t * 4 * math.pi
        for bras in (0, math.pi):
            rr = r * t
            x = cx + rr * math.cos(ang + bras); y = cy + rr * 0.5 * math.sin(ang + bras)
            rad = 3.2 * (1 - t) + 1
            c.d.ellipse([(x - rad) * s, (y - rad) * s, (x + rad) * s, (y + rad) * s], fill=melange(VIOLET_SOFT, (40, 30, 70), t))
    c.d.ellipse([(cx - 8) * s, (cy - 6) * s, (cx + 8) * s, (cy + 6) * s], fill=WHITE)

def slide1():
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 08", "01/05")
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Ton Wi-Fi doit beaucoup à des astronomes.", c.display(66), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    etoiles(c, c.m, y + 30, W - c.m, y + 300)
    galaxie(c, 860, y + 90, 64)
    sol = 1090
    vise = radiotelescope(c, 400, sol, 470)
    ondes_du_ciel(c, 800, y + 120, vise[0] / c.s, vise[1] / c.s)
    c.d.line(c._p(c.m, sol, W - c.m, sol), fill=(20, 80, 58), width=3 * c.s)
    c.para((c.m, sol + 30), "Un radiotélescope : une grande antenne qui capte les ondes radio venues de l'espace.", c.mono(27), fill=MUTED, width=W - 2 * c.m, leading=1.35)
    c.footer(H - 70, right="glisse", arrow=True)
    return c


def fleche(c, pts, couleur, largeur, tete=22):
    """Une ligne brisée qui finit par une pointe de flèche pleine."""
    s = c.s
    *corps, (xa, ya), (xb, yb) = pts
    ang = math.atan2(yb - ya, xb - xa)
    fin = (xb - math.cos(ang) * tete * 0.8, yb - math.sin(ang) * tete * 0.8)
    c.d.line([(x * s, y * s) for x, y in corps + [(xa, ya), fin]], fill=couleur, width=largeur * s, joint="curve")
    pointe = [(xb, yb), (xb - tete * math.cos(ang - 0.42), yb - tete * math.sin(ang - 0.42)), (xb - tete * math.cos(ang + 0.42), yb - tete * math.sin(ang + 0.42))]
    c.d.polygon([(x * s, y * s) for x, y in pointe], fill=couleur)

def impact(c, x, y, couleur, angle):
    """Trois petits traits qui montrent le rebond sur le mur."""
    s = c.s
    for da in (-0.6, 0, 0.6):
        a = angle + da
        c.d.line([((x + 10 * math.cos(a)) * s, (y + 10 * math.sin(a)) * s), ((x + 24 * math.cos(a)) * s, (y + 24 * math.sin(a)) * s)], fill=couleur, width=3 * s)

def routeur(c, x, y):
    s = c.s; d = c.d
    d.rounded_rectangle(c._p(x - 62, y - 26, x + 62, y + 10), radius=10 * s, fill=(30, 22, 60), outline=VIOLET_SOFT, width=3 * s)
    for k in range(4):
        d.ellipse(c._p(x - 40 + k * 16 - 4, y - 12, x - 40 + k * 16 + 4, y - 4), fill=GREEN if k < 3 else (60, 80, 70))
    for dx, ang in ((-44, -0.35), (44, 0.35)):
        d.line(c._p(x + dx, y - 26, x + dx + 60 * math.sin(ang), y - 26 - 60 * math.cos(ang)), fill=VIOLET_SOFT, width=7 * s)

def meuble(c, x0, x1, y_haut, sol):
    s = c.s
    c.d.rounded_rectangle(c._p(x0, y_haut, x1, sol), radius=6 * s, fill=(12, 30, 24), outline=(40, 90, 70), width=2 * s)
    c.d.line(c._p((x0 + x1) / 2, y_haut + 10, (x0 + x1) / 2, sol - 10), fill=(40, 90, 70), width=2 * s)

def personne(c, x, sol):
    """Quelqu'un assis sur un canapé, tourné vers la gauche, téléphone à la main."""
    s = c.s; d = c.d; peau = (66, 130, 106); habit = (26, 96, 72); habit2 = (20, 76, 58)
    d.rounded_rectangle(c._p(x - 110, sol - 190, x + 120, sol - 100), radius=22 * s, fill=(28, 24, 56))  # dossier
    d.rounded_rectangle(c._p(x - 110, sol - 110, x + 120, sol - 20), radius=22 * s, fill=(34, 30, 66))   # assise
    for xp in (x - 100, x + 100):
        d.rectangle(c._p(xp, sol - 20, xp + 14, sol), fill=(28, 24, 56))
    d.rounded_rectangle(c._p(x - 20, sol - 230, x + 50, sol - 100), radius=26 * s, fill=habit)          # buste
    d.rounded_rectangle(c._p(x - 90, sol - 122, x + 40, sol - 84), radius=18 * s, fill=habit2)         # cuisses
    d.rounded_rectangle(c._p(x - 92, sol - 110, x - 62, sol - 8), radius=14 * s, fill=habit2)          # jambes
    d.rounded_rectangle(c._p(x - 104, sol - 22, x - 56, sol - 4), radius=8 * s, fill=(14, 50, 38))      # pieds
    d.ellipse(c._p(x - 20, sol - 300, x + 36, sol - 242), fill=peau)                                     # tête
    tx, ty = x - 62, sol - 232                                                                            # le téléphone, devant le visage
    d.line(c._p(x + 10, sol - 200, x - 30, sol - 165, tx + 6, ty + 20), fill=habit, width=20 * s, joint="curve")  # bras
    d.rounded_rectangle(c._p(tx - 15, ty - 26, tx + 15, ty + 26), radius=6 * s, fill=(10, 20, 16), outline=WHITE, width=3 * s)
    d.rectangle(c._p(tx - 10, ty - 18, tx + 10, ty + 16), fill=(70, 200, 150))
    return tx, ty

def maison(c, x0, y_toit, x1, sol, mur=16):
    s = c.s; d = c.d; trait = (40, 110, 84)
    haut = y_toit + 150
    d.polygon(c._p(x0 - 40, haut, (x0 + x1) / 2, y_toit, x1 + 40, haut), fill=(14, 40, 30), outline=trait)
    d.line(c._p(x0 - 40, haut, (x0 + x1) / 2, y_toit, x1 + 40, haut), fill=trait, width=4 * s)
    d.rectangle(c._p(x0, haut, x1, sol), fill=(5, 14, 11))                    # l'intérieur, vu en coupe
    for a, b, e, f in ((x0 - mur, haut, x0, sol), (x1, haut, x1 + mur, sol), (x0 - mur, haut - mur, x1 + mur, haut)):
        d.rectangle(c._p(a, b, e, f), fill=(26, 70, 54))
    d.rectangle(c._p(x0 - 70, sol, x1 + 70, sol + mur), fill=(26, 70, 54))     # le sol
    d.rectangle(c._p(x0 - mur, haut + 90, x0, haut + 210), fill=(70, 140, 200))  # une fenêtre dans le mur
    d.line(c._p((x0 + x1) / 2, haut, (x0 + x1) / 2, haut + 40), fill=trait, width=3 * s)   # le lustre
    d.pieslice(c._p((x0 + x1) / 2 - 30, haut + 30, (x0 + x1) / 2 + 30, haut + 80), 180, 360, fill=(40, 110, 84))
    return haut

def slide2():
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 08", "02/05")
    c.tag((c.m, 170), "le_probleme")
    y = c.para((c.m, 226), "Dans une maison, les ondes rebondissent partout.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    x0, x1, sol = c.m + 30, W - c.m - 30, 960
    haut = maison(c, x0, y + 40, x1, sol)
    meuble(c, x0 + 40, x0 + 230, sol - 90, sol)
    rx, ry = x0 + 135, sol - 100
    routeur(c, rx, ry)
    px, py = personne(c, x1 - 160, sol)
    src = (rx, ry - 30); dst = (px - 22, py)
    # les échos : l'un rebondit au plafond, l'autre au sol ; ils font un détour, donc arrivent plus tard
    for bx, by, ang, bout in (((rx + px) / 2 - 10, haut + 2, math.pi / 2, (px - 4, py - 30)),
                              ((rx + px) / 2 - 60, sol - 2, -math.pi / 2, (px - 4, py + 30))):
        fleche(c, [src, (bx, by), bout], RED, 4)
        impact(c, bx, by, RED, ang)
    fleche(c, [src, dst], GREEN, 7, tete=30)
    yl = sol + 70
    c.d.line(c._p(c.m, yl + 18, c.m + 60, yl + 18), fill=GREEN, width=7 * c.s)
    c.para((c.m + 84, yl), "Le signal direct : il arrive en premier.", c.mono(26), fill=TEXT, width=W - 2 * c.m - 84)
    c.d.line(c._p(c.m, yl + 88, c.m + 60, yl + 88), fill=RED, width=4 * c.s)
    c.para((c.m + 84, yl + 70), "Ses échos : ils rebondissent au plafond, au sol, sur les murs, et arrivent en retard. Tout se mélange.", c.mono(26), fill=TEXT, width=W - 2 * c.m - 84, leading=1.35)
    c.footer(H - 70, right="glisse", arrow=True)
    return c



def bloc(c, x0, x1, y, h, couleur, fantome=None):
    """Un morceau de message, et son écho (fantôme rouge décalé) qui arrive un peu après."""
    s = c.s
    if fantome:
        c.d.rounded_rectangle(c._p(x0 + fantome, y + 8, x1 + fantome, y + h + 8), radius=8 * s, outline=RED, width=3 * s)
    c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=8 * s, fill=couleur)


def phrase(c, x, y, mots, espace, echo, couleur, alpha_echo, dans_la_pause=False):
    """Écrit les mots, chacun suivi de son écho (le même mot, en rouge, un peu plus loin).
    dans_la_pause : l'écho, déjà affaibli, tombe dans le silence qui suit le mot."""
    f = c.display(40, 600)
    xx = x
    for mot in mots:
        decal = c.length(mot, f) + 12 if dans_la_pause else echo
        c.text((xx + decal, y + 6), mot, c.display(30, 600) if dans_la_pause else f, melange((0, 0, 0), RED, alpha_echo))
        xx += c.length(mot, f) + espace
    xx = x
    for mot in mots:
        c.text((xx, y), mot, f, couleur)
        xx += c.length(mot, f) + espace


def slide3():
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 08", "03/05")
    c.tag((c.m, 170), "leur_idee")
    y = c.para((c.m, 226), "Comme parler dans une pièce qui résonne.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    mots = ["Bon", "jour", "à", "tous"]
    # 1. on parle vite : l'écho de chaque mot tombe sur le mot suivant
    ya = y + 60
    c.text((x0, ya), "SI TU PARLES TRÈS VITE", c.mono(22, 500), RED)
    c.d.rounded_rectangle(c._p(x0, ya + 40, x1, ya + 140), radius=14 * c.s, outline=LINE, width=2 * c.s)
    phrase(c, x0 + 30, ya + 64, mots, 4, 30, WHITE, 0.9)
    c.para((x0, ya + 160), "L'écho de chaque mot couvre le suivant : on ne comprend plus rien.", c.mono(25), fill=MUTED, width=x1 - x0, leading=1.35)
    # 2. on parle lentement, avec un petit silence : l'écho s'éteint dans le silence
    ya += 290
    c.text((x0, ya), "SI TU PARLES LENTEMENT, AVEC DES PAUSES", c.mono(22, 500), GREEN)
    c.d.rounded_rectangle(c._p(x0, ya + 40, x1, ya + 140), radius=14 * c.s, outline=LINE, width=2 * c.s)
    phrase(c, x0 + 30, ya + 64, mots, 140, 30, WHITE, 0.4, dans_la_pause=True)
    c.para((x0, ya + 160), "L'écho, plus faible, tombe dans la pause : chaque mot reste clair.", c.mono(25), fill=MUTED, width=x1 - x0, leading=1.35)
    # 3. l'astuce : plein de « voix » lentes en même temps, pour rester rapide
    ya += 270
    c.para((x0, ya), "Leur astuce : découper le message en plein de petits messages lents, envoyés en même temps. Lent pour l'écho, rapide au total.",
           c.mono(26), fill=TEXT, width=x1 - x0, leading=1.4)
    c.para((x0, ya + 140), "Le calcul qui fait ce découpage, ils s'en servaient déjà pour écouter le ciel.", c.mono(24), fill=GREEN, width=x1 - x0, leading=1.35)
    c.footer(H - 70, right="glisse", arrow=True)
    return c


def slide4():
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 08", "04/05")
    c.tag((c.m, 170), "le_brevet")
    y = c.para((c.m, 226), "1996 : l'idée est brevetée.", c.display(62), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    y0, y1 = y + 90, 1150
    s = c.s
    # la fiche d'archive : un onglet, un cadre net, un tampon
    c.d.rounded_rectangle(c._p(x0, y0 - 46, x0 + 320, y0 + 12), radius=12 * s, fill=(10, 30, 22), outline=TRAIT_F, width=2 * s)
    c.text((x0 + 24, y0 - 34), "ARCHIVE · BREVET", c.mono(20, 500), GREEN)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * s, fill=(6, 18, 14), outline=TRAIT_F, width=2 * s)
    for yy in range(int(y0) + 60, int(y1) - 20, 48):                 # des lignes de papier, très discrètes
        c.d.line(c._p(x0 + 30, yy, x1 - 30, yy), fill=(12, 32, 25), width=1 * s)
    lignes = [("NUMÉRO", "US 5 487 069"), ("TITRE", "« Wireless LAN » (réseau local sans fil)"), ("PUBLIÉ", "23 janvier 1996, États-Unis"),
              ("DÉPOSANT", "CSIRO, la recherche publique australienne"),
              ("INVENTEURS", "John O'Sullivan, Graham Daniels, Terence Percival, Diethelm Ostry, John Deane")]
    yy = y0 + 46
    for titre, texte in lignes:
        c.text((x0 + 40, yy), titre, c.mono(20, 500), MUTED)
        yy = c.para((x0 + 40, yy + 32), texte, c.display(32, 500), fill=WHITE, width=x1 - x0 - 80, leading=1.25) + 34
    # le tampon, penché
    from PIL import Image, ImageDraw
    f = c.display(34, 700)
    tw = int(c.d.textlength("ACCORDÉ", font=f)) + 60 * s
    t = Image.new("RGBA", (tw, 90 * s), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
    dt.rounded_rectangle((3 * s, 3 * s, tw - 3 * s, 87 * s), radius=10 * s, outline=GREEN, width=5 * s)
    dt.text((tw / 2, 45 * s), "ACCORDÉ", font=f, fill=GREEN, anchor="mm")
    t = t.rotate(-10, expand=True, resample=Image.BICUBIC)
    c.img.paste(t, (int((x1 - 60) * s - t.width), int((y1 - 40) * s - t.height)), t)
    c.footer(H - 70, right="glisse", arrow=True)
    return c


TRAIT_F = (24, 90, 66)


def ondes_wifi(c, cx, cy, r, couleur=GREEN):
    s = c.s
    c.d.ellipse(c._p(cx - 14, cy - 14, cx + 14, cy + 14), fill=couleur)
    for k in (1, 2, 3):
        rr = r * k / 3
        c.d.arc(c._p(cx - rr, cy - rr, cx + rr, cy + rr), 225, 315, fill=couleur, width=12 * s)


def slide5():
    c = Canvas(W, H, s=3)
    c.header(70, "LE SAVIEZ-VOUS · 08", "05/05")
    c.tag((c.m, 170), "la_suite")
    y = c.para((c.m, 226), "Plus de 400 millions de dollars.", c.display(66), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "C'est ce que le CSIRO a récupéré en redevances et en procès auprès des fabricants qui utilisaient sa technique.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y = c.para((c.m, y + 40), "Le Wi-Fi n'a pas un seul inventeur : d'autres pays revendiquent aussi des morceaux de l'invention. Mais la prochaine fois que ta vidéo charge vite dans le salon, pense aux radioastronomes.",
               c.mono(27), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    ondes_wifi(c, W / 2, y + 250, 160)
    c.para((c.m, 1120), "Sources : CSIRO ; brevet US 5 487 069 (Espacenet). Illustrations redessinées.", c.mono(21), fill=MUTED, width=W - 2 * c.m)
    c.footer(H - 70)
    return c


SLIDES = [("accroche", slide1), ("probleme", slide2), ("solution", slide3), ("brevet", slide4), ("fin", slide5)]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for vieux in OUT.glob("0*.png"):
        vieux.unlink()
    pages = []
    for i, (nom, dessiner) in enumerate(SLIDES, 1):
        pages.append(dessiner().save(OUT / f"{i:02d}-{nom}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
