"""« Le saviez-vous » : pourquoi ton téléphone chauffe, et ce qu'il fait quand il a trop chaud.

    python modeles/saviez_vous_telephone_chaud.py

Sortie : 5 slides et un PDF dans calendrier/2027-01-06-saviez-vous-telephone-chaud/.
Prévu en vidéo avec voix (proposition du 04/01) ; fait en carrousel pour prendre de l'avance (Siméon, 22/12).
Mise en page « grand chiffre » : un thermomètre qui monte.
Faits : page d'assistance d'Apple « Si votre iPhone ou iPad devient trop chaud ou trop froid » (support.apple.com/fr-fr/118431) :
utilisation prévue entre 0 et 35 °C ; quand il fait trop chaud, la recharge ralentit ou s'arrête, l'écran
s'assombrit ou devient noir, les performances baissent, et un message « Température » peut s'afficher.
"""

from carrousel_simple import AMBRE, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, encadre, nb, rendre, source, texte, titre
from content_kit import RED

OUT = ROOT / "calendrier" / "2027-01-06-saviez-vous-telephone-chaud"
SOURCES = "Source : assistance Apple, « Si votre iPhone devient trop chaud ou trop froid » ; le principe vaut pour tous les téléphones."


def thermometre(c, x, y_haut, y_bas, niveau, couleur):
    c.d.rounded_rectangle(c._p(x - 26, y_haut, x + 26, y_bas), radius=26 * c.s, fill=SURFACE, outline=MUTED, width=3 * c.s)
    c.d.ellipse(c._p(x - 48, y_bas - 30, x + 48, y_bas + 66), fill=couleur)
    haut = y_bas - (y_bas - y_haut - 30) * niveau
    c.d.rounded_rectangle(c._p(x - 14, haut, x + 14, y_bas + 10), radius=14 * c.s, fill=couleur)
    c.protect(x - 48, y_haut, x + 48, y_bas + 66, pad=6)


def couverture(c):
    y = titre(c, "le_saviez_vous", "Ton téléphone chauffe. Normal, ou pas ?")
    texte(c, y + 20, "Chaque calcul dégage un peu de chaleur. Le vrai sujet, c'est quand ça devient trop.", MUTED)
    thermometre(c, 540, 560, 1020, 0.7, AMBRE)
    c.text((640, 700), "35 °C", c.display(64), AMBRE)
    c.text((640, 780), "au-delà, il se protège", c.mono(24), MUTED)


def pourquoi(c):
    y = titre(c, "pourquoi", "Trois choses le font chauffer.") + 30
    for t, d in (("Le processeur qui travaille", "un jeu, une vidéo, le GPS, la caméra : plus il calcule, plus il chauffe."),
                 ("La charge", "la batterie chauffe en se remplissant, encore plus en charge rapide."),
                 ("La chaleur d'à côté", "le soleil, une voiture fermée, un oreiller : la chaleur vient s'ajouter.")):
        c.text((c.m, y), nb(t), c.mono(30, 500), AMBRE)
        y = texte(c, y + 48, d) + 36
    encadre(c, y, "Souvent, c'est les trois en même temps : un jeu, en charge, au soleil.", couleur=RED)
    source(c, SOURCES)


def chiffre(c):
    y = titre(c, "le_chiffre", "0 à 35 °C : la zone de confort d'un iPhone.") + 30
    y = texte(c, y, "C'est la température autour du téléphone pour laquelle il est conçu, d'après Apple. À Cotonou, en plein soleil, on la dépasse vite.") + 30
    thermometre(c, 260, y + 20, y + 420, 0.85, RED)
    for i, (lab, coul) in enumerate((("au-delà de 35 °C", RED), ("zone normale", GREEN), ("en dessous de 0 °C", MUTED))):
        c.text((380, y + 80 + i * 130), lab, c.mono(28, 500), coul)
    source(c, SOURCES)


def protection(c):
    y = titre(c, "il_se_protege", "Quand il a trop chaud, il lève le pied.") + 30
    for t in ("la recharge ralentit, ou s'arrête", "l'écran s'assombrit, voire devient noir", "certaines applis ralentissent",
              "un message « Température » peut s'afficher"):
        c.d.ellipse(c._p(c.m + 4, y + 10, c.m + 26, y + 32), fill=AMBRE)
        y = texte(c, y, t, WHITE, 28, 500, x=c.m + 52) + 26
    encadre(c, y + 10, "Ce n'est pas une panne : c'est le téléphone qui protège sa batterie. Laisse-le refroidir à l'ombre.", couleur=GREEN)
    source(c, SOURCES)


def gestes(c):
    y = titre(c, "les_bons_gestes", "Les bons gestes.") + 30
    for t in ("Pas au soleil, ni sur le tableau de bord", "Pas sous l'oreiller pendant la charge", "Enlever la coque pendant une longue charge",
              "Ne pas jouer pendant qu'il charge", "S'il a trop chaud : à l'ombre, et on attend"):
        c.check(c.m + 6, y + 8, 24)
        y = texte(c, y, t, WHITE, 28, 500, x=c.m + 52) + 28
    texte(c, y + 20, "Enregistre-le pour les journées chaudes.", MUTED, 25)
    source(c, SOURCES)


if __name__ == "__main__":
    rendre(OUT, "LE SAVIEZ-VOUS · TÉLÉPHONE", [couverture, pourquoi, chiffre, protection, gestes])
