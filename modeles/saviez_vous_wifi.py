"""« Le saviez-vous » : une technique clé du Wi-Fi rapide vient de radioastronomes australiens (CSIRO).

    python modeles/saviez_vous_wifi.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-11-saviez-vous-wifi/.
Mise en page « archive » : des fiches de dossier (onglet, tampon, texte à la machine), et des schémas redessinés
dans la DA (aucune photo : la seule photo libre trouvée date de 2013 et sa licence impose le partage à l'identique).
Faits vérifiés : CSIRO, « Our top 10 inventions » (l'équipe de la division Radiophysique s'appuyait sur ses
connaissances des ondes radio venues de la radioastronomie ; transmettre beaucoup de données vite et de façon
fiable en intérieur, grâce à la transformée de Fourier rapide) ; brevet US 5 487 069 « Wireless LAN », publié le
23 janvier 1996 (Espacenet) ; équipe : John O'Sullivan, Graham Daniels, Terence Percival, Diethelm Ostry, John Deane ;
le problème des échos (trajets multiples) ; plus de 400 millions de dollars de redevances (chiffre arrondi vers le
bas : les sources donnent « plus de 430 millions » sans préciser la devise) ; d'autres pays revendiquent aussi des
briques du Wi-Fi, d'où « une technique clé », jamais « l'inventeur du Wi-Fi ».
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, LINE, MUTED, RED, ROOT, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-11-saviez-vous-wifi"
W, H = 1080, 1350
TOTAL = 5
PAPIER = (14, 26, 24)
OR = (255, 206, 92)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 08", f"{i:02d}/{TOTAL:02d}")
    return c


def fiche(c, y0, y1, onglet, tampon=None):
    """Une fiche d'archive : un onglet en haut à gauche, un cadre, et un tampon en biais."""
    x0, x1 = c.m, W - c.m
    c.d.rounded_rectangle(c._p(x0, y0 - 40, x0 + 300, y0 + 10), radius=10 * c.s, fill=PAPIER, outline=LINE, width=2 * c.s)
    c.text((x0 + 22, y0 - 28), onglet, c.mono(20, 500), MUTED)
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=14 * c.s, fill=PAPIER, outline=LINE, width=2 * c.s)
    if tampon:
        tx, ty = x1 - 200, y0 + 40
        c.d.rounded_rectangle(c._p(tx, ty, tx + 170, ty + 54), radius=6 * c.s, outline=RED, width=3 * c.s)
        c.text((tx + 85, ty + 27), tampon, c.mono(22, 500), RED, anchor="mm")
    return x0, x1


def antenne(c, cx, cy, r):
    """Un radiotélescope : une parabole tournée vers le ciel sur son pied."""
    # la coupe, ouverte vers le haut, et le récepteur au-dessus, tenu par trois bras
    c.d.chord(c._p(cx - r, cy - r * 0.95, cx + r, cy + r * 0.25), 0, 180, outline=GREEN, width=5 * c.s)
    c.d.line(c._p(cx - r * 0.7, cy - r * 0.2, cx, cy - r * 0.95, cx + r * 0.7, cy - r * 0.2), fill=GREEN, width=3 * c.s)
    c.d.line(c._p(cx, cy + r * 0.25, cx, cy - r * 0.95), fill=GREEN, width=3 * c.s)
    c.d.ellipse(c._p(cx - 10, cy - r * 0.95 - 10, cx + 10, cy - r * 0.95 + 10), fill=GREEN)
    c.d.line(c._p(cx, cy + r * 0.1, cx - r * 0.35, cy + r * 0.9), fill=MUTED, width=5 * c.s)
    c.d.line(c._p(cx, cy + r * 0.1, cx + r * 0.35, cy + r * 0.9), fill=MUTED, width=5 * c.s)
    c.d.line(c._p(cx - r * 0.7, cy + r * 0.9, cx + r * 0.7, cy + r * 0.9), fill=MUTED, width=4 * c.s)


def ondes_wifi(c, cx, cy, r, couleur=VIOLET_SOFT):
    c.d.ellipse(c._p(cx - 9, cy - 9, cx + 9, cy + 9), fill=couleur)
    for k in (1, 2, 3):
        rr = r * k / 3
        c.d.arc(c._p(cx - rr, cy - rr, cx + rr, cy + rr), 225, 315, fill=couleur, width=7 * c.s)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    c.para((c.m, 226), "Ton Wi-Fi doit beaucoup à des astronomes.", c.display(66), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    y0, y1 = 560, 1060
    fiche(c, y0, y1, "DOSSIER · CSIRO", "AUSTRALIE")
    antenne(c, 330, 830, 170)
    for k in range(5):                                  # des ondes qui descendent du ciel
        x = 250 + k * 40
        c.d.line(c._p(x, 610, x + 30, 655), fill=FAINT_VERT, width=3 * c.s)
    c.text((560, 760), "radioastronomie", c.mono(24, 500), GREEN)
    c.d.line(c._p(560, 810, 760, 810), fill=MUTED, width=2 * c.s)
    c.d.polygon([(770 * c.s, 800 * c.s), (770 * c.s, 820 * c.s), (788 * c.s, 810 * c.s)], fill=MUTED)
    ondes_wifi(c, 880, 900, 110)
    c.text((560, 880), "Wi-Fi", c.mono(24, 500), VIOLET_SOFT)
    c.para((c.m, 1110), "Une histoire d'ondes venues du ciel, d'échos et de maths.", c.mono(28), fill=MUTED, width=W - 2 * c.m)


FAINT_VERT = (40, 110, 80)


def chercheurs(c):
    c.tag((c.m, 170), "les_chercheurs")
    y = c.para((c.m, 226), "Des chercheurs habitués aux signaux très faibles.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    y0 = y + 80
    x0, x1 = fiche(c, y0, y0 + 430, "FICHE · ÉQUIPE")
    lignes = [("Où", "CSIRO, l'organisme de recherche public australien, division Radiophysique."),
              ("Qui", "John O'Sullivan, Graham Daniels, Terence Percival, Diethelm Ostry et John Deane."),
              ("Leur métier", "La radioastronomie : capter des ondes radio venues de très loin, noyées dans le bruit, et les démêler.")]
    yy = y0 + 40
    for titre, texte in lignes:
        c.text((x0 + 36, yy), titre.upper(), c.mono(20, 500), GREEN)
        yy = c.para((x0 + 36, yy + 36), texte, c.mono(26), fill=TEXT, width=x1 - x0 - 72, leading=1.35) + 34


def maison(c, x0, y0, x1, y1):
    c.d.rectangle(c._p(x0, y0, x1, y1), outline=MUTED, width=4 * c.s)
    c.d.line(c._p((x0 + x1) / 2, y0, (x0 + x1) / 2, y0 + (y1 - y0) * 0.55), fill=MUTED, width=4 * c.s)


def probleme(c):
    c.tag((c.m, 170), "le_probleme")
    y = c.para((c.m, 226), "Dans une maison, les ondes rebondissent partout.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    x0, y0, x1, y1 = c.m + 40, y + 90, W - c.m - 40, y + 610
    maison(c, x0, y0, x1, y1)
    bx, by = x0 + 110, y1 - 120                        # la box
    rx, ry = x1 - 140, y0 + 130                        # le téléphone
    c.d.rounded_rectangle(c._p(bx - 50, by - 22, bx + 50, by + 22), radius=8 * c.s, fill=VIOLET)
    c.d.rounded_rectangle(c._p(rx - 26, ry - 46, rx + 26, ry + 46), radius=10 * c.s, outline=WHITE, width=4 * c.s)
    c.d.line(c._p(bx, by, rx, ry), fill=GREEN, width=5 * c.s)                       # le trajet direct
    for (px, py) in ((x0 + 340, y0), ((x0 + x1) / 2, y1), (x1, y1 - 200)):          # les rebonds : des échos en retard
        c.d.line(c._p(bx, by, px, py, rx, ry), fill=RED, width=3 * c.s, joint="curve")
    c.text((bx, by + 50), "la box", c.mono(22), MUTED, anchor="ma")
    c.text((rx - 50, ry - 20), "ton téléphone", c.mono(22), MUTED, anchor="rm")
    yy = y1 + 50
    c.d.line(c._p(c.m, yy + 14, c.m + 50, yy + 14), fill=GREEN, width=5 * c.s)
    c.text((c.m + 66, yy), "le signal direct", c.mono(24), TEXT)
    c.d.line(c._p(c.m, yy + 64, c.m + 50, yy + 64), fill=RED, width=3 * c.s)
    c.text((c.m + 66, yy + 50), "ses échos, qui arrivent en retard et brouillent tout", c.mono(24), TEXT)


def solution(c):
    c.tag((c.m, 170), "la_solution")
    y = c.para((c.m, 226), "Les mêmes maths que pour écouter le ciel.", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "Pour démêler les signaux du ciel, ils utilisaient une méthode de calcul, la transformée de Fourier rapide. Ils l'ont appliquée au signal radio d'une maison : découper l'envoi en petits morceaux qui résistent aux échos.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y0 = y + 80
    x0, x1 = fiche(c, y0, y0 + 300, "BREVET · US 5 487 069", "1996")
    c.text((x0 + 36, y0 + 50), "« Wireless LAN »", c.display(40, 600), WHITE)
    c.para((x0 + 36, y0 + 120), "Le réseau local sans fil. Brevet publié aux États-Unis le 23 janvier 1996.", c.mono(25), fill=MUTED, width=x1 - x0 - 72, leading=1.35)
    yb = y0 + 360                                       # des petites barres : le signal découpé
    for k in range(16):
        h = 30 + 50 * abs(math.sin(k * 0.9))
        c.d.rounded_rectangle(c._p(c.m + k * 58, yb + 100 - h, c.m + k * 58 + 38, yb + 100), radius=6 * c.s, fill=GREEN if k % 3 else VIOLET_SOFT)


def fin(c):
    c.tag((c.m, 170), "la_suite")
    y = c.para((c.m, 226), "Plus de 400 millions de dollars.", c.display(66), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "C'est ce que le CSIRO a récupéré en redevances et en procès auprès des fabricants qui utilisaient sa technique.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y = c.para((c.m, y + 40), "Le Wi-Fi n'a pas un seul inventeur : d'autres pays revendiquent aussi des morceaux de l'invention. Mais la prochaine fois que ta vidéo charge vite dans le salon, pense aux radioastronomes.",
               c.mono(27), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    ondes_wifi(c, W / 2, y + 230, 120, GREEN)
    c.para((c.m, 1120), "Sources : CSIRO ; brevet US 5 487 069 (Espacenet). Schémas redessinés.", c.mono(21), fill=MUTED, width=W - 2 * c.m)


SLIDES = [accroche, chercheurs, probleme, solution, fin]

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
