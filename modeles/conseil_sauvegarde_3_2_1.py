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


def nuage(c, cx, cy, l, couleur=WHITE, fond=(0, 0, 0)):
    """L'icône du cloud : trois bosses sur une base plate, dessinée en contour plein."""
    def forme(e, col):
        r1, r2, r3 = l * 0.2 - e, l * 0.28 - e, l * 0.17 - e
        c.d.ellipse(c._p(cx - l * 0.24 - r1, cy - r1, cx - l * 0.24 + r1, cy + r1), fill=col)
        c.d.ellipse(c._p(cx - r2, cy - l * 0.12 - r2, cx + r2, cy - l * 0.12 + r2), fill=col)
        c.d.ellipse(c._p(cx + l * 0.26 - r3, cy + l * 0.03 - r3, cx + l * 0.26 + r3, cy + l * 0.03 + r3), fill=col)
        c.d.rounded_rectangle(c._p(cx - l * 0.42 + e, cy, cx + l * 0.42 - e, cy + l * 0.2 - e), radius=int((l * 0.1) * c.s), fill=col)
    forme(0, couleur)
    forme(4, fond)


def maison(c, cx, cy, l, couleur=MUTED):
    """Une petite maison : toit, murs, porte."""
    c.d.polygon(c._p(cx - l * 0.55, cy, cx, cy - l * 0.45, cx + l * 0.55, cy), outline=couleur, width=3 * c.s)
    c.d.rectangle(c._p(cx - l * 0.42, cy, cx + l * 0.42, cy + l * 0.5), outline=couleur, width=3 * c.s)
    c.d.rectangle(c._p(cx - l * 0.09, cy + l * 0.22, cx + l * 0.09, cy + l * 0.5), fill=couleur)


def gros_chiffre(c, chiffre, mot, y=230):
    c.text((c.m, y), chiffre, c.display(220, 700), GREEN)
    c.glitch((c.m, y), chiffre, c.display(220, 700), fill=GREEN, offset=6)
    c.text((c.m + 190, y + 70), mot, c.display(64, 600), WHITE)


def accroche(c):
    c.tag((c.m, 170), "tes_données")
    y = c.para((c.m, 226), "Ton téléphone te lâche demain. Tes photos sont où\u00a0?", c.display(64), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "Si tout est dans le téléphone, tout part avec lui. La règle 3-2-1 évite ça.", c.mono(27),
           fill=MUTED, width=W - 2 * c.m)
    cx, cy, h = W / 2, 860, 330
    telephone(c, cx, cy, h, WHITE)
    for a, b in [((-0.05, -0.2), (0.12, 0.02)), ((0.12, 0.02), (0.04, 0.2)), ((0.12, 0.02), (0.3, 0.1))]:  # l'écran fissuré
        c.d.line(c._p(cx + a[0] * h, cy + a[1] * h, cx + b[0] * h, cy + b[1] * h), fill=RED, width=3 * c.s)
    x = c.m
    for mot in ["perdu", "volé", "tombé dans l'eau", "écran noir"]:
        x = c.chip(x, 1070, mot, color=RED, size=22) + 14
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
               fill=TEXT, width=W - 2 * c.m) + 50
    # deux cadres : chez toi (le téléphone et le disque), ailleurs (en ligne, ou chez un proche)
    largeur = (W - 2 * c.m - 80) / 2
    gx, dx = c.m, c.m + largeur + 80
    for x, titre, couleur in [(gx, "CHEZ TOI", MUTED), (dx, "AILLEURS", GREEN)]:
        c.box(x, y, x + largeur, y + 300, fill=SURFACE, outline=couleur)
        c.text((x + 24, y + 22), titre, c.mono(20, 500), couleur)
    c.protect(c.m, y, W - c.m, y + 300, pad=4)
    telephone(c, gx + largeur * 0.3, y + 160, 150, WHITE)
    disque(c, gx + largeur * 0.72, y + 165, 120, WHITE)
    c.arrow(gx + largeur + 12, y + 150, 56, fill=GREEN)
    nuage(c, dx + largeur * 0.3, y + 150, 150, GREEN, SURFACE)
    c.text((dx + largeur * 0.3, y + 250), "en ligne", c.mono(20, 500), GREEN, anchor="mm")
    maison(c, dx + largeur * 0.74, y + 140, 90, GREEN)
    c.text((dx + largeur * 0.74, y + 250), "chez un proche", c.mono(20, 500), GREEN, anchor="mm")
    c.para((c.m, y + 340), "L'un ou l'autre suffit : à toi de choisir à qui tu confies ta copie.", c.mono(23), fill=MUTED, width=W - 2 * c.m)


def ce_soir(c):
    c.tag((c.m, 170), "ce_soir")
    y = c.para((c.m, 226), "Deux gestes, ce soir.", c.display(66), fill=WHITE, leading=1.12, glitch=True, slice=0,
               width=W - 2 * c.m) + 40
    for k, (titre, texte) in enumerate([("Choisis ta copie « ailleurs »", "La sauvegarde automatique de ton téléphone (Google sur Android, iCloud sur iPhone) ou un autre service en ligne. Tu préfères ne rien confier à une entreprise ? Un disque rangé chez un proche."),
                                        ("Fais une copie sur un disque", "Une fois par mois, branche une clé USB ou un disque dur et copie tes photos et tes documents.")]):
        c.box(c.m, y, W - c.m, y + 250, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 250, pad=4)
        c.text((c.m + 30, y + 28), f"0{k + 1}", c.display(52), VIOLET)
        c.text((c.m + 130, y + 34), titre, c.display(34, 500), WHITE)
        c.para((c.m + 130, y + 90), texte, c.mono(23), fill=TEXT, width=W - 2 * c.m - 160)
        y += 275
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
