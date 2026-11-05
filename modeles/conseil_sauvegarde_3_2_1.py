"""Conseil grand public : la règle 3-2-1 pour ne jamais perdre ses photos et ses documents.

    python modeles/conseil_sauvegarde_3_2_1.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-18-conseil-sauvegarde-3-2-1/.
Mise en page « schéma » : chaque slide dessine où sont les copies (le téléphone, un disque,
le cloud), sans logo ni marque. Règle tirée du guide « Data Backup Options » de la CISA :
3 copies (l'original et 2 sauvegardes), sur 2 supports différents, dont 1 hors de chez soi.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-18-conseil-sauvegarde-3-2-1"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "CONSEIL · TES DONNÉES", f"{i:02d}/{TOTAL:02d}")
    return c


def telephone(c, cx, cy, h, couleur=WHITE, barre=False):
    w = h * 0.52
    c.d.rounded_rectangle(c._p(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=int(h * 0.1 * c.s), outline=couleur, width=4 * c.s)
    c.d.rounded_rectangle(c._p(cx - w * 0.18, cy - h / 2 + 10, cx + w * 0.18, cy - h / 2 + 20), radius=4 * c.s, fill=couleur)
    # une photo sur l'écran
    c.d.rectangle(c._p(cx - w * 0.32, cy - h * 0.22, cx + w * 0.32, cy + h * 0.14), outline=couleur, width=2 * c.s)
    c.d.polygon(c._p(cx - w * 0.28, cy + h * 0.1, cx - w * 0.05, cy - h * 0.08, cx + w * 0.1, cy + h * 0.04, cx + w * 0.18, cy - h * 0.02, cx + w * 0.28, cy + h * 0.1), fill=couleur)
    if barre:
        c.d.line(c._p(cx - w * 0.7, cy + h * 0.55, cx + w * 0.7, cy - h * 0.55), fill=RED, width=6 * c.s)


def disque(c, cx, cy, l, couleur=WHITE):
    c.d.rounded_rectangle(c._p(cx - l / 2, cy - l * 0.32, cx + l / 2, cy + l * 0.32), radius=int(l * 0.08 * c.s), outline=couleur, width=4 * c.s)
    c.d.ellipse(c._p(cx + l * 0.3, cy + l * 0.12, cx + l * 0.38, cy + l * 0.2), fill=couleur)
    c.d.line(c._p(cx - l * 0.35, cy - l * 0.1, cx + l * 0.1, cy - l * 0.1), fill=couleur, width=3 * c.s)


def nuage(c, cx, cy, l, couleur=WHITE):
    r = l * 0.2
    for dx, dy, k in [(-0.22, 0.05, 1), (0, -0.1, 1.35), (0.22, 0.05, 1.05)]:
        c.d.ellipse(c._p(cx + dx * l - r * k, cy + dy * l - r * k, cx + dx * l + r * k, cy + dy * l + r * k), outline=couleur, width=4 * c.s)
    c.d.rectangle(c._p(cx - l * 0.3, cy + l * 0.02, cx + l * 0.3, cy + l * 0.25), fill=(0, 0, 0))
    c.d.line(c._p(cx - l * 0.4, cy + l * 0.25, cx + l * 0.4, cy + l * 0.25), fill=couleur, width=4 * c.s)


def maison(c, cx, cy, l, couleur=MUTED):
    c.d.line(c._p(cx - l / 2, cy, cx, cy - l * 0.4, cx + l / 2, cy), fill=couleur, width=3 * c.s)
    c.d.rectangle(c._p(cx - l * 0.38, cy, cx + l * 0.38, cy + l * 0.45), outline=couleur, width=3 * c.s)


def gros_chiffre(c, chiffre, mot, y=230):
    c.text((c.m, y), chiffre, c.display(220, 700), GREEN)
    c.glitch((c.m, y), chiffre, c.display(220, 700), fill=GREEN, offset=6)
    c.text((c.m + 190, y + 70), mot, c.display(64, 600), WHITE)


def accroche(c):
    c.tag((c.m, 170), "tes_données")
    y = c.para((c.m, 226), "Ton téléphone tombe dans l'eau. Tes photos sont où ?", c.display(68), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "Si la réponse est « dans le téléphone », elles sont perdues. La règle 3-2-1 évite ça.", c.mono(27),
           fill=MUTED, width=W - 2 * c.m)
    telephone(c, W / 2, 880, 330, WHITE, barre=True)
    for k in range(4):  # l'eau
        y = 1060 + k * 22
        c.d.arc(c._p(W / 2 - 300 + (k % 2) * 30, y - 20, W / 2 + 300, y + 20), start=200, end=340, fill=VIOLET_SOFT, width=3 * c.s)
    c.tear(640, 12, -24)
    c.tear(1180, 10, 22, color=GREEN, alpha=0.2)


def trois(c):
    gros_chiffre(c, "3", "copies")
    y = c.para((c.m, 520), "L'original, et deux sauvegardes. Une seule copie, c'est zéro sauvegarde.", c.mono(28), fill=TEXT,
               width=W - 2 * c.m) + 60
    for k, (nom, dessin) in enumerate([("l'original", telephone), ("sauvegarde 1", disque), ("sauvegarde 2", nuage)]):
        cx = c.m + 140 + k * 300
        dessin(c, cx, y + 120, 200, GREEN if k else WHITE)
        c.text((cx, y + 270), nom, c.mono(22, 500), WHITE if not k else GREEN, anchor="mm")
    c.tear(y + 360, 14, -24)


def deux(c):
    gros_chiffre(c, "2", "supports")
    y = c.para((c.m, 520), "Pas deux copies au même endroit : si le téléphone casse, les deux partent avec lui.", c.mono(28),
               fill=TEXT, width=W - 2 * c.m) + 50
    c.box(c.m, y, W / 2 - 20, y + 300, fill=SURFACE, outline=RED)
    telephone(c, c.m + 110, y + 150, 170, MUTED)
    c.text((c.m + 270, y + 120), "2 copies", c.display(30, 600), WHITE, anchor="mm")
    c.text((c.m + 270, y + 165), "dans le", c.mono(20), MUTED, anchor="mm")
    c.text((c.m + 270, y + 192), "téléphone", c.mono(20), MUTED, anchor="mm")
    c.cross(W / 2 - 70, y + 20, 26)
    c.box(W / 2 + 20, y, W - c.m, y + 300, fill=SURFACE, outline=GREEN)
    telephone(c, W / 2 + 110, y + 150, 170, WHITE)
    disque(c, W / 2 + 290, y + 150, 140, GREEN)
    c.check(W - c.m - 70, y + 20, 26)
    c.protect(c.m, y, W - c.m, y + 300, pad=4)
    c.para((c.m, y + 340), "Par exemple : le téléphone et un disque dur ou une clé USB.", c.mono(24, 500), fill=GREEN, width=W - 2 * c.m)


def un(c):
    gros_chiffre(c, "1", "ailleurs")
    y = c.para((c.m, 520), "Une copie hors de chez toi : un vol, un incendie, une inondation n'emportent pas tout.", c.mono(28),
               fill=TEXT, width=W - 2 * c.m) + 60
    maison(c, c.m + 170, y + 120, 240)
    telephone(c, c.m + 120, y + 200, 110, WHITE)
    disque(c, c.m + 225, y + 200, 90, WHITE)
    c.text((c.m + 170, y + 300), "chez toi", c.mono(22, 500), MUTED, anchor="mm")
    c.arrow(c.m + 340, y + 150, 160, fill=GREEN)
    nuage(c, W - c.m - 200, y + 140, 260, GREEN)
    c.text((W - c.m - 200, y + 300), "le cloud, ou chez un proche", c.mono(22, 500), GREEN, anchor="mm")
    c.tear(y + 380, 14, 24)


def ce_soir(c):
    c.tag((c.m, 170), "ce_soir")
    y = c.para((c.m, 226), "Deux gestes, ce soir.", c.display(66), fill=WHITE, leading=1.12, glitch=True, slice=0,
               width=W - 2 * c.m) + 40
    for k, (titre, texte) in enumerate([("Active la sauvegarde automatique", "Dans les réglages de ton téléphone : Google Photos ou Google One sur Android, iCloud sur iPhone. C'est ta copie « ailleurs »."),
                                        ("Fais une copie sur un disque", "Une fois par mois, branche une clé USB ou un disque dur et copie tes photos et tes documents.")]):
        c.box(c.m, y, W - c.m, y + 240, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 240, pad=4)
        c.text((c.m + 30, y + 28), f"0{k + 1}", c.display(52), VIOLET)
        c.text((c.m + 130, y + 34), titre, c.display(34, 500), WHITE)
        c.para((c.m + 130, y + 90), texte, c.mono(23), fill=TEXT, width=W - 2 * c.m - 160)
        y += 270
    c.box(c.m, y + 10, W - c.m, y + 170, fill=SURFACE, outline=GREEN)
    c.protect(c.m, y + 10, W - c.m, y + 170, pad=4)
    c.para((c.m + 40, y + 42), "Et de temps en temps, vérifie qu'une photo s'ouvre bien depuis ta sauvegarde.", c.display(32, 500),
           fill=WHITE, width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, y + 200), "Source : CISA, « Data Backup Options ».", c.mono(20), fill=FAINT)


SLIDES = [accroche, trois, deux, un, ce_soir]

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
