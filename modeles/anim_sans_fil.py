"""Vidéo avec voix du 15 janvier 2027 : la charge sans fil, ou comment le courant passe sans contact.

    python modeles/anim_sans_fil.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « vue éclatée » (nouveau) : le téléphone couché sur son socle s'ouvre en couches ; les lignes du champ magnétique
sont calculées (le champ d'une boucle de courant), pas dessinées à la main.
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
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE  # noqa: E402
from dessins_da import lueur  # noqa: E402
from objets_da import CLAIR, CORPS, CORPS2, CUIVRE, NOIR, TRAIT, Repere, anneau_faraday, bobine, socle  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, incliner, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Tu poses ton téléphone, et il se charge. Pas de prise, pas de contact. Alors, par où passe le courant ?",
    "Ouvrons. Dans le socle, il y a un fil de cuivre enroulé en spirale : une bobine. Et dans ton téléphone, il y en a une deuxième.",
    "Le courant tourne dans la première bobine. Il change de sens plus de cent mille fois par seconde. Et ça crée, tout autour, un champ magnétique.",
    "Ce champ traverse la coque. Quand il atteint la deuxième bobine, il y fait naître un courant. Un vrai, qui part dans la batterie.",
    "Ça s'appelle l'induction. Michael Faraday l'a montrée en 1831, avec un anneau de fer et deux fils enroulés.",
    "Mais les deux bobines doivent être face à face, et presque collées. Décale ton téléphone… et la charge s'effondre.",
    "Au passage, une partie de l'énergie se perd en chaleur. C'est pour ça qu'il tiédit un peu.",
    "Donc, pose-le bien au centre. Retire la coque épaisse, ou en métal. Et ne laisse rien entre les deux : ni carte, ni pièce.",
]
TITRES = ["Par où passe le courant ?", "Deux bobines de cuivre", "Un champ invisible", "Il réveille l'autre bobine",
          "Une idée de 1831", "Face à face, ou rien", "Pourquoi il tiédit", "Les bons gestes"]
f = Film("2027-01-15-comment-charge-sans-fil", "sans-fil", "sans_fil", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
INCL = 0.30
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
    x0, x1, y0, y1 = 0, c.img.width, max(0, round((cy - zmax * R) * c.s)), min(c.img.height, round((cy + R * 0.75) * c.s))
    calque = Image.new("RGB", (x1 - x0, y1 - y0))
    d = ImageDraw.Draw(calque)
    for ligne in lignes():
        for s in (-1, 1):
            pts = [(cx + s * a * R, cy - b * R) for a, b in ligne]
            pas = 7
            for i in range(0, len(pts) - pas, pas):
                if pts[i][1] < cy - zmax * R or (dessous is False and pts[i][1] > cy + R * 0.55):
                    continue
                loin = math.hypot(pts[i][0] - cx, pts[i][1] - cy) / R
                vif = (0.42 + 0.58 * (((i / pas + phase) % 4) < 2)) * math.exp(-max(0, loin - 1.2) * 0.30) * min(1.0, (pts[i][1] - (cy - zmax * R)) / (R * 0.7))
                d.line([(a * c.s, b * c.s - y0) for a, b in pts[i:i + pas + 1]], fill=fondu(coul, q * vif * (0.6 + 0.4 * k * force)), width=round(6 * c.s), joint="curve")
    petit = calque.resize((calque.width // 4, calque.height // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3.2 * c.s)).resize(calque.size, Image.BILINEAR)
    boite_ = (x0, y0, x1, y1)
    c.img.paste(ImageChops.add(ImageChops.add(c.img.crop(boite_), petit), calque), boite_[:2])


# ---------- le téléphone couché ----------
def couche(c, cx, y, larg, contenu=None, q=1.0, ecran=(6, 22, 15), dos=False, ep=1.0, fuite=0.80, incl=0.52):
    """Le téléphone de référence, couché : son bas vers nous. (cx, y) = le milieu du bord avant ; `dos` : vu par le dos, transparent."""
    H = larg * 2.1
    prof = H * incl * 0.62
    e = larg * 0.055 * ep
    A = [(cx - larg * fuite / 2, y - prof), (cx + larg * fuite / 2, y - prof), (cx + larg / 2, y), (cx - larg / 2, y)]
    ray = larg * 0.13

    def pose(dy, plein, dessin):
        incliner(c, dessin, larg, H, [(a, b + dy) for a, b in A], q)

    def forme(g, marge=0.0):
        m = Image.new("L", g.img.size)
        ImageDraw.Draw(m).rounded_rectangle((marge * g.s, marge * g.s, g.img.width - 1 - marge * g.s, g.img.height - 1 - marge * g.s), radius=(ray - marge) * g.s, fill=255)
        return m

    def tranche(coul):
        def d(g):
            g.d.rectangle((0, 0, g.img.width, g.img.height), fill=coul)
            return forme(g)
        return d

    n = max(2, int(e / 1.5))
    for i in range(n, 0, -1):                               # l'épaisseur
        pose(e * i / n, True, tranche(CLAIR if i in (n,) else CORPS2))

    def dessus(g):
        w = larg
        g.d.rounded_rectangle(g._p(0, 0, w, H), radius=ray * g.s, fill=(10, 16, 13), outline=CLAIR, width=round(w / 75 * g.s))
        b = w * 0.045
        if not dos:
            g.d.rounded_rectangle(g._p(b, b, w - b, H - b), radius=(ray - b) * g.s, fill=ecran)
            if contenu:
                contenu(g, b, b, w - b, H - b)
            r = w * 0.028
            g.d.ellipse(g._p(w / 2 - r, b + w * 0.05, w / 2 + r, b + w * 0.05 + 2 * r), fill=(0, 0, 0))
        else:
            g.d.rounded_rectangle(g._p(b, b, w - b, H - b), radius=(ray - b) * g.s, fill=(12, 30, 23), outline=TRAIT, width=round(w / 130 * g.s))
            if contenu:
                contenu(g, b, b, w - b, H - b)
        return forme(g)

    pose(0, False, dessus)
    return A, prof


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


def bobine_dos(t, vif, transparent=True, phase=0.0, pc=None):
    """L'intérieur du téléphone vu en transparence : la bobine, et la batterie au-dessus."""
    def d(g, x0, y0, x1, y1):
        w, h, m = x1 - x0, y1 - y0, (x0 + x1) / 2
        yb = y0 + h * 0.56
        bobine(g, m, yb, w * 0.37, vif=vif, phase=phase)
        a = (m - w * 0.33, y0 + h * 0.07, m + w * 0.33, y0 + h * 0.27)
        g.d.rounded_rectangle(g._p(*a), radius=w * 0.05 * g.s, fill=NOIR, outline=CLAIR if pc else TRAIT, width=round(w * 0.018 * g.s))
        if pc is not None:
            i = w * 0.035
            g.d.rounded_rectangle(g._p(a[0] + i, a[1] + i, a[0] + i + (a[2] - a[0] - 2 * i) * pc, a[3] - i), radius=w * 0.03 * g.s, fill=GREEN)
        g.text((m, (a[1] + a[3]) / 2), "batterie", g.mono(max(12, int(w * 0.115)), 500), NOIR if pc and pc > 0.45 else WHITE, anchor="mm")
        trait(g, [(m, yb - w * 0.37), (m, a[3])], mix((206, 128, 66), (255, 206, 140), vif), w * 0.03)
        if vif > 0.2:
            for j in range(3):
                u = (j / 3 + t * 0.9) % 1
                y = entre(yb - w * 0.37, a[3], u)
                g.d.ellipse(g._p(m - w * 0.03, y - w * 0.03, m + w * 0.03, y + w * 0.03), fill=WHITE)
    return d


# ---------- les scènes ----------
def scene_pose(c, t):
    R = f.ou(385, 320)
    cy = Y(f.ou(0.66, 0.68))
    b = p(t, 0.25, 0.7)
    larg = f.ou(460, 380)
    socle(c, f.W / 2, cy, R, INCL, voyant=b, fil=210)
    v = p(t, 0.95, 0.5)
    if v:
        lueur(c, f.W / 2, cy - R * 0.15, R * 1.25, GREEN, 0.30 * v)
        socle(c, f.W / 2, cy, R, INCL, voyant=1, fil=210)
    y = cy + R * 0.30 - (1 - b) * f.ou(150, 110)
    couche(c, f.W / 2, y, larg, ecran_charge(34 + max(0, t - 1) * 0.8, t, v))
    q = p(t, quand(0, "par où passe"))
    if q:
        for s in (-1, 1):
            mot(c, f.W / 2 + s * R * 0.86, cy - R * 0.62, "?", f.ou(150, 120), AMBRE, q, display=True)


def eclate(c, t, u, vif1=0.0, vif2=0.0, ecart=1.0, pc=None, lignes_=0.0, phase=0.0, noms=(0, 0), chute=0.0):
    """Le socle ouvert en bas, le téléphone transparent au-dessus. `u` : l'ouverture."""
    R = f.ou(385, 320)
    cy = Y(0.80)
    larg = f.ou(460, 380)
    haut = entre(0, f.ou(500, 370), u) * ecart
    socle(c, f.W / 2, cy, R, INCL, voyant=vif1, fil=230, couvercle=1 - u)
    if u > 0.05:
        bobine(c, f.W / 2, cy - 2, R * 0.80, INCL, vif=vif1, phase=phase)
    if lignes_:
        champ(c, f.W / 2, cy - 6, R * 0.55, t, 1.0, lignes_, zmax=3.2)
        # la moitié avant de la bobine repasse devant les lignes
        bobine(c, f.W / 2, cy - 2, R * 0.80, INCL, vif=vif1, phase=phase)
    y = cy + R * 0.30 - haut
    couche(c, f.W / 2, y, larg, bobine_dos(t, vif2, phase=-phase, pc=pc) if u > 0.05 else ecran_charge(38, t), dos=u > 0.05)
    if lignes_ and haut > 60:                               # et les lignes traversent le téléphone
        champ(c, f.W / 2, cy - 6, R * 0.55, t, 1.0, lignes_ * 0.35, zmax=3.2)
    return R, cy, y, larg


def scene_ouvre(c, t):
    u = p(t, quand(1, "Ouvrons"), 1.0)
    R, cy, y, larg = eclate(c, t, u)
    a, b = p(t, quand(1, "un fil de cuivre")), p(t, quand(1, "il y en a une"))
    if a:
        mot(c, f.X0, cy - R * 0.44, "bobine 1", f.ou(38, 33), CUIVRE, a, "lm", fond=NOIR)
        mot(c, f.X0, cy - R * 0.44 + 44, "dans le socle", f.ou(27, 25), MUTED, a, "lm", fond=NOIR)
    if b:
        x = f.W / 2 + larg * 0.56
        yy = y - larg * 0.28
        mot(c, f.X1, yy - 20, "bobine 2", f.ou(38, 33), CUIVRE, b, "rm", fond=NOIR)
        mot(c, f.X1, yy + 26, "dans le", f.ou(27, 25), MUTED, b, "rm", fond=NOIR)
        mot(c, f.X1, yy + 60, "téléphone", f.ou(27, 25), MUTED, b, "rm", fond=NOIR)


def scene_champ(c, t):
    v = p(t, quand(2, "Le courant tourne"), 0.6)
    l = p(t, quand(2, "Et ça crée"), 1.2)
    alt = 0.18 * math.sin(t * 2.6) if t > quand(2, "Il change") else (t - DEBUTS[2]) * 0.12
    R, cy, y, larg = eclate(c, t, 1.0, vif1=v, lignes_=l, phase=alt)
    s = p(t, quand(2, "Il change"))
    if s:                                                   # le courant alternatif, mesuré
        x0, x1, yy = f.X0, f.X0 + f.ou(240, 216), Y(0.05)
        boite(c, x0, yy - 34, x1, yy + f.ou(152, 138), fondu(TRAIT, s), fondu((8, 26, 20), s), 14, 3)
        ym = yy + 26
        trait(c, [(x0 + 14 + i * (x1 - x0 - 28) / 60, ym + 32 * math.sin(i * 0.42 - t * 9)) for i in range(61)], fondu(AMBRE, s), 5)
        mot(c, (x0 + x1) / 2, yy + f.ou(92, 86), "+ de 100 000", f.ou(29, 26), WHITE, s)
        mot(c, (x0 + x1) / 2, yy + f.ou(126, 113), "fois/seconde", f.ou(25, 23), MUTED, s)
    if l:
        mot(c, f.X1, cy - R * 0.62, "champ", f.ou(34, 30), MAGN, l, "rm", fond=NOIR)
        mot(c, f.X1, cy - R * 0.62 + 42, "magnétique", f.ou(34, 30), MAGN, l, "rm", fond=NOIR)


def scene_reveil(c, t):
    b = p(t, quand(3, "il y fait naître"), 0.6)
    e = p(t, quand(3, "Un vrai"), 0.5)
    pc = min(1.0, 0.18 + max(0, t - quand(3, "Un vrai")) * 0.22) if e else 0.18
    ap = entre(1.0, 0.72, p(t, DEBUTS[3], 1.6))             # le téléphone redescend dans le champ
    eclate(c, t, 1.0, vif1=1.0, vif2=b, lignes_=1.0, phase=0.18 * math.sin(t * 2.6), ecart=ap, pc=pc)
    if b:
        mot(c, f.X1, Y(0.03), "un courant", f.ou(36, 31), CUIVRE, b, "rm")
        mot(c, f.X1, Y(0.03) + 44, "tout neuf", f.ou(36, 31), CUIVRE, b, "rm")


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
    """Vue de dessus : le téléphone glisse, la charge tombe."""
    g = p(t, quand(5, "Décale"), 1.5)
    R = f.ou(232, 196)
    cx, cy = f.X0 + R * 1.28, Y(0.46)
    dx = g * R * 1.22
    d = dx / (2 * R)                                         # la part des deux bobines encore face à face
    lien = max(0.0, (2 / math.pi) * (math.acos(min(1, d)) - d * math.sqrt(max(0, 1 - d * d)))) ** 2.0
    ph = t * 0.12
    c.d.ellipse(c._p(cx - R * 1.28, cy - R * 1.28, cx + R * 1.28, cy + R * 1.28), fill=CORPS, outline=CLAIR, width=4 * c.s)
    bobine(c, cx, cy, R * 0.98, vif=1.0, phase=ph)
    h = f.ou(850, 760)
    l = h / 2.1
    x0, x1, y0, y1 = cx + dx - l / 2, cx + dx + l / 2, cy - h * 0.52, cy + h * 0.48
    # le téléphone, transparent : seulement son contour et sa bobine
    zone = (max(0, round(x0 * c.s)), round(y0 * c.s), min(c.img.width, round(x1 * c.s)), round(y1 * c.s))
    m = Image.new("L", (zone[2] - zone[0], zone[3] - zone[1]))
    ImageDraw.Draw(m).rounded_rectangle((zone[0] and 0, 0, m.width - 1, m.height - 1), radius=l * 0.13 * c.s, fill=150)
    c.img.paste(Image.new("RGB", m.size, (8, 20, 16)), zone[:2], m)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=l * 0.13 * c.s, outline=CLAIR, width=6 * c.s)
    bobine(c, cx + dx, cy, R * 0.80, vif=lien, support=False, phase=-ph)
    # la puissance reçue
    X, ya, yb = f.X1 - 40, Y(0.10), Y(0.80)
    if g < 0.98 or True:
        c.d.rounded_rectangle(c._p(X - 34, ya, X + 34, yb), radius=16 * c.s, fill=NOIR, outline=CLAIR, width=4 * c.s)
        n = 12
        for i in range(n):
            y = yb - 14 - (i + 1) * (yb - ya - 24) / n
            on = i < round(lien * n)
            c.d.rounded_rectangle(c._p(X - 22, y + 5, X + 22, y + (yb - ya - 24) / n - 3), radius=5 * c.s, fill=mix(RED, GREEN, i / n * 1.4) if on else (22, 38, 32))
    mot(c, f.X1, yb + 50, "charge", f.ou(32, 28), WHITE, 1, "rm")
    mot(c, f.X1, yb + 94, "pleine" if lien > 0.8 else "faible" if lien > 0.12 else "presque rien", f.ou(32, 28), GREEN if lien > 0.8 else AMBRE if lien > 0.12 else RED, 1, "rm", fond=NOIR)


def scene_chaud(c, t):
    R = f.ou(385, 320)
    cy = Y(0.72)
    larg = f.ou(460, 380)
    v = p(t, quand(6, "se perd en chaleur"), 1.2)
    socle(c, f.W / 2, cy, R, INCL, voyant=1, fil=210)
    lueur(c, f.W / 2, cy - R * 0.15, R * 1.3, mix(GREEN, (255, 120, 50), v), 0.30 + 0.22 * v)
    socle(c, f.W / 2, cy, R, INCL, voyant=1, fil=210)
    A, prof = couche(c, f.W / 2, cy + R * 0.30, larg, ecran_charge(62, t))
    if v:                                                   # l'air tiède qui monte
        for i in range(5):
            x = f.W / 2 + (i - 2) * larg * 0.26
            y0 = cy - R * 0.45 - prof * 0.30
            n = 34
            pts = [(x + 15 * math.sin(j * 0.36 + t * 3.4 + i), y0 - j * f.ou(8.4, 6.4)) for j in range(n)]
            for j in range(n - 1):
                trait(c, pts[j:j + 2], fondu(mix((255, 150, 70), AMBRE, j / n), v * (1 - j / n) * min(1, (j + 1.5) / 4)), 7)
        mot(c, f.W / 2, Y(0.02), "un peu tiède : normal", f.ou(40, 34), AMBRE, p(t, quand(6, "C'est pour ça")))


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
            c.telephone(X, Yy, h * 0.74, q=q, contenu=lambda u, v, w, z: (bobine(c, (u + w) / 2, Yy, h * 0.13, vif=1, phase=t * 0.2, q=q)))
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
f.instants = [(0, None, 1.4), (0, "courant ?", 0.4), (1, "en spirale", 0.5), (1, "deuxième", 0.6), (2, "sens plus", 0.4), (2, "magnétique", 0.7), (3, "atteint", 0.5), (3, "la batterie", 0.8),
              (4, "Faraday", 0.4), (4, "enroulés", 0.5), (5, "face à face", 0.4), (5, "Décale", 0.7), (5, "s'effondre", 1.0), (6, "un peu", 0.5), (7, "ou en métal", 0.4), (7, "pièce", 0.7)]

if __name__ == "__main__":
    f.lancer(sys.argv[1:])
