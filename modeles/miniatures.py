"""Les miniatures (couvertures) des vidéos : une seule mise en page, pour que le profil forme un ensemble.

    python modeles/miniatures.py dossier     # toutes les miniatures, et grille.png : l'aperçu du profil

Règles de la mise en page : 1080 × 1920, mais tout ce qui compte tient dans le carré visible sur le profil (3:4, de y = 240
à y = 1680) ; en haut la rubrique, au milieu un seul objet, très grand, en bas une question de 2 à 5 mots en très gros ;
une couleur par rubrique (« Comment ça marche » : vert ; « Le saviez-vous » : ambre ; humour : violet).
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "outils")]
from content_kit import GREEN, MUTED, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from dessins_da import lueur  # noqa: E402
from objets_da import box_wifi, cadenas, compteur, doigt  # noqa: E402
from video_voix import AMBRE, fondu, mix, trait  # noqa: E402

RUBRIQUES = {"comment": ("COMMENT ÇA MARCHE", GREEN), "saviez": ("LE SAVIEZ-VOUS", AMBRE), "humour": ("HUMOUR DE DEV", VIOLET_SOFT)}


def miniature(rubrique, titre, objet, fort=()):
    """`titre` : une liste de lignes ; `fort` : les lignes écrites dans la couleur de la rubrique ; `objet(c)` dessine entre y = 400 et y = 1240."""
    nom, coul = RUBRIQUES[rubrique]
    c = Canvas(1080, 1920, s=2)
    lueur(c, 540, 830, 620, coul, 0.20)
    objet(c)
    # un dégradé noir sous le titre : il reste lisible quel que soit l'objet
    voile = Image.new("L", (1, 100))
    for i in range(100):
        voile.putpixel((0, i), min(255, int(i * 6)))
    voile = voile.resize((c.img.width, 760 * 2))
    c.img.paste(Image.new("RGB", voile.size, (0, 0, 0)), (0, 1180 * 2), voile)
    f = c.mono(36, 500)
    l = c.length(nom, f)
    c.d.rounded_rectangle(c._p(84, 292, 84 + l + 56, 366), radius=37 * c.s, fill=coul)
    c.text((84 + 28 + l / 2, 329), nom, f, (6, 18, 13), anchor="mm")
    c.text((996, 329), "</SD>", c.mono(36, 500), coul, anchor="rm")
    px = 132
    while max(c.length(t.replace(" ?", "\u00a0?"), c.display(px)) for t in titre) > 912:
        px -= 4
    y = 1590 - (len(titre) - 1) * px * 1.06
    for i, t in enumerate(titre):
        c.glitch((84, y + i * px * 1.06), t.replace(" ?", "\u00a0?"), c.display(px), fill=coul if i in fort else WHITE, offset=5, anchor="ls")
    c.d.rectangle(c._p(84, 1628, 244, 1638), fill=coul)
    return c.render()


# ---------- les objets ----------
def o_empreinte(c):
    doigt(c, 540, 415, 450, longueur=2.5)


def o_wifi(c):
    for i in range(6):
        r = 110 + i * 92
        c.d.arc(c._p(540 - r, 840 - r, 540 + r, 840 + r), 205, 335, fill=fondu(GREEN, (1 - i / 6.5) ** 1.3), width=round((16 - i * 1.6) * c.s))
    box_wifi(c, 540, 1210, 800)


def o_compteur(c):
    compteur(c, 540, 410, 640, "0.3", coffret=False, voyant=1)


def o_whatsapp(c):
    from anim_whatsapp import MESSAGE, brouille, bulle
    bulle(c, 100, 470, 780, MESSAGE, GREEN, 58)
    c.d.polygon([tuple(v * c.s for v in q) for q in ((516, 660), (564, 660), (540, 694))], fill=WHITE)
    bulle(c, 180, 730, 780, brouille(MESSAGE, "cle1"), AMBRE, 58, encre=AMBRE)
    cadenas(c, 540, 1060, 210, AMBRE)


def o_sans_fil(c):
    import anim_sans_fil as a
    from objets_da import Vue, socle, telephone_3d
    for i in range(2):
        socle(c, 530, 850, 390, a.PLONGEE, voyant=1, fil=230)
        if not i:
            lueur(c, 530, 850, 620, GREEN, 0.40)
    telephone_3d(c, Vue(530, 850, a.PLONGEE, a.TOUR), 440, 2, a.ecran_charge(64, 0.3), ombre=0)


def o_chaud(c):
    import anim_telephone_chaud as a
    from content_kit import RED
    a.halo(c, 540, 830, 640, RED, 0.55)
    c.telephone(540, 830, 840, contenu=lambda *e: a.interieur(c, e, 0.2, 1.0, "tout"))
    l = 840 / c.TELEPHONE_RATIO
    c.d.rounded_rectangle(c._p(540 - l / 2, 410, 540 + l / 2, 1250), radius=int(l * 0.14 * c.s), outline=RED, width=7 * c.s)


def o_azerty(c):
    def ecran(x0, y0, x1, y1):
        c.text(((x0 + x1) / 2, (y0 + y1) / 2), "A Z E R T Y", c.display(104), AMBRE, anchor="mm")
    c.ordinateur(540, 420, 760, contenu=ecran)


def o_an_2000(c):
    import anim_an_2000 as a
    a.horloge(c, 540, 440, 88, "31/12/99")
    c.d.polygon([tuple(v * c.s for v in q) for q in ((506, 622), (574, 622), (540, 668))], fill=WHITE)
    a.horloge(c, 540, 720, 196, "1900", couleur=AMBRE)      # le bug : minuit passe, et l'année redevient 1900


def fenetre(c, x0, y0, x1, y1, fond, barre=(24, 34, 30)):
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=22 * c.s, fill=barre, outline=(92, 112, 104), width=3 * c.s)
    c.d.rectangle(c._p(x0 + 3, y0 + 62, x1 - 3, y1 - 22), fill=fond)
    c.d.rounded_rectangle(c._p(x0 + 3, y1 - 60, x1 - 3, y1 - 3), radius=20 * c.s, fill=fond)
    for i, k in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
        c.d.ellipse(c._p(x0 + 28 + i * 38, y0 + 21, x0 + 50 + i * 38, y0 + 43), fill=k)


def o_logo(c):
    fenetre(c, 110, 420, 970, 1190, (246, 240, 230))         # tout le reste a été poussé dehors
    from humour_logo_plus_grand import poser
    poser(c.img, 545 * c.s, 800 * c.s, 900 * c.s, ombre=1)   # le logo, sorti du site


def o_resolutions(c):
    from content_kit import RED
    for i, (texte, tenue) in enumerate((("Relire l'IA", False), ("Écrire les tests", False), ("Pas de prod vendredi", False), ("Laisser l'IA coder", True))):
        y = 430 + i * 196
        coul = GREEN if tenue else (70, 92, 84)
        c.d.rounded_rectangle(c._p(110, y, 970, y + 164), radius=22 * c.s, fill=(8, 26, 20), outline=coul, width=4 * c.s)
        c.d.rounded_rectangle(c._p(150, y + 46, 222, y + 118), radius=12 * c.s, outline=coul, width=6 * c.s)
        if tenue:
            trait(c, [(166, y + 82), (182, y + 100), (208, y + 64)], GREEN, 10)
        f = c.mono(52, 500)
        c.text((268, y + 82), texte, f, WHITE if tenue else (120, 146, 136), anchor="lm")
        if not tenue:
            c.d.rectangle(c._p(260, y + 80, 276 + c.length(texte, f), y + 88), fill=RED)


def o_coupure(c):
    from content_kit import RED
    fenetre(c, 110, 430, 970, 1200, (8, 22, 17))
    for i, l in enumerate((0.62, 0.9, 0.84, 0.9, 0.5)):
        c.d.rounded_rectangle(c._p(160, 550 + i * 52, 160 + 760 * l, 570 + i * 52), radius=10 * c.s, fill=(38, 74, 60))
    c.text((540, 940), "99 %", c.display(190), RED, anchor="mm")
    c.d.rounded_rectangle(c._p(160, 1070, 920, 1122), radius=26 * c.s, fill=(20, 40, 32))
    c.d.rounded_rectangle(c._p(160, 1070, 160 + 760 * 0.985, 1122), radius=26 * c.s, fill=RED)


def o_photo(c):
    """L'œil de l'aigrette : net à gauche, en gros carrés à droite."""
    import anim_photo_whatsapp as a
    x0, y0, x1, y1 = 120, 410, 960, 1230
    for im, part in ((a.reduite(1600), 0), (a.reduite(520, 13), 1)):
        i, *_ = a.vue(im, a.OEIL[0] - 0.002, a.OEIL[1], im.width * 0.125, im.width * 0.125 * (y1 - y0) / (x1 - x0), (round((x1 - x0) * c.s), round((y1 - y0) * c.s)), net=bool(part))
        if part:
            m = i.width // 2
            c.img.paste(i.crop((m, 0, i.width, i.height)), (round(x0 * c.s) + m, round(y0 * c.s)))
        else:
            c.img.paste(i, (round(x0 * c.s), round(y0 * c.s)))
    trait(c, [(540, y0), (540, y1)], WHITE, 8)
    c.d.rounded_rectangle(c._p(x0 - 4, y0 - 4, x1 + 4, y1 + 4), radius=10 * c.s, outline=GREEN, width=8 * c.s)


def o_lion(c):
    """Le lion, et les grains dont il sort : trois moments de la même image."""
    import anim_ia_image as a
    x0, y0, x1, y1 = 120, 410, 960, 1230
    l, h = round((x1 - x0) * c.s), round((y1 - y0) * c.s)
    for nom, g, d in (("lion-30", 0, 0.52), ("lion-25", 0.52, 0.76), ("lion-18", 0.76, 1)):
        i = a.image(nom).resize((l, l), Image.LANCZOS)
        c.img.paste(i.crop((round(g * l), 0, round(d * l), h)), (round(x0 * c.s) + round(g * l), round(y0 * c.s)))
    c.d.rounded_rectangle(c._p(x0 - 4, y0 - 4, x1 + 4, y1 + 4), radius=10 * c.s, outline=GREEN, width=8 * c.s)


def o_vrai_faux(c):
    """Deux oiseaux : celui de gauche est fait par une IA, celui de droite est une vraie photo. On ne dit pas lequel."""
    import anim_photo_whatsapp as b
    from anim_ia_image import image
    for k, (nom, dx) in enumerate((("oiseau-ia", 0.44), ("aig", 0.42))):
        x0 = 100 + k * 450
        im = image(nom)
        v, *_ = b.vue(im, dx, 0.42, im.width * 0.53, im.width, (430 * c.s, 811 * c.s))
        b.coller(c, v, x0, 415, x0 + 430, 1226, 26, bord=GREEN, larg=8)
    c.d.ellipse(c._p(540 - 92, 820 - 92, 540 + 92, 820 + 92), fill=(0, 0, 0), outline=GREEN, width=8 * c.s)
    c.text((540, 818), "?", c.display(120), WHITE, anchor="mm")


# la vidéo → sa rubrique, son titre, son objet, la ligne en couleur
COUVERTURES = {
    "2026-12-26-humour-logo-plus-grand": ("humour", ["Juste un peu", "plus grand…"], o_logo, (1,)),
    "2026-12-30-saviez-vous-telephone-chaud": ("comment", ["Pourquoi", "il chauffe ?"], o_chaud, (1,)),
    "2027-01-01-saviez-vous-an-2000": ("saviez", ["Le bug de", "l'an 2000"], o_an_2000, (1,)),
    "2027-01-04-humour-resolutions-2027": ("humour", ["Mes bonnes", "résolutions"], o_resolutions, (1,)),
    "2027-01-22-saviez-vous-empreinte": ("saviez", ["Il garde ton", "empreinte ?"], o_empreinte, (1,)),
    "2027-01-06-saviez-vous-azerty": ("saviez", ["Pourquoi", "AZERTY ?"], o_azerty, (1,)),
    "2027-01-08-comment-wifi": ("comment", ["Pourquoi", "ça rame ?"], o_wifi, (1,)),
    "2027-01-25-humour-coupure-99": ("humour", ["Et là,", "coupure…"], o_coupure, (1,)),
    "2027-01-11-comment-whatsapp-chiffre": ("comment", ["Qui lit tes", "messages ?"], o_whatsapp, (1,)),
    "2027-01-13-comment-compteur": ("comment", ["Comment", "il compte ?"], o_compteur, (1,)),
    "2027-01-15-comment-charge-sans-fil": ("comment", ["Sans fil,", "mais comment ?"], o_sans_fil, (1,)),
    "2027-01-18-comment-photo-whatsapp": ("comment", ["Où sont", "les détails ?"], o_photo, (1,)),
    "2027-01-20-comment-ia-image": ("comment", ["D'où sort", "ce lion ?"], o_lion, (1,)),
    "2027-01-29-comment-empreinte-ia": ("comment", ["Vrai", "ou faux ?"], o_vrai_faux, (1,)),
}


if __name__ == "__main__":
    dossier = Path(sys.argv[1])
    if len(sys.argv) > 2:                                   # une seule : python modeles/miniatures.py dossier 2027-01-18
        for nom, (r, t, o, fo) in COUVERTURES.items():
            if nom.startswith(sys.argv[2]):
                miniature(r, t, o, fo).resize((1080, 1920), Image.LANCZOS).save(dossier / f"{nom}.png", optimize=True)
        sys.exit()
    L, Hc, g = 400, 533, 8                                  # et la grille du profil : trois colonnes, des cases 3:4, le plus récent en premier
    n = -(-len(COUVERTURES) // 3)
    grille = Image.new("RGB", (3 * L + 2 * g, n * Hc + (n - 1) * g))
    for i, (nom, (r, t, o, fo)) in enumerate(reversed(COUVERTURES.items())):
        im = miniature(r, t, o, fo).resize((1080, 1920), Image.LANCZOS)
        im.save(dossier / f"{nom}.png", optimize=True)
        grille.paste(im.crop((0, 240, 1080, 1680)).resize((L, Hc), Image.LANCZOS), ((i % 3) * (L + g), (i // 3) * (Hc + g)))
    grille.save(dossier / "grille.png")
