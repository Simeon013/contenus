"""Vidéo avec voix du 29 janvier 2027 : les empreintes cachées dans les images faites par IA.

    python modeles/anim_empreinte_ia.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Idée de Siméon (27/12/2026), à la suite de la vidéo du lion (20/1). Style « le scanner » (nouveau) : une ligne de lumière passe sur l'image et
révèle ce qu'on ne voit pas. La marque montrée est la nôtre, vraiment posée et vraiment retrouvée (modeles/marque_cachee.py) : la recette de SynthID
n'est pas publique, et c'est écrit à l'écran.
Faits, vérifiés le 27 décembre 2026 : OpenAI, « Advancing content provenance » (19/5/2026, mis à jour le 5/10/2026) et aide 8912793 (images de ChatGPT :
Content Credentials et SynthID ; l'étiquette se perd avec une capture d'écran ; la marque peut disparaître si l'image est très abîmée ; un
résultat négatif ne prouve rien) ; Google DeepMind, page SynthID (marque imperceptible, posée à la création ; SynthID Detector ouvert à tous :
Google et partenaires, dont OpenAI) ; blog Google, 10/12/2026 (le détecteur lit aussi les Content Credentials) ; C2PA (étiquette signée : outil, date).
FLUX.2 [klein], qui a fait nos lions, a tourné avec la bibliothèque diffusers : aucun filigrane dans son code, aucune étiquette dans le fichier.
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
import marque_cachee as marque  # noqa: E402
from anim_ia_image import cadre, image  # noqa: E402
from anim_photo_whatsapp import coller, vue  # noqa: E402
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE  # noqa: E402
from objets_da import CLAIR, CORPS, NOIR, TRAIT  # noqa: E402
from video_voix import AMBRE, Film, boite, coche, croix, entre, fleche, fondu, mix, mot, p, poly, trait  # noqa: E402

VOIX = [
    "Deux fois le même lion. Mais une des deux images porte une marque, cachée dedans. Tu la vois ? C'est normal. Elle est faite pour ne pas se voir.",
    "Quand une IA fabrique une image, elle peut changer un tout petit peu la couleur des points. Beaucoup trop peu pour ton œil.",
    "Mais si on montre seulement ces changements, en les grossissant… voilà la marque. Toi, tu ne la vois pas. Un logiciel, lui, sait la retrouver.",
    "Et elle est solide. On recadre l'image : la marque est toujours là. On la compresse : toujours là. Une capture d'écran : toujours là. Il faut vraiment abîmer l'image pour la perdre.",
    "La plus connue s'appelle SynthID. Google l'a créée, et aujourd'hui, les images de ChatGPT la portent aussi.",
    "Il existe aussi une étiquette, rangée dans le fichier : quel outil, quelle date. Très utile. Mais une simple capture d'écran, et elle disparaît.",
    "Pour vérifier une image, Google a un outil ouvert à tous : SynthID Detector. Tu envoies l'image, et il cherche les deux : la marque, et l'étiquette.",
    "Attention quand même. S'il ne trouve rien, l'image n'est pas forcément vraie. L'IA qui a fait ce lion ne met aucune marque. Une marque trouvée, c'est une réponse. Pas de marque… c'est encore une question.",
]
TITRES = ["Où est la marque ?", "1. Elle change presque rien", "2. La marque, grossie", "3. Elle est solide", "Elle s'appelle SynthID", "Et l'étiquette ?", "Vérifie toi-même", "Rien trouvé ? Méfiance"]
f = Film("2027-01-29-comment-empreinte-ia", "empreinte-ia", "ia", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
BLEU = (110, 200, 255)


@lru_cache(maxsize=1)
def paire():
    sans = image("lion-30")
    return sans, marque.poser(sans)


@lru_cache(maxsize=1)
def revelee():
    """La différence entre les deux images, grossie : du vert et du violet, selon le sens du changement."""
    sans, avec = (np.asarray(i, float) for i in paire())
    d = (avec - sans).mean(2) * 38
    r = np.zeros(d.shape + (3,))
    for k in range(3):
        r[..., k] = np.where(d > 0, d * GREEN[k] / 255, -d * (150, 90, 255)[k] / 255)
    return Image.fromarray(np.clip(r, 0, 255).astype("uint8"))


@lru_cache(maxsize=1)
def essais():
    """Les vraies mesures : pour chaque dégât, l'image obtenue et la force de la marque retrouvée."""
    return {nom: (im, marque.chercher(im, e)) for nom, (im, e) in marque.degats(paire()[1]).items()}


SEUIL = 7.0


def scanner(c, dessous, dessus, x0, y0, cote, u, bord=CLAIR, q=1.0):
    """`dessus` apparaît sous une ligne de lumière qui descend (`u` de 0 à 1)."""
    n = round(cote * c.s)
    im = dessous.resize((n, n), Image.LANCZOS)
    h = round(n * u)
    if h:
        im.paste(dessus.resize((n, n), Image.LANCZOS).crop((0, 0, n, h)), (0, 0))
    coller(c, im, x0, y0, x0 + cote, y0 + cote, 22, q, bord=bord, larg=4)
    if 0 < u < 1:
        y = y0 + cote * u
        trait(c, [(x0 + 4, y), (x0 + cote - 4, y)], WHITE, 6)
        for k in range(1, 9):
            trait(c, [(x0 + 4, y + k * 4), (x0 + cote - 4, y + k * 4)], fondu(GREEN, 0.55 - k * 0.06), 3) if y + k * 4 < y0 + cote - 4 else None


def jauge(c, x0, y, x1, v, q=1.0, h=26):
    """La force de la marque ; le trait blanc : le seuil au-dessous duquel ce n'est que du hasard."""
    if q <= 0:
        return
    plein = 40.0
    ok = v >= SEUIL
    c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=h / 2 * c.s, fill=fondu((28, 44, 38), q))
    xv = x0 + (x1 - x0) * min(1, v / plein)
    if xv - x0 > h:
        c.d.rounded_rectangle(c._p(x0, y, xv, y + h), radius=h / 2 * c.s, fill=fondu(GREEN if ok else RED, q))
    xs = x0 + (x1 - x0) * SEUIL / plein
    trait(c, [(xs, y - 7), (xs, y + h + 7)], fondu(WHITE, q), 4)


# ---------- les scènes ----------
def scene_deux(c, t):
    g = 24
    T = f.ou((f.X1 - f.X0 - g) / 2, 430)
    y0 = Y(f.ou(0.20, 0.12))
    q2 = p(t, DEBUTS[0] + 0.7, 0.5)
    sans, avec = paire()
    xg = f.W / 2 - T - g / 2
    for k, (im, q) in enumerate(((sans, 1), (avec, q2))):
        x = xg + k * (T + g)
        coller(c, im, x, y0, x + T, y0 + T, 22, q, bord=CLAIR)
        mot(c, x + T / 2, y0 + T + f.ou(66, 52), "AB"[k], f.ou(76, 62), WHITE, q, display=True)
    z = p(t, quand(0, "Tu la vois"), 0.3) * (1 - p(t, quand(0, "C'est normal"), 0.3))
    a = p(t, quand(0, "Tu la vois") - 0.2, 0.3)
    if a:                                                   # une loupe cherche, et ne trouve rien
        u = (t - quand(0, "Tu la vois")) * 0.8
        k = int(max(0, u)) % 2
        cx = xg + T * (0.5 + 0.28 * math.sin(u * 3.1)) + (T + g) * (0.5 + 0.5 * math.sin(u * 1.5 - 1.2))
        cy = y0 + T * (0.45 + 0.25 * math.cos(u * 2.3))
        R = f.ou(118, 100)
        cote2 = T
        quel = 0 if cx < f.W / 2 else 1
        px, py = (cx - (xg + quel * (T + g))) / cote2, (cy - y0) / cote2
        i, *_ = vue(paire()[quel], min(1, max(0, px)), min(1, max(0, py)), 90, 90, (round(2 * R * c.s),) * 2)
        coller(c, i, cx - R, cy - R, cx + R, cy + R, q=a, bord=AMBRE, larg=9, rond=True)
        b = 0.7071 * R
        trait(c, [(cx + b, cy + b), (cx + b + R * 0.62, cy + b + R * 0.62)], fondu(AMBRE, a), 20)
    e = p(t, quand(0, "Elle est faite"), 0.4)
    mot(c, f.W / 2, y0 + T + f.ou(200, 146), "la réponse : B", f.ou(46, 40), GREEN, e, display=True)


def scene_points(c, t):
    """Quelques points, vus de très près : leur valeur avant et après la marque."""
    sans, avec = (np.asarray(i) for i in paire())
    y, x, n = 268, 300, 6                                   # dans la crinière
    a, b = sans[y:y + n, x:x + n], avec[y:y + n, x:x + n]
    T = f.ou((f.X1 - f.X0 - 90) / 2, 380)
    k = T / n
    y0 = Y(f.ou(0.05, 0.02))
    v = p(t, quand(1, "elle peut changer"), 0.6)
    xg = f.W / 2 - T - 45
    for cote_, m, q in ((0, a, 1), (1, b, v)):
        x0 = xg + cote_ * (T + 90)
        for i in range(n):
            for j in range(n):
                coul = tuple(int(w) for w in m[i, j])
                c.d.rectangle(c._p(x0 + j * k + 2, y0 + i * k + 2, x0 + (j + 1) * k - 2, y0 + (i + 1) * k - 2), fill=fondu(coul, q))
                clair = sum(coul) > 330
                mot(c, x0 + (j + 0.5) * k, y0 + (i + 0.5) * k, str(coul[0]), f.ou(24, 21), (20, 16, 10) if clair else (240, 236, 226), q)
        mot(c, x0 + T / 2, y0 + T + f.ou(48, 38), ("avant", "après")[cote_], f.ou(34, 30), WHITE, q)
    fleche(c, f.W / 2 - 34, y0 + T / 2, f.W / 2 + 16, y0 + T / 2, fondu(WHITE, v), 8, 22)
    z = p(t, quand(1, "un tout petit peu"), 0.5)
    if z:                                                   # un seul point, comparé en grand
        i, j = max(((i, j) for i in range(n) for j in range(n)), key=lambda q: (abs(int(b[q][0]) - int(a[q][0])) == 3, -abs(q[0] - 2)))
        for s in (0, 1):
            x0 = xg + s * (T + 90)
            c.d.rectangle(c._p(x0 + j * k, y0 + i * k, x0 + (j + 1) * k, y0 + (i + 1) * k), outline=fondu(GREEN, z), width=6 * c.s)
        yb = y0 + T + f.ou(112, 84)
        l, h = f.X1 - f.X0, f.ou(230, 170)
        c.d.rectangle(c._p(f.X0, yb, f.X0 + l / 2, yb + h), fill=fondu(tuple(int(w) for w in a[i, j]), z))
        c.d.rectangle(c._p(f.X0 + l / 2, yb, f.X1, yb + h), fill=fondu(tuple(int(w) for w in b[i, j]), z))
        mot(c, f.X0 + l / 4, yb + h / 2, str(int(a[i, j][0])), f.ou(80, 64), WHITE, z, display=True, fond=NOIR)
        mot(c, f.X0 + 3 * l / 4, yb + h / 2, str(int(b[i, j][0])), f.ou(80, 64), WHITE, z, display=True, fond=NOIR)
        e = p(t, quand(1, "Beaucoup trop"), 0.4)
        mot(c, f.W / 2, yb + h + f.ou(56, 42), "deux couleurs différentes, côte à côte", f.ou(33, 29), GREEN, e)


def scene_revelee(c, t):
    cote = f.ou(900, 690)
    y0 = Y(0)
    a = quand(2, "en les grossissant") - 0.2
    u = min(1.0, max(0.0, (t - a) / 1.8))
    r = p(t, quand(2, "Toi, tu ne la vois"), 0.5) * (1 - p(t, quand(2, "Un logiciel"), 0.4))
    x0 = f.W / 2 - cote / 2
    dessus = Image.blend(revelee(), paire()[1], r) if r else revelee()
    scanner(c, paire()[1], dessus, x0, y0, cote, u, GREEN if u >= 1 else CLAIR)
    z = p(t, a + 1.6, 0.4)
    mot(c, f.W / 2, y0 + cote + f.ou(56, 42), "les changements, grossis 38 fois", f.ou(33, 29), GREEN, z)
    mot(c, f.W / 2, y0 + cote + f.ou(104, 80), "notre marque d'essai : celle de SynthID est secrète", f.ou(27, 25), MUTED, z)


def scene_solide(c, t):
    """Trois dégâts, trois vraies mesures ; puis un quatrième, et la marque est perdue."""
    lignes = (("recadrée", "On recadre", "recadrée"), ("compressée", "On la compresse", "compressée"), ("capture", "Une capture", "capture d'écran"), ("abîmée", "Il faut vraiment", "très abîmée"))
    e = f.ou(22, 16)
    T = (f.h - 3 * e) / 4 - f.ou(4, 2)
    for k, (cle, extrait, nom) in enumerate(lignes):
        d = quand(3, extrait)
        q = p(t, d - 0.05, 0.35)
        if not q:
            continue
        im, v = essais()[cle]
        y = Y(0) + k * (T + e)
        net = cle == "abîmée"
        n = round(T * c.s)
        coller(c, im.resize((n, n), Image.NEAREST if net else Image.LANCZOS), f.X0, y, f.X0 + T, y + T, 16, q, bord=GREEN if v >= SEUIL else RED)
        x = f.X0 + T + f.ou(40, 34)
        mot(c, x, y + T * 0.24, nom, f.ou(42, 36), WHITE, q, "lm", display=True)
        u = p(t, d + 0.5, 0.7)
        jauge(c, x, y + T * 0.46, f.X1, v * u, q, f.ou(28, 22))
        z = p(t, d + 1.0, 0.3)
        ok = v >= SEUIL
        (coche if ok else croix)(c, x + 16, y + T * 0.82, f.ou(15, 12), fondu(GREEN if ok else RED, z), 7)
        mot(c, x + f.ou(48, 40), y + T * 0.82, "marque retrouvée" if ok else "marque perdue", f.ou(31, 27), GREEN if ok else RED, z, "lm")


def scene_synthid(c, t):
    q = p(t, DEBUTS[4] - 0.1, 0.4)
    y = Y(f.ou(0.14, 0.12))
    mot(c, f.W / 2, y, "SynthID", f.ou(150, 126), GREEN, q, display=True)
    n = f.ou(64, 52)                                        # la marque, comme une trame derrière le nom
    a, b = p(t, quand(4, "Google l'a"), 0.4), p(t, quand(4, "les images de ChatGPT"), 0.4)
    l, g = (f.X1 - f.X0 - 28) / 2, 28
    h = f.ou(560, 440)
    y1 = Y(f.ou(0.32, 0.30))
    for k, (z, nom, sous, coul, im) in enumerate(((a, "Google", "l'a créée", BLEU, "elephant"), (b, "ChatGPT", "l'utilise aussi", AMBRE, "lion-c"))):
        if not z:
            continue
        x = f.X0 + k * (l + g)
        boite(c, x, y1, x + l, y1 + h, fondu(coul, z), fondu((9, 26, 20), z), 24, 4)
        T = l - f.ou(80, 150)
        xi, yi = x + (l - T) / 2, y1 + f.ou(40, 28)
        u = ((t - (DEBUTS[4])) * 0.42 + k * 0.3) % 1.5
        rev = revelee()
        base = image(im)
        r2 = Image.blend(base.resize((640, 640)), rev, 0.62)
        scanner(c, base, r2, xi, yi, T, min(1.0, u) if u < 1.0 else 0.0, coul, z)
        mot(c, x + l / 2, y1 + h - f.ou(100, 78), nom, f.ou(50, 42), coul, z, display=True)
        mot(c, x + l / 2, y1 + h - f.ou(46, 36), sous, f.ou(31, 27), WHITE, z)
    mot(c, f.W / 2, y1 + h + f.ou(70, 50), "images d'illustration", f.ou(26, 24), MUTED, b)


def scene_etiquette(c, t):
    """Le fichier et son étiquette ; puis une capture d'écran : la même image, sans rien."""
    T = f.ou(470, 370)
    x0, y0 = f.X0, Y(0.0)
    s = quand(5, "Mais une simple")
    lion = image("lion-30")
    coller(c, lion, x0, y0, x0 + T, y0 + T, 22, 1, bord=CLAIR)
    q = p(t, quand(5, "rangée dans"), 0.5)
    if q:                                                   # l'étiquette, attachée par un fil
        xe, ye, w, h = x0 + T + f.ou(36, 60), y0 + f.ou(70, 40), f.X1 - x0 - T - f.ou(36, 60), f.ou(330, 280)
        c.d.line([tuple(v * c.s for v in a) for a in ((x0 + T - 20, y0 + 36), (x0 + T + 20, y0 + 26), (xe + w * 0.5, ye + 26))], fill=fondu(CLAIR, q), width=4 * c.s, joint="curve")
        poly(c, [(xe + 34, ye), (xe + w - 34, ye), (xe + w, ye + 38), (xe + w, ye + h), (xe, ye + h), (xe, ye + 38)], fondu((226, 234, 229), q))
        c.d.ellipse(c._p(xe + w / 2 - 13, ye + 16, xe + w / 2 + 13, ye + 42), fill=NOIR)
        for k, (nom, val, d) in enumerate((("outil", "une IA", "quel outil"), ("date", "20/01, 08:23", "quelle date"), ("signature", "vérifiable", "quelle date"))):
            z = p(t, quand(5, d) + (0.5 if k == 2 else 0), 0.3)
            yy = ye + f.ou(92, 80) + k * f.ou(80, 66)
            mot(c, xe + 26, yy, nom, f.ou(24, 22), (96, 118, 108), z * q, "lm") if z else None
            mot(c, xe + 26, yy + f.ou(32, 28), val, f.ou(32, 28), (18, 40, 31), z * q, "lm") if z else None
    v = p(t, s, 0.4)
    if v:                                                   # la capture d'écran
        fl = max(0.0, 1 - abs(t - quand(5, "capture") - 0.15) / 0.18)
        yb = y0 + T + f.ou(110, 74)
        xb = f.X1 - T
        coller(c, lion, xb, yb, xb + T, yb + T, 22, v, bord=mix(CLAIR, WHITE, fl), larg=4 + 10 * fl)
        for sx in (0, 1):                                   # les coins du cadre de capture
            for sy in (0, 1):
                X, Yy = xb - 18 + sx * (T + 36), yb - 18 + sy * (T + 36)
                dx, dy = (1 - 2 * sx) * 52, (1 - 2 * sy) * 52
                trait(c, [(X + dx, Yy), (X, Yy), (X, Yy + dy)], fondu(WHITE, v), 7)
        fleche(c, x0 + T * 0.36, y0 + T + 24, x0 + T * 0.36, yb + T * 0.34, fondu(WHITE, v), 8, 24)
        mot(c, x0, yb + T * 0.56, "capture", f.ou(38, 34), WHITE, v, "lm")
        mot(c, x0, yb + T * 0.56 + f.ou(50, 42), "d'écran", f.ou(38, 34), WHITE, v, "lm")
        z = p(t, quand(5, "et elle disparaît"), 0.4)
        mot(c, x0, yb + T * 0.56 + f.ou(130, 104), "plus", f.ou(38, 34), RED, z, "lm")
        mot(c, x0, yb + T * 0.56 + f.ou(178, 144), "d'étiquette", f.ou(38, 34), RED, z, "lm")


def scene_verifie(c, t):
    """L'outil, redessiné en simple : on dépose l'image, il cherche les deux signaux."""
    w = f.X1 - f.X0
    h = f.ou(1060, 810)
    y0 = Y(0)
    boite(c, f.X0, y0, f.X1, y0 + h, CLAIR, (9, 22, 17), 28, 4)
    c.d.rounded_rectangle(c._p(f.X0 + 4, y0 + 4, f.X1 - 4, y0 + f.ou(96, 82)), radius=26 * c.s, fill=(16, 42, 32))
    mot(c, f.X0 + 40, y0 + f.ou(50, 43), "SynthID Detector", f.ou(42, 36), WHITE, p(t, quand(6, "SynthID"), 0.4), "lm", display=True)
    d = quand(6, "Tu envoies")
    T = f.ou(520, 380)
    xi, yi = f.W / 2 - T / 2, y0 + f.ou(136, 110)
    u = p(t, d, 0.7)
    for k in range(20):                                     # la zone de dépôt, en pointillés
        s = T / 20
        for a in ((xi + k * s, yi, xi + k * s + s * 0.55, yi), (xi + k * s, yi + T, xi + k * s + s * 0.55, yi + T), (xi, yi + k * s, xi, yi + k * s + s * 0.55), (xi + T, yi + k * s, xi + T, yi + k * s + s * 0.55)):
            trait(c, [a[:2], a[2:]], TRAIT, 4)
    if u:
        yy = entre(yi + f.ou(700, 520), yi, u)
        r = quand(6, "il cherche")
        v = min(1.0, max(0.0, (t - r) / 1.5))
        avec = paire()[1]
        scanner(c, avec, Image.blend(avec, revelee(), 0.6), xi, yy, T, v, GREEN if v >= 1 else CLAIR)
    for k, (nom, ex) in enumerate((("la marque cachée", "la marque, et"), ("l'étiquette du fichier", "l'étiquette."))):
        q = p(t, quand(6, ex), 0.35)
        y = yi + T + f.ou(74, 56) + k * f.ou(120, 92)
        boite(c, f.X0 + 40, y, f.X1 - 40, y + f.ou(98, 76), fondu(TRAIT, max(0.35, q)), fondu((12, 34, 26), max(0.35, q)), 18, 3)
        mot(c, f.X0 + 78, y + f.ou(49, 38), nom, f.ou(36, 31), WHITE, max(0.35, q), "lm")
        coche(c, f.X1 - 96, y + f.ou(49, 38), f.ou(20, 17), fondu(GREEN, q), 10)
    mot(c, f.X1 - 40, y0 + f.ou(50, 43), "écran simplifié", f.ou(25, 23), MUTED, 1, "rm")


def scene_mefiance(c, t):
    cote = f.ou(700, 520)
    y0 = Y(0)
    x0 = f.W / 2 - cote / 2
    lion = image("lion-30")
    r = DEBUTS[7] + 0.2
    u = min(1.0, max(0.0, (t - r) / 1.5))
    scanner(c, lion, lion, x0, y0, cote, u, RED if u >= 1 else CLAIR)
    q = p(t, r + 1.5, 0.3)
    if q:
        l, h = f.ou(470, 390), f.ou(92, 78)
        boite(c, f.W / 2 - l / 2, y0 + cote - h / 2, f.W / 2 + l / 2, y0 + cote + h / 2, fondu(RED, q), fondu((26, 9, 11), q), h / 2, 5)
        mot(c, f.W / 2, y0 + cote, "aucune marque", f.ou(42, 36), WHITE, q)
    e = p(t, quand(7, "L'IA qui a fait"), 0.4)
    mot(c, f.W / 2, y0 + cote + f.ou(104, 78), "et pourtant, c'est une IA qui l'a fait", f.ou(33, 29), AMBRE, e)
    for k, (ex, a, b, coul) in enumerate((("Une marque trouvée", "marque trouvée", "une réponse", GREEN), ("Pas de marque", "pas de marque", "encore une question", AMBRE))):
        z = p(t, quand(7, ex), 0.4)
        y = y0 + cote + f.ou(160, 122) + k * f.ou(122, 98)
        h = f.ou(104, 84)
        boite(c, f.X0, y, f.X1, y + h, fondu(coul, z), fondu((10, 28, 21), z), 20, 4)
        mot(c, f.X0 + 36, y + h / 2, a, f.ou(33, 30), WHITE, z, "lm")
        mot(c, f.X1 - 36, y + h / 2, b, f.ou(33, 30), coul, z, "rm")


f.scenes = [scene_deux, scene_points, scene_revelee, scene_solide, scene_synthid, scene_etiquette, scene_verifie, scene_mefiance]
f.instants = [(0, "Mais une", 0.6), (0, "Tu la vois", 0.6), (0, "pour ne pas", 0.4), (1, "la couleur", 0.6), (1, "ton œil", 0.4), (2, "grossissant", 0.4), (2, "voilà", 0.9), (3, "On la", 0.6),
              (3, "la perdre", 0.6), (4, "aussi", 0.3), (5, "quelle date", 0.7), (5, "disparaît", 0.5), (6, "Tu envoies", 1.0), (6, "l'étiquette.", 0.4), (7, "Attention", 1.9), (7, "une question", 0.5)]

if __name__ == "__main__":
    f.lancer(sys.argv[1:])
