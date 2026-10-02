"""Humour du samedi : « C'est juste un petit changement. »

    python modeles/humour_petit_changement.py

Sortie : calendrier/2026-10-10-humour-petit-changement/visuel.png (1080 × 1350).
Ce que le client voit (un bouton qui bouge), puis ce que le dev voit (tout ce qui suit).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-10-humour-petit-changement"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H)
    c.header(70, "HUMOUR · VIE DE DEV")
    c.tag((c.m, 170), "le_client")
    y = c.para((c.m, 226), "« C'est juste un petit changement. »", c.display(68), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)

    # Ce que le client voit : un bouton déplacé de quelques pixels
    y += 46
    c.text((c.m, y), "Ce que le client voit :", c.mono(26), MUTED)
    y += 50
    c.box(c.m, y, W - c.m, y + 120, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 120, pad=4)
    c.chip(c.m + 40, y + 34, "Valider", color=MUTED, size=24)
    c.arrow(c.m + 250, y + 61, length=90, fill=GREEN)
    c.chip(c.m + 380, y + 34, "Valider", color=GREEN, size=24)
    c.text((c.m + 600, y + 61), "un bouton qui bouge", c.mono(22), MUTED, anchor="lm")
    y += 170

    # Ce que le dev voit : tout ce qui suit
    c.text((c.m, y), "Ce que je vois :", c.mono(26), MUTED)
    y += 54
    for ligne in ["le bouton", "le formulaire qui va avec", "la base de données", "l'appli mobile", "les tests"]:
        c.arrow(c.m, y + 17, length=30, fill=VIOLET)
        c.text((c.m + 50, y), ligne, c.mono(28), TEXT)
        y += 50
    c.arrow(c.m, y + 22, length=30, fill=GREEN)
    c.glitch((c.m + 50, y), "et mon week-end.", c.display(40), fill=GREEN, offset=4)
    c.tear(y + 110, 18, -26)
    c.footer(H - 70, right="tague ton chef de projet")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
