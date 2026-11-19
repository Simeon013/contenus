"""« Le saviez-vous » : le premier SMS de l'histoire disait « Merry Christmas » (3 décembre 1992).

    python modeles/saviez_vous_premier_sms.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-04-saviez-vous-premier-sms/.
Mise en page « fausse interface » : l'écran d'un téléphone des années 1990 redessiné dans la DA
(aucun vrai modèle reproduit), puis nos bulles de messages d'aujourd'hui.
Faits vérifiés chez Vodafone (vodafone.com, 25e anniversaire, 2017 ; vodafone.co.uk, 30e anniversaire,
2022) : envoyé le 3 décembre 1992 par Neil Papworth, 22 ans, depuis un ordinateur ; reçu par Richard
Jarvis sur un Orbitel 901 de 2,1 kg ; 160 caractères au plus ; le « bip » de Nokia en 1993 ; les SMS
entre réseaux différents en 1999 ; environ 5 milliards de personnes en envoient encore (2022) ;
pendant les essais, des messages « test » avaient circulé avant : c'est la version officielle.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-04-saviez-vous-premier-sms"
W, H = 1080, 1350
TOTAL = 5
LCD = (150, 176, 120)
LCD_ENCRE = (30, 44, 26)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 07", f"{i:02d}/{TOTAL:02d}")
    return c


def vieux_telephone(c, cx, y0, largeur, lignes, hauteur=None):
    """Un téléphone des années 1990, redessiné : coque épaisse, petit écran vert, clavier."""
    hauteur = hauteur or largeur * 1.9
    x0, x1 = cx - largeur / 2, cx + largeur / 2
    c.d.rounded_rectangle(c._p(x0, y0, x1, y0 + hauteur), radius=int(largeur * 0.16 * c.s), fill=(28, 32, 30), outline=MUTED, width=3 * c.s)
    c.d.rectangle(c._p(cx + largeur * 0.22, y0 - largeur * 0.32, cx + largeur * 0.32, y0 + 6), fill=(28, 32, 30), outline=MUTED, width=2 * c.s)  # l'antenne
    ex0, ey0, ex1 = x0 + largeur * 0.12, y0 + largeur * 0.22, x1 - largeur * 0.12
    ey1 = ey0 + largeur * 0.62
    c.d.rectangle(c._p(ex0, ey0, ex1, ey1), fill=LCD, outline=(70, 80, 60), width=2 * c.s)
    taille = max(14, int(largeur * 0.075))
    for k, ligne in enumerate(lignes):
        c.text((ex0 + 14, ey0 + 14 + k * taille * 1.45), ligne, c.mono(taille, 500), LCD_ENCRE)
    # le clavier : 4 rangées de 3 touches
    tw = (x1 - x0 - largeur * 0.3) / 3
    for r in range(4):
        for k in range(3):
            tx = x0 + largeur * 0.15 + k * tw
            ty = ey1 + largeur * 0.18 + r * tw * 0.62
            c.d.rounded_rectangle(c._p(tx + 6, ty, tx + tw - 6, ty + tw * 0.45), radius=int(8 * c.s), fill=(50, 56, 52))
    c.protect(x0, y0 - largeur * 0.32, x1, y0 + hauteur, pad=6)


def bulle(c, x0, y, x1, texte, a_droite=False, couleur=VIOLET):
    h = 96
    c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=26 * c.s, fill=(24, 14, 44) if not a_droite else (8, 40, 28),
                          outline=couleur, width=2 * c.s)
    c.text((x0 + 30, y + h / 2), texte, c.mono(28, 500), WHITE, anchor="lm")
    c.protect(x0, y, x1, y + h, pad=4)
    return y + h


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    y = c.para((c.m, 226), "Le premier SMS de l'histoire disait…", c.display(66),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    vieux_telephone(c, W / 2, y + 110, 300, ["1 message", "", "Merry", "Christmas"])
    c.para((c.m, 1080), "Un 3 décembre, il y a 34 ans.", c.mono(28), fill=MUTED, width=W - 2 * c.m)
    c.tear(y + 40, 12, -24)


def envoi(c):
    c.tag((c.m, 170), "3_decembre_1992")
    y = c.para((c.m, 226), "Envoyé depuis un ordinateur. Reçu sur un téléphone de 2,1 kg.", c.display(58),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "Neil Papworth, 22 ans, développe le service de messages courts pour Vodafone. Il tape « Merry Christmas » sur un ordinateur et l'envoie à Richard Jarvis, de Vodafone.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    # l'ordinateur à gauche, la flèche, le téléphone à droite
    x0 = c.m
    c.box(x0, y + 40, x0 + 330, y + 260, fill=SURFACE, outline=LINE)
    c.d.rectangle(c._p(x0 + 24, y + 64, x0 + 306, y + 214), fill=(6, 20, 14))
    c.text((x0 + 40, y + 100), "> Merry Christmas", c.mono(22, 500), GREEN)
    c.d.rectangle(c._p(x0 + 120, y + 260, x0 + 210, y + 290), fill=(28, 32, 30))
    c.protect(x0, y + 40, x0 + 330, y + 290, pad=4)
    c.arrow(x0 + 360, y + 150, 150, fill=GREEN)
    vieux_telephone(c, W - c.m - 150, y + 60, 200, ["Merry", "Christmas"], hauteur=330)
    c.text((W - c.m - 150, y + 420), "Orbitel 901 : 2,1 kg", c.mono(24, 500), MUTED, anchor="mm")


def limite(c):
    c.tag((c.m, 170), "160_caracteres")
    y = c.para((c.m, 226), "160 caractères. Pas un de plus.", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "Les premiers SMS avaient une limite de 160 caractères. Alors on a inventé des raccourcis, et des visages faits avec des signes du clavier : les ancêtres des emojis.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    bulle(c, c.m, y, c.m + 520, "Merry Christmas")
    c.text((c.m + 540, y + 48), "15 / 160", c.mono(26, 500), GREEN, anchor="lm")
    y += 130
    bulle(c, c.m + 260, y, W - c.m, "slt, tu vi1 2m1 ? :-)", a_droite=True, couleur=GREEN)
    y += 150
    c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 30), radius=15 * c.s, fill=(8, 22, 15), outline=LINE, width=2 * c.s)
    c.d.rounded_rectangle(c._p(c.m, y, c.m + (W - 2 * c.m) * 15 / 160, y + 30), radius=15 * c.s, fill=GREEN)
    c.text((c.m, y + 50), "le premier SMS n'utilisait que 15 caractères sur 160", c.mono(22), MUTED)
    c.protect(c.m, y, W - c.m, y + 30, pad=4)


def ensuite(c):
    c.tag((c.m, 170), "la_suite")
    y = c.para((c.m, 226), "Puis le « bip », et les SMS entre réseaux.", c.display(62),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m) + 40
    for an, texte in (("1992", "Le premier SMS, « Merry Christmas »."),
                      ("1993", "Nokia ajoute un « bip » reconnaissable à l'arrivée d'un message."),
                      ("1999", "On peut enfin envoyer un SMS à quelqu'un qui est chez un autre opérateur."),
                      ("aujourd'hui", "Environ 5 milliards de personnes en envoient encore (Vodafone, 2022) : codes de connexion, colis, rendez-vous.")):
        c.d.ellipse(c._p(c.m + 6, y + 8, c.m + 30, y + 32), fill=GREEN)
        c.text((c.m + 56, y + 20), an, c.display(36, 600), VIOLET_SOFT, anchor="lm")
        y = c.para((c.m + 56, y + 56), texte, c.mono(26), fill=TEXT, width=W - 2 * c.m - 56, leading=1.35) + 40
    c.d.line(c._p(c.m + 18, 420, c.m + 18, y - 60), fill=LINE, width=2 * c.s)


def fin(c):
    c.tag((c.m, 170), "le_detail")
    y = c.para((c.m, 226), "Et avant « Merry Christmas » ?", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=1, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Pendant les essais, des messages « test » avaient déjà circulé. Mais la version officielle, celle que Vodafone raconte, c'est un vœu de Noël.",
               c.mono(28), fill=TEXT, width=W - 2 * c.m) + 50
    bulle(c, c.m, y, c.m + 300, "test", couleur=LINE)
    bulle(c, c.m + 340, y + 120, W - c.m, "Merry Christmas", a_droite=True, couleur=GREEN)
    c.para((c.m, y + 300), "La prochaine fois que tu reçois un code par SMS, pense à ses 34 ans.", c.display(34, 500),
           fill=GREEN, width=W - 2 * c.m, leading=1.25)
    c.para((c.m, 1120), "Sources : Vodafone (vodafone.com, 2017 ; vodafone.co.uk, 2022). Téléphones redessinés.",
           c.mono(20), fill=FAINT, width=W - 2 * c.m)


SLIDES = [accroche, envoi, limite, ensuite, fin]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
