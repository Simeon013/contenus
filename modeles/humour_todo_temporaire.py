"""Post léger du samedi : rien n'est plus permanent qu'une solution temporaire.

    python modeles/humour_todo_temporaire.py

Sortie : calendrier/2026-10-24-humour-todo-temporaire/visuel.png (1080 × 1350).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, MUTED, ROOT, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-24-humour-todo-temporaire"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE DE DEV")
    c.tag((c.m, 170), "temporaire")
    y = c.para((c.m, 226), "Rien n'est plus permanent qu'une solution temporaire.", c.display(66), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 50
    y = c.code(c.m, y, [
        "// TODO : solution temporaire,",
        "// on corrige ça lundi",
        "const total = prix * 1.18 // en dur",
    ], size=26, title="panier.js")
    y += 44
    c.text((c.m, y), "git blame", c.mono(24, 500), VIOLET)
    y += 50
    c.text((c.m, y), "Ajouté par : moi", c.mono(26), TEXT)
    c.text((c.m, y + 48), "Il y a : 2 ans", c.mono(26), TEXT)
    c.text((c.m, y + 96), "Lundis passés depuis : 104", c.mono(26), TEXT)
    y += 190
    c.para((c.m, y), "Elle marche. Personne n'ose y toucher.\nC'est devenu de l'architecture.", c.display(42, 500),
           fill=GREEN, leading=1.25, width=W - 2 * c.m)
    c.tear(1080, 16, -26)
    c.tear(1120, 12, 28, color=GREEN, alpha=0.18)
    c.text((c.m, H - 160), "Signé : un mercenaire du développement.", c.mono(22), FAINT)
    c.footer(H - 70, right="partage-le à ton équipe")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print((OUT / "visuel.png").relative_to(ROOT))
