"""Vidéo avec voix du 29 janvier 2027 : les empreintes cachées dans les images faites par IA.

    python modeles/anim_empreinte_ia.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Idée de Siméon (27/12/2026), à la suite de la vidéo du lion (20/1). L'introduction dit d'abord pourquoi ces marques existent (Siméon : « introduire
calmement… il est difficile de connaître le vrai du faux »). La rue, la maison et l'oiseau de gauche sont faits par IA (FLUX.2 [klein]), l'oiseau
de droite est la vraie photo de la NASA. Style « le scanner » (nouveau) : une ligne de lumière passe sur l'image et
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
    "Aujourd'hui, une IA fabrique une image en quelques secondes. Et ces images sont de plus en plus réalistes. Regarde ces deux oiseaux. L'un est une vraie photo. L'autre n'a jamais existé. Lequel ?… C'est celui de gauche.",
    "Et c'est un vrai problème. Une fausse photo d'inondation peut faire peur à tout un quartier. Une fausse maison à louer peut te faire perdre ton argent. À l'œil, on ne sait plus ce qui est vrai.",
    "Alors, des entreprises qui créent ces IA ont eu une idée : cacher une marque dans leurs images. Comme ça, on peut savoir d'où elles viennent. Voici deux fois le même lion. Un seul porte la marque. Tu la vois ? Non. Et c'est fait exprès.",
    "Pour la cacher, on change un tout petit peu la couleur des points. Beaucoup trop peu pour ton œil.",
    "Mais si on montre seulement ces changements, en les grossissant… voilà la marque. Toi, tu ne la vois pas. Un logiciel, lui, sait la retrouver.",
    "Et elle est solide. On recadre l'image, on la compresse, on fait une capture d'écran : elle est toujours là. Il faut vraiment abîmer l'image pour la perdre.",
    "La plus connue s'appelle SynthID. Google l'a créée, et aujourd'hui, les images de ChatGPT la portent aussi.",
    "Pour vérifier une image, Google a un outil ouvert à tous : SynthID Detector. Tu envoies l'image, et il cherche la marque.",
    "Mais s'il ne trouve rien, l'image n'est pas forcément vraie. L'IA qui a fait ce lion ne met aucune marque. Une marque trouvée, c'est une réponse. Pas de marque… c'est encore une question.",
]
TITRES = ["Vrai ou faux ?", "Pourquoi c'est un problème", "L'idée : une marque cachée", "1. Elle change presque rien", "2. La marque, grossie", "3. Elle est solide", "Elle s'appelle SynthID", "Vérifie toi-même", "Rien trouvé ? Méfiance"]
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
def scene_oiseaux(c, t):
    """La vraie photo de la NASA et un oiseau d'IA. On laisse chercher, puis on dit lequel."""
    d = quand(0, "Regarde ces deux")
    a = 1 - p(t, d - 0.2, 0.4)
    if a > 0:                                               # d'abord : des images qui arrivent, de plus en plus vite
        noms = ("lion-b", "rue", "elephant", "lion-d", "maison", "lion-c", "lion-30", "lion-d", "rue", "lion-b", "elephant", "rue")
        nc = 3
        s = (f.X1 - f.X0 - 2 * 18) / nc
        nl = f.ou(4, 3)
        for k in range(nc * nl):
            q = p(t, 0.25 + (d - 1.0) * (k / (nc * nl)) ** 0.75, 0.35)
            i, j = divmod(k, nc)
            y = Y(0) + i * (s * f.ou(0.86, 0.80) + 18)
            x = f.X0 + j * (s + 18)
            h = s * f.ou(0.86, 0.80)
            im = image(noms[k])
            v, *_ = vue(im, 0.5, 0.45, im.width, im.width * h / s, (round(s * c.s), round(h * c.s)))
            coller(c, v, x, y, x + s, y + h, 14, q * a, bord=TRAIT)
        return
    g = 24
    T = f.ou((f.X1 - f.X0 - g) / 2, 420)
    B = f.ou(1.18, 1.0)
    y0 = Y(f.ou(0.10, 0.06))
    xg = f.W / 2 - T - g / 2
    q = p(t, d - 0.1, 0.5)
    r = p(t, quand(0, "C'est celui"), 0.4)
    for k, (nom, cx, vrai) in enumerate((("oiseau-ia", 0.5, False), ("aig", 0.5, True))):
        x = xg + k * (T + g)
        im = image(nom)
        v, *_ = vue(im, cx, 0.45, im.width / B, im.width, (round(T * c.s), round(T * B * c.s)))
        coller(c, v, x, y0, x + T, y0 + T * B, 22, q, bord=mix(CLAIR, GREEN if vrai else RED, r), larg=4 + 3 * r)
        mot(c, x + T / 2, y0 + T * B + f.ou(66, 52), "AB"[k], f.ou(76, 62), WHITE, q * (1 - r), display=True)
        mot(c, x + T / 2, y0 + T * B + f.ou(62, 48), "vraie photo" if vrai else "faite par une IA", f.ou(33, 30), GREEN if vrai else RED, r)


def scene_probleme(c, t):
    """Deux situations de tous les jours, avec des images fabriquées exprès, et marquées comme fausses."""
    h = f.ou(500, 370)
    l = f.X1 - f.X0
    for k, (nom, ex, titre, sous, dx) in enumerate((("rue", "Une fausse photo", "« Ça se passe chez nous ! »", "faire peur à tout un quartier", 0.5), ("maison", "Une fausse maison", "« À louer, paie la visite »", "te faire perdre ton argent", 0.5))):
        d = quand(1, ex)
        q = p(t, d - 0.1 if k else DEBUTS[1] - 0.2, 0.4)
        if not q:
            continue
        y = Y(0) + k * (h + f.ou(40, 28))
        boite(c, f.X0, y, f.X1, y + h, fondu(TRAIT, q), fondu((12, 30, 24), q), 24, 3)
        T = h - 40
        im = image(nom)
        v, *_ = vue(im, dx, 0.5, im.width, im.width, (round(T * c.s),) * 2)
        coller(c, v, f.X0 + 20, y + 20, f.X0 + 20 + T, y + 20 + T, 16, q, bord=RED)
        x = f.X0 + T + f.ou(48, 52)
        ft = c.mono(f.ou(35, 32), 500)
        c.para((x, y + f.ou(60, 34)), titre.replace(" !", "\u00a0!").replace("« ", "«\u00a0").replace(" »", "\u00a0»"), ft, fill=fondu(WHITE, q), width=f.X1 - 24 - x, leading=1.4)
        z = p(t, d + 1.2, 0.4)
        if z:
            c.para((x, y + f.ou(232, 176)), sous, c.mono(f.ou(29, 27), 500), fill=fondu(AMBRE, z), width=f.X1 - 24 - x, leading=1.4)
        e = p(t, d + 0.7, 0.3)
        lb, hb = f.ou(150, 124), f.ou(62, 52)
        boite(c, x, y + h - 30 - hb, x + lb, y + h - 30, fondu(RED, e), fondu((30, 9, 12), e), 12, 4)
        mot(c, x + lb / 2, y + h - 30 - hb / 2, "FAUX", f.ou(38, 32), RED, e, display=True)


def scene_deux(c, t):
    g = 24
    T = f.ou((f.X1 - f.X0 - g) / 2, 430)
    y0 = Y(f.ou(0.20, 0.12))
    q1, q2 = p(t, quand(2, "Voici deux fois") - 0.1, 0.5), p(t, quand(2, "le même lion") - 0.2, 0.5)
    sans, avec = paire()
    xg = f.W / 2 - T - g / 2
    for k, (im, q) in enumerate(((sans, q1), (avec, q2))):
        x = xg + k * (T + g)
        coller(c, im, x, y0, x + T, y0 + T, 22, q, bord=CLAIR)
        mot(c, x + T / 2, y0 + T + f.ou(66, 52), "AB"[k], f.ou(76, 62), WHITE, q, display=True)
    d = 1 - q1
    if d > 0:                                               # l'idée : une image sort de l'IA, et la marque se glisse dedans
        im = image("elephant")
        cote = f.ou(660, 500)
        xi, yi = f.W / 2 - cote / 2, Y(f.ou(0.06, 0.04))
        c1 = quand(2, "cacher une marque")
        u = min(1.0, max(0.0, (t - c1 + 0.1) / 1.6))
        dessus = Image.blend(im, revelee(), 0.62)
        r = p(t, c1 + 1.9, 0.7)                             # puis elle redevient invisible
        if r:
            dessus = Image.blend(dessus, im, r)
        scanner(c, im, dessus, xi, yi, cote, u, GREEN if u >= 1 else CLAIR, d)
        mot(c, f.W / 2, yi + cote + f.ou(84, 62), "fabriquée par une IA", f.ou(36, 32), GREEN, d * p(t, quand(2, "savoir d'où"), 0.4))
    a = p(t, quand(2, "Tu la vois") - 0.2, 0.3)
    if a:                                                   # une loupe cherche, et ne trouve rien
        u = (t - quand(2, "Tu la vois")) * 0.8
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
    e = p(t, quand(2, "Et c'est fait exprès"), 0.4)
    mot(c, f.W / 2, y0 + T + f.ou(200, 146), "la réponse : B", f.ou(46, 40), GREEN, e, display=True)


def scene_points(c, t):
    """Quelques points, vus de très près : leur valeur avant et après la marque."""
    sans, avec = (np.asarray(i) for i in paire())
    y, x, n = 268, 300, 6                                   # dans la crinière
    a, b = sans[y:y + n, x:x + n], avec[y:y + n, x:x + n]
    T = f.ou((f.X1 - f.X0 - 90) / 2, 380)
    k = T / n
    y0 = Y(f.ou(0.05, 0.02))
    v = p(t, quand(3, "on change"), 0.6)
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
    z = p(t, quand(3, "un tout petit peu"), 0.5)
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
        e = p(t, quand(3, "Beaucoup trop"), 0.4)
        mot(c, f.W / 2, yb + h + f.ou(56, 42), "deux couleurs différentes, côte à côte", f.ou(33, 29), GREEN, e)


def scene_revelee(c, t):
    cote = f.ou(900, 690)
    y0 = Y(0)
    a = quand(4, "en les grossissant") - 0.2
    u = min(1.0, max(0.0, (t - a) / 1.8))
    r = p(t, quand(4, "Toi, tu ne la vois"), 0.5) * (1 - p(t, quand(4, "Un logiciel"), 0.4))
    x0 = f.W / 2 - cote / 2
    dessus = Image.blend(revelee(), paire()[1], r) if r else revelee()
    scanner(c, paire()[1], dessus, x0, y0, cote, u, GREEN if u >= 1 else CLAIR)
    z = p(t, a + 1.6, 0.4)
    mot(c, f.W / 2, y0 + cote + f.ou(56, 42), "les changements, grossis 38 fois", f.ou(33, 29), GREEN, z)
    mot(c, f.W / 2, y0 + cote + f.ou(104, 80), "notre marque d'essai : celle de SynthID est secrète", f.ou(27, 25), MUTED, z)


def scene_solide(c, t):
    """Trois dégâts, trois vraies mesures ; puis un quatrième, et la marque est perdue."""
    lignes = (("recadrée", "On recadre", "recadrée"), ("compressée", "on la compresse", "compressée"), ("capture", "on fait une capture", "capture d'écran"), ("abîmée", "Il faut vraiment", "très abîmée"))
    e = f.ou(22, 16)
    T = (f.h - 3 * e) / 4 - f.ou(4, 2)
    for k, (cle, extrait, nom) in enumerate(lignes):
        d = quand(5, extrait)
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
        u = p(t, d + 0.3, 0.6)
        jauge(c, x, y + T * 0.46, f.X1, v * u, q, f.ou(28, 22))
        z = p(t, d + 0.8, 0.3)
        ok = v >= SEUIL
        (coche if ok else croix)(c, x + 16, y + T * 0.82, f.ou(15, 12), fondu(GREEN if ok else RED, z), 7)
        mot(c, x + f.ou(48, 40), y + T * 0.82, "marque retrouvée" if ok else "marque perdue", f.ou(31, 27), GREEN if ok else RED, z, "lm")


def scene_synthid(c, t):
    q = p(t, DEBUTS[6] - 0.1, 0.4)
    y = Y(f.ou(0.14, 0.12))
    mot(c, f.W / 2, y, "SynthID", f.ou(150, 126), GREEN, q, display=True)
    n = f.ou(64, 52)                                        # la marque, comme une trame derrière le nom
    a, b = p(t, quand(6, "Google l'a"), 0.4), p(t, quand(6, "les images de ChatGPT"), 0.4)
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
        u = ((t - (DEBUTS[6])) * 0.42 + k * 0.3) % 1.5
        rev = revelee()
        base = image(im)
        r2 = Image.blend(base.resize((640, 640)), rev, 0.62)
        scanner(c, base, r2, xi, yi, T, min(1.0, u) if u < 1.0 else 0.0, coul, z)
        mot(c, x + l / 2, y1 + h - f.ou(100, 78), nom, f.ou(50, 42), coul, z, display=True)
        mot(c, x + l / 2, y1 + h - f.ou(46, 36), sous, f.ou(31, 27), WHITE, z)
    mot(c, f.W / 2, y1 + h + f.ou(70, 50), "images d'illustration", f.ou(26, 24), MUTED, b)


def scene_verifie(c, t):
    """L'outil, redessiné en simple : on dépose l'image, il cherche la marque."""
    w = f.X1 - f.X0
    h = f.ou(940, 730)
    y0 = Y(f.ou(0.04, 0.03))
    boite(c, f.X0, y0, f.X1, y0 + h, CLAIR, (9, 22, 17), 28, 4)
    c.d.rounded_rectangle(c._p(f.X0 + 4, y0 + 4, f.X1 - 4, y0 + f.ou(96, 82)), radius=26 * c.s, fill=(16, 42, 32))
    mot(c, f.X0 + 40, y0 + f.ou(50, 43), "SynthID Detector", f.ou(42, 36), WHITE, p(t, quand(7, "SynthID"), 0.4), "lm", display=True)
    d = quand(7, "Tu envoies")
    T = f.ou(520, 380)
    xi, yi = f.W / 2 - T / 2, y0 + f.ou(136, 110)
    u = p(t, d, 0.7)
    for k in range(20):                                     # la zone de dépôt, en pointillés
        s = T / 20
        for a in ((xi + k * s, yi, xi + k * s + s * 0.55, yi), (xi + k * s, yi + T, xi + k * s + s * 0.55, yi + T), (xi, yi + k * s, xi, yi + k * s + s * 0.55), (xi + T, yi + k * s, xi + T, yi + k * s + s * 0.55)):
            trait(c, [a[:2], a[2:]], TRAIT, 4)
    if u:
        yy = entre(yi + f.ou(700, 520), yi, u)
        v = min(1.0, max(0.0, (t - d - 0.55) / 1.0))
        avec = paire()[1]
        scanner(c, avec, Image.blend(avec, revelee(), 0.6), xi, yy, T, v, GREEN if v >= 1 else CLAIR)
    q = p(t, d + 1.5, 0.3)
    y, hb = yi + T + f.ou(96, 70), f.ou(120, 96)
    boite(c, f.X0 + 40, y, f.X1 - 40, y + hb, fondu(GREEN, q) if q else (30, 60, 48), (12, 34, 26), 18, 3)
    mot(c, f.X0 + 78, y + hb / 2, "marque trouvée" if q > 0.3 else "il cherche…", f.ou(38, 33), WHITE if q > 0.3 else MUTED, 1, "lm")
    coche(c, f.X1 - 96, y + hb / 2, f.ou(22, 18), fondu(GREEN, q), 10)
    mot(c, f.X1 - 40, y0 + f.ou(50, 43), "écran simplifié", f.ou(25, 23), MUTED, 1, "rm")


def scene_mefiance(c, t):
    cote = f.ou(700, 520)
    y0 = Y(0)
    x0 = f.W / 2 - cote / 2
    lion = image("lion-30")
    r = DEBUTS[8] + 0.2
    u = min(1.0, max(0.0, (t - r) / 1.5))
    scanner(c, lion, lion, x0, y0, cote, u, RED if u >= 1 else CLAIR)
    q = p(t, r + 1.5, 0.3)
    if q:
        l, h = f.ou(470, 390), f.ou(92, 78)
        boite(c, f.W / 2 - l / 2, y0 + cote - h / 2, f.W / 2 + l / 2, y0 + cote + h / 2, fondu(RED, q), fondu((26, 9, 11), q), h / 2, 5)
        mot(c, f.W / 2, y0 + cote, "aucune marque", f.ou(42, 36), WHITE, q)
    e = p(t, quand(8, "L'IA qui a fait"), 0.4)
    mot(c, f.W / 2, y0 + cote + f.ou(104, 78), "et pourtant, c'est une IA qui l'a fait", f.ou(33, 29), AMBRE, e)
    for k, (ex, a, b, coul) in enumerate((("Une marque trouvée", "marque trouvée", "une réponse", GREEN), ("Pas de marque", "pas de marque", "encore une question", AMBRE))):
        z = p(t, quand(8, ex), 0.4)
        y = y0 + cote + f.ou(160, 122) + k * f.ou(122, 98)
        h = f.ou(104, 84)
        boite(c, f.X0, y, f.X1, y + h, fondu(coul, z), fondu((10, 28, 21), z), 20, 4)
        mot(c, f.X0 + 36, y + h / 2, a, f.ou(33, 30), WHITE, z, "lm")
        mot(c, f.X1 - 36, y + h / 2, b, f.ou(33, 30), coul, z, "rm")


f.scenes = [scene_oiseaux, scene_probleme, scene_deux, scene_points, scene_revelee, scene_solide, scene_synthid, scene_verifie, scene_mefiance]
f.instants = [(0, "réalistes", 0.4), (0, "L'autre", 0.5), (0, "gauche", 0.3), (1, "tout un", 0.6), (1, "À l'œil", 0.3), (2, "cacher une marque", 1.2), (2, "d'où elles", 0.5), (2, "Tu la vois", 0.6),
              (2, "exprès", 0.4), (3, "ton œil", 0.4), (4, "voilà", 0.9), (5, "la perdre", 0.8), (6, "aussi", 0.3), (7, "Tu envoies", 0.8), (7, "il cherche la marque", 0.6), (8, "aucune marque", 0.5), (8, "une question", 0.5)]

def bande_son(son):
    """Ambiance « le scanner » : un pouls lent, un célesta, et des passages de scanner."""
    q = quand
    d = q(0, "Regarde ces deux")
    e = [(0.25 + (d - 1.0) * (k / 12) ** 0.75, son.declencheur() * 0.55) for k in range(12)] + [(q(0, "Lequel"), son.blip(62, 0.14)), (q(0, "C'est celui"), son.ping(79))]
    e += [(q(1, "Une fausse photo") + 0.7, son.lame(son.note(45), 0.8, 5) * 0.8), (q(1, "Une fausse maison") + 0.7, son.lame(son.note(43), 0.8, 5) * 0.8), (q(1, "À l'œil"), son.descente(3))]
    c = q(2, "cacher une marque")
    e += [(c - 0.1, son.balayage(1.6, 500, 1500)), (c + 1.6, son.sonar(81)), (q(2, "Voici deux fois"), son.souffle(0.6, 2) * 0.6), (q(2, "Tu la vois"), son.blip(64, 0.14)), (q(2, "Et c'est fait"), son.ping(84))]
    e += [(q(3, "on change") + 0.06 * i, son.tic(i) * 1.4) for i in range(16)] + [(q(3, "un tout petit peu"), son.ping(76))]
    a = q(4, "en les grossissant") - 0.2
    e += [(a, son.balayage(1.8, 300, 1700)), (a, son.grains(1.8, True, 3) * 0.8), (a + 1.8, son.sonar(84)), (q(4, "Un logiciel"), son.sonar(79))]
    for x in ("On recadre", "on la compresse", "on fait une capture"):
        e += [(q(5, x), son.declencheur() * 0.8), (q(5, x) + 0.8, son.ping(81))]
    v = q(5, "Il faut vraiment")
    e += [(v, son.papier(3, 0.7) * 0.9), (v + 0.8, son.blip(50, 0.25))]
    e += [(DEBUTS[6] - 0.1, son.clochette(79)), (q(6, "Google l'a"), son.sonar(76)), (q(6, "les images de ChatGPT"), son.sonar(81))]
    r = q(7, "Tu envoies") + 0.55
    e += [(q(7, "Tu envoies"), son.souffle(0.6, 6) * 0.7), (r, son.balayage(1.0, 500, 1500)), (r + 1.0, son.reussite())]
    e += [(DEBUTS[8] + 0.2, son.balayage(1.5, 1200, 400)), (DEBUTS[8] + 1.7, son.blip(52, 0.25)), (q(8, "Une marque trouvée"), son.reussite()), (q(8, "Pas de marque"), son.sonar(74))]
    return son.musique_scanner(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
