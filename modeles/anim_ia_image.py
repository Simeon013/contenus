"""Vidéo avec voix du 20 janvier 2027 : comment une IA dessine une image.

    python modeles/anim_ia_image.py [planche sortie.png [4x5] | maquette sortie.mp4 | son]

Style « le brouillard » (nouveau) : tout est vrai. Un modèle ouvert (DreamShaper 8, famille Stable Diffusion) a tourné sur la machine, et
chaque étape a été enregistrée : ce qu'on voit apparaître, c'est son vrai travail (modeles/photos/ia-lion).
Phrase donnée à l'IA (en anglais) : « a lion wearing sunglasses, relaxing on a tropical beach, palm trees, sunny ».
Faits : Wikipédia, « Diffusion model » (le modèle apprend à inverser l'ajout de bruit ; on part d'une image de bruit au hasard et on applique
le réseau étape par étape ; un encodeur de texte le guide) ; Hugging Face, « The Annotated Diffusion Model » (on ajoute du bruit petit à
petit jusqu'au bruit pur ; le réseau apprend à deviner le bruit ajouté). D'autres IA dessinent autrement : la vidéo montre cette famille.
Exception connue, dite dans les textes : ces modèles peuvent parfois reproduire une image vue très souvent pendant l'apprentissage.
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
    "Tu écris : un lion en lunettes de soleil, sur la plage. Quelques secondes plus tard, l'image est là. Pas d'appareil photo, pas de pinceau. Alors, d'où elle sort ?",
    "D'abord, l'IA apprend. On prend une vraie photo, et on la couvre de grains. Un peu, puis beaucoup, jusqu'à ne plus rien voir.",
    "Son exercice : deviner les grains, et les enlever. Elle recommence sur des millions et des millions d'images. À force, elle sait nettoyer.",
    "Maintenant, on lui donne une image faite seulement de grains, tirés au hasard. Dessous, il n'y a rien. Mais elle nettoie quand même.",
    "Et c'est ta phrase qui la guide. À chaque passage, elle enlève un peu de grain. Une masse sombre… du bleu, du sable… et le lion apparaît.",
    "Change les grains de départ : la même phrase donne un autre lion. Garde les grains et change la phrase : le lion devient un éléphant… ou un bus. Et regarde le palmier, à droite : il a gardé sa place.",
    "Elle n'a donc pas retrouvé cette photo. Elle l'a fabriquée. Regarde dans le sable : une deuxième paire de lunettes. Personne ne l'a demandée. C'est beau… mais ce n'est pas une preuve.",
]
TITRES = ["D'où sort ce lion ?", "1. On abîme une photo", "2. Elle apprend à nettoyer", "3. Rien que des grains", "4. Le lion apparaît", "Autre grain, autre lion", "Cette plage n'existe pas"]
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
SALIE = ["aig", "aig-b060", "aig-b150", "aig-b260", "aig-b380", "aig-b520", "aig-b680", "aig-b850", "aig-b999"]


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
    fin = quand(0, "Quelques")
    n = int(max(0, (t - d + 0.2) / max(0.5, fin - d - 0.2)) * sum(len(a) + 1 for a, _ in PHRASE)) if t < fin else None
    h, (cx, cy) = champ_texte(c, f.X0, Y(0), f.X1, n)
    if t < fin and (t * 2) % 1 < 0.6:
        c.d.rectangle(c._p(cx + 4, cy - 20, cx + 8, cy + 20), fill=WHITE)
    cote = f.ou(840, 640)
    a = quand(0, "l'image est là") - 1.0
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
    for i in L:                                             # ici, un grain ordinaire : ces vignettes sont trop petites pour le modèle
        b = rnd.normal(0, 95, (50, 50, 3)).repeat(4, 0).repeat(4, 1)
        sales.append(Image.fromarray(np.clip(np.asarray(i, float) * 0.55 + 60 + b, 0, 255).astype("uint8")))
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
        coller(c, _taille("aig-b380", round(T * c.s)), x0, y0, x0 + T, y0 + T, 22, z, bord=AMBRE)
        c.d.rounded_rectangle(c._p(x1, y0, x1 + T, y0 + T), radius=22 * c.s, fill=fondu((10, 24, 19), z), outline=fondu(TRAIT, z), width=4 * c.s)
        if e < 1 and dev:
            mot(c, x1 + T / 2, y0 + T / 2, "?", f.ou(190, 170), AMBRE, dev * z * (1 - e), display=True)
        coller(c, _taille("aig-n380", round(T * c.s)), x1, y0, x1 + T, y0 + T, 22, e * z, bord=GREEN)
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
    i, *_ = vue(im, 0.5, 0.5, 512 * z, 512 * z, (round(cote * c.s),) * 2)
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
    u = min(1.0, max(0.0, (t - a) / (fin - a)))
    x = 30 * u
    mots = 0 if u < 0.36 else 1 if u < 0.62 else 2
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
    """En haut : la même phrase, d'autres grains. En bas : les mêmes grains, d'autres phrases."""
    g = 22
    T = (f.X1 - f.X0 - 2 * g) / 3
    ph = f.ou(74, 58)
    H = T * f.ou(1.18, 0.96)
    y1 = Y(0) + ph
    y2 = y1 + H + f.ou(118, 84)
    b = quand(5, "Garde les grains")
    q1, q2 = p(t, DEBUTS[5] - 0.3, 0.3), p(t, b, 0.4)
    mot(c, f.X0, y1 - ph / 2 - 4, "même phrase, autres grains", f.ou(33, 28), AMBRE, q1, "lm")
    mot(c, f.X0, y2 - ph / 2 - 4, "mêmes grains, autre phrase", f.ou(33, 28), GREEN, q2, "lm")
    r = quand(5, "la même phrase")
    e = quand(5, "change la phrase")
    lots = ((y1, q1, ("lion-b", "lion-c", "lion-d"), [r + 0.25 * k for k in range(3)], AMBRE, (3, 9, 14)),
            (y2, q2, ("lion-30", "elephant", "bus"), [b + 0.3, quand(5, "un éléphant") - 0.35, quand(5, "ou un bus") - 0.3], GREEN, (0, 0, 0)))
    for y, q, noms, ts, coul, tour in lots:
        if not q:
            continue
        for k, nom in enumerate(noms):
            x = f.X0 + k * (T + g)
            bruit = image("lion-00")
            if tour[k]:                                     # d'autres grains : le même hasard, pris ailleurs
                bruit = bruit.rotate(90 * (k + 1)).transpose(Image.FLIP_LEFT_RIGHT)
            u = p(t, ts[k], 0.7)
            im = Image.blend(bruit, image(nom), u)
            i, *_ = vue(im, 0.44 if tour[k] else 0.58, 0.56 if tour[k] else 0.5, 512 * min(1, T / H), 512 * min(1, H / T), (round(T * c.s), round(H * c.s)))
            coller(c, i, x, y, x + T, y + H, 18, q, bord=mix(TRAIT, coul, u))
    z = p(t, quand(5, "Et regarde le palmier"), 0.4)
    if z:                                                   # le même palmier, à la même place : il vient des grains
        lv = min(1, T / H)
        for k, px in enumerate((0.89, 0.89, 0.875)):
            x = f.X0 + k * (T + g) + (px - (1 - lv)) / lv * T
            y = y2 + 0.26 * H
            c.d.ellipse(c._p(x - T * 0.15, y - T * 0.30, x + T * 0.15, y + T * 0.30), outline=fondu(WHITE, z), width=7 * c.s)


LUNETTES = (0.287, 0.886)


def scene_preuve(c, t):
    cote = f.ou(840, 640)
    y0 = Y(0)
    x0 = cadre(c, _taille("lion-30", round(cote * c.s)), y0, cote)
    q = p(t, quand(6, "Regarde dans"), 0.5)
    if q:
        px, py = x0 + LUNETTES[0] * cote, y0 + LUNETTES[1] * cote
        r0 = cote * 0.085
        c.d.ellipse(c._p(px - r0 * 1.5, py - r0 * 0.8, px + r0 * 1.5, py + r0 * 0.8), outline=fondu(RED, q), width=6 * c.s)
        R = f.ou(206, 168)
        cx, cy = f.X1 - R + 4, Y(1) - R + f.ou(30, 14)
        trait(c, [(px + r0 * 1.2, py + r0 * 0.5), (cx - R * 0.8, cy - R * 0.55)], fondu(RED, q), 4)
        i, *_ = vue(image("lion-30"), *LUNETTES, 130, 130, (round(2 * R * c.s),) * 2)
        coller(c, i, cx - R, cy - R, cx + R, cy + R, q=q, bord=RED, larg=7, rond=True)
        z = p(t, quand(6, "une deuxième"), 0.4)
        yy = Y(1) - f.ou(130, 96)
        mot(c, f.X0, yy, "une 2e paire !", f.ou(44, 37), RED, z, "lm", display=True)
        mot(c, f.X0, yy + f.ou(62, 50), "personne n'a demandé ça", f.ou(29, 25), MUTED, p(t, quand(6, "Personne"), 0.4), "lm")
    k = p(t, quand(6, "mais ce n'est"), 0.25)
    if k:                                                   # le tampon
        w, h = f.ou(640, 520), f.ou(130, 108)
        s = c.s
        im = Image.new("RGBA", (round(w * s), round(h * s)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((3 * s, 3 * s, im.width - 3 * s, im.height - 3 * s), radius=16 * s, outline=RED + (255,), width=8 * s, fill=(20, 4, 6, 225))
        ft = c.display(f.ou(66, 54))
        d.text((im.width / 2, im.height / 2), "PAS UNE PREUVE", font=ft.font_variant(size=round(f.ou(66, 54) * s)) if ft.size < 40 * s else ft, fill=RED + (255,), anchor="mm")
        im = im.rotate(8, expand=True, resample=Image.BICUBIC)
        e = 1 + 0.5 * (1 - k)
        im = im.resize((round(im.width * e), round(im.height * e)), Image.BICUBIC)
        a = im.getchannel("A").point(lambda v: int(v * k))
        c.img.paste(im.convert("RGB"), (round(f.W / 2 * s - im.width / 2), round((y0 + cote * 0.22) * s - im.height / 2)), a)


f.scenes = [scene_demande, scene_abime, scene_exercice, scene_grains, scene_lion, scene_autres, scene_preuve]
f.instants = [(0, "sur la plage", 0.2), (0, "est là", 0.6), (1, "une vraie", 0.3), (1, "beaucoup", 0.2), (1, "voir.", 0.4), (2, "les enlever", 0.7), (2, "millions et", 0.4), (2, "sait", 0.4),
              (3, "rien.", 0.2), (4, "ta phrase", 0.3), (4, "Une masse", 0.2), (4, "du bleu", 0.3), (4, "apparaît", 1.0), (5, "un autre lion", 0.6), (5, "éléphant", 0.5), (5, "bus", 0.5), (5, "sa place", 0.3), (6, "deuxième", 0.8), (6, "preuve", 0.4)]

if __name__ == "__main__":
    f.lancer(sys.argv[1:])
