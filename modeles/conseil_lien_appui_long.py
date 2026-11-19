"""Conseil : vérifier un lien avant de cliquer (l'appui long qui montre la vraie adresse).

    python modeles/conseil_lien_appui_long.py

Sortie : 4 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-30-conseil-lien-appui-long/.
Mise en page « schéma » : le texte d'un lien d'un côté, la vraie adresse de l'autre, et le geste
dessiné sur un téléphone. Adresses et messages inventés (« exemple.bj »). Barre d'adresse et encadré repris de
conseil_faux_sites.py (le post du 23/11, dont celui-ci est le prolongement).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from conseil_site_telephone import case_a_cocher, telephone  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-30-conseil-lien-appui-long"
W, H = 1080, 1350
TOTAL = 4
AMBRE = (242, 184, 75)
PEAU = (196, 150, 118)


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


def encadre(c, y, texte, couleur=GREEN, h=150):
    c.box(c.m, y, W - c.m, y + h, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + h, pad=4)
    c.bar(c.m, y, y + h)
    c.para((c.m + 36, y + 30), texte, c.mono(28, 500), width=W - 2 * c.m - 72, fill=couleur)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "CONSEIL · SÉCURITÉ", f"{i:02d}/{TOTAL:02d}")
    return c


def message(c, x0, y, x1, texte, lien):
    """Une bulle de message reçu, avec un lien souligné."""
    h = 150
    c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=22 * c.s, fill=(24, 14, 44), outline=VIOLET, width=2 * c.s)
    c.text((x0 + 30, y + 40), texte, c.mono(27, 500), WHITE, anchor="lm")
    f = c.mono(27, 500)
    c.text((x0 + 30, y + 98), lien, f, VIOLET_SOFT, anchor="lm")
    largeur = c.d.textlength(lien, font=f) / c.s
    c.d.line(c._p(x0 + 30, y + 116, x0 + 30 + largeur, y + 116), fill=VIOLET_SOFT, width=2 * c.s)
    c.protect(x0, y, x1, y + h, pad=4)
    return y + h


def couverture(c):
    c.tag((c.m, 170), "avant_de_cliquer")
    y = c.para((c.m, 226), "Un lien peut afficher un nom… et t'emmener ailleurs.", c.display(66),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 60
    c.text((c.m, y), "ce que tu vois", c.mono(24, 500), MUTED)
    message(c, c.m, y + 40, W - c.m, "Ton colis t'attend :", "livraison.exemple.bj")
    y += 230
    c.arrow(W / 2, y, 70, down=True, fill=RED)
    y += 100
    c.text((c.m, y), "où il mène vraiment", c.mono(24, 500), RED)
    barre(c, c.m, y + 40, W - c.m, None, couleur=RED, cadenas=False, surligne=("", "livraison-exemple.top", "/payer"))
    c.para((c.m, y + 160), "Le geste pour le voir avant de cliquer : glisse.", c.mono(27), fill=TEXT, width=W - 2 * c.m)
    c.para((c.m, 1120), "Adresses inventées pour l'exemple.", c.mono(20), fill=FAINT)


def piege(c):
    c.tag((c.m, 170), "le_piege")
    y = c.para((c.m, 226), "Le texte d'un lien, c'est juste du texte.", c.display(62),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "N'importe qui peut écrire un nom rassurant et cacher une tout autre adresse derrière. C'est la base des faux messages de livraison, de banque ou de « cadeau ».",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    # le schéma : deux boîtes reliées
    bw = (W - 2 * c.m - 80) / 2
    for k, (titre, valeur, couleur) in enumerate((("ce qui est écrit", "livraison.exemple.bj", GREEN),
                                                  ("l'adresse cachée", "livraison-exemple.top", RED))):
        x = c.m + k * (bw + 80)
        c.box(x, y, x + bw, y + 200, fill=SURFACE, outline=couleur)
        c.text((x + 24, y + 30), titre, c.mono(22, 500), MUTED)
        c.para((x + 24, y + 90), valeur, c.mono(26, 500), fill=couleur, width=bw - 48)
        c.protect(x, y, x + bw, y + 200, pad=4)
    cx, cy = W / 2, y + 100  # le signe « différent », dessiné (la police n'a pas ce glyphe)
    c.d.line(c._p(cx - 22, cy - 10, cx + 22, cy - 10), fill=WHITE, width=5 * c.s)
    c.d.line(c._p(cx - 22, cy + 10, cx + 22, cy + 10), fill=WHITE, width=5 * c.s)
    c.d.line(c._p(cx + 12, cy - 28, cx - 12, cy + 28), fill=WHITE, width=5 * c.s)
    y += 260
    encadre(c, y, "Avant de cliquer, il faut donc voir la vraie adresse. Et il y a un geste pour ça.", h=150)


def geste(c):
    c.tag((c.m, 170), "le_geste")
    y = c.para((c.m, 226), "Garde le doigt appuyé sur le lien. Sans ouvrir.", c.display(62),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 40
    # le téléphone, à gauche
    px0, px1 = c.m, c.m + 380
    ex0, ey0, ex1, ey1 = telephone(c, px0, y, px1, y + 640)
    c.d.rounded_rectangle(c._p(ex0 + 16, ey0 + 60, ex1 - 16, ey0 + 170), radius=16 * c.s, fill=(24, 14, 44))
    c.text((ex0 + 32, ey0 + 92), "Ton colis t'attend :", c.mono(17, 500), WHITE, anchor="lm")
    c.text((ex0 + 32, ey0 + 134), "livraison.exemple.bj", c.mono(17, 500), VIOLET_SOFT, anchor="lm")
    # l'aperçu qui s'ouvre, avec la vraie adresse
    c.d.rounded_rectangle(c._p(ex0 + 10, ey0 + 200, ex1 - 10, ey0 + 330), radius=14 * c.s, fill=(30, 10, 16), outline=RED, width=2 * c.s)
    c.text((ex0 + 26, ey0 + 236), "livraison-exemple.top", c.mono(17, 500), RED, anchor="lm")
    c.text((ex0 + 26, ey0 + 272), "/payer", c.mono(17, 500), RED, anchor="lm")
    c.text((ex0 + 26, ey0 + 308), "Ouvrir · Copier", c.mono(15), MUTED, anchor="lm")
    # le doigt
    fx, fy = ex0 + 230, ey0 + 160
    c.d.ellipse(c._p(fx - 30, fy - 10, fx + 30, fy + 70), fill=PEAU, outline=(120, 84, 60), width=2 * c.s)
    # les explications, à droite
    x = px1 + 50
    yy = y + 10
    for k, (titre, texte) in enumerate((("Sur téléphone", "Appui long sur le lien : l'adresse complète (ou un aperçu) s'affiche. Tu relâches sans ouvrir."),
                                        ("Sur ordinateur", "Passe la souris sur le lien, sans cliquer : l'adresse apparaît en bas de la fenêtre."))):
        c.text((x, yy), titre, c.mono(26, 500), GREEN)
        yy = c.para((x, yy + 44), texte, c.mono(24), fill=TEXT, width=W - c.m - x, leading=1.35) + 50
    c.para((c.m, 1120), "Dans les navigateurs et les applis de mail. Écran redessiné, adresses inventées.", c.mono(20), fill=FAINT)


def regarder(c):
    c.tag((c.m, 170), "ce_que_tu_regardes")
    y = c.para((c.m, 226), "Ce que tu regardes dans l'adresse.", c.display(62),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m) + 40
    for k, (titre, texte, couleur) in enumerate((
            ("Le nom juste avant le premier « / »", "C'est lui qui compte. « exemple.bj.livraison.top/… » mène chez « livraison.top », pas chez « exemple.bj ».", GREEN),
            ("Un lien raccourci ?", "Les liens courts (du type bit.ly) cachent tout. Prudence s'il vient d'un inconnu.", AMBRE),
            ("Dans le doute", "Ne clique pas : tape toi-même l'adresse du site que tu connais, ou ouvre son appli.", GREEN))):
        case_a_cocher(c, c.m, y + 4, taille=46, cochee=True, couleur=couleur)
        c.text((c.m + 70, y + 26), titre, c.mono(28, 500), WHITE, anchor="lm")
        y = c.para((c.m + 70, y + 64), texte, c.mono(25), fill=TEXT, width=W - 2 * c.m - 70, leading=1.35) + 46
    c.para((c.m, y + 10), "Enregistre ce post et montre le geste à tes proches.", c.mono(26), fill=MUTED, width=W - 2 * c.m)


SLIDES = [couverture, piege, geste, regarder]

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
