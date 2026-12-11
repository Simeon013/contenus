"""Humour du samedi 26/12 : le client qui veut « juste un logo un peu plus grand ».

    python modeles/humour_logo_plus_grand.py          # vidéo 9:16 + son
    python modeles/humour_logo_plus_grand.py apercu   # une image par étape

Reel court (environ 18 s), sans voix : musique et sons. Mise en page « fausse interface » :
une page de site redessinée dans la DA (la « Pâtisserie Délice » est inventée), un compteur
« taille du logo » et les messages du client. Pas de personnage (règle de l'humour).
Le logo grossit à chaque demande jusqu'à manger toute la page ; dernier message : le menu.
"""

import sys
from pathlib import Path

from PIL import Image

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


def logo(c, cx, cy, z):
    """Le logo inventé : un rond avec « PD » et le nom à côté ; z = facteur de taille."""
    r = 34 * z
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), fill=AMBRE)
    c.text((cx, cy + 2 * z), "PD", c.display(max(8, round(30 * z))), (40, 22, 10), anchor="mm")
    c.text((cx + r + 16 * z, cy), "Pâtisserie Délice", c.display(max(8, round(26 * z))), (60, 36, 18), anchor="lm")


def page(z):
    """La page de site, dessinée à part puis collée dans l'image (le logo ne déborde pas)."""
    c = Canvas(PW, PH, s=1, margin=40)
    c.d.rectangle([0, 0, PW, PH], fill=CREME)
    # barre du navigateur
    c.d.rectangle([0, 0, PW, 64], fill=(28, 34, 31))
    for i, col in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
        c.d.ellipse([24 + i * 30, 24, 40 + i * 30, 40], fill=col)
    c.d.rounded_rectangle([140, 16, PW - 30, 48], radius=16, fill=(12, 18, 15))
    c.text((164, 32), "patisserie-delice.bj", c.mono(18), MUTED, anchor="lm")
    # contenu de la page (dessiné d'abord : le logo passe par-dessus)
    c.d.rectangle([0, 64, PW, 170], fill=(246, 240, 230))
    for i, lien in enumerate(("Accueil", "Gâteaux", "Contact")):
        c.text((PW - 360 + i * 120, 117), lien, c.mono(20), (90, 70, 50), anchor="lm")
    c.text((40, 250), "Des gâteaux faits", c.display(56), (50, 30, 15))
    c.text((40, 318), "maison, chaque matin.", c.display(56), (50, 30, 15))
    c.d.rounded_rectangle([40, 420, 300, 486], radius=33, fill=(196, 120, 40))
    c.text((170, 453), "Commander", c.mono(22, 500), WHITE, anchor="mm")
    for i in range(3):
        x0 = 40 + i * 284
        c.d.rounded_rectangle([x0, 560, x0 + 260, 820], radius=18, fill=(226, 210, 186))
        c.d.ellipse([x0 + 70, 610, x0 + 190, 730], fill=(210, 150, 90))
        c.text((x0 + 130, 780), ("Fraisier", "Moelleux", "Tarte")[i], c.mono(20, 500), (80, 60, 40), anchor="mm")
    c.text((40, 900), "Livraison à Cotonou et Calavi.", c.mono(22), (110, 90, 70))
    # le logo, ancré en haut à gauche : il grossit vers la droite et vers le bas
    # à partir de 300 %, il glisse vers le centre de la page, qu'il finit par couvrir
    r = 34 * z
    k = adoucir(max(0.0, min(1.0, (z - 3) / 12)))
    cx0, cy0 = 40 + r, 117 + max(0, r - 34) * 0.9
    logo(c, cx0 + (PW / 2 - cx0) * k, cy0 + (PH / 2 + 40 - cy0) * k, z)
    return c.img


def bulle(c, x1, y, texte, couleur=TEXT, contour=LINE, q=1.0):
    """Bulle de message du client, calée à droite ; renvoie sa hauteur."""
    f = c.mono(32)
    lignes = c.wrap(texte, f, 700)
    largeur = max(c.length(l, f) for l in lignes) + 56
    h = len(lignes) * 46 + 36
    x0 = x1 - largeur
    fond = tuple(int(v * q) for v in (14, 40, 28))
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
    # le dernier message du client
    envoyes = [(t0, m) for t0, m in MESSAGES if t >= t0]
    if envoyes:
        t0, m = envoyes[-1]
        q = min(1, (t - t0) / 0.25)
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
    if sys.argv[1:] == ["apercu"]:
        instants = [0, 2.0, 5.0, 8.2, 11.2, 13.0, 15.5, 18.5]
        vues = [image(t).resize((360, 640)) for t in instants]
        planche = Image.new("RGB", (360 * 4, 640 * 2))
        for i, v in enumerate(vues):
            planche.paste(v, ((i % 4) * 360, (i // 4) * 640))
        planche.save(OUT / "apercu.png")
        print(OUT / "apercu.png")
    else:
        video(image, DUREE, OUT / f"{NOM}.mp4")
        sonoriser()
        print(f"{NOM}.mp4 dans {OUT.relative_to(ROOT)}")
