"""Génère le carrousel QuickEat (LinkedIn, Instagram) dans la DA du portfolio.

    python modeles/carrousel_quickeat.py

Sortie dans calendrier/2026-10-14-quickeat-etude-de-cas/ : une image PNG par slide (1080 × 1350,
format 4:5 accepté par LinkedIn et Instagram) et un PDF qui les assemble, à
publier comme « document » sur LinkedIn.

Les textes reprennent l'étude de cas du portfolio (src/data/case-studies.ts) et en suivent
la règle : ne dire que ce que le produit fait aujourd'hui (aucun nombre de
clients, pas de Mobile Money, pas de commande à emporter).
Le dessin et les règles du glitch viennent de outils/content_kit.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import ASSETS, BLACK, FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas

SHOTS = ASSETS / "quickeat"
OUT = ROOT / "calendrier" / "2026-10-14-quickeat-etude-de-cas"
W, H = 1080, 1350


def slide(index: int, total: int) -> Canvas:
    c = Canvas(W, H)
    c.header(70, "QUICKEAT · ÉTUDE DE CAS", f"{index:02d}/{total:02d}")
    return c


def footer(c: Canvas, last=False):
    c.footer(H - 70, right="" if last else "glisse", arrow=not last)


def cover(c: Canvas):
    c.tag((c.m, 170), "étude_de_cas")
    c.glitch_slice((c.m - 6, 212), "QuickEat", c.display(168), dx=24, band=(0.46, 0.58), offset=7)
    y = c.para(
        (c.m, 430),
        "Le client commande depuis sa table. La salle suit en direct. Le patron pilote depuis son téléphone.",
        c.display(40, 500), fill=WHITE, leading=1.3, protect=True,
    )
    c.text((c.m, y + 26), "Next.js · FastAPI — Cotonou, 2026", c.mono(24), MUTED)
    # Le tableau de bord déborde du bas : on devine le produit.
    c.shot(SHOTS / "tableau-de-bord.png", c.m, 740, W - c.m + 40, h=520, radius=16)
    c.box(0, H - 108, W, H, outline=BLACK, fill=BLACK, width=1)
    c.tear(690, 14, -26)
    c.tear(900, 22, 30, color=GREEN, alpha=0.2)


def problem(c: Canvas):
    c.tag((c.m, 170), "le_problème")
    y = c.para((c.m, 226), "Une commande, trois allers-retours.", c.display(64), fill=WHITE, leading=1.15, glitch=True, slice=1)
    c.text((c.m, y + 8), "Dans un maquis ou une brasserie de Cotonou :", c.mono(22), MUTED)

    steps = ["Le client appelle.", "Le serveur note sur un bout de papier.", "La cuisine attend ce papier."]
    y += 70
    for i, step in enumerate(steps, 1):
        c.box(c.m, y, W - c.m, y + 92, fill=SURFACE)
        c.protect(c.m, y, W - c.m, y + 92, pad=4)
        c.text((c.m + 30, y + 46), f"0{i}", c.display(34), GREEN, anchor="lm")
        c.text((c.m + 110, y + 46), step, c.mono(28, 500), WHITE, anchor="lm")
        if i < len(steps):
            c.arrow(c.m + 46, y + 102, length=28, down=True, fill=FAINT)
        y += 140
    c.tear(y - 176, 12, 22, color=GREEN, alpha=0.2)

    y += 20
    for line in [
        "Les bons se perdent entre le passe et la table.",
        "L’addition d’une tablée qui a pris trois tournées se reconstitue de mémoire.",
        "Le patron ne sait ce qui s’est vendu qu’en fin de journée.",
    ]:
        c.text((c.m, y), "×", c.display(30), VIOLET)
        y = c.para((c.m + 44, y + 2), line, c.mono(27), W - 2 * c.m - 44) + 20
    c.tear(y + 20, 22, -28)


def answer(c: Canvas):
    c.tag((c.m, 170), "la_réponse")
    y = c.para((c.m, 226), "Relier les trois acteurs de la salle.", c.display(64), fill=WHITE, leading=1.15, glitch=True, slice=0)
    y += 40
    rows = [
        ("CLIENT", "Scanne le QR code de sa table, commande et suit sa commande. Rien à installer."),
        ("SALLE", "Voit chaque table à la seconde : à accepter, en cuisine, prête, à encaisser."),
        ("PATRON", "Pilote depuis son téléphone : ce qui se vend, pendant le service."),
    ]
    for label, body in rows:
        c.box(c.m, y, W - c.m, y + 196, fill=SURFACE)
        c.protect(c.m, y, W - c.m, y + 196, pad=4)
        c.bar(c.m, y, y + 196)
        c.text((c.m + 36, y + 30), label, c.display(30), GREEN)
        c.para((c.m + 36, y + 78), body, c.mono(27), W - 2 * c.m - 70)
        y += 220
    c.tear(y - 232, 14, -26)
    y += 16
    c.para(
        (c.m, y),
        "Le paiement reste au restaurant : le client règle comme il l’a toujours fait, le serveur note seulement le mode de paiement.",
        c.mono(24, 300), fill=MUTED,
    )
    c.tear(1180, 20, 30, color=GREEN, alpha=0.18)


def guest(c: Canvas):
    c.tag((c.m, 170), "côté_client")
    c.glitch_slice((c.m, 222), "Scanner, commander,", c.display(62))
    c.glitch((c.m, 296), "suivre.", c.display(62))
    c.text((c.m, 392), "Sans application à installer.", c.mono(24), MUTED)
    w, gap, top = 400, 60, 460
    x1 = (W - 2 * w - gap) / 2
    x2 = x1 + w + gap
    c.shot(SHOTS / "client-carte.png", x1, top, w, h=640, radius=26)
    c.shot(SHOTS / "client-suivi.png", x2, top, w, h=640, radius=26)
    c.tear(600, 18, -26)
    c.tear(900, 12, 24, color=GREEN, alpha=0.2)
    c.text((x1, top + 660), "La carte, depuis le QR code", c.mono(19), TEXT)
    c.text((x2, top + 660), "Le suivi, de « Reçue » à « Payée »", c.mono(19), TEXT)


def floor(c: Canvas):
    c.tag((c.m, 170), "côté_salle")
    c.glitch((c.m, 222), "Chaque table,", c.display(62))
    c.glitch_slice((c.m, 296), "à la seconde.", c.display(62))
    c.text((c.m, 392), "L’écran de salle, sur la tablette des serveurs.", c.mono(24), MUTED)
    c.shot(SHOTS / "salle-tablette.png", c.m, 460, W - 2 * c.m, h=620, radius=16)
    c.tear(560, 20, -26)
    c.tear(960, 12, 24, color=GREEN, alpha=0.2)
    x, y = c.m, 1112
    for chip in ["à accepter", "en cuisine", "prête à servir", "à encaisser"]:
        x = c.chip(x, y, chip, size=22) + 12


def manager(c: Canvas):
    c.tag((c.m, 170), "côté_patron")
    c.glitch_slice((c.m, 222), "Le service en direct,", c.display(62))
    c.glitch((c.m, 296), "pas en fin de journée.", c.display(62))
    c.text((c.m, 392), "Le tableau de bord du manager.", c.mono(24), MUTED)
    c.shot(SHOTS / "tableau-de-bord.png", c.m, 470, W - 2 * c.m, radius=16)
    c.tear(620, 16, 28, color=GREEN, alpha=0.2)
    c.tear(900, 22, -26)
    c.para(
        (c.m, 1060),
        "Encaissé du jour, commandes, état des tables : sur un restaurant de démonstration.",
        c.mono(21, 300), fill=MUTED,
    )


def choices(c: Canvas):
    c.tag((c.m, 170), "sous_le_capot")
    c.glitch_slice((c.m, 222), "3 choix qui comptent.", c.display(62))
    items = [
        ("Le contrat d’API fait foi", "Les types TypeScript sont générés depuis le schéma OpenAPI. Un champ renommé côté serveur casse la compilation, pas l’écran d’un client."),
        ("Pensé pour une salle pleine", "Zones tactiles de 44 px minimum, 52 px sur la tablette des serveurs. Un statut porte toujours un mot en plus de sa couleur."),
        ("Un seul vocabulaire", "Les statuts viennent de l’API, traduits une seule fois. Client, salle et manager lisent les mêmes mots pour la même commande."),
    ]
    y = 340
    for i, (title, body) in enumerate(items, 1):
        c.text((c.m, y), f"0{i}", c.display(44), VIOLET)
        c.para((c.m + 90, y + 4), title, c.display(34), W - 2 * c.m - 90, fill=WHITE, protect=True)
        y = c.para((c.m + 90, y + 60), body, c.mono(26), W - 2 * c.m - 90) + 48
        if i < len(items):
            c.hline(y - 22, x0=c.m + 90)
    c.tear(560, 14, -24)
    c.tear(y + 10, 22, 30, color=GREEN, alpha=0.18)


def role(c: Canvas):
    c.tag((c.m, 170), "mon_rôle")
    y = c.para((c.m, 226), "J’ai développé l’interface web.", c.display(62), fill=WHITE, leading=1.15, glitch=True, slice=0)
    y += 30
    for line in ["La carte côté client", "L’écran de salle des serveurs", "Le back-office du manager", "Des évolutions de l’API FastAPI"]:
        c.text((c.m, y), ">", c.display(34), GREEN)
        c.para((c.m + 44, y + 4), line, c.mono(30, 500), fill=WHITE)
        y += 70
    c.tear(y - 150, 14, -24)
    y += 40
    for label, value in [("Équipe", "Layers-Tec"), ("Stack", "Next.js · FastAPI"), ("Statut", "Bêta depuis septembre 2026, restaurants pilotes à Cotonou")]:
        c.hline(y)
        c.text((c.m, y + 30), label.upper(), c.mono(20), FAINT)
        y = c.para((c.m + 200, y + 26), value, c.mono(27), W - 2 * c.m - 200) + 26
    c.hline(y)
    c.tear(y + 60, 24, 30, color=GREEN, alpha=0.18)


def outro(c: Canvas):
    c.globe(W * 0.78, 520, 300)
    c.tear(470, 26, -30)
    c.tear(640, 12, 22, color=GREEN, alpha=0.22)

    c.tag((c.m, 170), "contact")
    c.glitch((c.m, 250), "Un projet", c.display(96), offset=6)
    c.glitch_slice((c.m, 356), "du même genre ?", c.display(96), dx=20, offset=6)

    y = 560
    c.para((c.m, y), "L’étude de cas complète :", c.mono(24), fill=MUTED)
    c.para((c.m, y + 44), "simeon013.github.io/projets/quickeat", c.mono(28, 500), fill=GREEN)

    c.chip(c.m, 760, "Disponible pour de nouveaux projets", size=22, dot=True, fill=BLACK)

    c.text((c.m, 900), "Siméon Daouda", c.display(56), WHITE)
    c.text((c.m - 2, 976), "Mercenaire du développement", c.display(34, 500), VIOLET)
    c.text((c.m, 976), "Mercenaire du développement", c.display(34, 500), GREEN)
    c.text((c.m, 1040), "Web · Mobile · SaaS — Cotonou, Bénin", c.mono(22), MUTED)


SLIDES = [cover, problem, answer, guest, floor, manager, choices, role, outro]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, draw in enumerate(SLIDES, 1):
        c = slide(i, len(SLIDES))
        draw(c)
        footer(c, last=i == len(SLIDES))
        path = OUT / f"{i:02d}-{draw.__name__}.png"
        pages.append(c.save(path))
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} Ko")
    pdf = OUT / "carrousel.pdf"
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=144)
    print(f"{pdf.relative_to(ROOT)}  {pdf.stat().st_size // 1024} Ko")
