"""Sécurité : comment les escrocs fabriquent une fausse adresse de site (lettres qui se ressemblent,
lettres d'un autre alphabet, mot ajouté, autre fin d'adresse).

    python modeles/conseil_faux_sites.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-23-conseil-faux-sites/.
Mise en page « comparatif » : à chaque slide, la vraie adresse en vert et les fausses en rouge,
la différence surlignée. Pas de conseils de Black Friday (demandé par Siméon le 18/11) : on montre
comment les escrocs s'y prennent, et pourquoi ça marche.
« maboutique » est inventée. L'exemple Google montre le principe des lettres d'un autre alphabet
(les « o » cyrilliques) : la police n'a pas ces lettres, mais c'est justement le point, elles
s'affichent pareil ; la forme « xn--ggle-55da.com » est la vraie traduction de cette fausse adresse.
Sources : documentation de Chrome sur les noms de domaine internationaux (IDN : lettres qui se
ressemblent, affichage en « xn-- », gestionnaires de mots de passe) ; douane.gouv.fr (fausses
adresses qui ne diffèrent que d'un caractère).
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


def slide(i):
    c = Canvas(W, H)
    c.header(70, "SÉCURITÉ · ARNAQUES", f"{i:02d}/{TOTAL:02d}")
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


def entete_ruse(c, n, titre, tag):
    c.tag((c.m, 170), tag)
    c.text((W - c.m, 188), f"ruse {n}/3", c.mono(24, 500), RED, anchor="rm")
    return c.para((c.m, 226), titre, c.display(60), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)


def ligne(c, y, etiquette, couleur, **barre_args):
    c.text((c.m, y), etiquette, c.mono(23, 500), couleur)
    adresse = barre_args.pop("adresse", None)
    barre(c, c.m, y + 36, W - c.m, adresse, couleur=couleur, **barre_args)
    return y + 130


def couverture(c):
    c.tag((c.m, 170), "fausses_adresses")
    y = c.para((c.m, 226), "Comment les escrocs fabriquent une fausse adresse.", c.display(66),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Un faux site peut tout copier : le logo, les photos, les couleurs, même le cadenas. Une seule chose lui est impossible : avoir la même adresse. Alors il en fabrique une qui y ressemble.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    y = ligne(c, y, "la vraie", GREEN, adresse="maboutique.com")
    for etiquette, piege in (("une fausse ?", ("", "rn", "aboutique.com")), ("une fausse ?", ("maboutique", "-promo", ".shop"))):
        y = ligne(c, y, etiquette, RED, surligne=piege)
    c.para((c.m, 1120), "« maboutique » est un nom inventé pour l'exemple.", c.mono(20), fill=FAINT)


def ressemble(c):
    y = entete_ruse(c, 1, "Remplacer une lettre par une autre qui lui ressemble.", "ruse_1") + 30
    y = c.para((c.m, y), "Sur un petit écran, l'œil lit ce qu'il s'attend à voir. Les escrocs jouent là-dessus :",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = ligne(c, y, "la vraie", GREEN, adresse="maboutique.com")
    for etiquette, piege in (("« rn » à la place de « m »", ("", "rn", "aboutique.com")),
                             ("un « l » à la place du « i »", ("mabout", "l", "que.com")),
                             ("un zéro à la place du « o »", ("mab", "0", "utique.com"))):
        y = ligne(c, y, etiquette, RED, surligne=piege)
    c.para((c.m, y + 10), "Une seule lettre change. Pour l'ordinateur, c'est un tout autre site.", c.mono(26, 500), fill=AMBRE, width=W - 2 * c.m)


def alphabet(c):
    y = entete_ruse(c, 2, "Utiliser une lettre d'un autre alphabet.", "ruse_2") + 30
    y = c.para((c.m, y), "Les adresses peuvent contenir des lettres du monde entier. Or le « o » de l'alphabet russe (cyrillique) s'affiche exactement comme notre « o ».",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = ligne(c, y, "la vraie (o latins)", GREEN, adresse="google.com")
    y = ligne(c, y, "la fausse : les deux « o » sont cyrilliques", RED, surligne=("g", "oo", "gle.com"))
    c.para((c.m, y), "À l'écran : impossible de voir la différence. Pour l'ordinateur, deux adresses différentes. Sa vraie forme :",
           c.mono(26), fill=TEXT, width=W - 2 * c.m)
    y += 110
    c.box(c.m, y, W - c.m, y + 80, fill=SURFACE, outline=LINE)
    c.text((c.m + 30, y + 40), "xn--ggle-55da.com", c.mono(32, 500), AMBRE, anchor="lm")
    c.protect(c.m, y, W - c.m, y + 80, pad=4)
    c.para((c.m, y + 110), "Certains navigateurs repèrent la ruse et affichent cette forme en « xn-- ». Pas toujours, et pas dans les messages.",
           c.mono(24), fill=MUTED, width=W - 2 * c.m)
    c.para((c.m, 1120), "Source : documentation de Chrome sur les noms de domaine internationaux.", c.mono(20), fill=FAINT)


def ajout(c):
    y = entete_ruse(c, 3, "Ajouter un mot rassurant, ou changer la fin.", "ruse_3") + 30
    y = c.para((c.m, y), "Le vrai nom est bien là… mais entouré d'autre chose. Et c'est cet ensemble qui fait l'adresse.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = ligne(c, y, "la vraie", GREEN, adresse="maboutique.com")
    for etiquette, piege in (("un tiret et un mot « promo »", ("maboutique", "-promo", ".com")),
                             ("un mot « officiel »", ("maboutique", "-officiel", ".com")),
                             ("une autre fin d'adresse", ("maboutique", ".shop", ""))):
        y = ligne(c, y, etiquette, RED, surligne=piege)
    c.para((c.m, y + 10), "« promo », « officiel », « livraison », « securite » : les mots qui rassurent sont les plus utilisés.",
           c.mono(25, 500), fill=AMBRE, width=W - 2 * c.m)


def pourquoi(c):
    c.tag((c.m, 170), "pourquoi_ca_marche")
    y = c.para((c.m, 226), "Pourquoi ça marche aussi bien ?", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=1, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "On ne lit pas une adresse, on la reconnaît d'un coup d'œil. Et le faux site arrive souvent par un lien, dans un message pressant (« dernière chance », « colis bloqué »).",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    encadre(c, y, "Et le cadenas ? Le faux site a le sien. Il protège la connexion… vers l'escroc.", couleur=RED, h=150)
    y += 190
    encadre(c, y, "Ce qui ne se trompe pas : un gestionnaire de mots de passe ne remplit rien sur une adresse qui n'est pas exactement la bonne.", h=190)
    c.para((c.m, y + 230), "Partage-le à ceux qui achètent en ligne.", c.mono(26), fill=MUTED, width=W - 2 * c.m)
    c.para((c.m, 1120), "Sources : documentation de Chrome (noms de domaine internationaux) ; douane.gouv.fr.", c.mono(20), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, ressemble, alphabet, ajout, pourquoi]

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
