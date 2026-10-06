"""Post léger du samedi : les 6 étapes du débogage.

    python modeles/humour_etapes_debogage.py

Sortie : calendrier/2026-10-17-humour-etapes-debogage/visuel.png (1080 × 1350).
Clin d'œil au « le saviez-vous » de la veille (le premier bug, 1947).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, MUTED, ROOT, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-17-humour-etapes-debogage"
W, H = 1080, 1350
ETAPES = ["« Ça ne peut pas arriver. »", "« Ça n'arrive pas chez moi. »", "« Ça ne devrait pas arriver. »",
          "« Pourquoi ça arrive ? »", "« Ah. »"]


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE DE DEV")
    c.tag((c.m, 170), "débogage")
    y = c.para((c.m, 226), "Les 6 étapes du débogage.", c.display(72), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y += 60
    for i, etape in enumerate(ETAPES, 1):
        c.text((c.m, y), f"0{i}", c.display(48), VIOLET)
        c.text((c.m + 110, y + 8), etape, c.mono(32, 500), TEXT)
        y += 96
    c.text((c.m, y), "06", c.display(48), GREEN)
    y2 = c.para((c.m + 110, y + 4), "« Mais comment ça marchait avant ? »", c.display(44), width=W - 2 * c.m - 110,
                fill=GREEN, leading=1.15, glitch=True)
    c.tear(max(y2, y + 60) + 60, 18, -26)
    c.text((c.m, H - 170), "Étape bonus : « Bon, on n'y touche plus. »", c.mono(24), FAINT)
    c.footer(H - 70, right="enregistre pour ton prochain bug")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
