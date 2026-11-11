"""Conseil : avant le Black Friday, 4 réflexes pour repérer un faux site avant de payer.

    python modeles/conseil_faux_sites.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-23-conseil-faux-sites/.
Mise en page « liste à cocher » : la liste complète en couverture, puis un réflexe par slide,
qui se coche. Les adresses, la boutique et les montants sont inventés (« maboutique »).
Source : douane.gouv.fr, « Achats en ligne : 3 conseils pour éviter les arnaques pendant les
soldes » (vérifier le vendeur et sa réputation, l'offre trop belle, le moyen de paiement,
l'adresse exacte du site). Le cadenas : voir la vidéo du 11/11 (modeles/anim_cadenas.py).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from conseil_site_telephone import case_a_cocher  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-23-conseil-faux-sites"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
REFLEXES = [
    "L'adresse, lettre par lettre",
    "Le cadenas ne prouve rien sur le vendeur",
    "Le prix trop beau, le vendeur introuvable",
    "Le paiement hors du site",
]


def slide(i):
    c = Canvas(W, H)
    c.header(70, "CONSEIL · ACHATS EN LIGNE", f"{i:02d}/{TOTAL:02d}")
    return c


def barre(c, x0, y, x1, adresse, couleur=LINE, cadenas=True, surligne=None):
    """Une barre d'adresse de navigateur, redessinée (aucun vrai site)."""
    c.d.rounded_rectangle(c._p(x0, y, x1, y + 72), radius=36 * c.s, fill=(6, 22, 15), outline=couleur, width=3 * c.s)
    x = x0 + 34
    if cadenas:
        c.d.rounded_rectangle(c._p(x, y + 34, x + 24, y + 54), radius=4 * c.s, fill=MUTED)
        c.d.arc(c._p(x + 4, y + 20, x + 20, y + 42), 180, 360, fill=MUTED, width=3 * c.s)
        x += 44
    f = c.mono(30, 500)
    if surligne:
        avant, piege, apres = surligne
        c.text((x, y + 36), avant, f, WHITE, anchor="lm")
        x += c.d.textlength(avant, font=f) / c.s
        largeur = c.d.textlength(piege, font=f) / c.s
        c.d.rectangle(c._p(x - 2, y + 16, x + largeur + 2, y + 56), fill=(70, 14, 20))
        c.text((x, y + 36), piege, f, RED, anchor="lm")
        x += largeur
        c.text((x, y + 36), apres, f, WHITE, anchor="lm")
    else:
        c.text((x, y + 36), adresse, f, WHITE, anchor="lm")
    c.protect(x0, y, x1, y + 72, pad=4)


def entete(c, n, titre):
    case_a_cocher(c, c.m, 160, taille=56, cochee=True)
    c.text((c.m + 80, 188), f"réflexe {n}/4", c.mono(26, 500), GREEN, anchor="lm")
    return c.para((c.m, 250), titre, c.display(60), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)


def encadre(c, y, texte, couleur=GREEN, h=150):
    c.box(c.m, y, W - c.m, y + h, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + h, pad=4)
    c.bar(c.m, y, y + h)
    c.para((c.m + 36, y + 30), texte, c.mono(28, 500), width=W - 2 * c.m - 72, fill=couleur)


def couverture(c):
    c.tag((c.m, 170), "black_friday")
    y = c.para((c.m, 226), "Avant de payer vendredi : 4 réflexes contre les faux sites.", c.display(66),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 50
    for k, r in enumerate(REFLEXES):
        yy = y + k * 104
        c.box(c.m, yy, W - c.m, yy + 84, fill=SURFACE, outline=LINE)
        case_a_cocher(c, c.m + 22, yy + 19, taille=46)
        c.text((c.m + 96, yy + 42), r, c.mono(29, 500), TEXT, anchor="lm")
        c.protect(c.m, yy, W - c.m, yy + 84, pad=4)
    c.para((c.m, y + 4 * 104 + 30), "Le Black Friday, c'est le 27 novembre. Les faux sites aussi le savent.",
           c.mono(26), fill=MUTED, width=W - 2 * c.m)
    c.tear(y - 30, 14, -24)


def adresse(c):
    y = entete(c, 1, "Lis l'adresse, lettre par lettre.") + 30
    y = c.para((c.m, y), "Les faux sites copient tout : le logo, les photos, les couleurs. Mais pas l'adresse. Il leur manque une lettre, ou il y en a une de trop.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    c.text((c.m, y), "la vraie", c.mono(24, 500), GREEN)
    barre(c, c.m, y + 40, W - c.m, "maboutique.com", couleur=GREEN)
    y += 150
    for k, (avant, piege, apres) in enumerate((("", "rn", "aboutique.com"), ("maboutique", "-promo.shop", ""))):
        c.text((c.m, y + k * 130), "un faux" if k == 0 else "un autre faux", c.mono(24, 500), RED)
        barre(c, c.m, y + 40 + k * 130, W - c.m, None, couleur=RED, surligne=(avant, piege, apres))
    y += 2 * 130 + 20
    c.para((c.m, y), "« rn » ressemble à « m ». Sur un petit écran, on ne voit pas la différence.",
           c.mono(26, 500), fill=AMBRE, width=W - 2 * c.m)
    c.para((c.m, 1120), "Adresses inventées pour l'exemple.", c.mono(20), fill=FAINT)


def cadenas(c):
    y = entete(c, 2, "Le cadenas ne prouve rien sur le vendeur.") + 30
    y = c.para((c.m, y), "Il dit une seule chose : la connexion entre toi et le site est chiffrée. Personne ne lit ce que tu tapes en chemin.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    barre(c, c.m, y, W - c.m, None, couleur=RED, surligne=("", "rn", "aboutique.com"))
    c.text((c.m + 20, y + 100), "ci-dessus : un faux site, avec son cadenas", c.mono(24, 500), RED)
    y += 180
    y = c.para((c.m, y), "Mais un faux site peut avoir un cadenas, lui aussi. Il chiffre très bien… ce que tu envoies à l'escroc.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    encadre(c, y, "Cadenas = connexion protégée. Pas « vendeur honnête ».", h=120)


def prix(c):
    y = entete(c, 3, "Un prix trop beau, un vendeur introuvable.") + 30
    # la fausse annonce
    x0, x1 = c.m, W - c.m
    c.box(x0, y, x1, y + 250, fill=SURFACE, outline=RED)
    c.protect(x0, y, x1, y + 250, pad=4)
    c.text((x0 + 36, y + 40), "Téléphone neuf, dernier modèle", c.mono(28, 500), WHITE)
    c.text((x0 + 36, y + 118), "450 000 F", c.mono(30), FAINT, anchor="lm")
    barre_prix = c.d.textlength("450 000 F", font=c.mono(30)) / c.s
    c.d.line(c._p(x0 + 32, y + 118, x0 + 40 + barre_prix, y + 118), fill=FAINT, width=3 * c.s)
    c.text((x0 + 36, y + 150), "89 000 F", c.display(66), RED)
    c.text((x1 - 36, y + 180), "-80 % · plus que 2 !", c.mono(26, 500), AMBRE, anchor="ra")
    y += 290
    y = c.para((c.m, y), "Avant de commander, cherche qui vend :", c.mono(28, 500), fill=WHITE, width=W - 2 * c.m) + 20
    for k, ligne in enumerate(("un nom, une adresse, un contact (les mentions légales)",
                               "des avis… ailleurs que sur le site lui-même",
                               "depuis quand le site existe")):
        case_a_cocher(c, c.m, y + k * 70, taille=40, cochee=True)
        c.para((c.m + 64, y + k * 70 + 2), ligne, c.mono(26), fill=TEXT, width=W - 2 * c.m - 64)
    c.para((c.m, 1120), "Annonce inventée pour l'exemple.", c.mono(20), fill=FAINT)


def paiement(c):
    y = entete(c, 4, "Le paiement hors du site : stop.") + 30
    y = c.para((c.m, y), "Un vrai site encaisse sur sa page de paiement. Un faux te demande souvent de payer autrement :",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    # la conversation qui doit alerter
    for k, msg in enumerate(("Pour valider ta commande, envoie le montant par Mobile Money au 01 XX XX XX XX.",
                             "Ou fais un virement, et envoie-moi la capture sur WhatsApp.")):
        hb = 130
        c.d.rounded_rectangle(c._p(c.m, y, W - c.m - 120, y + hb), radius=22 * c.s, fill=(24, 14, 44), outline=VIOLET, width=2 * c.s)
        c.para((c.m + 30, y + 24), msg, c.mono(26, 500), fill=WHITE, width=W - 2 * c.m - 180, leading=1.3)
        c.protect(c.m, y, W - c.m - 120, y + hb, pad=4)
        y += hb + 24
    y += 10
    encadre(c, y, "Une fois l'argent envoyé hors du site, le récupérer est très difficile. On ferme la page.", couleur=RED, h=150)
    c.para((c.m, y + 190), "Enregistre ce post et partage-le avant vendredi.", c.mono(26), fill=MUTED, width=W - 2 * c.m)
    c.para((c.m, 1120), "Source : douane.gouv.fr (achats en ligne pendant les soldes et le Black Friday).",
           c.mono(20), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, adresse, cadenas, prix, paiement]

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
