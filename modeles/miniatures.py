"""Les miniatures (couvertures) des vidéos : une seule mise en page, pour que le profil forme un ensemble.

    python modeles/miniatures.py essai sortie.png     # la grille du profil, avant et après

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
    from objets_da import socle
    socle(c, 540, 960, 430, 0.30, voyant=1, fil=230)
    lueur(c, 540, 900, 560, GREEN, 0.34)
    socle(c, 540, 960, 430, 0.30, voyant=1, fil=230)
    a.couche(c, 540, 960 + 430 * 0.30, 530, a.ecran_charge(64, 0.3))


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


COUVERTURES = {
    "telephone-chaud": ("comment", ["Pourquoi", "il chauffe ?"], o_chaud, (1,)),
    "azerty": ("saviez", ["Pourquoi", "AZERTY ?"], o_azerty, (1,)),
    "empreinte": ("saviez", ["Il garde ton", "empreinte ?"], o_empreinte, (1,)),
    "wifi": ("comment", ["Pourquoi", "ça rame ?"], o_wifi, (1,)),
    "whatsapp": ("comment", ["Qui lit tes", "messages ?"], o_whatsapp, (1,)),
    "compteur": ("comment", ["Comment", "il sait ?"], o_compteur, (1,)),
    "sans-fil": ("comment", ["Sans fil,", "mais comment ?"], o_sans_fil, (1,)),
}


if __name__ == "__main__":
    if sys.argv[1:2] == ["essai"]:
        from concurrent.futures import ThreadPoolExecutor  # noqa: F401
        cles = ["telephone-chaud", "azerty", "empreinte", "wifi", "whatsapp", "compteur"]
        # avant : la première image des vidéos, comme aujourd'hui
        import anim_azerty, anim_compteur, anim_empreinte, anim_telephone_chaud, anim_whatsapp, anim_wifi
        prem = {"telephone-chaud": anim_telephone_chaud.image, "azerty": anim_azerty.image, "empreinte": anim_empreinte.image,
                "wifi": anim_wifi.f.image, "whatsapp": anim_whatsapp.f.image, "compteur": anim_compteur.f.image}
        L, Hc, g = 400, 533, 8                               # le profil : trois colonnes, des cases 3:4
        bloc = 3 * L + 2 * g
        p = Canvas(2 * bloc + 260, 2 * Hc + g + 210, s=1)
        for b, (nom, fab, coul) in enumerate((("Aujourd'hui : la première image", lambda k: prem[k](0), MUTED), ("Avec des miniatures", lambda k: miniature(*COUVERTURES[k][:3], fort=COUVERTURES[k][3]), GREEN))):
            x0 = 80 + b * (bloc + 100)
            p.text((x0, 70), nom, p.display(46), coul, anchor="lm")
            for i, k in enumerate(cles):
                im = fab(k)
                im = im.crop((0, im.height // 2 - im.width * 2 // 3, im.width, im.height // 2 + im.width * 2 // 3)).resize((L, Hc), Image.LANCZOS)
                p.img.paste(im, (x0 + (i % 3) * (L + g), 130 + (i // 3) * (Hc + g)))
        p.img.save(sys.argv[2])
    else:
        for k, (r, t, o, fo) in COUVERTURES.items():
            miniature(r, t, o, fo).save(Path(sys.argv[1]) / f"{k}.png")
