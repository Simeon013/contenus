"""Conseil grand public : 3 tests pour voir si ton site s'affiche bien sur téléphone.

    python modeles/conseil_site_telephone.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-09-conseil-site-telephone/.
Mise en page « liste à cocher » : chaque test est une case, avec un téléphone dessiné qui
montre le problème tel qu'on le voit (pas de capture d'un vrai site).
Faits : 44 px, la taille minimale d'une cible tactile recommandée par le W3C (WCAG 2.5.5)
et Apple (44 points) ; PageSpeed Insights (pagespeed.web.dev) est l'outil gratuit de Google.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-09-conseil-site-telephone"
W, H = 1080, 1350
TOTAL = 5
ECRAN = (8, 28, 20)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "CONSEIL · TON SITE", f"{i:02d}/{TOTAL:02d}")
    return c


def case_a_cocher(c, x, y, taille=46, cochee=False, couleur=GREEN):
    c.d.rounded_rectangle(c._p(x, y, x + taille, y + taille), radius=8 * c.s, outline=couleur, width=3 * c.s,
                          fill=(10, 52, 36) if cochee else None)
    if cochee:
        c.check(x + taille * 0.2, y + taille * 0.25, taille * 0.6, fill=couleur)


def telephone(c, x0, y0, x1, y1):
    """Cadre de téléphone ; renvoie la zone d'écran (x0, y0, x1, y1)."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=40 * c.s, fill=SURFACE, outline=MUTED, width=3 * c.s)
    mx = (x0 + x1) / 2
    c.d.rounded_rectangle(c._p(mx - 44, y0 + 16, mx + 44, y0 + 32), radius=8 * c.s, fill=(0, 0, 0))
    c.protect(x0, y0, x1, y1, pad=8)
    ex0, ey0, ex1, ey1 = x0 + 18, y0 + 48, x1 - 18, y1 - 30
    c.d.rectangle(c._p(ex0, ey0, ex1, ey1), fill=ECRAN)
    return ex0, ey0, ex1, ey1


def lignes_texte(c, x, y, largeur, n, couleur=FAINT, pas=26):
    for k in range(n):
        lw = largeur * (0.92 if k % 3 else 0.7)
        c.d.rounded_rectangle(c._p(x, y + k * pas, x + lw, y + k * pas + 10), radius=5 * c.s, fill=couleur)


def entete_test(c, numero, titre, consigne):
    c.tag((c.m, 170), f"test_{numero}")
    y = c.para((c.m, 226), titre, c.display(64), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    return c.para((c.m, y + 24), consigne, c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40


def verdict(c, y, mauvais, bon):
    """Deux lignes : ce qui doit t'alerter (croix), ce qui est bon (coche)."""
    f = c.mono(25, 500)
    for k, (texte, ok) in enumerate([(mauvais, False), (bon, True)]):
        yy = y + k * 96
        (c.check if ok else c.cross)(c.m + 6, yy + 6, 24)
        c.para((c.m + 60, yy), texte, f, fill=GREEN if ok else TEXT, width=W - 2 * c.m - 60)
    return y + 192


def accroche(c):
    c.tag((c.m, 170), "ton_site")
    y = c.para((c.m, 226), "Ton site s'affiche-t-il bien sur téléphone ?", c.display(70), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "3 tests à faire toi-même. 2 minutes. Pas besoin d'être développeur.", c.mono(28),
           fill=MUTED, width=W - 2 * c.m)
    y0 = 560
    c.box(c.m, y0, W - c.m, y0 + 400, fill=SURFACE, outline=LINE)
    c.protect(c.m, y0, W - c.m, y0 + 400, pad=4)
    for k, texte in enumerate(["Le texte ne déborde pas", "Les boutons se touchent au pouce", "La page ne rame pas"]):
        yy = y0 + 56 + k * 116
        case_a_cocher(c, c.m + 48, yy)
        c.text((c.m + 130, yy + 23), texte, c.display(38, 500), WHITE, anchor="lm")
    c.tear(1040, 12, -24)
    c.tear(1150, 10, 22, color=GREEN, alpha=0.2)


def deborde(c):
    y = entete_test(c, 1, "Le texte qui déborde.", "Ouvre ton site sur ton téléphone et fais glisser ton doigt vers la gauche, sur chaque page.")
    # deux téléphones : la page plus large que l'écran, puis la page qui tient
    for k, (x0, ok) in enumerate([(c.m + 40, False), (W / 2 + 60, True)]):
        ex0, ey0, ex1, ey1 = telephone(c, x0, y, x0 + 330, y + 470)
        if ok:
            c.d.rectangle(c._p(ex0 + 20, ey0 + 24, ex1 - 20, ey0 + 110), fill=(14, 52, 38))
            lignes_texte(c, ex0 + 20, ey0 + 140, ex1 - ex0 - 40, 9)
        else:
            # la page est plus large que l'écran : la suite dépasse, hors de l'écran (en pointillés)
            c.box(ex1 + 6, ey0 + 24, ex1 + 150, ey0 + 300, outline=RED, dashed=True)
            c.d.rectangle(c._p(ex0 + 20, ey0 + 24, ex1, ey0 + 110), fill=(60, 26, 30))
            c.text((ex0 + 36, ey0 + 67), "Bienvenue chez nou", c.mono(24, 500), WHITE, anchor="lm")
            c.text((ex1 + 18, ey0 + 67), "s !", c.mono(24, 500), FAINT, anchor="lm")
            lignes_texte(c, ex0 + 20, ey0 + 140, ex1 - ex0 - 20, 7, couleur=(110, 70, 70))
            c.d.line(c._p(ex0 + 70, ey1 - 50, ex1 - 70, ey1 - 50), fill=RED, width=4 * c.s)
            c.d.line(c._p(ex0 + 70, ey1 - 50, ex0 + 84, ey1 - 62), fill=RED, width=4 * c.s)
            c.d.line(c._p(ex0 + 70, ey1 - 50, ex0 + 84, ey1 - 38), fill=RED, width=4 * c.s)
        c.text((x0 + 165, y + 500), "la page glisse de côté" if not ok else "tout tient dans l'écran", c.mono(21, 500),
               RED if not ok else GREEN, anchor="mm")
    verdict(c, y + 560, "La page bouge de côté, ou un mot est coupé au bord.", "Tout tient dans l'écran, sans zoomer.")


def boutons(c):
    y = entete_test(c, 2, "Les boutons trop petits.", "Touche chaque bouton et chaque lien avec ton pouce, sans zoomer. Comme un client pressé.")
    x0 = c.m + 40
    ex0, ey0, ex1, ey1 = telephone(c, x0, y, x0 + 360, y + 470)
    # deux petits liens collés, le pouce couvre les deux
    c.text((ex0 + 24, ey0 + 40), "Menu", c.mono(22, 500), TEXT)
    lignes_texte(c, ex0 + 24, ey0 + 90, ex1 - ex0 - 48, 4)
    for k, mot in enumerate(["Appeler", "WhatsApp"]):
        bx = ex0 + 40 + k * 120
        c.d.rectangle(c._p(bx, ey0 + 230, bx + 104, ey0 + 256), outline=VIOLET_SOFT, width=2 * c.s)
        c.text((bx + 52, ey0 + 243), mot, c.mono(16, 500), VIOLET_SOFT, anchor="mm")
    px, py, r = ex0 + 152, ey0 + 248, 50
    c.d.ellipse(c._p(px - r, py - r * 1.2, px + r, py + r * 1.2), fill=(150, 112, 88), outline=(196, 150, 120), width=2 * c.s)
    c.text((x0 + 180, y + 500), "le pouce touche les deux", c.mono(21, 500), RED, anchor="mm")
    # à droite : la bonne taille
    x1 = W / 2 + 70
    c.d.rounded_rectangle(c._p(x1, y + 120, W - c.m - 20, y + 210), radius=16 * c.s, fill=(10, 52, 36), outline=GREEN, width=3 * c.s)
    c.text(((x1 + W - c.m - 20) / 2, y + 165), "Appeler", c.display(34, 500), WHITE, anchor="mm")
    c.d.rounded_rectangle(c._p(x1, y + 236, W - c.m - 20, y + 326), radius=16 * c.s, fill=(10, 52, 36), outline=GREEN, width=3 * c.s)
    c.text(((x1 + W - c.m - 20) / 2, y + 281), "WhatsApp", c.display(34, 500), WHITE, anchor="mm")
    c.para((x1, y + 356), "Au moins 44 px de haut, et de l'espace entre eux : la taille d'un bout de doigt.", c.mono(21),
           fill=GREEN, width=W - c.m - 20 - x1)
    verdict(c, y + 560, "Tu touches le mauvais bouton, ou tu dois zoomer.", "Chaque bouton se touche du premier coup.")


def rame(c):
    y = entete_test(c, 3, "La page qui rame.", "Coupe le Wi-Fi, passe en données mobiles, loin de la box. Ouvre ton site et compte.")
    # un chronomètre et une page qui charge encore
    cx, cy, r = c.m + 190, y + 190, 150
    c.d.ellipse(c._p(cx - r, cy - r, cx + r, cy + r), outline=MUTED, width=4 * c.s)
    c.d.rectangle(c._p(cx - 22, cy - r - 30, cx + 22, cy - r - 8), fill=MUTED)
    c.d.pieslice(c._p(cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), start=-90, end=-90 + 360 * 0.7, fill=(60, 26, 30))
    c.text((cx, cy), "1, 2, 3…", c.display(40, 600), WHITE, anchor="mm")
    x0 = W / 2 + 40
    ex0, ey0, ex1, ey1 = telephone(c, x0, y - 10, x0 + 330, y + 400)
    for k in range(4):
        c.d.rectangle(c._p(ex0 + 20, ey0 + 30 + k * 80, ex1 - 20, ey0 + 90 + k * 80), fill=(16, 40, 30))
    c.d.arc(c._p((ex0 + ex1) / 2 - 30, ey1 - 90, (ex0 + ex1) / 2 + 30, ey1 - 30), start=0, end=270, fill=GREEN, width=5 * c.s)
    yy = y + 450
    c.box(c.m, yy, W - c.m, yy + 170, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, yy, W - c.m, yy + 170, pad=4)
    c.para((c.m + 36, yy + 28), "Le test du pro, gratuit : tape l'adresse de ton site sur pagespeed.web.dev et regarde la note « Mobile ».",
           c.mono(25, 500), fill=WHITE, width=W - 2 * c.m - 72)
    verdict(c, yy + 210, "Tu as le temps de compter au-delà de 3 sur une page blanche.", "La page s'affiche avant que tu t'impatientes.")


def bilan(c):
    c.tag((c.m, 170), "ton_bilan")
    y = c.para((c.m, 226), "Un test a raté ? Ça se corrige.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m) + 40
    for k, (texte, cause) in enumerate([("Le texte déborde", "une image ou un bloc trop large pour l'écran"),
                                        ("Les boutons sont trop petits", "des liens pensés pour une souris, pas un pouce"),
                                        ("La page rame", "souvent des images trop lourdes")]):
        c.box(c.m, y, W - c.m, y + 150, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 150, pad=4)
        c.cross(c.m + 40, y + 38, 26)
        c.text((c.m + 100, y + 30), texte, c.display(34, 500), WHITE)
        c.para((c.m + 100, y + 86), cause, c.mono(22), fill=MUTED, width=W - 2 * c.m - 130)
        y += 172
    c.box(c.m, y + 20, W - c.m, y + 200, fill=SURFACE, outline=GREEN)
    c.protect(c.m, y + 20, W - c.m, y + 200, pad=4)
    c.para((c.m + 40, y + 52), "Fais les 3 tests, puis dis-moi en commentaire combien de tests tu as réussis sur 3.",
           c.display(34, 500), fill=WHITE, width=W - 2 * c.m - 80, leading=1.25)


SLIDES = [accroche, deborde, boutons, rame, bilan]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="enregistre ce post" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
