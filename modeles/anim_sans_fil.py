"""Vidéo avec voix du 15 janvier 2027 : la charge sans fil, ou comment le courant passe sans contact.

    python modeles/anim_sans_fil.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « on ouvre, puis on coupe » : le téléphone retourné et démonté (d'après les photos et radios d'iFixit), puis coupé en deux et vu
de côté, toujours posé sur son socle (Siméon, 26/12 : jamais transparent ni en l'air, on ne sait plus si c'est l'avant ou l'arrière).
Les lignes du champ magnétique sont calculées (le champ d'une boucle de courant), pas dessinées à la main.
Faits : Wireless Power Consortium, « How Qi works » (courant alternatif dans la bobine émettrice, champ magnétique,
tension dans la bobine réceptrice) ; Wikipédia, « Qi » (105 à 205 kHz ; bobines à 5 mm, au plus 40 mm) ; Royal
Institution (Faraday, 29 août 1831 : anneau de fer, deux enroulements) ; Apple 108377 (au centre du chargeur ; retirer une
coque épaisse ou en métal ; cartes et puces à écarter ; le téléphone peut tiédir un peu).
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from dessins_da import lueur  # noqa: E402
from objets_da import CLAIR, CORPS, CORPS2, CUIVRE, NOIR, TRAIT, Repere, Vue, anneau_faraday, bobine, socle, socle_coupe, telephone_3d, telephone_coupe, telephone_dos, telephone_ouvert  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Tu poses ton téléphone, et il se charge. Pas de prise, pas de contact. Alors, par où passe le courant ?",
    "Ouvrons. Dans le socle, il y a un fil de cuivre enroulé en spirale : une bobine. Et dans ton téléphone, il y en a une deuxième.",
    "Le courant tourne dans la première bobine. Il change de sens plus de cent mille fois par seconde. Et ça crée, tout autour, un champ magnétique.",
    "Ce champ traverse la coque. Quand il atteint la deuxième bobine, il y fait naître un courant. Un vrai, qui part dans la batterie.",
    "Ça s'appelle l'induction. Michael Faraday l'a montrée en 1831, avec un anneau de fer et deux fils enroulés.",
    "Mais les deux bobines doivent être face à face, et presque collées. Soulève ton téléphone : ça s'arrête. Décale-le : la charge s'effondre.",
    "Au passage, une partie de l'énergie se perd en chaleur. C'est pour ça qu'il tiédit un peu.",
    "Donc, pose-le bien au centre. Retire la coque épaisse, ou en métal. Et ne laisse rien entre les deux : ni carte, ni pièce.",
]
TITRES = ["Par où passe le courant ?", "Deux bobines de cuivre", "Un champ invisible", "Il réveille l'autre bobine",
          "Une idée de 1831", "Face à face, ou rien", "Pourquoi il tiédit", "Les bons gestes"]
f = Film("2027-01-15-comment-charge-sans-fil", "sans-fil", "sans_fil", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
MAGN = (150, 128, 255)


# ---------- le champ d'une boucle de courant ----------
def _B(r, z, n=48):
    """Le champ (Br, Bz) d'une boucle de rayon 1 posée en z = 0, par la loi de Biot et Savart."""
    a = (np.arange(n) + 0.5) / n * 2 * math.pi
    d = (r * r + z * z + 1 - 2 * r * np.cos(a)) ** 1.5
    return float((z * np.cos(a) / d).sum() / n), float(((1 - r * np.cos(a)) / d).sum() / n)


@lru_cache(maxsize=1)
def lignes():
    """Les lignes de champ, dans le plan qui coupe la bobine : on part du centre et on suit le champ."""
    sorties = []
    for r0 in (0.10, 0.26, 0.42, 0.57, 0.70, 0.81):
        pts, r, z = [(r0, 0.0)], r0, 0.0
        for _ in range(900):
            br, bz = _B(r, z)
            n = math.hypot(br, bz)
            br2, bz2 = _B(r + 0.015 * br / n, z + 0.015 * bz / n)
            n2 = math.hypot(br2, bz2)
            r, z = r + 0.03 * br2 / n2, z + 0.03 * bz2 / n2
            pts.append((r, z))
            if (z <= 0 and len(pts) > 5) or z > 4 or r > 5:
                break
        demi = pts
        sorties.append(demi + [(a, -b) for a, b in demi[::-1]] if z <= 0 else demi[::-1] and [(a, -b) for a, b in demi[::-1]] + demi)
    return sorties


def champ(c, cx, cy, R, t, force, q=1.0, zmax=9, coul=MAGN, dessous=False):
    """Les lignes, de part et d'autre, avec des tirets qui avancent et repartent (le courant alternatif)."""
    if q <= 0:
        return
    phase = 26 * math.sin(t * 2.6)
    k = abs(math.cos(t * 2.6))
    # sur un calque à part, ajouté à l'image : une lumière, qui ne peut qu'éclairer ce qu'il y a derrière
    x0, x1, y0, y1 = 0, c.img.width, max(0, round((cy - zmax * R) * c.s)), min(c.img.height, round((cy + R * (1.9 if dessous else 0.75)) * c.s))
    calque = Image.new("RGB", (x1 - x0, y1 - y0))
    d = ImageDraw.Draw(calque)
    for ligne in lignes():
        for s in (-1, 1):
            pts = [(cx + s * a * R, cy - b * R) for a, b in ligne]
            pas = 7
            for i in range(0, len(pts) - pas, pas):
                if pts[i][1] < cy - zmax * R or (dessous is False and pts[i][1] > cy + R * 0.55):
                    continue
                bas = min(1.0, max(0.0, (cy + R * 1.8 - pts[i][1]) / (R * 0.8))) if dessous else 1.0
                loin = math.hypot(pts[i][0] - cx, pts[i][1] - cy) / R
                vif = (0.42 + 0.58 * (((i / pas + phase) % 4) < 2)) * math.exp(-max(0, loin - 1.2) * 0.30) * min(1.0, (pts[i][1] - (cy - zmax * R)) / (R * 0.7))
                d.line([(a * c.s, b * c.s - y0) for a, b in pts[i:i + pas + 1]], fill=fondu(coul, bas * q * vif * (0.6 + 0.4 * k * force)), width=round(6 * c.s), joint="curve")
    petit = calque.resize((calque.width // 4, calque.height // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3.2 * c.s)).resize(calque.size, Image.BILINEAR)
    boite_ = (x0, y0, x1, y1)
    c.img.paste(ImageChops.add(ImageChops.add(c.img.crop(boite_), petit), calque), boite_[:2])


# ---------- le téléphone sur son socle ----------
PLONGEE, TOUR = 0.58, -22                                   # vu d'assez haut, un peu de biais : on reconnaît le téléphone (Siméon, 25/12)


def ecran_charge(pc, t, vif=1.0):
    """L'écran pendant la charge : la batterie qui se remplit, un éclair, le pourcentage."""
    def d(g, x0, y0, x1, y1):
        w, h, m = x1 - x0, y1 - y0, (x0 + x1) / 2
        g.text((m, y0 + h * 0.20), f"{pc:.0f} %", g.display(max(12, int(w * 0.23))), WHITE, anchor="mm")
        bw, bh = w * 0.46, h * 0.40
        by = y0 + h * 0.34
        g.d.rounded_rectangle(g._p(m - bw * 0.2, by - w * 0.05, m + bw * 0.2, by), radius=4 * g.s, fill=CLAIR)
        g.d.rounded_rectangle(g._p(m - bw / 2, by, m + bw / 2, by + bh), radius=w * 0.07 * g.s, fill=NOIR, outline=CLAIR, width=round(w * 0.024 * g.s))
        i = w * 0.045
        n = (bh - 2 * i) * pc / 100
        g.d.rounded_rectangle(g._p(m - bw / 2 + i, by + bh - i - n, m + bw / 2 - i, by + bh - i), radius=w * 0.04 * g.s, fill=mix((40, 80, 64), GREEN, vif))
        k = w * 0.0052 * (1 + 0.06 * math.sin(t * 5))
        g.d.polygon([((m + a * k) * g.s, (by + bh / 2 + b * k) * g.s) for a, b in ((8, -46), (-26, 8), (-2, 8), (-14, 46), (26, -12), (2, -12), (20, -46))], fill=WHITE if vif > 0.4 else (120, 140, 132))
    return d


def ecran_veille(pc):
    """L'écran d'un téléphone qui ne charge pas : l'heure, et une petite batterie sans éclair."""
    def d(g, x0, y0, x1, y1):
        w, h, m = x1 - x0, y1 - y0, (x0 + x1) / 2
        g.text((m, y0 + h * 0.26), "10:24", g.display(max(12, int(w * 0.27))), WHITE, anchor="mm")
        bw, bh, y = w * 0.30, w * 0.15, y0 + h * 0.60
        g.d.rounded_rectangle(g._p(m - bw / 2, y, m + bw / 2, y + bh), radius=w * 0.03 * g.s, outline=(130, 150, 142), width=round(w * 0.014 * g.s))
        g.d.rectangle(g._p(m + bw / 2, y + bh * 0.3, m + bw / 2 + w * 0.02, y + bh * 0.7), fill=(130, 150, 142))
        i = w * 0.028
        g.d.rectangle(g._p(m - bw / 2 + i, y + i, m - bw / 2 + i + (bw - 2 * i) * pc / 100, y + bh - i), fill=RED if pc < 40 else (150, 170, 162))
        g.text((m, y + bh + h * 0.07), f"{pc} %", g.mono(max(10, int(w * 0.10)), 500), (150, 170, 162), anchor="mm")
    return d


def glisser(c, dessin, x0, y0, x1, y1, r, alpha):
    """Dessine un couvercle puis le rend transparent : ce qu'il cachait réapparaît dessous."""
    if alpha <= 0:
        return
    z = tuple(round(v) for v in c._p(x0, y0, x1, y1))
    z = (max(0, z[0]), max(0, z[1]), min(c.img.width, z[2]), min(c.img.height, z[3]))
    avant = c.img.crop(z)
    dessin()
    if alpha < 1:
        c.img.paste(Image.blend(avant, c.img.crop(z), alpha), z[:2])


# ---------- les scènes ----------
def pose(c, t, cy, haut=0.0, vif=1.0, ecran=None, lum=GREEN, force=0.34, ombre=0):
    """Le socle, sa lueur, et le téléphone à `haut` au-dessus."""
    R, larg = f.ou(345, 272), f.ou(410, 324)
    x = f.W / 2 - 10
    socle(c, x, cy, R, PLONGEE, voyant=vif, fil=230)
    if vif:
        lueur(c, x, cy, R * 1.55, lum, force * vif)
        socle(c, x, cy, R, PLONGEE, voyant=vif, fil=230)
    r = Repere(c, x, cy, R / 100)                           # l'éclair gravé au centre du socle
    r.poly([(a * 0.62, b * 0.62 * PLONGEE) for a, b in ((8, -46), (-26, 8), (-2, 8), (-14, 46), (26, -12), (2, -12), (20, -46))], mix(TRAIT, GREEN, vif))
    telephone_3d(c, Vue(x, cy, PLONGEE, TOUR), larg, 2 + haut, ecran, ombre=ombre)
    return R, x


def scene_pose(c, t):
    cy = Y(f.ou(0.66, 0.68))
    contact = quand(0, "et il se charge") + 0.15
    b = p(t, contact - 0.75, 0.75)
    v = p(t, contact, 0.3)
    flotte = 6 * math.sin(t * 3) * (1 - b)
    R, larg = f.ou(345, 272), f.ou(410, 324)
    x = f.W / 2 - 10
    pose(c, t, cy, (1 - b) * f.ou(400, 270) + flotte, v, ecran_charge(34 + max(0, t - contact) * 0.8, t, v) if t >= contact else ecran_veille(34), ombre=0)
    if 0 < v and t < contact + 0.9:                         # l'onde de lumière, au contact
        w = p(t, contact, 0.9)
        rr = R * (1 + 0.45 * w)
        c.d.ellipse(c._p(x - rr, cy - rr * PLONGEE, x + rr, cy + rr * PLONGEE), outline=fondu(GREEN, 1 - w), width=8 * c.s)
    q = p(t, quand(0, "par où passe"))
    if q:
        mot(c, f.X0 + 60, Y(f.ou(0.14, 0.12)), "?", f.ou(190, 150), AMBRE, q, display=True)
        mot(c, f.X1 - 60, Y(f.ou(0.14, 0.12)), "?", f.ou(190, 150), AMBRE, q, display=True)


def scene_ouvre(c, t):
    """À plat, vus de dessus : le téléphone se retourne, puis on enlève le dessus du socle et le dos du téléphone."""
    h = f.ou(900, 690)
    l = h / 2.1
    xt, cy = f.X1 - l / 2 - 8, Y(f.ou(0.50, 0.51))
    R = f.ou(210, 190)
    xs = f.X0 + R + 4
    d0 = DEBUTS[1] - 0.25
    tour = p(t, d0, 0.85)
    o1 = p(t, quand(1, "il y a un fil"), 0.7)
    o2 = p(t, quand(1, "Et dans ton téléphone"), 0.8)
    n1, n2 = p(t, quand(1, "une bobine")), p(t, quand(1, "il y en a une"))
    # le socle
    r = Repere(c, xs, cy, R / 100)
    cable = [(0, 98), (0, 130), (-6, 170), (-10, 230 if f.grand else 200)]
    r.ligne(cable, CLAIR, 13)
    r.ligne(cable, CORPS2, 8)
    r.rond(0, 0, 100, fond=(9, 18, 15), trait=CLAIR, larg=5)
    bobine(c, xs, cy, R * 0.80, patte=False)
    r.ligne([(0, 84), (0, 96)], CUIVRE, 5)

    def couvercle():
        y = cy - o1 * R * 0.8
        r2 = Repere(c, xs, y, R / 100)
        r2.rond(0, 0, 100, fond=CORPS, trait=CLAIR, larg=4)
        r2.rond(0, 0, 88, trait=TRAIT, larg=2)
        r2.poly([(a * 0.6, b * 0.6) for a, b in ((8, -46), (-26, 8), (-2, 8), (-14, 46), (26, -12), (2, -12), (20, -46))], mix(TRAIT, GREEN, 0.4))
    glisser(c, couvercle, xs - R - 6, cy - R * 1.9, xs + R + 6, cy + R + 6, 0, 1 - o1)
    # le téléphone : l'écran, puis le dos, puis l'intérieur
    if tour < 1:
        k = abs(math.cos(math.pi * tour))
        g = Canvas(round(l) + 40, round(h) + 40, s=c.s)
        g.img.paste((0, 0, 0), (0, 0, g.img.width, g.img.height))
        if tour < 0.5:
            g.telephone(g.w / 2, g.h / 2, h, contenu=lambda *e: ecran_charge(38, t)(g, *e))
        else:
            telephone_dos(g, g.w / 2, g.h / 2, h)
        im = g.img.resize((max(2, round(g.img.width * k)), g.img.height), Image.BILINEAR)
        c.img.paste(im, (round(xt * c.s - im.width / 2), round(cy * c.s - im.height / 2)))
    else:
        if o2 > 0:
            telephone_ouvert(c, xt, cy, h)
        dy = -o2 * h * 0.16
        glisser(c, lambda: telephone_dos(c, xt, cy + dy, h), xt - l / 2 - 14, cy - h * 0.68, xt + l / 2 + 14, cy + h / 2 + 8, 0, 1 - o2)
    nom = "ton téléphone, de dos" if tour > 0.5 else "ton téléphone"
    ty = f.ou(30, 27)
    mot(c, xt, cy - h / 2 - f.ou(46, 32), nom, ty, WHITE, p(t, d0 + (0.45 if tour > 0.5 else 0), 0.3))
    mot(c, xs, cy - R - f.ou(52, 40), "le socle", ty, WHITE, p(t, d0, 0.3) * (1 - p(t, quand(1, "il y a un fil") - 0.1, 0.2)) or p(t, quand(1, "une bobine") + 0.3, 0.3))
    if n1:
        mot(c, xs, cy, "1", f.ou(76, 66), AMBRE, n1, display=True)
    k = h / 420
    if n2:
        mot(c, xt, cy + h / 2 + f.ou(52, 36), "bobine 2", f.ou(38, 33), CUIVRE, n2)
        mot(c, xt - 4 * k, cy + 14 * k, "2", f.ou(64, 50), AMBRE, n2, display=True)
    e = p(t, quand(1, "Et dans ton téléphone") + 0.8, 0.4)  # les autres pièces, pour se repérer
    mot(c, xt - 31 * k, cy + 108 * k, "batterie", f.ou(26, 22), (190, 206, 214), e)
    mot(c, xt + 59 * k, cy - 77 * k, "carte", f.ou(24, 21), (170, 226, 204), e, fond=(26, 30, 34))
    for i, (y, q) in enumerate(((cy + R * (1.62 if f.grand else 1.4), n1),)):
        mot(c, xs + (R * 0.16 if f.grand else 0), y, "bobine 1", f.ou(38, 33), CUIVRE, q, fond=NOIR)


# ---------- la coupe ----------
def repere_coupe(c, t, q, x, y, k):
    """La vignette qui explique la coupe : le téléphone posé, et la lame qui passe au milieu."""
    if q <= 0:
        return
    socle(c, x, y, 150 * k, PLONGEE, voyant=1, fil=60)
    v = Vue(x, y, PLONGEE, TOUR)
    telephone_3d(c, v, 176 * k, 2, ecran_charge(38, t), ombre=0)
    pts = [v.P(a * 176 * k, 0, z * k) for a, z in ((-0.95, 0), (0.95, 0), (0.95, 80), (-0.95, 80))]
    z = [round(m) for m in (min(a for a, _ in pts) * c.s, min(b for _, b in pts) * c.s, max(a for a, _ in pts) * c.s, max(b for _, b in pts) * c.s)]
    m = Image.new("L", c.img.size)
    ImageDraw.Draw(m).polygon([tuple(u * c.s for u in a) for a in pts], fill=120)
    c.img.paste(Image.new("RGB", c.img.size, AMBRE), (0, 0), m)
    trait(c, pts + pts[:1], fondu(AMBRE, q), 4)


def coupe(c, t, x, y, k, vif1, vif2, champ_, pc, dx=0.0, haut=0.0, zmax=2.6):
    """Le socle et le téléphone coupés en deux, vus de côté. `y` : le plateau du socle ; `haut`, `dx` : le téléphone soulevé, décalé."""
    socle_coupe(c, x, y, k, vif1, t)
    telephone_coupe(c, x + dx, y - 2 - haut, k, vif2, pc, t)
    if champ_ > 0:
        champ(c, x, y + 42 * k, 142 * k, t, 1.0, champ_, zmax=zmax, dessous=True)


def decor_coupe(c, t, q=1.0):
    """Ce qui reste en place pendant les scènes 3 et 4 : la vignette et les noms."""
    x, y, k = f.W / 2, Y(f.ou(0.73, 0.75)), f.ou(1.10, 0.98)
    repere_coupe(c, t, q, f.X0 + f.ou(190, 150), Y(f.ou(0.13, 0.13)), f.ou(0.98, 0.74))
    mot(c, f.X0, Y(f.ou(0.285, 0.30)), "on coupe ici,", f.ou(29, 25), AMBRE, q, "lm")
    mot(c, f.X0, Y(f.ou(0.285, 0.30)) + f.ou(40, 34), "vue de côté", f.ou(29, 25), AMBRE, q, "lm")
    return x, y, k


def noms_coupe(c, x, y, k, q=1.0, dx=0):
    mot(c, x, y + 165 * k, "le socle", f.ou(32, 28), WHITE, q, fond=NOIR)
    mot(c, x + dx - 300 * k, y - 226 * k, "ton téléphone", f.ou(32, 28), WHITE, q, "lm", fond=NOIR)


def scene_champ(c, t):
    v = p(t, quand(2, "Le courant tourne") + 0.3, 0.6)
    l = p(t, quand(2, "Et ça crée"), 1.2)
    s = p(t, quand(2, "Il change"))
    x, y, k = decor_coupe(c, t)
    batt = 0.38
    alt = abs(math.cos(t * 2.6)) if s else 1
    coupe(c, t, x, y, k, v * (0.55 + 0.45 * alt), 0.0, l, batt)
    noms_coupe(c, x, y, k)
    r = Repere(c, x, y, k)
    mot(c, x, y + 42 * k, "bobine 1", 25 * k, CUIVRE, 1, fond=(9, 18, 15))
    mot(c, x, y - 38 * k, "bobine 2", 25 * k, CUIVRE, 1, fond=(12, 20, 18))
    mot(c, x + 100 * k, y - 110 * k, "batterie", 28 * k, WHITE, 1, fond=NOIR)
    if s:                                                   # le courant alternatif, mesuré
        x1, x0, yy = f.X1, f.X1 - f.ou(330, 290), Y(0.06)
        boite(c, x0, yy - 34, x1, yy + f.ou(176, 150), fondu(TRAIT, s), fondu((8, 26, 20), s), 14, 3)
        ym = yy + 30
        trait(c, [(x0 + 16 + i * (x1 - x0 - 32) / 60, ym + 36 * math.sin(i * 0.42 - t * 9)) for i in range(61)], fondu(AMBRE, s), 5)
        mot(c, (x0 + x1) / 2, yy + f.ou(106, 92), "+ de 100 000", f.ou(36, 31), WHITE, s)
        mot(c, (x0 + x1) / 2, yy + f.ou(146, 124), "fois par seconde", f.ou(27, 24), MUTED, s)
    mot(c, f.X1, Y(f.ou(0.40, 0.385)), "champ magnétique", f.ou(36, 31), MAGN, p(t, quand(2, "un champ")), "rm", fond=NOIR)


def scene_reveil(c, t):
    b = p(t, quand(3, "il y fait naître"), 0.6)
    e = quand(3, "Un vrai")
    pc = min(0.97, 0.38 + max(0, t - e) * 0.13)
    x, y, k = decor_coupe(c, t)
    alt = 0.55 + 0.45 * abs(math.cos(t * 2.6))
    coupe(c, t, x, y, k, alt, b * alt, 1.0, pc)
    noms_coupe(c, x, y, k)
    r = Repere(c, x, y, k)
    mot(c, x, y + 42 * k, "bobine 1", 25 * k, CUIVRE, 1, fond=(9, 18, 15))
    mot(c, x, y - 38 * k, "bobine 2", 25 * k, mix(CUIVRE, WHITE, b), 1, fond=(12, 20, 18))
    mot(c, x, y - 110 * k, f"batterie {pc * 100:.0f} %", 28 * k, WHITE, 1, fond=NOIR)
    if b:
        yy = Y(f.ou(0.12, 0.10))
        mot(c, f.X1, yy, "un courant", f.ou(44, 37), CUIVRE, b, "rm")
        mot(c, f.X1, yy + f.ou(56, 46), "tout neuf", f.ou(44, 37), CUIVRE, b, "rm")
        xb, yb = r.P(248, -74)
        fleche(c, f.X1 - 60, yy + f.ou(100, 82), xb + 18, yb - f.ou(140, 120), fondu(CUIVRE, b), 6, 20)


def scene_faraday(c, t):
    q = p(t, DEBUTS[4] - 0.2, 0.5)
    R = f.ou(232, 196)
    cx, cy = f.W / 2, Y(f.ou(0.36, 0.38))
    a = p(t, quand(4, "avec un anneau"), 0.5)
    v = a * (0.5 + 0.5 * math.sin(t * 6))
    anneau_faraday(c, cx, cy, R, v, v * 0.8, q)
    for cote, xx in ((-1, cx - R * 1.84), (1, cx + R * 1.84)):   # les fils, jusqu'à la pile et à l'appareil
        for s in (-1, 1):
            bout = (xx, cy + s * R * 0.40) if cote < 0 else (xx, cy + s * R * 0.22)
            trait(c, [(cx + cote * R * 1.382, cy + s * R * 0.22), (cx + cote * R * 1.60, cy + s * R * 0.44), (xx, cy + s * R * 0.44), bout], fondu(mix((206, 128, 66), (255, 214, 150), v * (0.8 if cote > 0 else 1)), q), R * 0.04)
    # une pile d'un côté, une ampoule-témoin de l'autre : l'aiguille d'un appareil de mesure
    xg, xd = cx - R * 1.84, cx + R * 1.84
    r = Repere(c, xg, cy, R / 250, q)
    r.rect(-44, -80, 44, 80, 12, CORPS2, CLAIR, 5)
    r.rect(-20, -98, 20, -80, 4, CUIVRE)
    r.texte(0, -44, "+", 54, WHITE, display=True)
    r.texte(0, 44, "-", 54, WHITE, display=True)
    r = Repere(c, xd, cy, R / 250, q)
    r.rond(0, 0, 66, fond=(10, 28, 21), trait=CLAIR, larg=6)
    for i in range(7):
        g = math.radians(-150 + i * 20)
        r.ligne([(46 * math.cos(g), 46 * math.sin(g) + 8), (56 * math.cos(g), 56 * math.sin(g) + 8)], TRAIT, 4)
    g = math.radians(-90 + 46 * math.sin(t * 6) * a)
    r.ligne([(0, 24), (52 * math.cos(g), 24 + 52 * math.sin(g))], AMBRE, 6)
    r.rond(0, 24, 7, fond=WHITE)
    an = p(t, quand(4, "Michael Faraday"), 0.4)
    mot(c, cx, cy + 8, "1831", f.ou(110, 88), GREEN, an, display=True)
    y = Y(f.ou(0.74, 0.77))
    mot(c, cx, y, "Michael Faraday", f.ou(52, 44), WHITE, an, display=True)
    d = p(t, quand(4, "et deux fils"), 0.4)
    mot(c, cx - R * 1.02, cy + R * 1.18, "fil 1", f.ou(32, 28), CUIVRE, d)
    mot(c, cx + R * 1.02, cy + R * 1.18, "fil 2", f.ou(32, 28), CUIVRE, d)
    mot(c, cx, cy - R * 1.24, "anneau de fer", f.ou(32, 28), CLAIR, a)
    mot(c, cx, y + f.ou(76, 60), "les deux fils ne se touchent pas", f.ou(32, 28), MUTED, d)


def scene_face(c, t):
    """En haut, le téléphone tel qu'on le voit ; en bas, la même chose coupée en deux. On le soulève, puis on le décale."""
    a, b = quand(5, "Soulève"), quand(5, "Décale")
    leve = p(t, a + 0.15, 0.6) * (1 - p(t, b - 0.45, 0.5))
    g = p(t, b + 0.25, 1.1)
    d = g * 0.95
    lien = max(0.0, (2 / math.pi) * (math.acos(min(1, d)) - d * math.sqrt(max(0, 1 - d * d)))) ** 1.6 * max(0.0, 1 - leve * 1.8)
    en = lien > 0.10
    k = f.ou(0.74, 0.60)
    x, yc = f.X0 + 380 * k + 6, Y(f.ou(0.885, 0.895))
    dx = d * 400 * k
    # en haut
    R, larg = f.ou(236, 182), f.ou(268, 204)
    ys = Y(f.ou(0.27, 0.26))
    for i in range(2):
        socle(c, x, ys, R, PLONGEE, voyant=lien, fil=0)
        if not i and lien > 0:
            lueur(c, x, ys, R * 1.5, GREEN, 0.34 * lien)
    telephone_3d(c, Vue(x + dx, ys, PLONGEE, TOUR), larg, 2 + leve * f.ou(150, 105), ecran_charge(52, t, max(0.5, lien)) if en else ecran_veille(52), ombre=0)
    # en bas
    coupe(c, t, x, yc, k, 1.0, lien if en else 0.0, 0.8, 0.52, dx=dx, haut=leve * f.ou(120, 84), zmax=2.2)
    r = Repere(c, x, yc, k)
    r.texte(0, 42, "1", 40, AMBRE, display=True)
    Repere(c, x + dx, yc - leve * f.ou(120, 84), k).texte(0, -38, "2", 40, AMBRE, display=True)
    q = p(t, quand(5, "face à face"), 0.4) * (1 - p(t, a, 0.3))
    if q:                                                   # l'alignement
        for s in (-1, 1):
            for i in range(8):
                y0 = yc + (74 - i * 20) * k
                trait(c, [(x + s * 212 * k, y0), (x + s * 212 * k, y0 - 11 * k)], fondu(GREEN, q), 5)
    if g > 0.3:                                             # l'écart entre les deux centres
        y1 = yc + 142 * k
        z = p(t, b + 0.7, 0.4)
        fleche(c, x, y1, x + dx - 22, y1, fondu(RED, z), 6, 18)
        mot(c, x + dx + 20, y1, "décalé", f.ou(30, 26), RED, z, "lm")
    if leve > 0.5:
        z = min(1, leve * 2 - 1)
        mot(c, x + 316 * k, yc - 46 * k, "trop loin", f.ou(30, 26), RED, z, "lm")


def scene_chaud(c, t):
    v = p(t, quand(6, "se perd en chaleur"), 1.2)
    cy = Y(f.ou(0.64, 0.66))
    R, x = pose(c, t, cy, 0, 1.0, ecran_charge(62, t), mix(GREEN, (255, 120, 50), v), 0.32 + 0.26 * v)
    if v:                                                   # l'air tiède qui monte au-dessus du téléphone
        for i in range(5):
            x0 = x + 60 + (i - 2) * R * 0.34
            y0 = cy - R * (0.98 - 0.10 * abs(i - 2))
            n = 34
            pts = [(x0 + 15 * math.sin(j * 0.36 + t * 3.4 + i), y0 - j * f.ou(7.6, 5.4)) for j in range(n)]
            for j in range(n - 1):
                trait(c, pts[j:j + 2], fondu(mix((255, 150, 70), AMBRE, j / n), v * (1 - j / n) * min(1, (j + 1.5) / 4)), 7)
        mot(c, f.W / 2, Y(0.0), "un peu tiède : normal", f.ou(40, 34), AMBRE, p(t, quand(6, "C'est pour ça")))


def carte_bancaire(c, x, y, l, q):
    r = Repere(c, x, y, l / 300, q)
    r.rect(-150, -94, 150, 94, 16, (52, 40, 96), VIOLET_SOFT, 5)
    r.rect(-150, -66, 150, -30, 0, (14, 12, 26))
    r.rect(-122, -8, -72, 30, 7, AMBRE)
    r.ligne([(-122, 11), (-72, 11)], (120, 84, 26), 3)
    r.ligne([(-97, -8), (-97, 30)], (120, 84, 26), 3)
    for i in range(4):
        r.ligne([(-122 + i * 62, 60), (-76 + i * 62, 60)], (190, 176, 240), 9)


def piece(c, x, y, l, q):
    r = Repere(c, x, y, l / 200, q)
    r.rond(0, 0, 100, fond=(196, 146, 58), trait=(255, 214, 140), larg=6)
    for i in range(40):
        a = i * math.pi / 20
        r.ligne([(88 * math.cos(a), 88 * math.sin(a)), (95 * math.cos(a), 95 * math.sin(a))], (130, 92, 30), 3)
    r.rond(0, 0, 74, trait=(130, 92, 30), larg=4)
    r.texte(0, -6, "100", 66, (92, 62, 16), display=True)
    r.texte(0, 38, "FCFA", 24, (92, 62, 16))


def coque(c, x, y, h, q):
    """Une coque en métal, vue de dos : l'ouverture de la caméra, les vis, le reflet."""
    l = h / 2.1
    r = Repere(c, x - l / 2, y - h / 2, h / 420, q)
    r.rect(0, 0, 200, 420, 28, (112, 128, 134), (206, 220, 224), 7)
    for i in range(9):
        r.ligne([(24 + i * 19, 150), (24 + i * 19, 392)], mix((128, 146, 152), (184, 200, 206), 0.5 + 0.5 * math.sin(i * 0.9)), 9)
    r.rect(20, 20, 104, 110, 20, NOIR, (206, 220, 224), 5)
    for a, b in ((172, 26), (172, 394), (28, 394)):
        r.rond(a, b, 8, fond=(66, 78, 84), trait=(206, 220, 224), larg=3)


def scene_gestes(c, t):
    a, b, d, e = p(t, quand(7, "pose-le")), p(t, quand(7, "Retire")), p(t, quand(7, "ni carte")), p(t, quand(7, "ni pièce"))
    l, h = (f.X1 - f.X0 - 36) / 2, (f.h - 36) / 2
    cases = ((0, 0, a, "bien au centre", GREEN), (1, 0, b, "sans coque en métal", RED), (0, 1, d, "pas de carte", RED), (1, 1, e, "pas de pièce", RED))
    for i, j, q, nom, coul in cases:
        if not q:
            continue
        x0, y0 = f.X0 + i * (l + 36), Y(0) + j * (h + 36)
        boite(c, x0, y0, x0 + l, y0 + h, fondu(coul, q), fondu((9, 26, 20), q), 24, 5)
        X, Yy = x0 + l / 2, y0 + h * 0.44
        if i == 0 and j == 0:
            r = h * 0.25
            c.d.ellipse(c._p(X - r * 1.25, Yy - r * 1.25, X + r * 1.25, Yy + r * 1.25), fill=fondu(CORPS2, q), outline=fondu(CLAIR, q), width=4 * c.s)
            c.telephone(X, Yy, h * 0.74, q=q, contenu=lambda *e: ecran_charge(80, t)(c, *e) if q > 0.6 else None)
            trait(c, [(X, y0 + 12), (X, y0 + h * 0.06)], fondu(GREEN, q), 5)
        elif i == 1 and j == 0:
            coque(c, X, Yy, h * 0.70, q)
        elif i == 0:
            carte_bancaire(c, X, Yy, l * 0.68, q)
        else:
            piece(c, X, Yy, h * 0.46, q)
        z = p(t, quand(7, ("pose-le", "Retire", "ni carte", "ni pièce")[i + 2 * j]) + 0.35, 0.3)
        if coul == RED:
            croix(c, x0 + l - 48, y0 + 48, 20, fondu(RED, z), 10)
        else:
            coche(c, x0 + l - 52, y0 + 48, 20, fondu(GREEN, z), 10)
        mot(c, X, y0 + h * 0.90, nom, f.ou(31, 29), WHITE, q)


f.scenes = [scene_pose, scene_ouvre, scene_champ, scene_reveil, scene_faraday, scene_face, scene_chaud, scene_gestes]
f.instants = [(0, None, 0.4), (0, "et il se charge", 0.35), (0, "courant ?", 0.4), (1, "Ouvrons", 0.35), (1, "un fil", 0.35), (1, "une bobine", 0.6), (1, "Et dans ton", 0.4), (1, "deuxième", 0.5),
              (2, "Le courant", 0.9), (2, "sens plus", 0.4), (2, "magnétique", 0.7), (3, "atteint", 0.3), (3, "la batterie", 0.8), (4, "enroulés", 0.5),
              (5, "face à face", 0.6), (5, "ça s'arrête", 0.0), (5, "Décale", 0.7), (5, "s'effondre", 0.7), (6, "un peu", 0.5), (7, "pièce", 0.7)]

def bande_son(son):
    """Ambiance « le verre » : des verres frottés et des gouttes, et le ronronnement du socle."""
    q = quand
    contact = q(0, "et il se charge") + 0.15
    e = [(contact, son.touche(3) * 2.2), (contact + 0.08, son.reussite()), (q(0, "par où passe"), son.blip(64, 0.14))]
    e += [(DEBUTS[1] - 0.2, son.souffle(0.8, 1) * 0.6), (q(1, "il y a un fil"), son.souffle(0.6, 2) * 0.6), (q(1, "une bobine"), son.ping(79)), (q(1, "Et dans ton téléphone"), son.souffle(0.7, 3) * 0.6), (q(1, "il y en a une"), son.ping(84))]
    e += [(q(2, "Le courant tourne"), son.disjoncteur() * 0.6), (q(2, "Le courant tourne") + 0.1, son.bourdon(max(2, DEBUTS[3] - q(2, "Le courant tourne") - 0.4))), (q(2, "Et ça crée"), son.balayage(1.4, 300, 900))]
    e += [(q(3, "Ce champ"), son.balayage(1.2, 500, 1300)), (q(3, "il y fait naître"), son.etincelles(0.9)), (q(3, "Un vrai"), son.ping(84))] + [(q(3, "Un vrai") + 0.5 + 0.3 * i, son.blip(72 + 2 * i, 0.08) * 0.7) for i in range(6)]
    e += [(q(4, "Michael"), son.clochette(79)), (q(4, "avec un anneau"), son.lame(son.note(67), 0.9, 4) * 0.7), (q(4, "et deux fils"), son.clochette(84))]
    e += [(q(5, "face à face"), son.ping(79)), (q(5, "Soulève") + 0.3, son.extinction(0.9)), (q(5, "Décale") - 0.02, son.touche(5) * 2), (q(5, "Décale") + 0.3, son.rature(2, 0.7) * 0.6), (q(5, "la charge s'effondre"), son.descente(5))]
    e += [(q(6, "se perd en chaleur"), son.vapeur(1.6) * 0.7)]
    e += [(q(7, "pose-le"), son.reussite()), (q(7, "Retire"), son.metal_coince() * 0.7), (q(7, "ni carte"), son.buzzer(0.3)), (q(7, "ni pièce"), son.lame(son.note(91), 0.6, 6) * 0.6)]
    return son.musique_verre(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
