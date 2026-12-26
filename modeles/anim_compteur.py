"""Vidéo avec voix du 13 janvier 2027 : comment un compteur prépayé sait combien il te reste.

    python modeles/anim_compteur.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « l'objet et son intérieur » (nouveau) : le vrai compteur à clavier, redessiné d'après la photo publiée par la SBEE,
qu'on utilise, puis qu'on ouvre. Les codes affichés sont inventés.
Faits : SBEE, « Types de compteurs » (crédits d'énergie achetés d'avance, « le compteur déduit l'énergie consommée
jusqu'à ce que le crédit soit épuisé ») ; STS Association (codes chiffrés, tapés au clavier, utilisables par le seul
compteur prévu, une seule fois) ; Eskom, « Prepayment Operation » (20 chiffres ; le crédit ajouté est en kWh ; à zéro, le
compteur coupe) ; Clou Global (identifiant unique gardé en mémoire, code déjà utilisé refusé).
Le compteur béninois a bien un clavier (photo SBEE) ; les pages lues de la SBEE ne donnent pas le nombre de chiffres du
code : la voix dit donc « une longue suite de chiffres ».
"""

import math
import random
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE  # noqa: E402
from dessins_da import lueur  # noqa: E402
from objets_da import CLAIR, CORPS, CORPS2, CUIVRE, NOIR, TRAIT, Repere, ampoule, cadenas, cle, compteur, fer, sept_segments, serveurs, ventilo  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Tu tapes une longue suite de chiffres sur ton compteur, et la lumière revient. Mais comment il sait combien tu as payé ? Personne ne l'a appelé.",
    "La réponse est dans le code. Quand tu paies, un ordinateur le fabrique, exprès pour ton compteur. Dedans, il cache le nombre de kilowattheures.",
    "Ton compteur, lui, a la clé dans sa mémoire. Il ouvre le code, et il lit deux choses : l'énergie achetée, et un numéro unique.",
    "Ce numéro, il s'en souvient. Retape le même code : refusé. Essaie-le chez le voisin : refusé aussi.",
    "Ensuite, il compte à l'envers. L'ampoule fait descendre le crédit tout doucement. Le ventilateur, un peu plus. Le fer à repasser… beaucoup plus vite.",
    "Et à zéro ? À l'intérieur, un interrupteur s'ouvre. Le courant ne passe plus. Jusqu'au prochain code.",
    "Donc, avant de payer, vérifie bien ton numéro de compteur. Si tu te trompes d'un chiffre, tu risques de payer la lumière d'un autre.",
]
TITRES = ["Comment il sait ?", "Tout est dans le code", "Il a la clé", "Un code, une seule fois", "Il compte à l'envers", "À zéro, il coupe", "Vérifie ton numéro"]
f = Film("2027-01-13-comment-compteur", "compteur", "compteur", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
CODE = "58204719360284175936"                              # inventé


def groupes(code):
    return [code[i:i + 4] for i in range(0, 20, 4)]


def scene_lumiere(c, t):
    on = p(t, quand(0, "et la lumière"), 0.35)
    n = int(max(0, (t - 0.3) / (quand(0, "et la lumière") - 0.45)) * 20)
    touche = CODE[n % 20] if n < 20 and (t * 8) % 1 < 0.7 else ">" if 20 <= n and t < quand(0, "et la lumière") + 0.25 else None
    larg = f.ou(500, 384)
    cx = f.X0 + larg / 2 + 6
    if on:                                                  # la lueur éclaire toute la scène, derrière les objets
        lueur(c, f.X1 - 170, Y(0.34), f.ou(560, 470), AMBRE, 0.34 * on)
    tape = CODE[max(0, n - 5):n] if n < 20 else ""
    pos = compteur(c, cx, Y(0.0) + 6, larg, "12.4", touche=touche, voyant=0.5 + 0.5 * math.sin(t * 9) if on else 0,
                   message=tape if n < 20 and tape else None if on else "-----")
    x, h = f.X1 - 170, f.ou(330, 270)
    trait(c, [(x, f.F["haut"] - 30), (x, Y(0.18))], CLAIR, 6)
    ampoule(c, x, Y(0.18), h, on)
    if touche:                                              # le doigt qui tape
        X, Yy = pos[touche]
        c.d.ellipse(c._p(X - 26, Yy - 22, X + 26, Yy + 22), outline=GREEN, width=5 * c.s)
    q = p(t, quand(0, "Mais comment"))
    if q:
        mot(c, x, Y(0.66), "12,4 kWh", f.ou(58, 48), AMBRE, q, display=True)
        mot(c, x, Y(0.66) + 62, "qui lui a dit ?", f.ou(33, 29), WHITE, q)


def scene_code(c, t):
    """L'achat : le téléphone paie, les serveurs mettent l'énergie dans un code, le code sort en reçu."""
    h = f.ou(470, 380)
    cxp = f.X0 + h / 4.2 + 8
    paye = p(t, quand(1, "Quand tu paies"))

    def ecran(x0, y0, x1, y1):
        m, w = (x0 + x1) / 2, x1 - x0
        mot(c, m, y0 + (y1 - y0) * 0.16, "Électricité", w * 0.105, MUTED)
        mot(c, m, y0 + (y1 - y0) * 0.33, "5 000", w * 0.21, WHITE, display=True)
        mot(c, m, y0 + (y1 - y0) * 0.44, "FCFA", w * 0.11, MUTED)
        c.d.rounded_rectangle(c._p(x0 + w * 0.1, y0 + (y1 - y0) * 0.60, x1 - w * 0.1, y0 + (y1 - y0) * 0.75), radius=14 * c.s, fill=mix((22, 92, 66), GREEN, paye))
        if paye > 0.5:
            coche(c, m, y0 + (y1 - y0) * 0.675, w * 0.07, NOIR, 8)
        else:
            mot(c, m, y0 + (y1 - y0) * 0.675, "Payer", w * 0.12, WHITE)

    c.telephone(cxp, Y(0.04) + h / 2, h, contenu=ecran)
    lo = f.ou(560, 484)                                     # des serveurs, pas un PC portable : c'est là que le code est fabriqué (Siméon, 26/12)
    fab = quand(1, "un ordinateur")
    o = p(t, fab, 0.5)
    cxo, lb = f.X1 - lo / 2 - 2, lo * 0.47
    cache = p(t, quand(1, "Dedans"), 0.6)
    if o:
        fleche(c, cxp + h / 4.2 + 16, Y(0.16), cxo - lo / 2 - 24, Y(0.16), fondu(GREEN, o), 7)
        yb = Y(0.03)
        for s in (-1, 1):
            serveurs(c, cxo + s * (lo - lb) / 2, yb, lb, t * 1.6 + s, o, rangs=8)
        hb = lb * 1.8
        x0, x1, y0, y1 = cxo - lo * 0.46, cxo + lo * 0.46, yb + hb * 0.50, yb + hb * 0.93
        boite(c, x0, y0, x1, y1, fondu(GREEN, o), fondu((6, 22, 16), o), 16, 4)
        w = x1 - x0
        mot(c, cxo, y0 + (y1 - y0) * 0.19, "compteur 0451 7752 647", w * 0.052, MUTED, o)
        r = random.Random(int(t * 14))
        fini = t > quand(1, "exprès")
        for i, g in enumerate(groupes(CODE)):
            x, yy = cxo + (i % 3 - 1) * w * 0.29 + (w * 0.145 if i > 2 else 0), y0 + (y1 - y0) * (0.48 if i < 3 else 0.78)
            mot(c, x, yy, g if fini else "".join(r.choice("0123456789") for _ in range(4)), w * 0.095, GREEN if fini else (60, 130, 100), o, display=True)
        mot(c, cxo, yb + hb + f.ou(34, 26), "les serveurs", f.ou(30, 26), WHITE, o)
    # le reçu, qu'on regarde à travers
    v = p(t, quand(1, "exprès"), 0.8)
    if v:
        x0, x1 = f.X0 + 40, f.X1 - 40
        y0 = Y(f.ou(0.60, 0.62))
        hh = f.h * f.ou(0.36, 0.37) * v
        pts = [(x0, y0), (x1, y0), (x1, y0 + hh)]
        dents = 30
        pts += [(x1 - (x1 - x0) * i / dents, y0 + hh + (14 if i % 2 else 0)) for i in range(dents + 1)]
        poly(c, pts, (224, 234, 229))
        if v > 0.75:
            encre = (18, 44, 34)
            mot(c, (x0 + x1) / 2, y0 + 44, "TON CODE", 28, (92, 116, 106))
            pas = (x1 - x0 - 60) / 5
            for i, g in enumerate(groupes(CODE)):
                mot(c, x0 + 30 + pas * (i + 0.5), y0 + f.ou(116, 104), g, f.ou(56, 58), encre, display=True)
            if cache:                                       # caché dedans : l'énergie
                y = y0 + f.ou(168, 146)
                yb = y0 + hh - 30
                c.d.rounded_rectangle(c._p(x0 + 40, y, x1 - 40, yb), radius=18 * c.s, fill=mix((224, 234, 229), (12, 40, 30), cache))
                m = (y + yb) / 2
                X = (x0 + x1) / 2
                poly(c, [(X - 200 + a * 1.0, m + b * 1.0) for a, b in ((8, -46), (-26, 8), (-2, 8), (-14, 46), (26, -12), (2, -12), (20, -46))], fondu(AMBRE, cache))
                mot(c, X - 140, m, "34,2 kWh", f.ou(80, 70), AMBRE, cache, "lm", display=True)


def scene_cle(c, t):
    """À l'intérieur du compteur : le code est un coffret fermé, la clé l'ouvre."""
    ouvre = p(t, quand(2, "Il ouvre"), 0.7)
    lc = f.ou(420, 330)
    cx = f.X0 + lc / 2 + 6
    compteur(c, cx, Y(0.03), lc, message="-----" if not ouvre else None, affiche="34.2", coffret=False, voyant=0.0)
    # la mémoire, qu'on tire hors du compteur
    x0, x1, y0, y1 = cx + lc / 2 + 60, f.X1, Y(0.03), Y(0.03) + lc * 1.0
    m = (x0 + x1) / 2
    k = p(t, quand(2, "a la clé"), 0.5)
    if k:
        poly(c, [(cx + lc * 0.40, Y(0.03) + lc * 0.95), (x0, y0 + 20), (x0, y1 - 20)], fondu((14, 40, 31), k))
        boite(c, x0, y0, x1, y1, fondu(GREEN, k), fondu((8, 24, 18), k), 20, 4)
        n = 7
        for i in range(n):                                  # les pattes de la puce
            yy = y0 + (y1 - y0) * (i + 0.7) / (n + 0.4)
            trait(c, [(x1, yy), (x1 + 16, yy)], fondu(GREEN, k), 5)
        mot(c, m, y0 + 42, "sa mémoire", f.ou(30, 27), GREEN, k)
        u = p(t, quand(2, "Il ouvre") - 0.5, 0.6)
        cle(c, m - (x1 - x0) * 0.24, (y0 + y1) / 2 + 24, (x1 - x0) * 0.62, AMBRE, q=k * (1 - 0.72 * u))
    # le code, coffret fermé puis ouvert
    yb0, yb1 = Y(f.ou(0.60, 0.61)), Y(1.0)
    boite(c, f.X0, yb0, f.X1, yb1, mix(AMBRE, GREEN, ouvre), (12, 28, 22), 24, 5)
    pas = (f.X1 - f.X0 - 40) / 5
    if ouvre < 1:
        for i, g in enumerate(groupes(CODE)):
            mot(c, f.X0 + 20 + pas * (i + 0.5), yb0 + 62, g, f.ou(60, 56), mix(AMBRE, (12, 28, 22), ouvre), 1, display=True)
        cadenas(c, f.W / 2, (yb0 + yb1) / 2 + f.ou(70, 56), f.ou(130, 104), mix(AMBRE, (12, 28, 22), ouvre ** 3), ouvre, serrure=(12, 28, 22))
        u = p(t, quand(2, "Il ouvre") - 0.5, 0.6)
        if u:
            cle(c, entre(m, f.W / 2 - 250, u) - 40, (yb0 + yb1) / 2 + f.ou(80, 64), 210, mix((12, 28, 22), AMBRE, u * (1 - ouvre ** 3)), trou=(12, 28, 22))
    a, b = p(t, quand(2, "l'énergie achetée")), p(t, quand(2, "et un numéro"))
    mi = f.W / 2
    ym = (yb0 + yb1) / 2
    if a:
        X = (f.X0 + mi) / 2
        poly(c, [(X + dx * 1.35, ym - 62 + dy * 1.35) for dx, dy in ((8, -46), (-26, 8), (-2, 8), (-14, 46), (26, -12), (2, -12), (20, -46))], fondu(AMBRE, a))
        mot(c, X, ym + 50, "34,2 kWh", f.ou(64, 54), WHITE, a, display=True)
        mot(c, X, ym + 112, "l'énergie achetée", 28, AMBRE, a)
    if b:
        X = (mi + f.X1) / 2
        trait(c, [(mi, yb0 + 40), (mi, yb1 - 40)], fondu(TRAIT, b), 3)
        # un ticket numéroté, avec ses encoches
        boite(c, X - 120, ym - 104, X + 120, ym - 14, fondu(VIOLET_SOFT, b), fondu((28, 22, 48), b), 14, 4)
        for s in (-1, 1):
            c.d.ellipse(c._p(X + s * 120 - 14, ym - 73, X + s * 120 + 14, ym - 45), fill=(12, 28, 22))
        mot(c, X, ym - 59, "n° 8 213", f.ou(42, 38), VIOLET_SOFT, b, display=True)
        mot(c, X, ym + 50, "unique", f.ou(64, 54), WHITE, b, display=True)
        mot(c, X, ym + 112, "jamais deux fois le même", f.ou(26, 25), VIOLET_SOFT, b)


def scene_refus(c, t):
    lc = f.ou(400, 330)
    y = Y(f.ou(0.16, 0.13))
    a, b = quand(3, "Retape"), quand(3, "Essaie-le")
    ra, rb = quand(3, "refusé."), quand(3, "refusé aussi")
    for i, (cx, d, r, nom) in enumerate(((f.X0 + lc / 2 + 10, a, ra, "chez toi"), (f.X1 - lc / 2 - 10, b, rb, "chez le voisin"))):
        q = p(t, d - 0.2) if i else 1.0
        if not q:
            continue
        saisie = d < t < r
        n = int((t - d) / max(0.1, r - d) * 20)
        rouge = t > r
        g = CODE[max(0, n - 5):n] or "-----"
        clign = 0.5 + 0.5 * math.sin(t * 14)
        pos = compteur(c, cx, y, lc, "34.2" if not i else "7.8", touche=CODE[n % 20] if saisie else None, voyant=clign if rouge else 0.0, q=q, coffret=False,
                       message=g if saisie else None, coul=None if not rouge else (232, 128, 118))
        mot(c, cx, y - f.ou(44, 36), nom, f.ou(36, 32), WHITE, q)
        z = p(t, r, 0.3)
        if z:
            X, Yy = pos["ecran"]
            rr = lc * 0.12 * (1.3 - 0.3 * z)
            c.d.rounded_rectangle(c._p(X - lc * 0.35, Yy - lc * 0.15, X + lc * 0.35, Yy + lc * 0.15), radius=8 * c.s, fill=(232, 128, 118))
            croix(c, X, Yy, rr, (110, 14, 20), 13)
            mot(c, cx, y + lc * 1.41 + f.ou(56, 44), "déjà utilisé" if not i else "pas son code", f.ou(36, 32), RED, z)
    m = p(t, DEBUTS[3] + 0.1)
    if t < a:                                               # il se souvient : le ticket entre dans la mémoire
        X = f.X1 - lc / 2 - 10
        yy = y + lc * 0.5
        boite(c, X - 130, yy - 48, X + 130, yy + 48, fondu(VIOLET_SOFT, m), fondu((28, 22, 48), m), 14, 4)
        mot(c, X, yy, "n° 8 213", 46, VIOLET_SOFT, m, display=True)
        s = p(t, quand(3, "il s'en souvient"))
        mot(c, X, yy + 96, "noté", f.ou(38, 34), GREEN, s)
        if s:
            coche(c, X - 84, yy + 94, 14, fondu(GREEN, s), 7)


# la puissance choisie pour l'illustration : une ampoule 10 W, un ventilateur 50 W, un fer 1 000 W
def scene_compte(c, t):
    ta, tv, tf = quand(4, "L'ampoule"), quand(4, "Le ventilateur"), quand(4, "Le fer à")
    credit = 34.2
    for d, v in ((ta, 0.10), (tv, 0.45), (tf, 5.2)):
        credit -= max(0, t - d) * v
    credit = max(0.4, credit)
    vit = 0.10 * (t > ta) + 0.45 * (t > tv) + 5.2 * (t > tf)
    phase = max(0, t - ta) * 1.2 + max(0, t - tv) * 1.8 + max(0, t - tf) * 7
    lc = f.ou(470, 380)
    cx = f.X0 + lc / 2 + 4
    y = Y(f.ou(0.10, 0.06))
    pos = compteur(c, cx, y, lc, f"{credit:.1f}", voyant=1.0 if phase % 1 < 0.4 and t > ta else 0.0, coffret=False)
    X, Yy = pos["voyant"]
    if phase % 1 < 0.4 and t > ta:
        lueur(c, X, Yy, 46, RED, 0.8)
    mot(c, cx, y + lc * 1.41 + 50, "il descend", f.ou(36, 32), mix(GREEN, RED, min(1, vit / 3)), p(t, ta))
    # les appareils branchés, chacun au bout de son fil
    xb = f.X1 - f.ou(170, 150)
    xf = cx + lc / 2 + f.ou(46, 56)
    ys = [Y(0.13), Y(0.48), Y(0.85)]
    for i, (d, yy, v, nom) in enumerate(((ta, ys[0], 1, "un peu"), (tv, ys[1], 2, "plus"), (tf, ys[2], 7, "beaucoup"))):
        q = p(t, d - 0.15)
        if not q:
            continue
        ya = yy - f.ou(97, 80) if i == 0 else yy + f.ou(128, 102) if i == 1 else yy - f.ou(40, 36)
        pts = [(cx + lc / 2 + 4, y + lc * 1.25), (xf, y + lc * 1.25), (xf, ya), (xb if i == 0 else xb - 40 if i == 1 else xb - f.ou(160, 138), ya)]
        trait(c, pts, fondu((70, 104, 90), q), 8)
        lon = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        for j in range(v * 2):                              # le courant : d'autant plus dense que l'appareil consomme
            s = ((j / (v * 2) + t * (0.25 + 0.05 * v)) % 1.0) * sum(lon)
            for (a, b), l in zip(zip(pts, pts[1:]), lon):
                if s <= l:
                    x, yp = entre(a[0], b[0], s / l), entre(a[1], b[1], s / l)
                    c.d.ellipse(c._p(x - 7, yp - 7, x + 7, yp + 7), fill=fondu(AMBRE, q))
                    break
                s -= l
        if i == 0:
            ampoule(c, xb, yy - f.ou(95, 78), f.ou(200, 160), q)
        elif i == 1:
            ventilo(c, xb, yy + f.ou(140, 112), f.ou(290, 230), t, q, q)
        else:
            fer(c, xb - f.ou(130, 112), yy + f.ou(56, 46), f.ou(260, 224), 0.6 + 0.4 * math.sin(t * 6), q)


def interrupteur(c, x, y, l, ferme, t, q=1.0):
    """Le relais, en vrai : une bobine, une lame de cuivre, deux contacts."""
    r = Repere(c, x, y, l / 400, q)
    r.rect(-200, -150, 200, 150, 22, (9, 24, 18), TRAIT, 5)
    a = entre(-0.42, 0.0, ferme)
    r.ligne([(-260, 30), (-120, 30)], CUIVRE, 18)
    r.ligne([(120, 30), (260, 30)], CUIVRE, 18)
    L = 226
    r.ligne([(-112, 22), (-112 + L * math.cos(a), 22 + L * math.sin(a))], (250, 196, 130), 16)
    r.rond(-112, 26, 19, fond=(96, 128, 114), trait=CLAIR, larg=5)
    r.rond(112, 26, 17, fond=CUIVRE, trait=CLAIR, larg=5)
    xb, yb = -112 + L * math.cos(a), 22 + L * math.sin(a)
    r.rond(xb, yb, 14, fond=(255, 214, 160))
    r.rect(-60, 70, 60, 126, 6, (52, 74, 65), CLAIR, 4)      # la bobine qui l'actionne
    for i in range(9):
        r.ligne([(-48 + i * 12, 70), (-48 + i * 12, 126)], (206, 128, 66), 6)
    return r


def scene_coupe(c, t):
    credit = max(0.0, 1.2 - (t - DEBUTS[5]) * 1.4)
    zero = credit <= 0
    o = p(t, quand(5, "un interrupteur"), 0.35)
    code = quand(5, "Jusqu'au prochain code")
    re = p(t, code + 0.5, 0.3)
    ferme = max(1 - o, re)
    lc = f.ou(400, 310)
    cx = f.X0 + lc / 2 + 6
    y = Y(0.02)
    vif = 1.0 if ferme > 0.95 else 0.0
    compteur(c, cx, y, lc, "20.0" if re > 0.5 else f"{credit:.1f}", coffret=False, voyant=0.0 if vif == 0 else float(t * 3 % 1 < 0.4), coul=(232, 128, 118) if zero and re < 0.5 else None)
    xa, h = f.X1 - f.ou(170, 160), f.ou(330, 260)
    trait(c, [(xa, f.F["haut"] - 30), (xa, Y(0.10))], CLAIR, 6)
    ampoule(c, xa, Y(0.10), h, vif)
    i = p(t, quand(5, "À l'intérieur"), 0.5)
    if i:
        yb = Y(f.ou(0.80, 0.77))
        l = f.ou(560, 440)
        X = f.W / 2
        poly(c, [(cx - lc * 0.36, y + lc * 1.40), (cx + lc * 0.36, y + lc * 1.40), (X + l * 0.5, yb - l * 0.375), (X - l * 0.5, yb - l * 0.375)], fondu((11, 31, 24), i))
        trait(c, [(f.X0, yb + 30 * l / 400), (X - l * 0.6, yb + 30 * l / 400)], fondu(CUIVRE, i), 18 * l / 400)
        trait(c, [(X + l * 0.6, yb + 30 * l / 400), (f.X1, yb + 30 * l / 400)], fondu(CUIVRE, i), 18 * l / 400)
        interrupteur(c, X, yb, l, ferme, t, i)
        n = 16
        for j in range(n):                                  # le courant qui arrive, et qui s'arrête à l'ouverture
            u = (j / n + t * 0.35) % 1
            x = entre(f.X0, f.X1, u)
            bloque = ferme < 0.95
            if bloque and x > X - l * 0.28:
                continue
            c.d.ellipse(c._p(x - 8, yb + 30 * l / 400 - 8, x + 8, yb + 30 * l / 400 + 8), fill=fondu(WHITE if not bloque else (150, 130, 110), i))
        mot(c, X, yb + l * 0.375 + f.ou(44, 36), "ouvert : plus rien ne passe" if ferme < 0.5 else "fermé : le courant passe", f.ou(34, 30), RED if ferme < 0.5 else GREEN, i)


def scene_numero(c, t):
    e = p(t, quand(6, "Si tu te trompes"), 0.4)
    bon, faux = "0451 7752 647", "0451 7752 847"
    lc = f.ou(330, 262)
    y = Y(f.ou(0.44, 0.42))
    h2 = f.ou(300, 236)
    # le champ à remplir
    yb = Y(0.02)
    boite(c, f.X0, yb, f.X1, yb + f.ou(250, 200), mix(GREEN, RED, e), (8, 26, 20), 24, 5)
    mot(c, f.W / 2, yb + 48, "numéro de compteur", f.ou(32, 28), MUTED)
    n = len(bon)
    vu = bon if t < quand(6, "Si tu te trompes") else faux
    k = min(n, int((t - DEBUTS[6]) * 9)) if t < quand(6, "Si tu te trompes") else n
    pas = (f.X1 - f.X0 - 90) / n
    for i, ch in enumerate(vu[:k]):
        d = e and ch != bon[i]
        mot(c, f.X0 + 45 + pas * (i + 0.5), yb + f.ou(152, 124), ch, f.ou(84, 74), RED if d else WHITE, display=True)
        if d:
            trait(c, [(f.X0 + 45 + pas * (i + 0.15), yb + f.ou(208, 172)), (f.X0 + 45 + pas * (i + 0.85), yb + f.ou(208, 172))], RED, 6)
    for i, (cx, nom) in enumerate(((f.X0 + lc / 2 + 16, "ton compteur"), (f.X1 - lc / 2 - 16, "celui d'un autre"))):
        ok = p(t, quand(6, "vérifie bien") + 0.8) * (1 - e) if i == 0 else e
        X = cx + (lc * 0.0)
        r = f.ou(116, 92)
        ampoule(c, cx, y - f.ou(134, 108), f.ou(120, 100), ok)
        compteur(c, cx, y, lc, "34.2" if ok > 0.5 else "0.0", coffret=False, voyant=ok * (t * 3 % 1 < 0.4), coul=None if ok > 0.5 else (112, 132, 122))
        mot(c, cx, y + lc * 1.41 + f.ou(44, 36), nom, f.ou(32, 28), WHITE)
        z = p(t, quand(6, "vérifie bien") + 0.5, 0.6) if i == 0 else p(t, quand(6, "tu risques"), 0.6)
        if (i == 0 and z and not e) or (i == 1 and z):
            fleche(c, f.W / 2, yb + f.ou(268, 214), entre(f.W / 2, cx + (90 if i == 0 else -90), z), entre(yb + f.ou(268, 214), y - f.ou(70, 50), z), GREEN if i == 0 else RED, 8)


f.scenes = [scene_lumiere, scene_code, scene_cle, scene_refus, scene_compte, scene_coupe, scene_numero]
f.instants = [(0, None, 0.0), (0, "longue suite", 0.6), (0, "Personne", 0.4), (1, "tu paies", 0.7), (1, "un ordinateur", 0.7), (1, "kilowattheures", 0.5), (2, "clé dans", 0.4), (2, "le code, et", 0.1),
              (2, "unique", 0.6), (3, "souvient", 0.6), (3, "aussi", 0.6), (4, "doucement", 0.3), (4, "plus vite", 0.6), (5, "s'ouvre", 0.4), (5, "prochain", 1.2), (6, "vérifie bien", 1.5), (6, "d'un autre", 0.6)]

def bande_son(son):
    """Ambiance « la maison » : une kalimba, une calebasse, et les bruits du compteur."""
    q = quand
    on = q(0, "et la lumière")
    e = [(0.3 + i * (on - 0.45) / 20, son.blip(76 + (i * 5) % 7, 0.06) * 0.7) for i in range(20)] + [(on, son.disjoncteur()), (on + 0.1, son.reussite()), (q(0, "Mais comment"), son.blip(64, 0.14))]
    e += [(q(1, "Quand tu paies"), son.ping(84)), (q(1, "Dedans"), son.serrure(1))] + [(q(1, "un ordinateur") + 0.11 * i, son.touche(i) * 1.3) for i in range(12)]
    e += [(q(2, "a la clé"), son.clochette(79)), (q(2, "Il ouvre"), son.serrure(2)), (q(2, "l'énergie achetée"), son.ping(79)), (q(2, "et un numéro"), son.ping(84))]
    e += [(q(3, "refusé."), son.buzzer(0.45)), (q(3, "refusé aussi"), son.buzzer(0.45)), (q(3, "il s'en souvient"), son.serrure(3))]
    ta, tv, tf, fin = q(4, "L'ampoule"), q(4, "Le ventilateur"), q(4, "Le fer à"), DEBUTS[5] - 0.4
    e += [(ta, son.disjoncteur() * 0.4), (tv, son.souffle_ventilateur(max(1.5, tf - tv)) * 0.9), (tf, son.vapeur(1.4))]
    t, i = ta, 0
    while t < fin:                                          # le compteur tique, de plus en plus vite
        e.append((t, son.tic(i) * 1.6))
        t, i = t + (0.5 if t < tv else 0.28 if t < tf else 0.09), i + 1
    e += [(q(5, "un interrupteur"), son.disjoncteur() * 1.2), (q(5, "un interrupteur") + 0.1, son.extinction(1.2))] + [(q(5, "Jusqu'au prochain code") + 0.09 * i, son.blip(76 + (i * 5) % 7, 0.06) * 0.7) for i in range(10)]
    e += [(DEBUTS[6] + 0.11 * i, son.tic(i)) for i in range(11)] + [(q(6, "vérifie bien") + 0.8, son.reussite()), (q(6, "Si tu te trompes"), son.buzzer(0.4)), (q(6, "tu risques"), son.descente(4))]
    return son.musique_kalimba(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
