"""Humour du samedi 26/12 : le client qui veut « juste un logo un peu plus grand ».

    python modeles/humour_logo_plus_grand.py          # vidéo 9:16 + son
    python modeles/humour_logo_plus_grand.py apercu sortie.png   # une image par étape

Reel court (environ 18 s), sans voix : musique et sons. Mise en page « fausse interface » :
une page de site redessinée dans la DA (la « Pâtisserie Délice » est inventée), un compteur
« taille du logo » et les messages du client. Pas de personnage (règle de l'humour).
Le logo est un petit gâteau dessiné, sans initiales : celles de la première version prêtaient à confusion (Siméon, 26/12).
Il grossit à chaque demande, pousse le menu et le contenu hors de l'écran, puis sort du site ; dernier message : le menu.
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-26-humour-logo-plus-grand"
NOM = "logo-plus-grand-9x16"
W, H = 1080, 1920
AMBRE = (242, 184, 75)
PW, PH = 912, 1040          # la page de site
PX, PY = 84, 420
CREME = (236, 228, 214)

# (instant, message du client) ; (début, fin, taille) des agrandissements
MESSAGES = [
    (0.0, "Le site est super ! Juste… le logo, un peu plus grand ?"),
    (4.6, "Encore un peu ?"),
    (7.6, "Il faut qu'on le voie de loin."),
    (10.6, "Plus grand. Vraiment plus grand."),
    (13.8, "Parfait ! Et maintenant, on peut ajouter le menu ?"),
]
ZOOMS = [(2.8, 3.5, 1.5), (5.8, 6.5, 3.0), (8.8, 9.6, 8.0), (11.8, 12.8, 20.0)]
FIN = 17.0                  # carte de fin
DUREE = 19.5


def taille(t):
    z = 1.0
    for t0, t1, cible in ZOOMS:
        if t >= t1:
            z = cible
        elif t > t0:
            z = z + (cible - z) * adoucir((t - t0) / (t1 - t0))
    return z


BASE = 62                   # la hauteur du logo à 100 %, en pixels ; à 2 000 % il dépasse la page


@lru_cache(maxsize=1)
def gateau():
    """Le logo : un petit gâteau (caissette plissée, crème en trois tours, cerise, vermicelles), en grand, fond transparent."""
    k = 7                                                   # 200 × 220 unités
    im = Image.new("RGBA", (200 * k, 220 * k))
    d = ImageDraw.Draw(im)
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    trait_, violet, clair, ombre = (74, 44, 26), (186, 164, 246), (222, 208, 255), (140, 112, 214)
    # la caissette et ses plis
    d.polygon(P([(36, 128), (164, 128), (148, 212), (52, 212)]), fill=(214, 134, 52))
    for i in range(8):
        a0, a1 = 36 + 16 * i, 36 + 16 * i + 8
        b0, b1 = 52 + 12 * i, 52 + 12 * i + 6
        d.polygon(P([(a0, 128), (a1, 128), (b1, 212), (b0, 212)]), fill=(242, 184, 75))
    d.line(P([(36, 128), (52, 212), (148, 212), (164, 128)]), fill=trait_, width=5 * k, joint="curve")
    # la crème : trois boudins, du plus large au plus petit, avec leur ombre et leur reflet
    for y, l, h in ((118, 78, 27), (84, 59, 25), (54, 38, 22)):
        boite = [(100 - l) * k, (y - h) * k, (100 + l) * k, (y + h) * k]
        d.ellipse(boite, fill=trait_)
        e = 4.6 * k
        dedans = [boite[0] + e, boite[1] + e, boite[2] - e, boite[3] - e]
        d.ellipse(dedans, fill=ombre)
        d.ellipse([dedans[0], dedans[1], dedans[2] - 5 * k, dedans[3] - 9 * k], fill=violet)
        d.arc([(100 - l + 15) * k, (y - h + 9) * k, (100 + l - 34) * k, (y + h - 6) * k], 190, 262, fill=clair, width=5 * k)
    # la cerise, sa queue, son reflet
    d.arc([98 * k, 3 * k, 146 * k, 51 * k], 182, 262, fill=trait_, width=4 * k)
    d.ellipse([80 * k, 14 * k, 120 * k, 52 * k], fill=trait_)
    d.ellipse([84 * k, 18 * k, 116 * k, 48 * k], fill=(232, 62, 70))
    d.ellipse([90 * k, 22 * k, 99 * k, 30 * k], fill=(255, 190, 190))
    # les vermicelles
    for x, y, a, coul in ((58, 112, 30, (255, 214, 120)), (82, 126, -40, (110, 226, 176)), (112, 116, 20, (255, 130, 130)), (140, 122, -30, (255, 214, 120)),
                          (72, 84, -25, (255, 130, 130)), (98, 92, 35, (255, 214, 120)), (128, 82, -45, (110, 226, 176)), (86, 60, 20, (110, 226, 176)), (113, 62, -30, (255, 130, 130))):
        dx, dy = 6 * math.cos(math.radians(a)), 6 * math.sin(math.radians(a))
        d.line(P([(x - dx, y - dy), (x + dx, y + dy)]), fill=coul, width=4 * k)
        for s in (-1, 1):
            d.ellipse([(x + s * dx - 2) * k, (y + s * dy - 2) * k, (x + s * dx + 2) * k, (y + s * dy + 2) * k], fill=coul)
    return im


def poser(img, cx, cy, h, ombre=0.0):
    """Pose le gâteau, haut de `h` pixels, centré en (cx, cy)."""
    g = gateau()
    s = g.resize((max(1, round(h * g.width / g.height)), max(1, round(h))), Image.LANCZOS)
    x, y = round(cx - s.width / 2), round(cy - s.height / 2)
    if ombre:
        m = Image.new("L", img.size)
        m.paste(s.getchannel("A").point(lambda v: int(v * 0.55 * ombre)), (x + 14, y + 26))
        img.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(22)))
    img.paste(s.convert("RGB"), (x, y), s.getchannel("A"))


def mesures(z):
    """La mise en page se recalcule comme sur un vrai site : (hauteur, largeur du logo, hauteur de l'en-tête)."""
    h = BASE * z
    return h, h * 200 / 220, max(106, h + 24)


def place(z):
    """Le centre du logo dans l'image : dans l'en-tête, à gauche ; à la toute fin, il occupe le milieu, faute de place."""
    h, l, entete = mesures(z)
    k = adoucir(max(0.0, min(1.0, (z - 8) / 9)))
    x0, y0 = PX + 40 + l / 2, PY + 64 + entete / 2
    return x0 + (W / 2 - x0) * k, y0 + (PY + PH / 2 + 10 - y0) * k


def page(z):
    """La page de site, dessinée à part puis collée dans l'image. Le logo pousse tout : le nom et le menu vers la droite,
    le contenu vers le bas (Siméon, 26/12 : « ça pousse aussi tout le reste »)."""
    c = Canvas(PW, PH, s=1, margin=40)
    c.d.rectangle([0, 0, PW, PH], fill=CREME)
    h, l, entete = mesures(z)
    bas = entete - 106                                      # ce que le contenu a perdu en hauteur
    # l'en-tête : le nom suit le logo, le menu suit le nom
    c.d.rectangle([0, 64, PW, 64 + entete], fill=(246, 240, 230))
    ym = 64 + entete / 2
    xn = 40 + l + 18
    c.text((xn, ym), "Pâtisserie Délice", c.display(34), (60, 36, 18), anchor="lm")
    xm = max(PW - 372, xn + 330)
    for i, lien in enumerate(("Accueil", "Gâteaux", "Contact")):
        c.text((xm + i * 120, ym), lien, c.mono(20), (90, 70, 50), anchor="lm")
    # le contenu, poussé vers le bas
    c.text((40, 250 + bas), "Des gâteaux faits", c.display(56), (50, 30, 15))
    c.text((40, 318 + bas), "maison, chaque matin.", c.display(56), (50, 30, 15))
    c.d.rounded_rectangle([40, 420 + bas, 300, 486 + bas], radius=33, fill=(196, 120, 40))
    c.text((170, 453 + bas), "Commander", c.mono(22, 500), WHITE, anchor="mm")
    for i in range(3):
        x0 = 40 + i * 284
        c.d.rounded_rectangle([x0, 560 + bas, x0 + 260, 820 + bas], radius=18, fill=(226, 210, 186))
        c.d.ellipse([x0 + 70, 610 + bas, x0 + 190, 730 + bas], fill=(210, 150, 90))
        c.text((x0 + 130, 780 + bas), ("Fraisier", "Moelleux", "Tarte")[i], c.mono(20, 500), (80, 60, 40), anchor="mm")
    c.text((40, 900 + bas), "Livraison à Cotonou et Calavi.", c.mono(22), (110, 90, 70))
    cx, cy = place(z)
    poser(c.img, cx - PX, cy - PY, h)
    # la barre de défilement : plus la page s'allonge, plus elle rétrécit
    vue = PH - 64
    c.d.rectangle([PW - 14, 64, PW, PH], fill=(222, 212, 196))
    c.d.rounded_rectangle([PW - 11, 68, PW - 3, 68 + (vue - 8) * vue / (vue + bas)], radius=4, fill=(150, 132, 112))
    # la barre du navigateur, par-dessus : rien ne passe dessous
    c.d.rectangle([0, 0, PW, 64], fill=(28, 34, 31))
    for i, col in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
        c.d.ellipse([24 + i * 30, 24, 40 + i * 30, 40], fill=col)
    c.d.rounded_rectangle([140, 16, PW - 30, 48], radius=16, fill=(12, 18, 15))
    c.text((164, 32), "patisserie-delice.bj", c.mono(18), MUTED, anchor="lm")
    return c.img


def bulle(c, x1, y, texte, couleur=TEXT, contour=LINE, q=1.0):
    """Bulle de message du client, calée à droite ; renvoie sa hauteur."""
    f = c.mono(32)
    lignes = c.wrap(texte, f, 700)
    largeur = max(c.length(l, f) for l in lignes) + 56
    h = len(lignes) * 46 + 36
    x0 = x1 - largeur
    fond = (14, 40, 28)
    c.d.rounded_rectangle([x0, y, x1, y + h], radius=24, fill=fond, outline=tuple(int(v * q) for v in contour), width=2)
    for i, l in enumerate(lignes):
        c.text((x0 + 28, y + 20 + i * 46), l, f, tuple(int(v * q) for v in couleur))
    return h


def image(t):
    c = Canvas(W, H, s=1)
    c.text((c.m, 150), "</SD>", c.mono(26), GREEN)
    c.text((c.w - c.m, 150), "VIE DE DEV", c.mono(24), MUTED, anchor="ra")
    if t >= FIN:
        q = min(1, (t - FIN) / 0.5)
        c.tag((c.m, 760), "le_client", size=44)
        c.para((c.m, 840), "« Juste un peu plus grand. »", c.display(90), fill=WHITE, leading=1.1, glitch=True)
        c.para((c.m, 1120), "Taille finale du logo : 2 000 %.", c.mono(36, 500), fill=AMBRE if q > 0.5 else MUTED)
        c.para((c.m, 1200), "Partage-le au client qui se reconnaîtra.", c.mono(30), fill=MUTED)
        c.text((c.m, H - 160), "simeon013.github.io", c.mono(26), GREEN)
        return c.img
    z = taille(t)
    # compteur
    c.text((c.m, 300), "taille du logo", c.mono(30), MUTED, anchor="lm")
    pourcent = f"{round(z * 100):,} %".replace(",", " ")
    couleur = WHITE if z < 2.5 else AMBRE if z < 10 else RED
    c.text((W - c.m, 300), pourcent, c.display(64), couleur, anchor="rm")
    c.d.line([c.m, 350, W - c.m, 350], fill=LINE, width=2)
    # la page
    c.img.paste(page(z), (PX, PY))
    c.d.rounded_rectangle([PX - 2, PY - 2, PX + PW + 2, PY + PH + 2], radius=6, outline=LINE, width=3)
    if z > 10:                                              # trop grand pour le site : il en sort
        poser(c.img, *place(z), BASE * z, ombre=min(1, (z - 10) / 5))
    # le dernier message du client
    envoyes = [(t0, m) for t0, m in MESSAGES if t >= t0]
    if envoyes:
        t0, m = envoyes[-1]
        q = min(1, (t - t0) / 0.25) if t0 else 1      # la première image se lit déjà
        dernier = m == MESSAGES[-1][1]
        c.text((W - c.m, PY + PH + 60), "le client", c.mono(24), FAINT, anchor="ra")
        bulle(c, W - c.m, PY + PH + 100 + int((1 - q) * 30), m, couleur=AMBRE if dernier else TEXT,
              contour=VIOLET if dernier else LINE, q=q)
    # barre de progression
    c.d.rectangle([0, 0, int(W * t / DUREE), 8], fill=GREEN)
    return c.img


def sonoriser():
    import son
    effets = [(t0, son.ping(88 if i < 4 else 91, 0.4)) for i, (t0, _) in enumerate(MESSAGES)]
    effets += [(t0, son.souffle(t1 - t0 + 0.2, graine=i, monte=True)) for i, (t0, t1, _) in enumerate(ZOOMS)]
    effets += [(t1 - 0.05, son.blip(60 + 6 * i, 0.12)) for i, (_, t1, _) in enumerate(ZOOMS)]
    effets += [(FIN, son.glitch(0.2, graine=3)), (FIN + 0.4, son.reussite())]
    piste = son.mixer(DUREE, son.musique(DUREE, tempo=104, ambiance="jeu"), effets)
    wav = OUT / f"{NOM}.wav"
    son.ecrire_wav(wav, piste)
    son.ajouter_son(OUT / f"{NOM}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:2] == ["apercu"]:
        instants = [0, 4.0, 7.0, 10.0, 12.3, 13.2, 15.5, 18.5]
        vues = [image(t).resize((360, 640)) for t in instants]
        planche = Image.new("RGB", (360 * 4, 640 * 2))
        for i, v in enumerate(vues):
            planche.paste(v, ((i % 4) * 360, (i // 4) * 640))
        planche.save(sys.argv[2])
    else:
        video(image, DUREE, OUT / f"{NOM}.mp4")
        sonoriser()
        print(f"{NOM}.mp4 dans {OUT.relative_to(ROOT)}")
