"""Vidéo avec voix du 20 janvier 2027 : comment une IA dessine une image.

    python modeles/anim_ia_image.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « le brouillard » (nouveau) : tout est vrai. Un modèle récent (FLUX.2 [klein] 4B Base, Black Forest Labs, janvier 2026) a tourné sur la
machine avec la phrase française affichée, et chaque étape a été enregistrée : ce qu'on voit apparaître, c'est son vrai travail (modeles/photos/ia-lion).
Première version refusée le 27/12 : elle montrait un modèle de 2022 comme si toutes les IA d'aujourd'hui marchaient ainsi (Siméon : « il faut
dire ce qui est actuel »).
Faits, vérifiés le 27 décembre 2026 : Black Forest Labs, FLUX 3 (juillet 2026, « multimodal flow matching model » : on part toujours de grains) ;
OpenAI, fiche de l'image native de GPT-4o (mars 2025 : « an autoregressive model », à la différence de DALL-E, « a diffusion model ») ; TechCrunch,
21/4/2026 (OpenAI refuse de dire comment marche ChatGPT Images 2.0) ; Google, fiche de Nano Banana 3 (renvoie à Gemini, sans expliquer) ;
arXiv 2604.28185, avril 2026 (les cinq familles ; la tendance au mélange : une partie décide quoi dessiner, l'autre fait l'image à partir du bruit).
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from anim_photo_whatsapp import coller, vue  # noqa: E402
from content_kit import GREEN, MUTED, RED, VIOLET_SOFT, WHITE  # noqa: E402
from objets_da import CLAIR, NOIR, TRAIT  # noqa: E402
from video_voix import AMBRE, Film, boite, entre, fleche, fondu, mix, mot, p, trait  # noqa: E402

VOIX = [
    "Tu écris : un lion en lunettes de soleil, sur la plage. Et l'image apparaît. Pas d'appareil photo, pas de pinceau. Alors, d'où elle sort ?",
    "D'abord, l'IA apprend. On prend une vraie photo, et on la couvre de grains. Un peu, puis beaucoup, jusqu'à ne plus rien voir.",
    "Son exercice : deviner les grains, et les enlever. Elle recommence sur des millions et des millions d'images. À force, elle sait nettoyer.",
    "Maintenant, on lui donne une image faite seulement de grains, tirés au hasard. Dessous, il n'y a rien. Mais elle nettoie quand même.",
    "Et c'est ta phrase qui la guide. À chaque passage, elle enlève un peu de grain. Un peu de bleu, en haut… une ombre, au milieu… et le lion apparaît.",
    "Change les grains de départ : la même phrase donne un autre lion. Garde les grains et change la phrase : le lion devient un éléphant… sur la même plage.",
    "Et aujourd'hui ? Beaucoup d'IA dessinent toujours comme ça. D'autres construisent l'image morceau par morceau, un peu comme on écrit une phrase. Et certaines mélangent les deux. ChatGPT et Google, eux, ne disent pas tout.",
    "Mais dans tous les cas, l'image est fabriquée. Ce lion a l'air vrai. Il n'a jamais existé. Alors, une belle image… ce n'est pas une preuve.",
]
TITRES = ["D'où sort ce lion ?", "1. On abîme une photo", "2. Elle apprend à nettoyer", "3. Rien que des grains", "4. Le lion apparaît", "Autre grain, autre lion", "Et aujourd'hui ?", "Il n'a jamais existé"]
f = Film("2027-01-20-comment-ia-image", "ia-image", "ia", VOIX, TITRES, "COMMENT ÇA MARCHE")
quand, Y, DEBUTS = f.quand, f.Y, f.DEBUTS
DOSSIER = Path(__file__).resolve().parent / "photos" / "ia-lion"
PHRASE = [("un lion", AMBRE), ("en lunettes de soleil,", VIOLET_SOFT), ("sur la plage", (110, 200, 255))]


@lru_cache(maxsize=80)
def image(nom):
    return Image.open(DOSSIER / f"{nom}.jpg").convert("RGB")


@lru_cache(maxsize=24)
def _taille(nom, cote):
    return image(nom).resize((cote, cote), Image.LANCZOS)


def etape(x, cote, noms):
    """Entre deux images enregistrées, un court fondu. `x` : la position dans `noms`."""
    x = min(len(noms) - 1, max(0.0, x))
    i = min(len(noms) - 2, int(x))
    u = x - i
    a, b = _taille(noms[i], cote), _taille(noms[i + 1], cote)
    return a if u <= 0 else b if u >= 1 else Image.blend(a, b, u)


LION = [f"lion-{i:02d}" for i in range(31)]
SALIE = ["aig"] + [f"aig-b{k:03d}" for k in (15, 30, 45, 60, 72, 84, 92, 100)]


def champ_texte(c, x0, y, x1, n=None, q=1.0, actif=-1):
    """Le champ où on écrit la demande ; `n` lettres déjà tapées."""
    taille = f.ou(38, 33)
    ft = c.mono(taille, 500)
    h = f.ou(150, 126)
    boite(c, x0, y, x1, y + h, fondu(CLAIR, q), fondu((14, 30, 24), q), 26, 3)
    seule = x0 + 32 + c.length(" ".join(a for a, _ in PHRASE), ft) <= x1 - 24
    x, yy, reste = x0 + 32, y + h * (0.5 if seule else 0.31), 10 ** 6 if n is None else n
    fin = (x, yy)
    for k, (t, coul) in enumerate(PHRASE):
        if x + c.length(t, ft) > x1 - 24:
            x, yy = x0 + 32, y + h * 0.70
        v = t[:max(0, reste)]
        c.text((x, yy), v, ft, fondu(coul if actif < 0 or actif >= k else mix((60, 70, 66), coul, 0.35), q), anchor="lm")
        if v:
            fin = (x + c.length(v, ft), yy)
        x += c.length(t + " ", ft)
        reste -= len(t) + 1
    return h, fin


# ---------- les scènes ----------
def cadre(c, im, cy0, cote, q=1.0, bord=CLAIR):
    x0 = f.W / 2 - cote / 2
    coller(c, im, x0, cy0, x0 + cote, cy0 + cote, 24, q, bord=bord, larg=4)
    return x0


def scene_demande(c, t):
    d = quand(0, "un lion")
    fin = quand(0, "Et l'image")
    n = int(max(0, (t - d + 0.2) / max(0.5, fin - d - 0.2)) * sum(len(a) + 1 for a, _ in PHRASE)) if t < fin else None
    h, (cx, cy) = champ_texte(c, f.X0, Y(0), f.X1, n)
    if t < fin and (t * 2) % 1 < 0.6:
        c.d.rectangle(c._p(cx + 4, cy - 20, cx + 8, cy + 20), fill=WHITE)
    cote = f.ou(840, 640)
    a = quand(0, "l'image apparaît") - 0.2
    y0 = Y(0) + h + f.ou(44, 34)
    q = p(t, fin - 0.2, 0.3)
    if q:
        cadre(c, etape(30 * min(1, max(0, (t - a + 0.4) / 1.6)), round(cote * c.s), LION), y0, cote, q, GREEN if t > a + 1.2 else CLAIR)
    z = p(t, quand(0, "Alors, d'où"), 0.3)
    if z:
        mot(c, f.W / 2 + cote / 2 - 90, y0 + 100, "?", f.ou(170, 140), AMBRE, z, display=True)


def scene_abime(c, t):
    cote = f.ou(860, 690)
    a, b = quand(1, "et on la couvre"), quand(1, "plus rien voir") + 0.4
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    y0 = Y(0)
    cadre(c, etape(u * 8, round(cote * c.s), SALIE), y0, cote)
    y = y0 + cote + f.ou(86, 58)
    x0, x1 = f.W / 2 - cote / 2 + 20, f.W / 2 + cote / 2 - 20
    trait(c, [(x0, y), (x1, y)], (44, 66, 58), 12)
    x = entre(x0, x1, u)
    trait(c, [(x0, y), (x, y)], AMBRE, 12)
    c.d.ellipse(c._p(x - 25, y - 25, x + 25, y + 25), fill=WHITE)
    mot(c, x0 - 10, y + f.ou(62, 48), "vraie photo", f.ou(31, 27), WHITE, 1, "lm")
    mot(c, x1 + 10, y + f.ou(62, 48), "que des grains", f.ou(31, 27), AMBRE, p(t, b - 0.6, 0.4), "rm")


@lru_cache(maxsize=1)
def tuiles():
    im = image("apprentissage")
    L = [im.crop((k * 200, 0, k * 200 + 200, 200)) for k in range(9)]
    rnd = np.random.default_rng(4)
    sales = []
    for i in L:                                             # un simple mélange avec les grains : ces vignettes sont trop petites pour le modèle
        x, y = int(rnd.integers(0, 440)), int(rnd.integers(0, 440))
        sales.append(Image.blend(i, image("lion-00").crop((x, y, x + 200, y + 200)), 0.74))
    return L, sales


def scene_exercice(c, t):
    m = quand(2, "Elle recommence")
    g = p(t, m + 0.5, 0.4)
    T = f.ou(420, 380)
    y0 = Y(f.ou(0.10, 0.10))
    if g < 1:                                               # une photo : avec ses grains, puis nettoyée par le modèle, en une fois
        x0, x1 = f.X0, f.X1 - T
        e = p(t, quand(2, "et les enlever") - 0.3, 0.7)
        dev = p(t, quand(2, "deviner"), 0.4)
        z = 1 - g
        coller(c, _taille("aig-b072", round(T * c.s)), x0, y0, x0 + T, y0 + T, 22, z, bord=AMBRE)
        c.d.rounded_rectangle(c._p(x1, y0, x1 + T, y0 + T), radius=22 * c.s, fill=fondu((10, 24, 19), z), outline=fondu(TRAIT, z), width=4 * c.s)
        if e < 1 and dev:
            mot(c, x1 + T / 2, y0 + T / 2, "?", f.ou(190, 170), AMBRE, dev * z * (1 - e), display=True)
        coller(c, _taille("aig-n072", round(T * c.s)), x1, y0, x1 + T, y0 + T, 22, e * z, bord=GREEN)
        yy = y0 + T + f.ou(130, 100)
        fleche(c, x0 + T / 2, yy, x1 + T / 2 - 30, yy, fondu(GREEN, e * z), 9, 28)
        mot(c, x0 + T / 2, y0 + T + f.ou(56, 44), "avec les grains", f.ou(31, 27), AMBRE, z)
        mot(c, x1 + T / 2, y0 + T + f.ou(56, 44), "nettoyée par l'IA", f.ou(31, 27), GREEN, e * z)
    if g:                                                   # et des milliers d'autres : la vague de nettoyage
        L, S = tuiles()
        nc, nl = 7, f.ou(8, 6)
        s = (f.X1 - f.X0) / nc
        yb = Y(0) + (f.h - nl * s) / 2
        u = (t - m - 0.8) * 4.4
        for i in range(nl):
            for j in range(nc):
                k = (i * 4 + j * 5 + (i * j) // 2) % 9
                q = p(t, m + 0.75 + (i + j) * 0.02, 0.3)
                v = min(1, max(0, u - (i + j) * 0.75 - 1))
                xa, ya = f.X0 + j * s + 5, yb + i * s + 5
                im = Image.blend(S[k], L[k], v)
                coller(c, im, xa, ya, xa + s - 10, ya + s - 10, 10, q, bord=mix(AMBRE, GREEN, v), larg=3)


def scene_grains(c, t):
    cote = f.ou(900, 700)
    y0 = Y(0) + f.ou(30, 10)
    im = image("lion-00")
    z = entre(1.0, 0.80, p(t, DEBUTS[3], 4.0))
    i, *_ = vue(im, 0.5, 0.5, im.width * z, im.width * z, (round(cote * c.s),) * 2)
    cadre(c, i, y0, cote, p(t, DEBUTS[3] - 0.2, 0.3), AMBRE)
    q = p(t, quand(3, "il n'y a rien"), 0.4) * (1 - p(t, quand(3, "Mais elle"), 0.4))
    if q:                                                   # on regarde dessous : du noir
        k = f.ou(300, 236)
        xa, ya = f.W / 2 - k / 2, y0 + cote / 2 - k / 2
        c.d.rounded_rectangle(c._p(xa, ya, xa + k, ya + k), radius=20 * c.s, fill=(0, 0, 0), outline=fondu(WHITE, q), width=5 * c.s)
        mot(c, xa + k / 2, ya + k / 2, "rien", f.ou(76, 62), WHITE, q, display=True)
    mot(c, f.W / 2, y0 + cote + f.ou(66, 48), "tirés au hasard", f.ou(34, 30), AMBRE, p(t, quand(3, "tirés au hasard"), 0.4))


def scene_lion(c, t):
    """Les 30 vraies étapes, l'une après l'autre."""
    a, fin = quand(4, "À chaque passage") - 0.1, quand(4, "le lion apparaît") + 0.9
    # les premières étapes se ressemblent : on y passe vite ; les suivantes tombent sur les mots qui les décrivent
    x = float(np.interp(t, [a, quand(4, "Un peu de bleu"), quand(4, "une ombre"), quand(4, "le lion apparaît"), fin], [0, 16.5, 20, 24, 30]))
    u = x / 30
    actif = -1 if t < a or u >= 1 else 2
    h, _ = champ_texte(c, f.X0, Y(0), f.X1, None, p(t, quand(4, "ta phrase") - 0.6, 0.4), actif)
    cote = f.ou(840, 640)
    y0 = Y(0) + h + f.ou(40, 30)
    cadre(c, etape(x, round(cote * c.s), LION), y0, cote, 1, mix(AMBRE, GREEN, u))
    n = min(30, int(x + 0.02))
    y = y0 + cote + f.ou(44, 0)
    if f.grand:
        for k in range(30):                                 # les passages, un par un
            xa = f.W / 2 - cote / 2 + k * cote / 30
            c.d.rounded_rectangle(c._p(xa + 3, y - 9, xa + cote / 30 - 3, y + 9), radius=6 * c.s, fill=GREEN if k < n else (36, 54, 47))
    mot(c, f.W / 2 + cote / 2 - 20, y0 + 44, f"passage {max(1, n)} sur 30" if t > a else "avant de commencer", f.ou(31, 27), WHITE, 1, "rm", fond=NOIR)


def scene_autres(c, t):
    """En haut : la même phrase, d'autres grains. En bas : les mêmes grains, une autre phrase, et la même plage."""
    g = 24
    T = (f.X1 - f.X0 - 2 * g) / 3
    ph = f.ou(74, 58)
    y1 = Y(0) + ph
    B = f.ou((f.X1 - f.X0 - g) / 2, 384)
    y2 = y1 + T + f.ou(118, 84)
    xb = f.W / 2 - B - g / 2
    b = quand(5, "Garde les grains")
    q1, q2 = p(t, DEBUTS[5] - 0.3, 0.3), p(t, b, 0.4)
    mot(c, f.X0, y1 - ph / 2 - 4, "même phrase, autres grains", f.ou(33, 28), AMBRE, q1, "lm")
    mot(c, f.X0, y2 - ph / 2 - 4, "mêmes grains, autre phrase", f.ou(33, 28), GREEN, q2, "lm")
    r = quand(5, "la même phrase")
    grains = image("lion-00")
    for k, nom in enumerate(("lion-b", "lion-c", "lion-d")):
        u = p(t, r + 0.25 * k, 0.7)
        autre = grains.rotate(90 * (k + 1)).transpose(Image.FLIP_LEFT_RIGHT).resize((512, 512))    # d'autres grains
        x = f.X0 + k * (T + g)
        coller(c, Image.blend(autre, image(nom), u), x, y1, x + T, y1 + T, 18, q1, bord=mix(TRAIT, AMBRE, u))
    for k, (nom, d) in enumerate((("lion-30", b + 0.3), ("elephant", quand(5, "un éléphant") - 0.3))):
        u = p(t, d, 0.7)
        x = xb + k * (B + g)
        coller(c, Image.blend(grains, image(nom), u), x, y2, x + B, y2 + B, 20, q2, bord=mix(TRAIT, GREEN, u))
    z = p(t, quand(5, "sur la même plage") - 0.1, 0.4)
    if z:                                                   # les palmiers et le bord de l'eau, à la même place
        for k in range(2):
            x = xb + k * (B + g)
            c.d.ellipse(c._p(x + B * 0.70, y2 + B * 0.31, x + B * 0.99, y2 + B * 0.58), outline=fondu(WHITE, z), width=7 * c.s)


@lru_cache(maxsize=1)
def ordre():
    """L'ordre des morceaux : ligne par ligne, de gauche à droite."""
    return [(i, j) for i in range(8) for j in range(8)]


def scene_aujourdhui(c, t):
    """Trois façons de faire, l'une sous l'autre, puis ceux qui ne disent pas tout."""
    lignes = ((quand(6, "Beaucoup"), "à partir des grains", "FLUX, par exemple", GREEN),
              (quand(6, "D'autres"), "morceau par morceau", "ChatGPT, au début de 2025", AMBRE),
              (quand(6, "Et certaines"), "les deux ensemble", "l'une prépare, l'autre dessine", (110, 200, 255)))
    T, e = f.ou(262, 192), f.ou(30, 20)
    for k, (d, nom, sous, coul) in enumerate(lignes):
        q = p(t, d - 0.1, 0.4)
        if not q:
            continue
        y = Y(0) + k * (T + e)
        u = min(1.0, max(0.0, (t - d) / 2.6))
        cote = round(T * c.s)
        fini = _taille("lion-30", cote)
        if k == 0:
            im = etape(30 * u, cote, LION)
        elif k == 1:                                        # un schéma : les morceaux arrivent l'un après l'autre
            im = Image.new("RGB", (cote, cote), (10, 24, 19))
            pas = cote / 8
            for n, (i, j) in enumerate(ordre()):
                if n < u * 64:
                    z = tuple(round(v) for v in (j * pas, i * pas, (j + 1) * pas, (i + 1) * pas))
                    im.paste(fini.crop(z), z[:2])
        else:                                               # un brouillon en gros morceaux, puis les grains s'effacent
            gros = image("lion-30").resize((8, 8), Image.BOX).resize((cote, cote), Image.NEAREST)
            if u < 0.45:
                im = Image.new("RGB", (cote, cote), (10, 24, 19))
                pas = cote / 8
                for n, (i, j) in enumerate(ordre()):
                    if n < u / 0.4 * 64:
                        z = tuple(round(v) for v in (j * pas, i * pas, (j + 1) * pas, (i + 1) * pas))
                        im.paste(gros.crop(z), z[:2])
            else:
                v = (u - 0.45) / 0.55
                im = Image.blend(gros, etape(12 + 18 * v, cote, LION), min(1, v * 2.5))
        coller(c, im, f.X0, y, f.X0 + T, y + T, 18, q, bord=coul)
        x = f.X0 + T + f.ou(40, 36)
        mot(c, x, y + T * 0.38, nom, f.ou(44, 40), coul, q, "lm", display=True)
        mot(c, x, y + T * 0.38 + f.ou(60, 50), sous, f.ou(29, 26), MUTED, q, "lm")
    z = p(t, quand(6, "ChatGPT et Google"), 0.4)
    if z:
        y = Y(0) + 3 * (T + e) + f.ou(26, 6)
        h = f.ou(140, 116)
        boite(c, f.X0, y, f.X1, y + h, fondu(RED, z), fondu((26, 9, 11), z), 22, 4)
        mot(c, f.X0 + 36, y + h * 0.32, "ChatGPT et Google aujourd'hui", f.ou(33, 30), WHITE, z, "lm")
        mot(c, f.X0 + 36, y + h * 0.70, "leur méthode exacte n'est pas publique", f.ou(28, 25), MUTED, z, "lm")
        mot(c, f.X1 - 54, y + h / 2, "?", f.ou(92, 76), RED, z, display=True)


def scene_preuve(c, t):
    cote = f.ou(912, 740)
    y0 = Y(0) + f.ou(40, 20)
    z = entre(1.0, 0.72, p(t, DEBUTS[7], 5.0))
    im = image("lion-30")
    i, *_ = vue(im, 0.42, 0.42, im.width * z, im.width * z, (round(cote * c.s),) * 2)
    cadre(c, i, y0, cote)
    k = p(t, quand(7, "ce n'est pas"), 0.25)
    if k:                                                   # le tampon
        w, h, s = f.ou(700, 580), f.ou(140, 118), c.s
        im = Image.new("RGBA", (round(w * s), round(h * s)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((3 * s, 3 * s, im.width - 3 * s, im.height - 3 * s), radius=16 * s, outline=RED + (255,), width=8 * s, fill=(20, 4, 6, 225))
        d.text((im.width / 2, im.height / 2), "PAS UNE PREUVE", font=c.display(72).font_variant(size=round(f.ou(72, 60) * s)), fill=RED + (255,), anchor="mm")
        im = im.rotate(8, expand=True, resample=Image.BICUBIC)
        e = 1 + 0.5 * (1 - k)
        im = im.resize((round(im.width * e), round(im.height * e)), Image.BICUBIC)
        a = im.getchannel("A").point(lambda v: int(v * k))
        c.img.paste(im.convert("RGB"), (round(f.W / 2 * s - im.width / 2), round((y0 + cote * 0.80) * s - im.height / 2)), a)


f.scenes = [scene_demande, scene_abime, scene_exercice, scene_grains, scene_lion, scene_autres, scene_aujourdhui, scene_preuve]
f.instants = [(0, "sur la plage", 0.2), (0, "apparaît", 0.9), (1, "une vraie", 0.3), (1, "beaucoup", 0.2), (1, "voir.", 0.4), (2, "Elle recommence", 0.2), (2, "millions et", 0.6), (3, "rien.", 0.2),
              (4, "Un peu de", 0.4), (4, "une ombre", 0.4), (4, "apparaît", 1.0), (5, "un autre lion", 0.6), (5, "même plage", 0.6), (6, "phrase", 0.2), (6, "ne disent", 0.6), (7, "preuve", 0.4)]

def bande_son(son):
    """Ambiance « le brouillard » : un arpège qui s'éclaircit, et des grains qui se posent ou se dissipent."""
    q = quand
    d, fin = q(0, "un lion"), q(0, "Et l'image")
    e = [(d - 0.1 + i * (fin - d - 0.1) / 26, son.touche(i) * 1.2) for i in range(26)] + [(fin, son.grains(1.5, False, 1)), (q(0, "l'image apparaît") + 0.9, son.ping(84)), (q(0, "Alors, d'où"), son.blip(62, 0.14))]
    a, b = q(1, "et on la couvre"), q(1, "plus rien voir") + 0.4
    e += [(q(1, "On prend"), son.declencheur()), (a, son.grains(b - a, True, 2))]
    m = q(2, "Elle recommence")
    e += [(q(2, "deviner"), son.blip(64, 0.14)), (q(2, "et les enlever") - 0.3, son.grains(0.8, False, 3)), (q(2, "et les enlever") + 0.4, son.ping(79))]
    e += [(m + 1.0 + 0.17 * i, son.ping(72 + (i * 5) % 14, 0.35) * 0.55) for i in range(int(max(4, (DEBUTS[3] - m - 1.4) / 0.17)))]
    e += [(DEBUTS[3] - 0.1, son.grains(1.4, True, 4)), (q(3, "il n'y a rien"), son.lame(son.note(43), 0.9, 4) * 0.9), (q(3, "Mais elle"), son.souffle(0.8, 5) * 0.6)]
    p0, p1 = q(4, "À chaque passage"), q(4, "le lion apparaît")
    e += [(p0, son.grains(p1 + 0.9 - p0, False, 6))] + [(p0 + (p1 - p0) * (i / 12) ** 0.9, son.tic(i) * 1.5) for i in range(13)] + [(p1 + 0.5, son.etincelles(1.0))]
    e += [(q(5, "la même phrase") + 0.25 * k + 0.4, son.ping(76 + 3 * k, 0.6)) for k in range(3)] + [(q(5, "Garde les grains"), son.grains(0.7, True, 7)), (q(5, "un éléphant") + 0.1, son.ping(72, 0.8)), (q(5, "sur la même plage"), son.clochette(84))]
    e += [(q(6, "Beaucoup"), son.grains(1.2, False, 8))] + [(q(6, "D'autres") + 0.16 * i, son.clic_souris(i) * 0.7) for i in range(15)]
    e += [(q(6, "Et certaines") + 0.1 * i, son.clic_souris(i) * 0.6) for i in range(9)] + [(q(6, "Et certaines") + 1.0, son.grains(1.1, False, 9)), (q(6, "ChatGPT et Google"), son.blip(55, 0.2))]
    e += [(q(7, "Il n'a jamais"), son.descente(4)), (q(7, "ce n'est pas"), son.disjoncteur() * 1.2)]
    return son.musique_brouillard(f.DUREE), e


f.bande_son = bande_son


if __name__ == "__main__":
    f.lancer(sys.argv[1:])
