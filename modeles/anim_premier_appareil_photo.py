"""Vidéo explicative avec voix : comment marche une photo numérique, de la pellicule au téléphone (Kodak, 1975).

    python modeles/anim_premier_appareil_photo.py apercu [dossier]  # une image fixe par étape et par format
    python modeles/anim_premier_appareil_photo.py voix     # génère la voix (un seul appel), les pauses et les mots
    python modeles/anim_premier_appareil_photo.py          # les deux vidéos, puis le son
    python modeles/anim_premier_appareil_photo.py son      # refait seulement le son

Sortie dans calendrier/2026-12-18-saviez-vous-premier-appareil-photo/ : photo-voix-4x5.mp4 et photo-voix-9x16.mp4.
Siméon (03/12) : la première version (53 s) allait trop vite ; « qu'on explique correctement comment le truc
fonctionne, comment ça fonctionnait avant, comment ça fonctionne aujourd'hui… la vidéo peut être longue ».
Puis, sur la version longue : « la voix et la vidéo sont souvent en décalé » et « utilisons une photo bien connue…
pas juste des bruits de pixels ». Donc :
- chaque événement tombe sur l'instant où le mot est prononcé (voix-photo-mots.json, voir voix.transcrire) ;
- une vraie photo, nette et riche en détails, choisie par Siméon : Angélique Kidjo en concert (Shawn Miller,
  Library of Congress, 2023, CC0 ; modeles/photos/LISEZMOI.md), créditée à l'écran. Elle sert de fil rouge : négatif,
  grille du capteur, rendu de 1975 reconstitué (100 × 100, tons moyens en parasites), filtres couleur sur ses
  bracelets, et le même zoom sur l'œil en 1975 et aujourd'hui.
Trois parties : AVANT (la pellicule), 1975 (l'appareil de Sasson, pièce par pièce), AUJOURD'HUI (le téléphone).

Faits et sources :
- IEEE Spectrum, « Kodak's first digital camera » (J. Goodrich, 6 avril 2022) : capteur CCD Fairchild 100 × 100,
  noir et blanc ; CCD inventés en 1969 aux Bell Labs, ils « captent une image mais ne la stockent pas » ; Sasson sur
  le sujet en 1974 ; objectif et mécanisme d'exposition d'une caméra Kodak XL55 ; convertisseur analogique-numérique
  Motorola ; mémoire DRAM (12 puces) ; 16 piles AA ; 3,6 kg, « à peu près la taille d'un grille-pain » ; capture en
  50 ms, 23 s pour l'écrire sur la cassette ; 30 images par cassette ; lecteur construit exprès, signal pour
  télévision, image affichée « environ 30 secondes plus tard » ; première photo en décembre 1975, une technicienne
  du labo, Joy Marshall, visage non visible ; les dirigeants « ne voyaient pas de marché » ; jamais commercialisé ;
  brevet américain accordé en 1978 (US 4 131 919) ; avant : « déposer la pellicule et attendre des jours ».
- Wikipédia, « Steven Sasson » : 23 s par image sur cassette ; 0,01 mégapixel ; 3,6 kg.
- Brevet US 3 971 065 (Bryce E. Bayer, Eastman Kodak, accordé le 20 juillet 1976) : mosaïque de filtres couleur,
  éléments verts (luminance) en damier, donc deux fois plus de vert.
La photo de Joy Marshall n'a pas été gardée (Sasson ne l'a pas sauvegardée). Siméon (03/12) : montrer à quoi ça
ressemblait, mais dire clairement que ce n'est pas la vraie photo. Illustration : une photo de labo de 1977 (NASA,
domaine public, modeles/photos/labo-nasa-1977.jpg) passée au même rendu, avec « Illustration : pas la vraie photo* ».
"""

import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-18-saviez-vous-premier-appareil-photo"
NOM = "photo-voix"
VOIX = OUT / "voix-photo.wav"
MOTS = OUT / "voix-photo-mots.json"
PHOTOS = ROOT / "modeles" / "photos"
AMBRE = (255, 206, 92)
BLEU = (96, 150, 255)
ROUGE = (240, 92, 92)
CREDIT = "Photo : Shawn Miller, Library of Congress, 2023 (domaine public, CC0)"
CREDIT_EINSTEIN = CREDIT_TERRE = CREDIT

TEXTES = [
    "Tu prends une photo, et elle s'affiche en une fraction de seconde. Mais que se passe-t-il vraiment dans ton téléphone ? Pour bien le comprendre, il faut remonter avant le numérique… à l'époque de la pellicule.",
    "Un appareil photo contenait alors un film : une bande de plastique couverte de minuscules cristaux d'argent, sensibles à la lumière. Quand tu déclenches, la lumière entre une fraction de seconde et modifie ces cristaux. Mais rien ne se voit encore : l'image est là… invisible.",
    "Pour la faire apparaître, on développe le film dans des bains chimiques, à l'abri de la lumière. Les cristaux éclairés noircissent. On obtient un négatif, où tout est inversé. Puis on tire la photo sur du papier. Un rouleau, c'est vingt-quatre ou trente-six photos, pas une de plus. Et il faut souvent des jours pour savoir si elles sont réussies… ou floues.",
    "En mille neuf cent soixante-neuf, un nouveau composant est inventé : le capteur CCD. Il sait capter une image… mais pas la garder. Quelques années plus tard, chez Kodak, un jeune ingénieur, Steven Sasson, est chargé de voir ce qu'on peut en faire.",
    "Son idée : remplacer la pellicule par ce capteur. Imagine une grille de cent cases sur cent : dix mille cases en tout. Chaque case transforme la lumière qu'elle reçoit en charge électrique. Beaucoup de lumière : beaucoup de charge. Peu de lumière : presque rien.",
    "Un convertisseur mesure ensuite chaque charge, et la change en nombre. Un petit nombre pour une case sombre, un grand nombre pour une case claire. La photo n'est plus une trace chimique. C'est une liste de dix mille nombres.",
    "Pour construire l'appareil, il récupère l'objectif d'une caméra Kodak, et ajoute des circuits, des puces de mémoire… et seize piles. Le tout pèse trois kilos six. À peu près la taille d'un grille-pain.",
    "Au déclenchement, le capteur saisit l'image en cinquante millièmes de seconde. Les nombres passent dans la mémoire, puis sont copiés sur une cassette magnétique. Et là, il faut patienter : vingt-trois secondes pour une seule photo. Une cassette en garde trente.",
    "Et pour voir la photo ? L'appareil n'a pas d'écran. On sort la cassette, on la glisse dans un lecteur construit exprès, branché sur une télévision. Le lecteur relit les nombres et reforme l'image. Une trentaine de secondes plus tard, elle apparaît. En noir et blanc.",
    "Décembre mille neuf cent soixante-quinze : la toute première photo montre une technicienne du labo, Joy Marshall. L'image est si grossière que son visage ne se distingue pas. Mais le principe marche. Pourtant, les dirigeants de Kodak n'y voient pas de marché. Un brevet est accordé en mille neuf cent soixante-dix-huit… mais l'appareil ne sera jamais vendu.",
    "Aujourd'hui, ton téléphone suit exactement le même chemin : lumière, charge électrique, nombre, mémoire. Mais son capteur compte des dizaines de millions de cases. Cinquante mégapixels, c'est cinq mille fois plus qu'en mille neuf cent soixante-quinze.",
    "Et la couleur ? Une case ne mesure que la quantité de lumière, pas sa couleur. Alors on pose devant chacune un filtre rouge, vert ou bleu, avec deux fois plus de vert, car notre œil y est plus sensible. Cette mosaïque a été inventée… chez Kodak aussi, par Bryce Bayer, brevetée en mille neuf cent soixante-seize.",
    "Chaque case ne connaît donc qu'une seule couleur : le téléphone devine les deux autres grâce à ses voisines. Puis une puce affine l'image, la compresse, et l'enregistre dans une mémoire sans aucune pièce qui bouge. Le tout, en une fraction de seconde.",
    "Lumière, charge, nombre, mémoire : c'est le chemin inventé en mille neuf cent soixante-quinze, avec dix mille cases et vingt-trois secondes de patience. Il est toujours là… dans ta poche.",
]

# (partie, titre, détail) : la légende sous chaque scène
ETAPES = [
    ("", "Que se passe-t-il ?", "Entre le clic et la photo à l'écran. Pour comprendre, on remonte à la pellicule."),
    ("AVANT", "La pellicule", "Un film couvert de cristaux d'argent. La lumière les modifie : l'image est là, invisible."),
    ("AVANT", "Le développement", "Bains chimiques, négatif, tirage papier. 24 ou 36 photos par rouleau, des jours d'attente."),
    ("1975", "Le capteur CCD", "Inventé en 1969 : il capte une image, mais ne la garde pas. Kodak confie le sujet à Steven Sasson."),
    ("1975", "De la lumière à la charge", "100 × 100 cases. Chaque case change la lumière reçue en charge électrique."),
    ("1975", "De la charge au nombre", "Un convertisseur mesure chaque case. La photo devient une liste de 10 000 nombres."),
    ("1975", "Le prototype", "Objectif de caméra Kodak, circuits, mémoire, 16 piles. 3,6 kg."),
    ("1975", "Du nombre à la cassette", "Capture en 0,05 s. Écriture sur cassette : 23 s par photo, 30 photos par cassette."),
    ("1975", "Voir la photo", "Pas d'écran : un lecteur relit la cassette et affiche l'image sur une télé, ~30 s plus tard."),
    ("1975", "La première photo", "Décembre 1975, Joy Marshall. Kodak ne voit pas de marché : brevet en 1978, jamais vendu."),
    ("AUJOURD'HUI", "Le même chemin", "Lumière, charge, nombre, mémoire. 50 mégapixels : 5 000 fois plus de cases."),
    ("AUJOURD'HUI", "La couleur", "Un filtre rouge, vert ou bleu sur chaque case, deux fois plus de vert. Bryce Bayer, Kodak, 1976."),
    ("AUJOURD'HUI", "En une fraction de seconde", "Le téléphone devine les couleurs manquantes, affine, compresse, enregistre."),
    ("", "Toujours dans ta poche", "Lumière, charge, nombre, mémoire : le chemin de 1975."),
]
N = len(TEXTES)

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=50, haut=290, bas=975, legende=1005, nom_px=36, texte_px=23),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=60, haut=440, bas=1390, legende=1440, nom_px=44, texte_px=28),
}

# Calage sur la voix : pauses données par voix.decouper (voix générée le 03/12, 3 min 07).
DECALAGE = 0.5
PAUSES = [11.57, 23.56, 42.5, 56.48, 69.17, 78.5, 89.44, 104.49, 117.96, 135.85, 149.25, 164.81, 177.51]
FIN_VOIX = 186.35
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 2.4


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")


def debut(k):
    return DECALAGE if k == 0 else DEBUTS[k - 1]


def fin(k):
    return DEBUTS[k] if k < len(DEBUTS) else FIN_VOIX + DECALAGE


def etape_de(t):
    return max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])


# ---------- le temps : chaque événement tombe sur le mot prononcé ----------
_INSTANTS = None
if MOTS.exists():
    import voix as _voix
    _INSTANTS = _voix.instants(TEXTES, json.loads(MOTS.read_text(encoding="utf-8")))


def T(k, m, n=1):
    """Instant (s, dans la vidéo) où la voix prononce le mot `m` (n-ième occurrence) du paragraphe k."""
    texte, i = TEXTES[k], -1
    for _ in range(n):
        i = texte.find(m, i + 1)
    if i < 0:
        raise ValueError(f"« {m} » absent du paragraphe {k}")
    if _INSTANTS:
        return DECALAGE + _INSTANTS[k](i)
    return debut(k) + (fin(k) - debut(k)) * i / len(texte)


def ap(t, k, m, d=0.35, n=1):
    """0 → 1 en douceur, à partir du moment où le mot est dit (légèrement en avance : l'œil suit la voix)."""
    return adoucir((t - T(k, m, n) + 0.08) / d)


def entre(t, a, b):
    return max(0.0, min(1.0, (t - a) / max(0.05, b - a)))


def coul(couleur, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(v * p) for v in couleur)


def nombre(n, decimales=0):
    return f"{n:,.{decimales}f}".replace(",", " ").replace(".", ",")


def zone():
    m = 84
    return m, F["haut"], W - m, F["bas"]


# ---------- les photos ----------
_photos = {}
# Les cadrages, en pixels de la photo (1447 × 2000) : Angélique Kidjo en concert, Library of Congress, 2023.
CADRES = {
    "portrait": (180, 60, 1380, 1260),    # tête et épaules
    "tete": (480, 420, 1080, 1020),       # le visage
    "detail": (270, 1380, 470, 1580),     # les bracelets de perles : plein de couleurs
    "oeil": (555, 580, 755, 780),         # un œil, pour comparer les détails
}
BOITE_DETAIL = CADRES["detail"]


def photo(nom):
    if nom not in _photos:
        if nom == "entiere":
            _photos[nom] = Image.open(PHOTOS / "kidjo-2023-library-of-congress.jpg").convert("RGB")
        elif nom in CADRES:
            _photos[nom] = photo("entiere").crop(CADRES[nom])
        elif nom.startswith("basse_"):                   # en n × n, noir et blanc : la définition du capteur de 1975
            base, n = nom.split("_")[1], int(nom.split("_")[2])
            _photos[nom] = ImageOps.grayscale(photo(base)).resize((n, n), Image.BOX).convert("RGB")
        elif nom == "reconstitution":                    # le rendu de 1975 : voir reconstituer()
            _photos[nom] = reconstituer(photo("portrait"))
        elif nom == "joy":                               # la photo n° 1, perdue : une illustration, voir plus bas
            labo = Image.open(PHOTOS / "labo-nasa-1977.jpg").convert("RGB")
            _photos[nom] = reconstituer(labo, bas_p=0.35, haut_p=0.65)
    return _photos[nom]


def reconstituer(im, n=100, graine=1975, bas_p=0.38, haut_p=0.72):
    """Reconstitution du rendu du prototype de 1975 (IEEE Spectrum) : 100 × 100, noir et blanc ; les zones
    nettement sombres ou claires passent, les tons intermédiaires sortent en parasites (« static »)."""
    g = ImageOps.grayscale(im).resize((n, n), Image.BOX)
    valeurs = sorted(g.get_flattened_data() if hasattr(g, 'get_flattened_data') else g.getdata())
    bas, haut = valeurs[int(len(valeurs) * bas_p)], valeurs[int(len(valeurs) * haut_p)]
    rnd = random.Random(graine)
    sortie = Image.new("L", (n, n))
    for j in range(n):
        for i in range(n):
            v = g.getpixel((i, j))
            sortie.putpixel((i, j), 18 if v <= bas else 235 if v >= haut else rnd.randint(0, 255))
    return sortie.convert("RGB")


def luminances(nom, n):
    """Luminosité de chaque case (0 à 1), contraste étiré : la peau sombre et les reflets restent lisibles."""
    petit = ImageOps.autocontrast(ImageOps.grayscale(photo(nom)).resize((n, n), Image.BOX), cutoff=2)
    return [[0.04 + 0.96 * petit.getpixel((i, j)) / 255 for i in range(n)] for j in range(n)]


def couleurs(nom, n):
    petit = photo(nom).resize((n, n), Image.BOX)
    return [[petit.getpixel((i, j)) for i in range(n)] for j in range(n)]


def coller(c, im, x, y, w, h, a=1.0, net=False, teinte=None):
    """Colle une photo dans le visuel. `net` : agrandissement sans lissage (on voit les cases)."""
    if a <= 0:
        return
    im = im.resize((max(1, int(w * c.s)), max(1, int(h * c.s))), Image.NEAREST if net else Image.LANCZOS)
    if teinte:
        im = Image.merge("RGB", [b.point(lambda v, f=f: int(v * f)) for b, f in zip(im.split(), teinte)])
    if a < 1:
        im = Image.blend(Image.new("RGB", im.size, (0, 0, 0)), im, a)
    c.img.paste(im, (int(x * c.s), int(y * c.s)))


def credit(c, texte, p=1.0):
    x0, y0, x1, y1 = zone()
    etiquette(c, x1, y1 + 2, texte, FAINT, 16, anchor="ra", p=p)


# ---------- dessins communs ----------
def fleche(c, x0, y0, x1, y1, couleur=MUTED, l=3, part=1.0):
    if part <= 0:
        return
    x1, y1 = x0 + (x1 - x0) * part, y0 + (y1 - y0) * part
    c.d.line(c._p(x0, y0, x1, y1), fill=couleur, width=l * c.s)
    a = math.atan2(y1 - y0, x1 - x0)
    for da in (2.6, -2.6):
        c.d.line(c._p(x1, y1, x1 + 14 * math.cos(a + da), y1 + 14 * math.sin(a + da)), fill=couleur, width=l * c.s)


def etiquette(c, x, y, texte, couleur=TEXT, taille=22, poids=500, anchor="la", p=1.0):
    if p > 0:
        c.text((x, y), texte, c.mono(taille, min(poids, 500)), coul(couleur, p), anchor=anchor)


def titre_scene(c, x, y, texte, couleur=GREEN, taille=96, p=1.0, anchor="la"):
    if p > 0:
        c.glitch((x - 4, y), texte, c.display(taille, 700), coul(couleur, p), offset=6, anchor=anchor)


def boite(c, x0, y0, x1, y1, couleur, p=1.0, fond=SURFACE, epais=3):
    if p > 0:
        c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=12 * c.s, fill=fond, outline=coul(couleur, p), width=epais * c.s)


def cassette(c, x0, y0, w, angle, contour=MUTED):
    s, h = c.s, w * 0.62
    c.d.rounded_rectangle(c._p(x0, y0, x0 + w, y0 + h), radius=12 * s, fill=SURFACE, outline=contour, width=3 * s)
    c.d.rounded_rectangle(c._p(x0 + w * 0.12, y0 + h * 0.18, x0 + w * 0.88, y0 + h * 0.62), radius=8 * s, outline=LINE, width=2 * s)
    for k in (0.32, 0.68):
        cx, cy, r = x0 + w * k, y0 + h * 0.4, w * 0.09
        c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=GREEN, width=3 * s)
        for b in range(3):
            a = angle + b * 2 * math.pi / 3
            c.d.line(c._p(cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)), fill=GREEN, width=3 * s)


def puce(c, cx, cy, l, texte="", couleur=GREEN, p=1.0, grille=0):
    """Une puce électronique : un carré, des pattes sur les quatre côtés."""
    if p <= 0:
        return
    s, k = c.s, coul(couleur, p)
    x0, y0, x1, y1 = cx - l / 2, cy - l / 2, cx + l / 2, cy + l / 2
    for n in range(6):
        u = x0 + l * (n + 0.5) / 6
        c.d.line(c._p(u, y0 - 12, u, y0), fill=coul(MUTED, p), width=3 * s)
        c.d.line(c._p(u, y1, u, y1 + 12), fill=coul(MUTED, p), width=3 * s)
        v = y0 + l * (n + 0.5) / 6
        c.d.line(c._p(x0 - 12, v, x0, v), fill=coul(MUTED, p), width=3 * s)
        c.d.line(c._p(x1, v, x1 + 12, v), fill=coul(MUTED, p), width=3 * s)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=8 * s, fill=SURFACE, outline=k, width=3 * s)
    if grille:
        g = l * 0.62 / grille
        gx, gy = cx - l * 0.31, cy - l * 0.36
        for j in range(grille):
            for i in range(grille):
                c.d.rectangle(c._p(gx + i * g + 1, gy + j * g + 1, gx + (i + 1) * g - 2, gy + (j + 1) * g - 2), outline=coul(LINE, p), width=1 * s)
    if texte:
        c.text((cx, cy + (l * 0.39 if grille else 0)), texte, c.mono(int(l * 0.1) + 8, 500), k, anchor="mm")


def television(c, x0, y0, w, contenu=None, p=1.0):
    s, h = c.s, w * 0.78
    c.d.rounded_rectangle(c._p(x0, y0, x0 + w, y0 + h), radius=18 * s, fill=SURFACE, outline=coul(MUTED, p), width=3 * s)
    e = (x0 + w * 0.08, y0 + h * 0.1, x0 + w * 0.72, y0 + h * 0.9)
    c.d.rounded_rectangle(c._p(*e), radius=14 * s, fill=(6, 14, 10), outline=coul(LINE, p), width=2 * s)
    for k in range(2):
        bx, by, r = x0 + w * 0.86, y0 + h * (0.3 + 0.22 * k), w * 0.045
        c.d.ellipse(c._p(bx - r, by - r, bx + r, by + r), outline=coul(MUTED, p), width=2 * s)
    c.d.line(c._p(x0 + w * 0.3, y0, x0 + w * 0.2, y0 - h * 0.22), fill=coul(MUTED, p), width=3 * s)
    c.d.line(c._p(x0 + w * 0.42, y0, x0 + w * 0.52, y0 - h * 0.22), fill=coul(MUTED, p), width=3 * s)
    if contenu:
        contenu(*e)
    return e


def pile(c, x, y, l, h, p=1.0):
    s = c.s
    c.d.rounded_rectangle(c._p(x, y + 5, x + l, y + h), radius=4 * s, outline=coul(AMBRE, p), width=2 * s)
    c.d.rectangle(c._p(x + l * 0.3, y, x + l * 0.7, y + 5), fill=coul(AMBRE, p))


def chemin(c, x0, y, x1, actifs, taille=22, hauteur=84):
    """Lumière → charge → nombre → mémoire : quatre boîtes reliées. `actifs` : combien sont allumées (0 à 4)."""
    noms = ["lumière", "charge", "nombre", "mémoire"]
    couleurs_ = [AMBRE, GREEN, VIOLET_SOFT, WHITE]
    gap = 34
    w = (x1 - x0 - 3 * gap) / 4
    for k, (nm, cl) in enumerate(zip(noms, couleurs_)):
        r = max(0.0, min(1.0, actifs[k] if isinstance(actifs, list) else actifs - k))
        if r <= 0:
            continue
        bx = x0 + k * (w + gap)
        boite(c, bx, y, bx + w, y + hauteur, cl, r)
        c.text((bx + w / 2, y + hauteur / 2), nm, c.mono(taille, 500), coul(cl, r), anchor="mm")
        if k:
            fleche(c, bx - gap + 4, y + hauteur / 2, bx - 4, y + hauteur / 2, coul(MUTED, r), l=2)


def barres(c, x, y, cote, lum, part=1.0, surbrillance=None):
    """La grille du capteur : dans chaque case, une barre de charge proportionnelle à la lumière reçue."""
    n = len(lum)
    pc = cote / n
    for j in range(n):
        for i in range(n):
            bx, by = x + i * pc, y + j * pc
            cl = WHITE if surbrillance == (i, j) else LINE
            c.d.rectangle(c._p(bx + 1, by + 1, bx + pc - 1, by + pc - 1), outline=cl, width=(2 if cl == WHITE else 1) * c.s)
            hh = (pc - 6) * lum[j][i] * part
            if hh > 0.5:
                c.d.rectangle(c._p(bx + 3, by + pc - 3 - hh, bx + pc - 3, by + pc - 3), fill=GREEN)


# ---------- les scènes : une par paragraphe ----------
def s_intro(c, t):
    x0, y0, x1, y1 = zone()
    haut = y1 - y0 - 20
    larg = haut / 2.1
    cx = x0 + larg / 2 + 6
    clic, affiche = T(0, "photo"), T(0, "s'affiche")

    def viseur(ex0, ey0, ex1, ey1):
        w, h = ex1 - ex0, ey1 - ey0
        p = photo("portrait")
        cote = min(w, h * 0.62)
        coller(c, p, ex0 + (w - cote) / 2, ey0 + h * 0.12, cote, cote)
        r = w * 0.11
        bx, by = (ex0 + ex1) / 2, ey1 - r * 1.8
        c.d.ellipse(c._p(bx - r, by - r, bx + r, by + r), outline=WHITE, width=4 * c.s)
        c.d.ellipse(c._p(bx - r * 0.75, by - r * 0.75, bx + r * 0.75, by + r * 0.75), fill=WHITE)
        if 0 <= t - clic < 0.18:                         # l'obturateur : l'écran blanchit un instant
            c.d.rectangle(c._p(ex0, ey0, ex1, ey1), fill=(235, 240, 236))
        v = adoucir((t - affiche) / 0.3)
        if v > 0:                                        # la photo prise, en vignette
            tw = w * 0.26
            coller(c, p, ex0 + 14, by - tw / 2, tw, tw, v)
            c.d.rectangle(c._p(ex0 + 14, by - tw / 2, ex0 + 14 + tw, by + tw / 2), outline=coul(WHITE, v), width=2 * c.s)
    c.telephone(cx, (y0 + y1) / 2, haut, contenu=viseur)
    # à droite : clic → ? → photo
    dx0, dx1 = cx + larg / 2 + 50, x1
    hb = 86
    a, b, m = adoucir((t - clic) / 0.3), adoucir((t - affiche) / 0.3), ap(t, 0, "Mais")
    ya, yq, yb = y0 + 40, y0 + 40 + hb + 60, y0 + 40 + 2 * hb + 220
    boite(c, dx0, ya, dx1, ya + hb, GREEN, a)
    etiquette(c, (dx0 + dx1) / 2, ya + hb / 2, "le clic", GREEN, 26, anchor="mm", p=a)
    boite(c, dx0, yb, dx1, yb + hb, WHITE, b)
    etiquette(c, (dx0 + dx1) / 2, yb + hb / 2, "la photo à l'écran", WHITE, 24, anchor="mm", p=b)
    etiquette(c, (dx0 + dx1) / 2, yb + hb + 28, "une fraction de seconde", MUTED, 20, anchor="mm", p=ap(t, 0, "fraction"))
    if m > 0:
        fleche(c, (dx0 + dx1) / 2, ya + hb + 8, (dx0 + dx1) / 2, yq - 8, MUTED, part=m)
        boite(c, dx0, yq, dx1, yq + 100, VIOLET_SOFT, m, epais=4)
        c.text(((dx0 + dx1) / 2, yq + 50), "?", c.display(70, 700), coul(VIOLET_SOFT, m), anchor="mm")
        fleche(c, (dx0 + dx1) / 2, yq + 108, (dx0 + dx1) / 2, yb - 8, MUTED, part=m)
        etiquette(c, dx0, yq + 112, "dans le téléphone", VIOLET_SOFT, 19, p=m)
    pe = ap(t, 0, "pellicule")
    if pe > 0:
        etiquette(c, dx0, y1 - 74, "pour comprendre,", MUTED, 21, p=pe)
        etiquette(c, dx0, y1 - 44, "retour à la pellicule", AMBRE, 23, p=pe)
    credit(c, CREDIT_EINSTEIN)


def film(c, x0, y0, x1, y1, a=1.0):
    s = c.s
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=coul((34, 24, 12), a), outline=coul(AMBRE, a), width=2 * s)
    for x in range(int(x0) + 14, int(x1) - 20, 34):
        for yy in (y0 + 10, y1 - 26):
            c.d.rounded_rectangle(c._p(x, yy, x + 18, yy + 16), radius=3 * s, fill=(0, 0, 0))


def s_pellicule(c, t):
    x0, y0, x1, y1 = zone()
    h = y1 - y0
    sh = min(380, h * 0.55)
    fy0 = y0 + (h - sh) * 0.55
    fy1 = fy0 + sh
    film(c, 0, fy0, W, fy1, ap(t, 1, "film"))
    cote = sh - 70
    fx = W / 2 - cote / 2
    fyy = fy0 + 35
    c.d.rectangle(c._p(fx - 30 - cote, fyy, fx - 30, fyy + cote), outline=coul(LINE, ap(t, 1, "film")), width=2 * c.s)
    c.d.rectangle(c._p(fx + cote + 30, fyy, fx + 2 * cote + 30, fyy + cote), outline=coul(LINE, ap(t, 1, "film")), width=2 * c.s)
    etiquette(c, x0, fy0 - 36, "le film : une bande de plastique", AMBRE, 22, p=ap(t, 1, "bande"))
    # les cristaux d'argent, dans une image du film
    n = 30
    lum = luminances("tete", n)
    pc = cote / n
    apparus = ap(t, 1, "cristaux", 0.5)
    modif = ap(t, 1, "modifie", 0.6)
    for j in range(n):
        for i in range(n):
            px, py = fx + (i + 0.5) * pc, fyy + (j + 0.5) * pc
            r = pc * 0.3
            fond = (110, 108, 100)
            if lum[j][i] > 0.42 and modif > 0:          # les cristaux touchés par la lumière
                fond = tuple(int(f + (v - f) * modif * min(1, (lum[j][i] - 0.42) * 3)) for f, v in zip(fond, VIOLET_SOFT))
            c.d.ellipse(c._p(px - r, py - r, px + r, py + r), fill=coul(fond, apparus))
    etiquette(c, x0, fy1 + 16, "des cristaux d'argent, sensibles à la lumière", TEXT, 22, p=apparus)
    d = T(1, "déclenches")
    lu = adoucir((t - d) / 0.2) * (1 - adoucir((t - T(1, "modifie") - 1.2) / 0.4))
    if lu > 0:
        for k in range(11):
            xa = W / 2 + (k - 5) * 22
            xb = fx + cote * (k + 0.5) / 11
            c.d.line(c._p(xa, y0 + 60, xb, fyy), fill=coul(AMBRE, lu * 0.8), width=3 * c.s)
        etiquette(c, W / 2, y0 + 34, "la lumière entre", AMBRE, 24, anchor="mm", p=lu)
    etiquette(c, x0, fy1 + 52, "les cristaux touchés changent", VIOLET_SOFT, 22, p=modif * (1 - ap(t, 1, "rien")))
    v = ap(t, 1, "rien", 0.4)
    if v > 0:
        c.text((x0, y0), "image latente", c.display(44, 600), coul(VIOLET_SOFT, v))
        etiquette(c, x0, y0 + 60, "elle est là, mais invisible à l'œil", MUTED, 21, p=v)
        etiquette(c, x0, fy1 + 52, "(ici en violet pour la voir)", MUTED, 21, p=v)


def s_developpement(c, t):
    x0, y0, x1, y1 = zone()
    h = y1 - y0
    bains = [("révélateur", AMBRE), ("arrêt", MUTED), ("fixateur", GREEN)]
    a = ap(t, 2, "bains")
    bw, bh = (x1 - x0 - 60) / 3, min(110, h * 0.15)
    yb0 = y0 + 26
    for k, (nm, cl) in enumerate(bains):
        bx = x0 + k * (bw + 30)
        boite(c, bx, yb0, bx + bw, yb0 + bh, cl, a, fond=None)
        if a > 0:
            niveau = yb0 + bh * 0.35 + 6 * math.sin(t * 3 + k)
            c.d.rectangle(c._p(bx + 4, niveau, bx + bw - 4, yb0 + bh - 4), fill=coul(tuple(v // 4 for v in cl), a))
        etiquette(c, bx + bw / 2, yb0 + bh + 22, nm, cl, 20, anchor="mm", p=a)
    etiquette(c, x0, y0 - 8, "dans le noir :", MUTED, 20, p=ap(t, 2, "abri"))
    yy = yb0 + bh + 74
    taille = min(h * 0.36, (x1 - x0) * 0.36)
    n = ap(t, 2, "négatif", 0.4)
    if n > 0:
        film(c, x0 - 14, yy - 28, x0 + taille + 14, yy + taille + 28, n)
        neg = ImageOps.invert(ImageOps.grayscale(photo("portrait"))).convert("RGB")
        coller(c, neg, x0, yy, taille, taille, n, teinte=(1.0, 0.78, 0.55))
        etiquette(c, x0, yy + taille + 40, "le négatif : tout est inversé", AMBRE, 21, p=n)
    pa = ap(t, 2, "papier", 0.4)
    if pa > 0:
        fleche(c, x0 + taille + 40, yy + taille / 2, x1 - taille - 40, yy + taille / 2, MUTED, part=pa)
        px = x1 - taille
        c.d.rectangle(c._p(px - 14, yy - 14, x1, yy + taille + 14), fill=coul((236, 232, 222), pa))
        coller(c, ImageOps.grayscale(photo("portrait")).convert("RGB"), px, yy, taille - 14, taille, pa, teinte=(1.0, 0.96, 0.88))
        etiquette(c, px - 14, yy + taille + 40, "le tirage sur papier", TEXT, 21, p=pa)
    yb = yy + taille + 92
    r = ap(t, 2, "vingt-quatre")
    if r > 0:
        c.text((x0, yb), "24 / 36", c.display(60, 700), coul(AMBRE, r))
        etiquette(c, x0, yb + 72, "photos par rouleau", TEXT, 21, p=r)
    jt = T(2, "jours")
    j = ap(t, 2, "jours")
    if j > 0:
        jours = 1 + int(2 * entre(t, jt, jt + 1.6))
        c.text((x1, yb), f"J+{jours}", c.display(60, 700), coul(VIOLET_SOFT, j), anchor="ra")
        etiquette(c, x1, yb + 72, "avant de voir le résultat", TEXT, 21, anchor="ra", p=j)
    credit(c, CREDIT_EINSTEIN, max(n, pa))


def s_ccd(c, t):
    x0, y0, x1, y1 = zone()
    h = y1 - y0
    a = ap(t, 3, "mille neuf")
    titre_scene(c, x0, y0, "1969", AMBRE, 100, a)
    etiquette(c, x0, y0 + 120, "Laboratoires Bell (États-Unis)", MUTED, 22, p=a)
    l = min(h * 0.34, 230)
    puce(c, x1 - l / 2 - 20, y0 + l / 2 + 20, l, "capteur CCD", GREEN, ap(t, 3, "capteur"), grille=8)
    yl = y0 + max(l + 90, 200)
    v = ap(t, 3, "capter")
    if v > 0:
        c.check(x0, yl + 4, 30, fill=coul(GREEN, v))
        etiquette(c, x0 + 50, yl, "il capte une image", TEXT, 28, p=v)
    w = ap(t, 3, "garder")
    if w > 0:
        c.cross(x0, yl + 64, 28, fill=coul(RED, w))
        etiquette(c, x0 + 50, yl + 60, "mais ne la garde pas", TEXT, 28, p=w)
    k = ap(t, 3, "Kodak")
    if k > 0:
        yk = yl + 150
        c.d.line(c._p(x0, yk - 20, x1, yk - 20), fill=coul(LINE, k), width=2 * c.s)
        c.text((x0, yk), "KODAK · 1974", c.display(54, 700), coul(AMBRE, k))
        etiquette(c, x0, yk + 76, "Steven Sasson, jeune ingénieur :", TEXT, 24, p=ap(t, 3, "Steven"))
        etiquette(c, x0, yk + 112, "« voir ce qu'on peut en faire »", GREEN, 24, p=ap(t, 3, "voir"))


def s_capteur(c, t):
    x0, y0, x1, y1 = zone()
    h = y1 - y0
    cote = min(h - 120, (x1 - x0) * 0.6)
    gx, gy = x0, y0 + 46
    n = 14
    lum = luminances("tete", n)
    ph = ap(t, 4, "remplacer", 0.4)
    ch_t = T(4, "charge")
    ch = entre(t, ch_t - 0.1, ch_t + 1.6)
    coller(c, photo("tete"), gx, gy, cote, cote, ph * (1 - 0.8 * ch))
    gr = ap(t, 4, "grille")
    if gr > 0:
        pc = cote / n
        for k in range(n + 1):
            c.d.line(c._p(gx + k * pc, gy, gx + k * pc, gy + cote), fill=coul(GREEN, gr * 0.8), width=1 * c.s)
            c.d.line(c._p(gx, gy + k * pc, gx + cote, gy + k * pc), fill=coul(GREEN, gr * 0.8), width=1 * c.s)
    if ch > 0:
        barres(c, gx, gy, cote, lum, ch)
    etiquette(c, x0, y0, "la photo tombe sur une grille de cases", MUTED, 21, p=gr)
    xr = gx + cote + 36
    d = ap(t, 4, "dix mille")
    if d > 0:
        c.text((xr, gy), "10 000", c.display(56, 700), coul(GREEN, d))
        etiquette(c, xr, gy + 68, "cases (100 × 100)", TEXT, 20, p=d)
        etiquette(c, xr, gy + 96, f"ici {n} × {n}", MUTED, 18, p=d)
    lu = ap(t, 4, "lumière")
    if lu > 0:
        etiquette(c, xr, gy + 150, "lumière", AMBRE, 22, p=lu)
        fleche(c, xr, gy + 192, xr + 60, gy + 192, AMBRE, part=lu)
        etiquette(c, xr, gy + 210, "charge", GREEN, 22, p=ap(t, 4, "charge"))
    for k, (mt, v, txt) in enumerate([("Beaucoup", 1.0, "beaucoup"), ("Peu", 0.1, "presque rien")]):
        b = ap(t, 4, mt)
        if b <= 0:
            continue
        yy = gy + 280 + k * 116
        pc = 70
        g = int(220 * v)
        c.d.rectangle(c._p(xr, yy, xr + pc, yy + pc), fill=coul((g, g, int(g * 0.9)), b), outline=LINE, width=2 * c.s)
        hh = (pc - 8) * v
        c.d.rectangle(c._p(xr + pc + 14, yy, xr + pc + 34, yy + pc), outline=coul(LINE, b), width=2 * c.s)
        c.d.rectangle(c._p(xr + pc + 14, yy + pc - hh, xr + pc + 34, yy + pc), fill=coul(GREEN, b))
        etiquette(c, xr, yy + pc + 10, txt, TEXT, 19, p=b)
    credit(c, CREDIT_EINSTEIN, ph)


def s_nombres(c, t):
    x0, y0, x1, y1 = zone()
    n = 5
    lum14 = luminances("tete", 14)
    lum = [row[5:10] for row in lum14[4:9]]               # un morceau du visage : l'œil et la joue
    cote = min(250, (x1 - x0) * 0.28)
    gx, gy = x0, y0 + 30
    pc = cote / n
    m0, m1 = T(5, "mesure"), T(5, "Un petit")
    lues = int(n * n * entre(t, m0, m1))
    barres(c, gx, gy, cote, lum, 1.0, surbrillance=(lues % n, lues // n) if lues < n * n else None)
    etiquette(c, gx, gy + cote + 14, "les charges (un bout de la grille)", GREEN, 19)
    a = ap(t, 5, "convertisseur")
    bx0 = gx + cote + 46
    bx1 = bx0 + 200
    by = gy + cote / 2
    fleche(c, gx + cote + 8, by, bx0 - 6, by, MUTED, part=a)
    if a > 0:
        boite(c, bx0, by - 70, bx1, by + 70, VIOLET_SOFT, a)
        etiquette(c, (bx0 + bx1) / 2, by - 16, "convertisseur", VIOLET_SOFT, 20, anchor="mm", p=a)
        etiquette(c, (bx0 + bx1) / 2, by + 18, "mesure, puis", MUTED, 17, anchor="mm", p=a)
        etiquette(c, (bx0 + bx1) / 2, by + 40, "donne un nombre", MUTED, 17, anchor="mm", p=a)
        fleche(c, bx1 + 6, by, bx1 + 44, by, MUTED, part=a)
    nx = bx1 + 58
    for k in range(min(lues, n * n)):
        i, j = k % n, k // n
        val = int(lum[j][i] * 99)
        c.text((nx + i * 56, gy + j * pc + pc / 2), f"{val:02d}", c.mono(24, 500), WHITE if val > 50 else MUTED, anchor="lm")
    yb = gy + cote + 76
    s1, s2 = ap(t, 5, "petit"), ap(t, 5, "grand")
    if s1 > 0:
        c.d.rectangle(c._p(x0, yb, x0 + 54, yb + 54), fill=coul((30, 30, 26), s1), outline=LINE, width=2 * c.s)
        etiquette(c, x0 + 72, yb + 27, "case sombre : petit nombre (08)", TEXT, 22, anchor="lm", p=s1)
    if s2 > 0:
        c.d.rectangle(c._p(x0, yb + 72, x0 + 54, yb + 126), fill=coul((220, 220, 200), s2), outline=LINE, width=2 * c.s)
        etiquette(c, x0 + 72, yb + 99, "case claire : grand nombre (91)", TEXT, 22, anchor="lm", p=s2)
    li = ap(t, 5, "liste")
    if li > 0:
        yl = yb + 160
        c.text((x0, yl), "10 000 nombres", c.display(60, 700), coul(GREEN, li))
        etiquette(c, x0, yl + 76, "plus de chimie : la photo est devenue des données", MUTED, 21, p=li)


def s_prototype(c, t):
    x0, y0, x1, y1 = zone()
    h = y1 - y0
    l = min(x1 - x0 - 120, h * 0.95)
    hb = l * 0.5
    cx, cy = x0 + l / 2, y0 + 40 + hb / 2
    bx0, by0, bx1, by1 = cx - l / 2, cy - hb / 2, cx + l / 2, cy + hb / 2
    boite(c, bx0, by0, bx1, by1, MUTED, ap(t, 6, "construire"))
    o = ap(t, 6, "objectif")
    if o > 0:
        r = hb * 0.3
        ox, oy = bx1 + r * 0.45, cy - hb * 0.08
        c.d.rounded_rectangle(c._p(bx1 - 4, oy - r * 0.8, ox, oy + r * 0.8), radius=6 * c.s, fill=SURFACE, outline=coul(GREEN, o), width=3 * c.s)
        c.d.ellipse(c._p(ox - r * 0.4, oy - r, ox + r * 0.4, oy + r), fill=(6, 18, 14), outline=coul(GREEN, o), width=4 * c.s)
        etiquette(c, x1, y0 - 4, "l'objectif d'une caméra Kodak", GREEN, 20, anchor="ra", p=o)
    ci = ap(t, 6, "circuits")
    for k in range(4):
        y = by0 + 26 + k * 22
        c.d.line(c._p(bx0 + 22, y, bx0 + l * 0.55, y), fill=coul(LINE, ci), width=7 * c.s)
    etiquette(c, bx0 + 22, by0 + 26 + 4 * 22 - 6, "circuits", MUTED, 19, p=ci)
    me = ap(t, 6, "mémoire")
    for k in range(6):
        px = bx0 + 24 + k * 40
        c.d.rectangle(c._p(px, by1 - 80, px + 28, by1 - 50), fill=coul((18, 40, 30), me), outline=coul(VIOLET_SOFT, me), width=2 * c.s)
    etiquette(c, bx0 + 24, by1 - 40, "puces de mémoire", VIOLET_SOFT, 19, p=me)
    pi = ap(t, 6, "seize")
    yp = by1 + 40
    if pi > 0:
        for k in range(16):
            col, rg = k % 8, k // 8
            pile(c, x0 + col * 46, yp + rg * 66, 30, 54, pi)
        etiquette(c, x0 + 8 * 46 + 16, yp + 50, "16 piles", AMBRE, 28, anchor="lm", p=pi)
    kg = T(6, "trois kilos")
    a = ap(t, 6, "trois kilos")
    if a > 0:
        yk = yp + 150
        c.text((x0, yk), nombre(3.6 * entre(t, kg, kg + 1.0), 1) + " kg", c.display(84, 700), coul(VIOLET_SOFT, a))
        etiquette(c, x0 + 330, yk + 34, "la taille d'un grille-pain", TEXT, 26, p=ap(t, 6, "grille-pain"))


def s_cassette(c, t):
    x0, y0, x1, y1 = zone()
    larg = x1 - x0
    a = ap(t, 7, "cinquante")
    c.text((x0, y0), "capture", c.mono(22, 500), coul(GREEN, max(a, 0.4)))
    c.d.rounded_rectangle(c._p(x0, y0 + 40, x1, y0 + 62), radius=11 * c.s, fill=(14, 30, 24))
    if a > 0:
        c.d.rounded_rectangle(c._p(x0, y0 + 40, x0 + 24, y0 + 62), radius=11 * c.s, fill=GREEN)
        etiquette(c, x1, y0, "0,05 s", GREEN, 26, anchor="ra", p=a)
    etiquette(c, x0, y0 + 84, "puis la mémoire, puis la cassette", MUTED, 21, p=ap(t, 7, "mémoire"))
    d0, d1 = T(7, "vingt-trois"), T(7, "Une cassette")
    e = entre(t, d0, d1)
    yc = y0 + 140
    vis = ap(t, 7, "copiés")
    c.text((x0, yc), "écriture sur la cassette", c.mono(22, 500), coul(AMBRE, max(0.4, vis)))
    c.d.rounded_rectangle(c._p(x0, yc + 40, x1, yc + 62), radius=11 * c.s, fill=(14, 30, 24))
    if e > 0:
        c.d.rounded_rectangle(c._p(x0, yc + 40, x0 + max(22, larg * e), yc + 62), radius=11 * c.s, fill=AMBRE)
    titre_scene(c, x0, yc + 90, f"{23 * e:0.1f} s".replace(".", ","), AMBRE, 110, ap(t, 7, "vingt-trois"))
    w = min(380, larg * 0.44)
    cassette(c, x1 - w, yc + 96, w, t * 5 if 0 < e < 1 else 0, contour=AMBRE if vis > 0 else MUTED)
    etiquette(c, x0, yc + 226, "pour UNE photo", TEXT, 26, p=ap(t, 7, "seule"))
    tr = ap(t, 7, "trente")
    if tr > 0:
        yt = yc + 120 + w * 0.62 + 30
        pc = (larg - 14 * 8) / 15
        for k in range(30):
            col, rg = k % 15, k // 15
            bx, by = x0 + col * (pc + 8), yt + rg * (pc + 8)
            c.d.rectangle(c._p(bx, by, bx + pc, by + pc), fill=coul((60, 60, 54), tr), outline=coul(LINE, tr), width=1 * c.s)
        etiquette(c, x0, yt + 2 * (pc + 8) + 10, "30 photos par cassette", TEXT, 22, p=tr)


def s_voir(c, t):
    x0, y0, x1, y1 = zone()
    larg = x1 - x0
    a = ap(t, 8, "écran")
    if a > 0:
        c.text((x0, y0), "pas d'écran", c.display(44, 600), coul(RED, a))
        c.cross(x0 + 270, y0 + 14, 30, fill=coul(RED, a))
    yrow = y0 + 120
    cw = larg * 0.2
    sortie = ap(t, 8, "sort")
    glisse = ap(t, 8, "glisse", 0.8)
    lx0, lw = x0 + larg * 0.27, larg * 0.28
    xcas = x0 + (lx0 + lw / 2 - cw / 2 - x0) * glisse
    le = ap(t, 8, "lecteur")
    if le > 0:
        boite(c, lx0, yrow + 60, lx0 + lw, yrow + 150, VIOLET_SOFT, le)
        c.d.rectangle(c._p(lx0 + 18, yrow + 74, lx0 + lw - 18, yrow + 84), fill=(0, 0, 0))
        etiquette(c, lx0 + lw / 2, yrow + 176, "un lecteur fait exprès", VIOLET_SOFT, 19, anchor="mm", p=le)
    if glisse < 1:
        cassette(c, xcas, yrow - 40 * glisse, cw, 0, contour=coul(AMBRE, max(0.4, sortie)))
    tv = ap(t, 8, "télévision")
    vu = entre(t, T(8, "reforme"), T(8, "apparaît"))
    tw = larg * 0.36
    if tv > 0:
        fleche(c, lx0 + lw + 10, yrow + 105, x1 - tw - 10, yrow + 105, MUTED, part=tv)

        def ecran(ex0, ey0, ex1, ey1):
            if vu > 0:
                cote = min(ex1 - ex0 - 16, ey1 - ey0 - 12)
                im = photo("reconstitution")
                lignes = max(1, int(100 * vu))
                coller(c, im.crop((0, 0, 100, lignes)), (ex0 + ex1) / 2 - cote / 2, ey0 + 6, cote, cote * lignes / 100, net=True)
        television(c, x1 - tw, yrow + 30, tw, ecran, tv)
        etiquette(c, x1 - tw / 2, yrow + 30 + tw * 0.78 + 22, "100 × 100, en noir et blanc*", WHITE, 19, anchor="mm", p=ap(t, 8, "noir et blanc"))
    yb = yrow + 30 + tw * 0.78 + 90
    tr = T(8, "trentaine")
    s = ap(t, 8, "trentaine")
    if s > 0:
        sec = 30 * entre(t, tr, T(8, "apparaît"))
        titre_scene(c, x0, yb, f"~ {int(sec)} s", VIOLET_SOFT, 100, s)
        etiquette(c, x0, yb + 124, "entre la cassette et l'image", TEXT, 22, p=s)
    credit(c, "* Rendu de 1975 reconstitué · " + CREDIT[8:], vu)


def s_premiere(c, t):
    x0, y0, x1, y1 = zone()
    titre_scene(c, x0, y0, "Décembre 1975", AMBRE, 64, ap(t, 9, "Décembre"))
    ph = ap(t, 9, "première photo")
    if ph > 0:
        c.text((x0, y0 + 100), "Photo n° 1", c.display(56, 600), coul(WHITE, ph))
    j = ap(t, 9, "Joy")
    etiquette(c, x0, y0 + 172, "Joy Marshall, technicienne", TEXT, 24, p=j)
    etiquette(c, x0, y0 + 202, "du labo de Kodak", TEXT, 24, p=j)
    g = ap(t, 9, "grossière")
    etiquette(c, x0, y0 + 250, "100 × 100, noir et blanc :", MUTED, 21, p=g)
    etiquette(c, x0, y0 + 278, "son visage ne se distingue pas", MUTED, 21, p=g)
    rc = 250
    if g > 0:                                            # la photo n'a pas été gardée : on montre le même défaut
        coller(c, photo("joy"), x1 - rc, y0 + 92, rc, rc, g, net=True)
        etiquette(c, x1 - rc, y0 + 92 + rc + 10, "Illustration :", AMBRE, 20, p=g)
        etiquette(c, x1 - rc, y0 + 92 + rc + 36, "pas la vraie photo*", AMBRE, 20, p=g)
        etiquette(c, x0, y1 - 30, "* La photo n° 1 n'a pas été conservée. Illustration : une photo de labo", MUTED, 17, p=g)
        etiquette(c, x0, y1 - 8, "  de 1977 (NASA, domaine public), passée au rendu de 1975.", MUTED, 17, p=g)
    mk = ap(t, 9, "principe")
    if mk > 0:
        c.check(x0, y0 + 326, 28, fill=coul(GREEN, mk))
        etiquette(c, x0 + 44, y0 + 322, "mais le principe marche", GREEN, 26, p=mk)
    yk = y0 + 420
    lignes = [("dirigeants", "un marché, selon Kodak ?", "non", False),
              ("brevet", "brevet accordé", "1978", True),
              ("jamais", "vendu au public", "jamais", False)]
    for k, (m, gauche, droite, ok) in enumerate(lignes):
        v = ap(t, 9, m)
        if v <= 0:
            continue
        yy = yk + k * 72
        c.d.line(c._p(x0, yy - 14, x1, yy - 14), fill=coul(LINE, v), width=1 * c.s)
        etiquette(c, x0, yy + 6, gauche, TEXT, 26, p=v)
        titre_scene(c, x1, yy - 4, droite, GREEN if ok else RED, 40, v, anchor="ra")


def s_aujourdhui(c, t):
    x0, y0, x1, y1 = zone()
    actifs = [ap(t, 10, "lumière"), ap(t, 10, "charge"), ap(t, 10, "nombre,"), ap(t, 10, "mémoire")]
    chemin(c, x0, y0, x1, actifs)
    etiquette(c, x0, y0 + 100, "comme en 1975", MUTED, 20, p=actifs[0])
    d = ap(t, 10, "dizaines")
    cote = min((x1 - x0 - 60) / 2, y1 - y0 - 330)
    yi = y0 + 220
    if d > 0:
        px0, py0, px1, py1 = CADRES["portrait"]           # le même cadrage sur l'œil, dans les deux photos
        ox0, oy0, ox1, oy1 = CADRES["oeil"]
        oeil = [(ox0 - px0) / (px1 - px0), (oy0 - py0) / (py1 - py0), (ox1 - px0) / (px1 - px0), (oy1 - py0) / (py1 - py0)]
        b = photo("basse_portrait_100")
        coller(c, b.crop(tuple(int(round(v * 100)) for v in oeil)), x0, yi, cote, cote, d, net=True)
        etiquette(c, x0, yi - 34, "1975 : 100 × 100 cases", AMBRE, 21, p=d)
        coller(c, photo("oeil"), x1 - cote, yi, cote, cote, d)
        etiquette(c, x1 - cote, yi - 34, "aujourd'hui : 50 millions", GREEN, 21, p=d)
        etiquette(c, W / 2, yi + cote / 2, "même", MUTED, 18, anchor="mm", p=d)
        etiquette(c, W / 2, yi + cote / 2 + 24, "zoom", MUTED, 18, anchor="mm", p=d)
    cq = T(10, "Cinquante")
    v = ap(t, 10, "Cinquante")
    if v > 0:
        titre_scene(c, W / 2, yi + cote + 16, "× " + nombre(5000 * entre(t, cq, cq + 2.0)), GREEN, 84, v, anchor="ma")
    etiquette(c, x0, y0 + 140, "des dizaines de millions de cases", WHITE, 24, p=d)
    credit(c, CREDIT_EINSTEIN, d)


BAYER = [["G", "R"], ["B", "G"]]
CANAL = {"R": 0, "G": 1, "B": 2}


def filtre(rgb, lettre, f=1.0):
    """Ce que mesure une case derrière son filtre : seulement sa couleur."""
    k = CANAL[lettre]
    seul = tuple(rgb[k] if n == k else 0 for n in range(3))
    gris = int(sum(rgb) / 3)
    return tuple(int(gris + (s - gris) * f) for s in seul)


def s_couleur(c, t):
    x0, y0, x1, y1 = zone()
    larg = x1 - x0
    cote = min((larg - 80) / 2, 320)
    gy = y0 + 30
    ent = photo("entiere")
    ew = cote * ent.width / ent.height
    coller(c, ent, x0 + (cote - ew) / 2, gy, ew, cote, ap(t, 11, "couleur"))
    k_ = cote / ent.height
    bx0, by0, bx1, by1 = [(v * k_) + (cote - ew) / 2 * (n_ % 2 == 0) for n_, v in enumerate(BOITE_DETAIL)]
    c.d.rectangle(c._p(x0 + bx0, gy + by0, x0 + bx1, gy + by1), outline=WHITE, width=2 * c.s)
    zx = x1 - cote
    fleche(c, x0 + bx1 + 6, gy + (by0 + by1) / 2, zx - 10, gy + cote / 2, coul(WHITE, 0.6), 2)
    n = 8
    cols = couleurs("detail", n)
    f = entre(t, T(11, "filtre"), T(11, "filtre") + 1.2)
    pc = cote / n
    for j in range(n):
        for i in range(n):
            rgb = cols[j][i]
            g = int(sum(rgb) / 3)
            v = filtre(rgb, BAYER[j % 2][i % 2], f) if f > 0 else (g, g, g)
            c.d.rectangle(c._p(zx + i * pc + 1, gy + j * pc + 1, zx + (i + 1) * pc - 1, gy + (j + 1) * pc - 1), fill=v)
    a = ap(t, 11, "quantité")
    etiquette(c, zx, gy - 30, "sans filtre : du gris seulement" if f <= 0 else "avec les filtres", MUTED, 19, p=max(a, f))
    yl = gy + cote + 30
    if f > 0:
        for k, (nm, cl, pct) in enumerate([("rouge", ROUGE, "1 case sur 4"), ("vert", GREEN, "2 cases sur 4"), ("bleu", BLEU, "1 case sur 4")]):
            xx = x0 + k * (larg / 3)
            c.d.rectangle(c._p(xx, yl, xx + 30, yl + 30), fill=coul(cl, f))
            etiquette(c, xx + 42, yl + 15, nm, TEXT, 21, anchor="lm", p=f)
            etiquette(c, xx, yl + 46, pct, cl, 19, p=ap(t, 11, "deux fois"))
    oe = ap(t, 11, "œil")
    if oe > 0:
        ey = yl + 100
        c.d.ellipse(c._p(x0, ey - 18, x0 + 76, ey + 18), outline=coul(WHITE, oe), width=3 * c.s)
        c.d.ellipse(c._p(x0 + 26, ey - 12, x0 + 50, ey + 12), fill=coul(GREEN, oe))
        etiquette(c, x0 + 96, ey, "notre œil est plus sensible au vert", TEXT, 21, anchor="lm", p=oe)
    b = ap(t, 11, "Bryce")
    if b > 0:
        yb = yl + 140
        boite(c, x0, yb, x1, yb + 120, AMBRE, b)
        c.text((x0 + 28, yb + 18), "Bryce Bayer · Kodak", c.display(38, 600), coul(AMBRE, b))
        etiquette(c, x0 + 28, yb + 76, "mosaïque brevetée en 1976, encore utilisée", TEXT, 21, p=b)
    credit(c, CREDIT_TERRE)


def s_traitement(c, t):
    x0, y0, x1, y1 = zone()
    larg = x1 - x0
    n = 8
    cols = couleurs("detail", n)
    pc = min(30, larg * 0.034)
    cote = pc * n
    gy = y0 + 20
    dv = ap(t, 12, "devine")
    res = entre(t, T(12, "devine"), T(12, "voisines") + 0.4)
    # à gauche : la mosaïque (ce que mesurent les cases) ; à droite : les couleurs devinées
    for j in range(n):
        for i in range(n):
            rgb = cols[j][i]
            c.d.rectangle(c._p(x0 + i * pc + 1, gy + j * pc + 1, x0 + (i + 1) * pc - 1, gy + (j + 1) * pc - 1),
                          fill=filtre(rgb, BAYER[j % 2][i % 2]))
    etiquette(c, x0, gy + cote + 12, "une seule couleur par case", TEXT, 19)
    xr = x1 - cote
    fleche(c, x0 + cote + 20, gy + cote / 2, xr - 20, gy + cote / 2, MUTED, part=dv)
    etiquette(c, (x0 + cote + xr) / 2, gy + cote / 2 - 30, "le téléphone devine", GREEN, 19, anchor="mm", p=dv)
    etiquette(c, (x0 + cote + xr) / 2, gy + cote / 2 + 30, "grâce aux voisines", MUTED, 18, anchor="mm", p=ap(t, 12, "voisines"))
    lignes = int(n * res + 0.999) if res > 0 else 0
    for j in range(lignes):
        for i in range(n):
            c.d.rectangle(c._p(xr + i * pc + 1, gy + j * pc + 1, xr + (i + 1) * pc - 1, gy + (j + 1) * pc - 1), fill=cols[j][i])
    etiquette(c, xr, gy + cote + 12, "les vraies couleurs", TEXT, 19, p=res)
    yp = gy + cote + 60
    pu = ap(t, 12, "puce")
    puce(c, x0 + 80, yp + 85, 140, "puce", VIOLET_SOFT, pu)
    for k, m in enumerate(["affine", "compresse", "enregistre"]):
        v = ap(t, 12, m)
        if v > 0:
            yy = yp + 20 + k * 52
            c.check(x0 + 196, yy + 4, 22, fill=coul(GREEN, v))
            etiquette(c, x0 + 232, yy, m, TEXT, 24, p=v)
    me = ap(t, 12, "mémoire")
    if me > 0:
        mx = x1 - 170
        boite(c, mx, yp + 10, mx + 150, yp + 160, WHITE, me)
        for k in range(5):
            c.d.rectangle(c._p(mx + 18 + k * 24, yp + 10, mx + 32 + k * 24, yp + 36), fill=coul(AMBRE, me))
        etiquette(c, mx + 75, yp + 100, "mémoire", WHITE, 20, anchor="mm", p=me)
        etiquette(c, mx + 75, yp + 186, "0 pièce qui bouge", MUTED, 19, anchor="mm", p=me)
    fr = ap(t, 12, "fraction")
    if fr > 0:
        yf = yp + 190
        titre_scene(c, x0, yf, "< 1 s", GREEN, 100, fr)
        etiquette(c, x0 + 290, yf + 30, "en 1975 : 23 s d'écriture", MUTED, 21, p=fr)
        etiquette(c, x0 + 290, yf + 62, "+ ~30 s pour la voir", MUTED, 21, p=fr)
    credit(c, CREDIT_TERRE)


def s_fin(c, t):
    x0, y0, x1, y1 = zone()
    actifs = [ap(t, 13, "Lumière"), ap(t, 13, "charge"), ap(t, 13, "nombre"), ap(t, 13, "mémoire")]
    chemin(c, x0, y0 + 10, x1, actifs)
    cote = min(230, (x1 - x0) * 0.3)
    yi = y0 + 150
    a = ap(t, 13, "inventé")
    if a > 0:
        coller(c, photo("reconstitution"), x0, yi, cote, cote, a, net=True)
        etiquette(c, x0, yi + cote + 12, "1975*", AMBRE, 24, p=a)
        etiquette(c, x0 + cote + 30, yi + 10, "10 000 cases", WHITE, 28, p=ap(t, 13, "dix mille"))
        etiquette(c, x0 + cote + 30, yi + 56, "23 secondes", AMBRE, 28, p=ap(t, 13, "vingt-trois"))
        etiquette(c, x0 + cote + 30, yi + 96, "de patience", AMBRE, 28, p=ap(t, 13, "vingt-trois"))
    po = ap(t, 13, "poche", 0.5)
    if po > 0:
        c.telephone(x1 - 70, yi + cote / 2, cote + 20, q=po,
                    contenu=lambda ex0, ey0, ex1, ey1: coller(c, photo("portrait"), ex0 + 4, (ey0 + ey1) / 2 - (ex1 - ex0 - 8) / 2,
                                                             ex1 - ex0 - 8, ex1 - ex0 - 8, po))
        c.para((x0, yi + cote + 70), "Toujours là, dans ta poche.", c.display(52, 600), fill=coul(GREEN, po), width=x1 - x0)
    s = ap(t, 13, "Il est", 0.6)
    etiquette(c, x0, y1 - 52, "Sources : IEEE Spectrum (2022) ; Wikipédia « Steven Sasson » ;", FAINT, 17, p=s)
    etiquette(c, x0, y1 - 28, "brevets US 4 131 919 et US 3 971 065.", FAINT, 17, p=s)
    credit(c, "* reconstitué · " + CREDIT, s)


SCENES = [s_intro, s_pellicule, s_developpement, s_ccd, s_capteur, s_nombres, s_prototype, s_cassette, s_voir,
          s_premiere, s_aujourdhui, s_couleur, s_traitement, s_fin]
assert len(SCENES) == N == len(ETAPES)

GLITCHS = [d + 0.02 for d in DEBUTS]                    # un court glitch à chaque changement d'étape


def image(t):
    k = etape_de(t)
    i = int(t * FPS)
    c = Canvas(W, H)
    partie, nom, detail = ETAPES[k]
    c.header(70, "LE SAVIEZ-VOUS · 09" + (f" · {partie}" if partie else ""), f"{k + 1:02d}/{N}")
    c.tag((c.m, F["tag"]), "le_saviez_vous")
    c.para((c.m, F["titre"]), "De la pellicule à ton téléphone", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    SCENES[k](c, t)
    u = t - (0 if k == 0 else DEBUTS[k - 1])
    y = F["legende"]
    c.text((c.m, y), f"{k + 1:02d}", c.display(42), coul(VIOLET, u / 0.3))
    c.text((c.m + 90, y + 2), nom, c.display(F["nom_px"]), coul(WHITE, u / 0.3))
    c.para((c.m + 90, y + 14 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
           width=W - 2 * c.m - 90, fill=coul(TEXT, (u - 0.15) / 0.35))
    for g in GLITCHS:
        if 0 <= t - g < 0.1:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(3):
                c.tear(rnd.randint(F["haut"], F["bas"]), rnd.randint(10, 40), rnd.randint(-40, 40),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.25)
    c.footer(H - 70)
    return c.render()


def bande_son(sortie):
    import numpy as np
    import son
    import voix as v

    effets = [(g, son.glitch(duree=0.1, graine=n) * 0.4) for n, g in enumerate(GLITCHS, 1)]
    effets += [(T(0, "photo"), son.souffle(0.3, graine=4)), (T(1, "déclenches"), son.souffle(0.4, graine=2)),
               (T(2, "papier"), son.ping(84, 0.4)), (T(3, "garder"), son.blip(56, 0.25)),
               (T(5, "liste"), son.reussite()), (T(6, "seize"), son.blip(80)), (T(7, "cinquante"), son.blip(92)),
               (T(8, "apparaît"), son.ping(88, 0.5)), (T(9, "jamais"), son.blip(56, 0.25)),
               (T(10, "Cinquante"), son.reussite()), (T(11, "Bryce"), son.ping(84, 0.4)),
               (T(12, "fraction"), son.reussite())]
    d0, d1 = T(7, "vingt-trois"), T(7, "Une cassette")
    effets += [(d0 + (d1 - d0) * n / 23, son.tic(graine=n)) for n in range(23)]   # une seconde, un tic
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 10
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="marimba"), effets)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)
    return sortie


def sonoriser():
    import son
    wav = bande_son(OUT / "bande-son.wav")
    for nom in FORMATS:
        son.ajouter_son(OUT / f"{NOM}-{nom}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1:]
    if mode == ["voix"]:
        import voix as v
        (OUT / "voix-photo.txt").write_text("\n\n".join(TEXTES) + "\n", encoding="utf-8")
        v.generer(TEXTES, VOIX)
        print("pauses :", v.decouper(VOIX, TEXTES), "durée :", round(v.duree(VOIX), 2))
        v.transcrire(VOIX, MOTS)
        sys.exit()
    if mode == ["son"]:
        sonoriser()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if mode and mode[0] == "apercu":
            dossier = Path(mode[1]) if len(mode) > 1 else OUT
            for k in range(N):
                image(fin(k) - 0.15).save(dossier / f"apercu-{nom}-{k:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if not (mode and mode[0] == "apercu"):
        sonoriser()
