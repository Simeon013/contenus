"""Carrousel de présentation (à épingler) : qui est Siméon, ce qu'il fait, pour qui.

    python modeles/presentation.py

Sortie dans calendrier/2026-10-05-presentation/ : 5 slides 1080 × 1350 et un PDF.
Faits repris du portfolio (src/i18n/ui.ts, src/data/projects.ts) et du CV : rien d'inventé.
Retiré du calendrier le 30/09/2026 avant publication : le script reste pour un épinglage futur.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import BLACK, GREEN, MUTED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas

OUT = ROOT / "calendrier" / "2026-10-05-presentation"
W, H = 1080, 1350


def slide(index, total):
    c = Canvas(W, H)
    c.header(70, "PRÉSENTATION", f"{index:02d}/{total:02d}")
    return c


def couverture(c):
    c.globe(W - 150, 980, 330, spin=-8)
    c.tear(900, 22, -30)
    c.tear(1120, 12, 24, color=GREEN, alpha=0.2)
    c.tag((c.m, 190), "présentation")
    c.text((c.m, 270), "Salut, moi c’est", c.display(56, 500), MUTED)
    c.glitch_slice((c.m - 6, 340), "Siméon.", c.display(170), dx=20, offset=7)
    c.para((c.m, 580), "Développeur web et mobile à Cotonou, cofondateur et CTO de Layers-Tec.", c.display(40, 500), width=720, fill=WHITE, leading=1.25, protect=True)
    c.text((c.m - 2, 700), "Mercenaire du développement", c.display(36, 500), VIOLET)
    c.text((c.m, 700), "Mercenaire du développement", c.display(36, 500), GREEN)


def ce_que_je_fais(c):
    c.tag((c.m, 170), "ce_que_je_fais")
    y = c.para((c.m, 226), "Je transforme un vrai problème de terrain en outil qui tourne.", c.display(62), fill=WHITE, leading=1.15, glitch=True, slice=0)
    y += 40
    for probleme, outil in [
        ("Une commande qui se perd entre la table et la cuisine", "QuickEat : commande au QR code"),
        ("Un billet à contrôler à l’entrée d’un événement", "ICIBillet Scan : contrôle par QR code"),
        ("Une file d’attente qui déborde", "SmartQueue : gestion des tickets (en cours)"),
    ]:
        c.box(c.m, y, W - c.m, y + 190, fill=SURFACE)
        c.protect(c.m, y, W - c.m, y + 190, pad=4)
        c.bar(c.m, y, y + 190)
        c.para((c.m + 36, y + 26), probleme, c.mono(26), width=W - 2 * c.m - 70, fill=MUTED)
        c.arrow(c.m + 38, y + 140, length=30, fill=GREEN)
        c.text((c.m + 84, y + 124), outil, c.mono(26, 500), GREEN)
        y += 214
    c.tear(y + 10, 20, 28, color=GREEN, alpha=0.18)


def pour_qui(c):
    c.tag((c.m, 170), "pour_qui")
    c.glitch_slice((c.m, 222), "Pour ceux qui ont", c.display(62))
    c.glitch((c.m, 296), "un vrai terrain.", c.display(62))
    y = 420
    for titre, texte in [
        ("Commerces et restaurants", "Commande, carte, site avec back-office."),
        ("Événementiel", "Billetterie, contrôle d’accès."),
        ("Startups et PME", "Produit web ou mobile, outils métier."),
        ("Agences et équipes tech", "Un renfort sur vos projets."),
    ]:
        c.text((c.m, y), ">", c.display(34), GREEN)
        c.text((c.m + 44, y), titre, c.display(42), WHITE)
        c.para((c.m + 44, y + 62), texte, c.mono(28), width=W - 2 * c.m - 44, fill=TEXT)
        y += 180
    c.tear(390, 14, -24)
    c.tear(y + 20, 22, 30, color=GREEN, alpha=0.18)


def mes_armes(c):
    c.tag((c.m, 170), "mes_armes")
    c.glitch_slice((c.m, 222), "Du premier écran", c.display(62))
    c.glitch((c.m, 296), "à la mise en ligne.", c.display(62))
    c.para((c.m, 392), "Et après : ce qui est livré reste suivi.", c.mono(26), fill=MUTED)
    y = 480
    for label, valeur in [
        ("WEB", "Laravel · Filament · Next.js · FastAPI"),
        ("MOBILE", "Flutter : Android et iOS, une seule base de code"),
        ("LAYERS-TEC", "Cofondateur et CTO depuis 2024"),
        ("FREELANCE", "Depuis 2022 : entreprises et startups"),
        ("FORMATION", "Licence en Architecture Logicielle, ESGIS"),
    ]:
        c.hline(y)
        c.text((c.m, y + 34), label, c.mono(20), (94, 127, 112))
        y = c.para((c.m + 230, y + 28), valeur, c.mono(27, 500), width=W - 2 * c.m - 230, fill=WHITE) + 30
    c.hline(y)
    c.tear(y + 60, 20, -26)


def contact(c):
    c.globe(W - 110, 1090, 260)
    c.tear(1010, 22, -30)
    c.tag((c.m, 170), "contact")
    c.glitch((c.m, 250), "Un projet", c.display(96), offset=6)
    c.glitch_slice((c.m, 356), "en tête ?", c.display(96), dx=18, offset=6)
    c.para((c.m, 560), "Écris-moi sur WhatsApp ou par e-mail. Tout est ici :", c.mono(26), width=W - 2 * c.m, fill=MUTED)
    c.para((c.m, 640), "simeon013.github.io", c.mono(34, 500), fill=GREEN)
    c.chip(c.m, 740, "Disponible pour de nouveaux projets", size=22, dot=True, fill=BLACK)
    c.para((c.m, 870), "Abonne-toi : conseils, coulisses et études de cas, trois fois par semaine.", c.display(38, 500), width=640, fill=WHITE, leading=1.25)


SLIDES = [couverture, ce_que_je_fais, pour_qui, mes_armes, contact]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i, len(SLIDES))
        dessiner(c)
        c.footer(H - 70, right="" if i == len(SLIDES) else "glisse", arrow=i < len(SLIDES))
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
