"""Briques communes des carrousels « explication » (5 slides 1080 × 1350) : en-tête, titre glitché,
paragraphes, encadré, ligne de source, rendu des PNG et du PDF.

Créé le 22/12/2026 pour prendre de l'avance (Siméon : « prends-moi une certaine marge ») : les modèles
saviez_vous_ussd, saviez_vous_an_2000, conseil_autorisations_applis, saviez_vous_telephone_chaud et
saviez_vous_azerty s'en servent et ne gardent que leurs dessins.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402,F401

W, H = 1080, 1350
AMBRE = (242, 184, 75)
BLEU = (88, 166, 255)


def nb(s):
    """Espaces insécables avant la ponctuation haute et dans les guillemets français."""
    for a, b in ((" :", "\u00a0:"), (" ?", "\u00a0?"), (" !", "\u00a0!"), (" ;", "\u00a0;"),
                 ("« ", "«\u00a0"), (" »", "\u00a0»"), (" %", "\u00a0%")):
        s = s.replace(a, b)
    return s


def titre(c, balise, texte, taille=62, y=170):
    c.tag((c.m, y), balise)
    return c.para((c.m, y + 56), nb(texte), c.display(taille), fill=WHITE, leading=1.12, glitch=True, slice=0,
                  width=W - 2 * c.m)


def texte(c, y, s, couleur=TEXT, taille=27, poids=400, x=None, largeur=None):
    x = c.m if x is None else x
    return c.para((x, y), nb(s), c.mono(taille, poids), fill=couleur, width=largeur or (W - c.m - x))


def encadre(c, y, s, couleur=GREEN, h=None, taille=26):
    lignes = c.wrap(nb(s), c.mono(taille, 500), W - 2 * c.m - 72)
    h = h or int(len(lignes) * taille * 1.45 + 60)
    c.box(c.m, y, W - c.m, y + h, fill=SURFACE)
    c.bar(c.m, y, y + h, color=couleur)
    c.para((c.m + 36, y + 30), nb(s), c.mono(taille, 500), fill=couleur, width=W - 2 * c.m - 72)
    c.protect(c.m, y, W - c.m, y + h, pad=4)
    return y + h


def source(c, s, y=1170):
    c.para((c.m, y), s, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def rendre(out, etiquette, slides):
    """`slides` : liste de fonctions dessinant sur un Canvas ; écrit 01-nom.png… et carrousel.pdf."""
    out.mkdir(parents=True, exist_ok=True)
    total, pages = len(slides), []
    for i, dessiner in enumerate(slides, 1):
        c = Canvas(W, H)
        c.header(70, etiquette, f"{i:02d}/{total:02d}")
        dessiner(c)
        c.footer(H - 70, right="" if i == total else "glisse", arrow=i < total)
        pages.append(c.save(out / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(out / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {out.relative_to(ROOT)}")


def planche(out, chemin):
    """Une planche des slides (contrôle visuel), hors du dépôt."""
    from PIL import Image
    fs = sorted(out.glob("0*.png"))
    ims = [Image.open(f).resize((540, 675)) for f in fs]
    m = Image.new("RGB", (540 * 3, 675 * ((len(ims) + 2) // 3)))
    for i, im in enumerate(ims):
        m.paste(im, ((i % 3) * 540, (i // 3) * 675))
    m.save(chemin)
