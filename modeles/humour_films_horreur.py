"""Post léger du samedi 31 octobre (Halloween) : les vrais films d'horreur du dev.

    python modeles/humour_films_horreur.py

Sortie : calendrier/2026-10-31-humour-films-horreur/visuel.png (1080 × 1350).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, ROOT, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-31-humour-films-horreur"
W, H = 1080, 1350
FILMS = [
    ("Mise en ligne, vendredi, 18 h", "Le week-end n'a jamais commencé."),
    ("git push --force", "Il ne reste personne pour raconter."),
    ("Délestage pendant la migration", "La base de données, coupée en deux."),
    ("« Ça marchait hier »", "Inspiré de faits réels. Tous les jours."),
    ("node_modules", "Il grossit. Personne ne sait ce qu'il mange."),
]


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE DE DEV · 31 OCTOBRE")
    c.tag((c.m, 170), "halloween")
    y = c.para((c.m, 226), "Les vrais films d'horreur du développeur.", c.display(66), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 40
    for i, (titre, pitch) in enumerate(FILMS, 1):
        c.text((c.m, y), f"0{i}", c.display(44), VIOLET)
        c.text((c.m + 100, y + 2), titre, c.display(36, 600), WHITE)
        c.text((c.m + 100, y + 54), pitch, c.mono(24), TEXT)
        c.protect(c.m, y, W - c.m, y + 90)
        y += 132
    c.para((c.m, y + 10), "Bientôt dans ton terminal.", c.display(40, 500), fill=GREEN)
    c.tear(1052, 10, -26)
    c.tear(1180, 14, 26, color=GREEN, alpha=0.18)
    c.text((c.m, H - 150), "Âmes sensibles : fais un Ctrl+S avant de lire.", c.mono(22), FAINT)
    c.footer(H - 70, right="partage-le à ton équipe")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print((OUT / "visuel.png").relative_to(ROOT))
