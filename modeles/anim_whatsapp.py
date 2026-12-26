"""Vidéo avec voix du 11 janvier 2027 : comment WhatsApp chiffre tes messages, et ce que ses serveurs voient vraiment.

    python modeles/anim_whatsapp.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « le voyage d'une bulle » (nouveau) : le même message du premier au dernier plan ; il passe par les vraies étapes
(les deux clés, le secret commun, le message brouillé, le serveur, le téléphone d'arrivée). Pas de logo.
Le texte brouillé est vraiment calculé à partir du message et d'une clé (SHA-256), il n'est pas tapé au hasard.
Faits : WhatsApp, « Encryption Overview » (30 octobre 2026) : les serveurs n'ont pas accès aux clés privées ; une clé par
message ; chiffré de l'appareil de l'un à l'appareil de l'autre ; vérification par QR code ou 60 chiffres. Aide WhatsApp
490592613091019 (la sauvegarde chiffrée de bout en bout est à activer pour une sauvegarde Google) et 820124435853543
(ouvrir la discussion, toucher le nom, puis « Chiffrement »). Exceptions non détaillées dans la vidéo : certaines
discussions avec des entreprises ou des assistants.
"""

import hashlib
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE  # noqa: E402
from dessins_da import lueur  # noqa: E402
from objets_da import CLAIR, CORPS, CORPS2, NOIR, TRAIT, Repere, cadenas, cle, serveurs  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Tu écris à Awa sur WhatsApp. Entre vous deux, il y a les serveurs de WhatsApp. Est-ce qu'ils peuvent lire ? Non. Et voici pourquoi.",
    "Dès l'installation, ton téléphone fabrique deux clés. Une clé publique, qu'il donne à tes contacts. Et une clé privée, qui ne sort jamais de chez toi.",
    "Ton téléphone combine ta clé privée avec la clé publique d'Awa. Le sien fait la même chose à l'envers. Et là, c'est magique : ils tombent sur le même secret.",
    "Avec ce secret, ton message devient illisible. Et pour le message suivant, la clé change. Une clé par message.",
    "Les serveurs font passer le paquet. Mais ils n'ont pas la clé : ils ne voient que du charabia. Chez Awa, le téléphone l'ouvre, et ton message réapparaît.",
    "Attention quand même. Si quelqu'un tient ton téléphone déverrouillé, il lit tout. Et ta sauvegarde, vérifie dans les réglages qu'elle est bien chiffrée.",
    "Tu veux être sûr que c'est bien Awa ? Dans la discussion, touche son nom, puis Chiffrement. Si vous avez les mêmes soixante chiffres, personne n'écoute au milieu.",
]
TITRES = ["Qui peut lire ça ?", "Deux clés chacun", "Le même secret", "Brouillé, à chaque fois", "Le serveur ne voit rien", "Les deux pièges", "Vérifie en 10 secondes"]
f = Film("2027-01-11-comment-whatsapp-chiffre", "whatsapp", "chiffrement", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
TOI, AWA, SECRET = GREEN, VIOLET_SOFT, AMBRE
MESSAGE = "On se voit à 18 h ?"
D_TOI, D_AWA, D_SECRET = (3, 6, 2, 5, 4), (6, 2, 5, 3, 1), (2, 5, 6, 3, 5)
SIGNES = "¤§#%&$@?¶µ£ß×÷±¬Ø¢Æ!*+=<>~^§"


def brouille(texte, cle_, n=None):
    """Le message brouillé : chaque signe dépend du texte et de la clé (SHA-256)."""
    h = hashlib.sha256(f"{cle_}|{texte}".encode()).digest() * 4
    return "".join(SIGNES[b % len(SIGNES)] for b in h[: n or len(texte)])


def bulle(c, x, y, l, texte, coul, taille=30, q=1.0, droite=True, fond=None, ferme=0.0, encre=WHITE, coches=False):
    """Une bulle de discussion, sa pointe, son texte sur une ou deux lignes. (x, y) = le coin haut gauche. Renvoie sa hauteur."""
    if q <= 0:
        return 0
    fo = c.mono(round(taille), 500)
    lignes = c.wrap(texte.replace(" ?", "\u00a0?"), fo, l - taille * 1.4)
    h = taille * 1.38 * len(lignes) + taille * 1.1
    fond = fond or mix((8, 24, 18), coul, 0.30)
    xb = x + l if droite else x
    s = 1 if droite else -1
    poly(c, [(xb - s * 4, y + h - taille * 1.1), (xb + s * taille * 0.55, y + h), (xb - s * taille * 1.1, y + h)], fondu(fond, q))
    c.d.rounded_rectangle(c._p(x, y, x + l, y + h), radius=taille * 0.62 * c.s, fill=fondu(fond, q))
    for i, li in enumerate(lignes):
        c.text((x + taille * 0.7, y + taille * (1.18 + 1.38 * i)), li, fo, fondu(encre, q), anchor="lm")
    if ferme:
        cadenas(c, x + l - taille * 1.0, y + h - taille * 0.9, taille * 0.95, fondu(SECRET, q * ferme), serrure=fond)
    if coches:
        for d in (0, taille * 0.28):
            trait(c, [(x + l - taille * 1.35 + d, y + h - taille * 0.46), (x + l - taille * 1.15 + d, y + h - taille * 0.27), (x + l - taille * 0.75 + d, y + h - taille * 0.72)], fondu((110, 190, 255), q), max(2, taille * 0.09))
    return h


def visage(c, x, y, r, coul, lettre):
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=mix((8, 24, 18), coul, 0.4), outline=coul, width=max(2, round(r * 0.1 * c.s)))
    c.text((x, y), lettre, c.display(max(10, round(r * 1.05))), WHITE, anchor="mm")


def discussion(nom, coul, dessin):
    """L'écran d'une discussion : l'en-tête avec la personne, puis `dessin(canvas, x0, y0, x1, y1)`, et la barre de saisie."""
    def d(c, x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        c.d.rectangle(c._p(x0, y0 + h * 0.02, x1, y0 + h * 0.115), fill=(14, 40, 31))
        visage(c, x0 + w * 0.15, y0 + h * 0.067, w * 0.075, coul, nom[0])
        c.text((x0 + w * 0.28, y0 + h * 0.067), nom, c.display(max(12, round(w * 0.098))), WHITE, anchor="lm")
        dessin(c, x0, y0 + h * 0.13, x1, y0 + h * 0.90)
        c.d.rounded_rectangle(c._p(x0 + w * 0.05, y0 + h * 0.915, x1 - w * 0.21, y0 + h * 0.975), radius=h * 0.03 * c.s, fill=(12, 34, 26), outline=(40, 86, 68), width=2 * c.s)
        r = w * 0.065
        X, Yy = x1 - w * 0.11, y0 + h * 0.945
        c.d.ellipse(c._p(X - r, Yy - r, X + r, Yy + r), fill=GREEN)
        poly(c, [(X - r * 0.4, Yy - r * 0.45), (X + r * 0.55, Yy), (X - r * 0.4, Yy + r * 0.45), (X - r * 0.2, Yy)], NOIR)
    return d


def deux_telephones(c, h, y, gauche, droite, q=1.0):
    l = h / 2.1
    xg, xd = f.X0 + l / 2 + 10, f.X1 - l / 2 - 10
    c.telephone(xg, y, h, q=q, contenu=lambda *e: gauche(c, *e))
    c.telephone(xd, y, h, q=q, contenu=lambda *e: droite(c, *e))
    return xg, xd, l


# ---------- les scènes ----------
def scene_qui(c, t):
    h = f.ou(700, 610)
    y = Y(f.ou(0.42, 0.42))
    vol = p(t, quand(0, "Entre vous"), 2.4)
    non = p(t, quand(0, "Non."), 0.3)
    l = h / 2.1
    taille = l * 0.085

    def g(cc, x0, y0, x1, y1):
        w = x1 - x0
        bulle(cc, x0 + w * 0.20, y0 + (y1 - y0) * 0.60, w * 0.72, MESSAGE, TOI, taille, coches=vol >= 1)

    def dr(cc, x0, y0, x1, y1):
        w = x1 - x0
        if vol >= 1:
            bulle(cc, x0 + w * 0.08, y0 + (y1 - y0) * 0.60, w * 0.72, MESSAGE, TOI, taille, droite=False, q=p(t, quand(0, "Entre vous") + 2.4, 0.3))

    ls = f.ou(196, 210)
    ys = y - ls * 0.70
    serveurs(c, f.W / 2, ys, ls, t)
    mot(c, f.W / 2, ys + ls * 1.4 + 46, "serveurs", f.ou(30, 28), WHITE)
    mot(c, f.W / 2, ys + ls * 1.4 + 84, "WhatsApp", f.ou(30, 28), MUTED)
    xg, xd, l = deux_telephones(c, h, y, discussion("Awa", AWA, g), discussion("Toi", TOI, dr))
    mot(c, xg, y + h / 2 + 46, "toi", f.ou(36, 32), TOI)
    mot(c, xd, y + h / 2 + 46, "Awa", f.ou(36, 32), AWA)
    if 0 < vol < 1:                                         # la bulle passe d'un téléphone à l'autre
        x = entre(xg + l * 0.05, xd - l * 0.55, vol)
        bulle(c, x, y + h * 0.17 - 90 * math.sin(math.pi * vol), l * 0.68, MESSAGE, TOI, taille)
    e = p(t, quand(0, "Est-ce qu'ils"), 0.4)
    if e:                                                   # l'œil sur les serveurs
        X, Yy, r = f.W / 2, ys - f.ou(96, 74), f.ou(82, 64)
        k = 1 - non
        pts = [(X - r + 2 * r * i / 24, Yy - r * 0.62 * math.sin(math.pi * i / 24) * (0.12 + 0.88 * k)) for i in range(25)]
        pts += [(X + r - 2 * r * i / 24, Yy + r * 0.62 * math.sin(math.pi * i / 24) * (0.12 + 0.88 * k)) for i in range(25)]
        poly(c, pts, fondu((226, 236, 231), e) if k > 0.3 else fondu(CORPS2, e))
        trait(c, pts + pts[:2], fondu(RED if non else CLAIR, e), 6)
        if k > 0.3:
            dx = r * 0.28 * math.sin(t * 2.2)
            c.d.ellipse(c._p(X + dx - r * 0.34, Yy - r * 0.34, X + dx + r * 0.34, Yy + r * 0.34), fill=fondu((40, 150, 110), e))
            c.d.ellipse(c._p(X + dx - r * 0.16, Yy - r * 0.16, X + dx + r * 0.16, Yy + r * 0.16), fill=NOIR)
        if non:
            mot(c, X, Yy - r * 1.15, "non", f.ou(52, 44), RED, non, display=True)


def scene_cles(c, t):
    h = f.ou(900, 760)
    l = h / 2.1
    cx, cy = f.X0 + l / 2 + 10, Y(0.02) + h / 2
    a, b = p(t, quand(1, "ton téléphone fabrique"), 0.6), None
    pub, pri = quand(1, "Une clé publique"), quand(1, "Et une clé privée")
    sort = p(t, quand(1, "qu'il donne"), 1.0)
    c.telephone(cx, cy, h, contenu=lambda *e: None)
    x0, x1 = cx - l * 0.40, cx + l * 0.40
    y1, y2 = cy - h * 0.20, cy + h * 0.18
    # la zone privée, un coffre dans le téléphone
    v = p(t, pri, 0.5)
    boite(c, x0, y2 - h * 0.15, x1, y2 + h * 0.17, fondu(mix(TRAIT, RED, v), a), fondu(mix((10, 30, 23), (34, 12, 14), v), a), 20, 5)
    lc = l * 0.58
    cle(c, cx - lc * 0.40, y2 - 6, lc, TOI, D_TOI, q=a, trou=(24, 16, 16) if v else NOIR)
    if v:
        mot(c, cx, y2 + h * 0.115, "ne sort jamais", f.ou(32, 28), RED, v)
        cadenas(c, x1 - 34, y2 - h * 0.15 + 38, 40, fondu(RED, v), serrure=(34, 12, 14))
    mot(c, cx, y2 - h * 0.195, "clé privée", f.ou(34, 30), WHITE, max(v, 0) if v else a * 0.0)
    # la clé publique : la même couleur, mais en contour, et des copies qui partent
    q = a
    pub_ = p(t, pub, 0.4)
    def publique(x, y, L, q):
        cle(c, x - L * 0.40, y, L, mix(TOI, WHITE, 0.55), (4, 2, 6, 3, 5), q=q)
    publique(cx, y1, lc, q)
    mot(c, cx, y1 - h * 0.10, "clé publique", f.ou(34, 30), WHITE, pub_)
    if sort:
        X = f.X1 - f.ou(150, 150)
        for i, (nom, coul) in enumerate((("Awa", AWA), ("Koffi", (120, 200, 255)), ("Maman", (255, 150, 120)))):
            u = p(t, quand(1, "qu'il donne") + i * 0.25, 0.8)
            if not u:
                continue
            yy = Y(0.10 + 0.30 * i)
            visage(c, X + 54, yy, f.ou(52, 44), fondu(coul, u) if u < 1 else coul, nom[0])
            mot(c, X + 54, yy + f.ou(86, 72), nom, f.ou(30, 27), WHITE, u)
            publique(entre(cx, X - 100, u), entre(y1, yy, u), f.ou(150, 140), 1.0)


def scene_secret(c, t):
    """Les deux téléphones, chacun avec sa clé privée et la clé publique de l'autre : le même secret des deux côtés."""
    a, b, s = quand(2, "ta clé privée"), quand(2, "Le sien fait"), quand(2, "ils tombent")
    lp = (f.X1 - f.X0 - 40) / 2
    hh = f.h * 0.97
    pub_toi, pub_awa = mix(TOI, WHITE, 0.55), mix(AWA, WHITE, 0.55)
    for i, (nom, coul, dents, autre, dautre, d) in enumerate((("toi", TOI, D_TOI, pub_awa, (1, 5, 2, 6, 3), a), ("Awa", AWA, D_AWA, pub_toi, (4, 2, 6, 3, 5), b))):
        x0 = f.X0 + i * (lp + 40)
        m = x0 + lp / 2
        q = p(t, d - 0.2) if i else 1.0
        if not q:
            continue
        boite(c, x0, Y(0), x0 + lp, Y(0) + hh, fondu(coul, q * 0.8), fondu((8, 24, 18), q), 34, 5)
        mot(c, m, Y(0.055), "chez toi" if not i else "chez Awa", f.ou(36, 32), coul, q)
        L = lp * 0.56
        u = p(t, d, 0.4)
        v = p(t, d + 1.0, 0.6)
        y1, y2, y3 = Y(0.20), Y(0.42), Y(0.78)
        z = p(t, s, 0.6)
        cle(c, m - L * 0.40, y1, L, coul, dents, q=u)
        mot(c, m, y1 + f.ou(84, 66), "ta clé privée" if not i else "sa clé privée", f.ou(27, 25), MUTED, u)
        mot(c, m, (y1 + y2) / 2 + f.ou(18, 14), "+", f.ou(60, 50), WHITE, v, display=True)
        cle(c, entre(f.X0 + f.W * (0.75 if not i else 0.0) - L * 0.4, m - L * 0.40, v), y2, L, autre, dautre, q=v)
        mot(c, m, y2 + f.ou(84, 66), "la publique d'Awa" if not i else "ta clé publique", f.ou(27, 25), MUTED, v)
        w = p(t, d + 1.9, 0.5)
        if w:                                               # les deux se combinent
            fleche(c, m, Y(0.545), m, Y(0.605), fondu(WHITE, w), 8)
            ro = math.sin(t * 3) * 0.0
            if z:
                lueur(c, m, y3, lp * 0.52, SECRET, 0.5 * z * (0.8 + 0.2 * math.sin(t * 5)))
            boite(c, x0 + 26, y3 - f.ou(120, 92), x0 + lp - 26, y3 + f.ou(130, 104), fondu(SECRET, w * (0.4 + 0.6 * z)), fondu((40, 30, 10), w), 22, 5)
            if z:
                L2 = lp * 0.64
                cle(c, m - L2 * 0.40, y3 - 20, L2, SECRET, D_SECRET, q=z, trou=(40, 30, 10))
                mot(c, m, y3 + f.ou(88, 70), "le secret", f.ou(32, 28), SECRET, z)
            else:
                mot(c, m, y3, "?", f.ou(110, 90), SECRET, w, display=True)
    if t > s + 0.5:
        e = p(t, s + 0.5, 0.4)
        X, Yy, r = f.W / 2, Y(0.78), f.ou(44, 38)
        c.d.ellipse(c._p(X - r, Yy - r, X + r, Yy + r), fill=fondu(SECRET, e))
        mot(c, X, Yy - 2, "=", f.ou(64, 54), NOIR, e, display=True)


def scene_brouille(c, t):
    u = quand(3, "ton message devient")
    k = p(t, u, 1.1)
    l = f.X1 - f.X0
    taille = f.ou(62, 54)
    n = int(k * len(MESSAGE) + 0.001)
    cle_y = Y(f.ou(0.06, 0.05))
    texte = brouille(MESSAGE, "cle1")[:n] + MESSAGE[n:]
    suite = p(t, quand(3, "Et pour le"), 0.5)
    if suite < 1:                                           # la bulle, en grand : la clé la balaie, les lettres se brouillent
        q = 1 - suite
        y = Y(0.26)
        fo = c.mono(taille, 500)
        lb = c.length(MESSAGE, fo) + taille * 1.6
        x = f.W / 2 - lb / 2
        hb = taille * 2.6
        fond = mix((8, 24, 18), mix(TOI, SECRET, k), 0.30)
        c.d.rounded_rectangle(c._p(x, y, x + lb, y + hb), radius=taille * 0.6 * c.s, fill=fondu(fond, q))
        poly(c, [(x + lb - 6, y + hb - taille), (x + lb + taille * 0.5, y + hb), (x + lb - taille, y + hb)], fondu(fond, q))
        pas = c.length("M", fo)
        for i, ch in enumerate(texte):
            fait = i < n
            c.text((x + taille * 0.8 + pas * (i + 0.5), y + hb / 2), ch, fo, fondu(SECRET if fait else WHITE, q), anchor="mm")
        X = x + taille * 0.8 + pas * n
        if 0 < k < 1:
            trait(c, [(X, y - 14), (X, y + hb + 14)], WHITE, 5)
        L = f.ou(250, 210)
        Xk = entre(x + L * 0.2, x + lb - L * 0.2, k)
        cle(c, Xk - L * 0.4, y - f.ou(150, 118), L, SECRET, D_SECRET, q=q)
        mot(c, f.W / 2, y + hb + f.ou(70, 54), "ce que tu écris" if k < 0.5 else "ce qui part de ton téléphone", f.ou(34, 30), WHITE if k < 0.5 else SECRET, q)
    if suite:
        cles = (("On se voit à 18 h ?", D_SECRET, SECRET), ("Oui, devant la pharmacie", (6, 3, 2, 6, 1), (255, 130, 110)), ("OK, j'arrive", (1, 4, 6, 2, 5), (120, 200, 255)))
        hr = f.h / 3
        for i, (m, dents, coul) in enumerate(cles):
            q = p(t, quand(3, "Et pour le") + i * 0.75, 0.45)
            if not q:
                continue
            y = Y(0) + hr * i + f.ou(20, 8)
            w = p(t, quand(3, "Et pour le") + i * 0.75 + 0.45, 0.6)
            n2 = int(w * len(m))
            ta = f.ou(34, 31)
            L = f.ou(230, 200)
            cle(c, f.X0 + L * 0.22, y + hr * 0.36, L, coul, dents, q=q)
            mot(c, f.X0 + L * 0.5, y + hr * 0.36 + f.ou(92, 70), f"clé n° {i + 1}", f.ou(29, 26), coul, q)
            xb = f.X0 + L + 50
            fo = c.mono(ta, 500)
            bulle(c, xb, y + hr * 0.10, f.X1 - xb - 18, m, TOI, ta, q=q)
            fleche(c, (xb + f.X1) / 2, y + hr * 0.10 + ta * 2.75, (xb + f.X1) / 2, y + hr * 0.10 + ta * 3.35, fondu(coul, w), 6, 16)
            bulle(c, xb, y + hr * 0.10 + ta * 3.9, f.X1 - xb - 18, brouille(m, f"cle{i + 1}")[:max(1, n2)], coul, ta, q=w, encre=coul, ferme=w)


def scene_serveur(c, t):
    """Le paquet traverse : la loupe montre ce que voit le serveur ; à l'arrivée, il s'ouvre."""
    ch = brouille(MESSAGE, "cle1")
    h = f.ou(560, 470)
    l = h / 2.1
    y = Y(0.0) + h / 2 + 8
    t0, t1 = DEBUTS[4] + 0.2, quand(4, "Mais ils")
    t2, t3 = quand(4, "Chez Awa") - 0.3, quand(4, "le téléphone l'ouvre")
    u = 0.5 * p(t, t0, max(0.5, t1 - t0)) + 0.5 * p(t, t2, max(0.4, t3 - t2))
    ouvert = p(t, t3 + 0.1, 0.8)
    taille = l * 0.088
    vide = lambda *a: None

    def dr(cc, x0, y0, x1, y1):
        if u >= 1:
            w = x1 - x0
            n = int(ouvert * len(MESSAGE))
            bulle(cc, x0 + w * 0.06, y0 + (y1 - y0) * 0.40, w * 0.76, MESSAGE[:n] + ch[n:], mix(SECRET, TOI, ouvert), taille, droite=False, encre=mix(SECRET, WHITE, ouvert))

    ls = f.ou(250, 220)
    ys = y - ls * 0.70
    trait(c, [(f.X0 + l, y), (f.X1 - l, y)], (40, 86, 68), 6)
    serveurs(c, f.W / 2, ys, ls, t)
    xg, xd, l = deux_telephones(c, h, y, discussion("Awa", AWA, lambda cc, x0, y0, x1, y1: bulle(cc, x0 + (x1 - x0) * 0.18, y0 + (y1 - y0) * 0.40, (x1 - x0) * 0.76, MESSAGE, TOI, taille)), discussion("Toi", TOI, dr))
    if 0 < u < 1:
        X = entre(xg, xd, u)
        lp, hp = f.ou(150, 132), f.ou(104, 92)
        boite(c, X - lp / 2, y - hp / 2, X + lp / 2, y + hp / 2, SECRET, (44, 33, 11), 16, 5)
        cadenas(c, X, y - 2, hp * 0.46, SECRET, serrure=(44, 33, 11))
    v = p(t, t1, 0.5)
    if v:                                                   # l'écran du serveur, en grand : du charabia
        x0, x1, y0, y1 = f.X0 + 20, f.X1 - 20, y + h / 2 + f.ou(60, 40), Y(1.0)
        fin = p(t, t3, 0.4)
        coul = mix(RED, TOI, fin)
        poly(c, [((xd if fin > 0.5 else f.W / 2) - 60, y + (h / 2 if fin > 0.5 else ls * 0.72)), ((xd if fin > 0.5 else f.W / 2) + 60, y + (h / 2 if fin > 0.5 else ls * 0.72)), (x1 - 90, y0), (x0 + 90, y0)], fondu((13, 32, 25), v))
        boite(c, x0, y0, x1, y1, fondu(coul, v), fondu((10, 26, 20), v), 24, 5)
        mot(c, x0 + 34, y0 + 46, "ce que voit le serveur" if fin < 0.5 else "ce que voit Awa", f.ou(32, 29), coul, v, "lm")
        n = int(ouvert * len(MESSAGE)) if fin > 0.5 else 0
        fo = c.mono(f.ou(66, 58), 500)
        pas = c.length("M", fo)
        X0 = f.W / 2 - pas * len(MESSAGE) / 2
        ym = (y0 + y1) / 2 + f.ou(24, 20)
        for i, a in enumerate(MESSAGE[:n] + ch[n:]):
            c.text((X0 + pas * (i + 0.5), ym), a, fo, fondu(WHITE if i < n else SECRET, v), anchor="mm")
        if fin < 0.5:                                       # la clé manque : son contour, vide
            mot(c, x1 - 34, y0 + 46, "pas de clé", f.ou(30, 27), MUTED, v, "rm")


def scene_pieges(c, t):
    a, b = p(t, quand(5, "Si quelqu'un"), 0.5), p(t, quand(5, "Et ta sauvegarde"), 0.5)
    lp = (f.X1 - f.X0 - 40) / 2
    h = min(f.h * 0.78, lp * 2.05)
    l = h / 2.1
    y = Y(0.0) + h / 2 + 6
    x1, x2 = f.X0 + lp / 2, f.X1 - lp / 2

    def ouvert(cc, X0, Y0, X1, Y1):
        w, hh = X1 - X0, Y1 - Y0
        ta = w * 0.078
        yy = Y0 + hh * 0.05
        for m, dr in ((MESSAGE, True), ("Oui, devant la pharmacie", False), ("OK, j'arrive", True)):
            yy += bulle(cc, X0 + w * (0.20 if dr else 0.06), yy, w * 0.74, m, TOI if dr else AWA, ta, droite=dr) + hh * 0.03

    def sauvegarde(cc, X0, Y0, X1, Y1):
        w, hh, m = X1 - X0, Y1 - Y0, (X0 + X1) / 2
        on = p(t, quand(5, "qu'elle est bien"), 0.4)
        mot(cc, m, Y0 + hh * 0.10, "Sauvegarde", w * 0.105, WHITE, display=True)
        # le nuage, et le cadenas qui se ferme
        k = w / 300
        Yc = Y0 + hh * 0.33
        for dx, dy, r in ((-58, 14, 42), (-12, -18, 60), (50, 2, 50), (0, 28, 38)):
            cc.d.ellipse(cc._p(m + (dx - r) * k, Yc + (dy - r) * k, m + (dx + r) * k, Yc + (dy + r) * k), fill=(70, 104, 91))
        cc.d.rounded_rectangle(cc._p(m - 98 * k, Yc + 6 * k, m + 98 * k, Yc + 58 * k), radius=26 * k * cc.s, fill=(70, 104, 91))
        cadenas(cc, m, Yc + 14 * k, 62 * k, mix(RED, GREEN, on), 1 - on, serrure=(30, 52, 44))
        yy = Y0 + hh * 0.60
        cc.d.rounded_rectangle(cc._p(X0 + w * 0.06, yy - hh * 0.075, X1 - w * 0.06, yy + hh * 0.075), radius=w * 0.05 * cc.s, fill=(14, 40, 31))
        mot(cc, X0 + w * 0.12, yy - hh * 0.025, "Chiffrée de", w * 0.068, WHITE, 1, "lm")
        mot(cc, X0 + w * 0.12, yy + hh * 0.025, "bout en bout", w * 0.068, WHITE, 1, "lm")
        xs = X1 - w * 0.20
        cc.d.rounded_rectangle(cc._p(xs - w * 0.075, yy - w * 0.045, xs + w * 0.075, yy + w * 0.045), radius=w * 0.045 * cc.s, fill=mix((70, 84, 78), GREEN, on))
        xr = entre(xs - w * 0.032, xs + w * 0.032, on)
        cc.d.ellipse(cc._p(xr - w * 0.036, yy - w * 0.036, xr + w * 0.036, yy + w * 0.036), fill=WHITE)

    if a:
        c.telephone(x1, y, h, q=a, contenu=lambda *e: discussion("Awa", AWA, ouvert)(c, *e) if a > 0.5 else None)
        cadenas(c, x1 + l * 0.40, y - h * 0.47, f.ou(76, 62), fondu(RED, a), 1.0)
        mot(c, x1, y + h / 2 + f.ou(58, 44), "déverrouillé :", f.ou(33, 29), RED, a)
        mot(c, x1, y + h / 2 + f.ou(104, 84), "on lit tout", f.ou(33, 29), RED, a)
    if b:
        c.telephone(x2, y, h, q=b, contenu=lambda *e: sauvegarde(c, *e) if b > 0.5 else None)
        on = p(t, quand(5, "qu'elle est bien"), 0.4)
        mot(c, x2, y + h / 2 + f.ou(58, 44), "sauvegarde :", f.ou(33, 29), mix(AMBRE, GREEN, on), b)
        mot(c, x2, y + h / 2 + f.ou(104, 84), "active l'option", f.ou(33, 29), mix(AMBRE, GREEN, on), b)


@lru_cache(maxsize=1)
def chiffres():
    r = random.Random(60)
    return ["".join(r.choice("0123456789") for _ in range(5)) for _ in range(12)]


def code_qr(c, x, y, l, q):
    """Un QR code illustratif (il n'ouvre rien) : trois repères et des modules."""
    n = 25
    k = l / n
    r = random.Random(8)
    c.d.rectangle(c._p(x - k, y - k, x + l + k, y + l + k), fill=fondu(WHITE, q))
    enc = fondu((8, 26, 20), q) if q > 0.99 else fondu((8, 26, 20), q)
    for i in range(n):
        for j in range(n):
            coin = (i < 8 and j < 8) or (i < 8 and j > n - 9) or (i > n - 9 and j < 8)
            if not coin and r.random() < 0.48:
                c.d.rectangle(c._p(x + j * k, y + i * k, x + (j + 1) * k + 0.4, y + (i + 1) * k + 0.4), fill=enc)
    for a, b in ((0, 0), (n - 7, 0), (0, n - 7)):
        c.d.rectangle(c._p(x + a * k, y + b * k, x + (a + 7) * k, y + (b + 7) * k), fill=enc)
        c.d.rectangle(c._p(x + (a + 1) * k, y + (b + 1) * k, x + (a + 6) * k, y + (b + 6) * k), fill=fondu(WHITE, q))
        c.d.rectangle(c._p(x + (a + 2) * k, y + (b + 2) * k, x + (a + 5) * k, y + (b + 5) * k), fill=enc)


def scene_verifie(c, t):
    e1, e2, e3 = quand(6, "touche son nom"), quand(6, "puis Chiffrement"), quand(6, "Si vous avez")
    ok = p(t, quand(6, "personne n'écoute"), 0.4)
    lp = (f.X1 - f.X0 - 40) / 2
    h = min(f.h * 0.86, lp * 2.06)
    l = h / 2.1
    y = Y(0.0) + h / 2 + 6

    def ecran(nom, coul, etape):
        def d(*e):
            X0, Y0, X1, Y1 = e
            w, hh, m = X1 - X0, Y1 - Y0, (X0 + X1) / 2
            if etape == 0:                                  # la discussion : on touche le nom
                discussion(nom, coul, lambda cc, a, b, cc1, dd: bulle(cc, a + w * 0.20, b + hh * 0.42, w * 0.74, MESSAGE, TOI, w * 0.078))(c, *e)
                z = p(t, e1, 0.3)
                if z:
                    r = w * (0.10 + 0.03 * math.sin(t * 8))
                    c.d.ellipse(c._p(X0 + w * 0.40 - r, Y0 + hh * 0.067 - r, X0 + w * 0.40 + r, Y0 + hh * 0.067 + r), outline=WHITE, width=4 * c.s)
            elif etape == 1:                                # la fiche : on touche « Chiffrement »
                visage(c, m, Y0 + hh * 0.17, w * 0.17, coul, nom[0])
                mot(c, m, Y0 + hh * 0.31, nom, w * 0.13, WHITE, display=True)
                for i, s in enumerate(("Médias", "Notifications", "Chiffrement", "Bloquer")):
                    yy = Y0 + hh * (0.45 + 0.115 * i)
                    vif = s == "Chiffrement"
                    c.d.rounded_rectangle(c._p(X0 + w * 0.06, yy - hh * 0.045, X1 - w * 0.06, yy + hh * 0.045), radius=w * 0.04 * c.s, fill=(18, 92, 66) if vif else (12, 34, 26), outline=GREEN if vif else None, width=3 * c.s)
                    mot(c, X0 + w * 0.13, yy, s, w * 0.072, WHITE if vif else MUTED, 1, "lm")
                    if vif:
                        cadenas(c, X1 - w * 0.16, yy, w * 0.075, GREEN, serrure=(18, 92, 66))
            else:                                           # le QR code et les 60 chiffres
                mot(c, m, Y0 + hh * 0.075, "Chiffrement", w * 0.10, WHITE, display=True)
                lq = w * 0.52
                code_qr(c, m - lq / 2, Y0 + hh * 0.15, lq, 1.0)
                for i, g in enumerate(chiffres()):
                    vu = p(t, e3 + 0.2 + i * 0.16, 0.2)
                    c.text((X0 + w * (0.17 + 0.22 * (i % 4)), Y0 + hh * (0.57 + 0.085 * (i // 4))), g, c.mono(max(11, round(w * 0.066)), 500), mix(MUTED, SECRET, vu), anchor="mm")
        return d

    etape = 0 if t < e2 - 0.1 else 1 if t < e2 + 1.3 else 2
    c.telephone(f.X0 + lp / 2, y, h, contenu=ecran("Awa", AWA, etape))
    q = p(t, e2 + 1.3, 0.4)
    if q:
        c.telephone(f.X1 - lp / 2, y, h, q=q, contenu=ecran("Toi", TOI, 2) if q > 0.6 else None)
    mot(c, f.X0 + lp / 2, y + h / 2 + f.ou(50, 40), "ton téléphone", f.ou(32, 28), TOI)
    mot(c, f.X1 - lp / 2, y + h / 2 + f.ou(50, 40), "celui d'Awa", f.ou(32, 28), AWA, q)
    if ok:
        X, Yy, r = f.W / 2, y + h * 0.36, f.ou(70, 58) * (1.2 - 0.2 * ok)
        lueur(c, X, Yy, r * 3, GREEN, 0.5 * ok)
        c.d.ellipse(c._p(X - r, Yy - r, X + r, Yy + r), fill=fondu(GREEN, ok))
        coche(c, X, Yy, r * 0.45, NOIR, 14)


f.scenes = [scene_qui, scene_cles, scene_secret, scene_brouille, scene_serveur, scene_pieges, scene_verifie]
f.instants = [(0, None, 0.2), (0, "peuvent lire", 0.3), (0, "voici", 0.2), (1, "fabrique", 0.8), (1, "tes contacts", 1.0), (1, "jamais", 0.3), (2, "avec la clé", 0.8), (2, "le même secret", 0.6),
              (3, "ton message", 0.55), (3, "illisible", 0.4), (3, "Une clé par", 0.9), (4, "charabia", 0.2), (4, "réapparaît", 0.7), (5, "lit tout", 0.2), (5, "chiffrée", 0.5), (6, "son nom", 0.5), (6, "Chiffrement", 0.6), (6, "au milieu", 0.5)]

def bande_son(son):
    """Ambiance « le secret » : un clavecin, des clés et des serrures."""
    q = quand
    e = [(q(0, "Tu écris") + 0.13 * i, son.touche(i) * 1.4) for i in range(8)] + [(q(0, "Entre vous"), son.souffle(1.6, 1) * 0.6), (q(0, "Non."), son.buzzer(0.4)), (q(0, "Est-ce qu'ils"), son.blip(64, 0.14))]
    e += [(q(1, "ton téléphone fabrique"), son.serrure(1)), (q(1, "Une clé publique"), son.clochette(84)), (q(1, "qu'il donne"), son.souffle(1.1, 2) * 0.6), (q(1, "Et une clé privée"), son.clochette(76)), (q(1, "ne sort jamais"), son.serrure(2))]
    e += [(q(2, "ta clé privée"), son.clochette(76)), (q(2, "avec la clé publique"), son.clochette(84)), (q(2, "Le sien fait"), son.clochette(79)), (q(2, "ils tombent"), son.etincelles())]
    e += [(q(3, "ton message devient"), son.glitch(0.5, 4)), (q(3, "ton message devient") + 0.6, son.serrure(3))] + [(q(3, "Et pour le") + 0.75 * i, son.serrure(4 + i) * 0.7) for i in range(3)]
    e += [(DEBUTS[4] + 0.2, son.souffle(1.6, 6) * 0.7), (q(4, "ils ne voient"), son.glitch(0.4, 8)), (q(4, "le téléphone l'ouvre"), son.serrure(9)), (q(4, "et ton message"), son.ping(84, 0.7))]
    e += [(DEBUTS[5], son.alerte_douce() * 0.8), (q(5, "il lit tout"), son.blip(55, 0.2)), (q(5, "qu'elle est bien"), son.serrure(10))]
    e += [(q(6, "touche son nom"), son.touche(20) * 2), (q(6, "puis Chiffrement"), son.touche(21) * 2)] + [(q(6, "Si vous avez") + 0.12 * i, son.tic(i)) for i in range(12)]
    e += [(q(6, "personne n'écoute"), son.reussite())]
    return son.musique_clavecin(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
