"""Post léger du samedi : l'urgence absolue du lundi matin… que personne n'ouvre pendant trois semaines.

    python modeles/humour_client_urgent.py

Sortie : calendrier/2027-01-16-humour-client-urgent/visuel.png (1080 × 1350). Deux messages en 40 minutes, puis
21 jours barrés sur le calendrier, puis la réponse : c'est le vide au milieu qui fait la blague. Aucun client reconnaissable.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, RED, ROOT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-16-humour-client-urgent"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H, s=3)
    s = c.s
    c.header(70, "LA VIE DE FREELANCE")
    c.tag((c.m, 150), "urgent")
    c.para((c.m, 200), "Livré en 40 minutes.", c.display(62), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)

    def bulle(x0, y, x1, h, texte, quand, fond, bord, taille=40, coul=WHITE):
        c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=28 * s, fill=fond, outline=bord, width=3 * s)
        c.text((x0 + 34, y + h / 2 - 16), texte, c.display(taille, 600), coul, anchor="lm")
        c.text((x1 - 28, y + h - 26), quand, c.mono(23), MUTED, anchor="rm")

    bulle(c.m, 316, W - 230, 140, "C'est URGENT !!!", "lundi, 08:02", (52, 14, 18), RED, 52)
    bulle(300, 480, W - c.m, 124, "C'est prêt, voici le lien.", "lundi, 08:42", (12, 64, 45), GREEN)

    # trois semaines barrées, jour après jour
    n, pas_x, pas_y, y0 = 7, (W - 2 * c.m) / 7, 116, 640
    for k in range(21):
        x, y = c.m + pas_x * (k % n), y0 + pas_y * (k // n)
        c.d.rounded_rectangle(c._p(x + 6, y + 6, x + pas_x - 6, y + pas_y - 6), radius=14 * s, fill=(10, 24, 18), outline=(38, 66, 54), width=2 * s)
        c.text((x + 20, y + 30), ("lun", "mar", "mer", "jeu", "ven", "sam", "dim")[k % n], c.mono(20), MUTED, anchor="lm")
        cx, cy, r = x + pas_x / 2, y + pas_y / 2 + 14, 21
        for d in (-1, 1):
            c.d.line(c._p(cx - r, cy - d * r, cx + r, cy + d * r), fill=(214, 78, 84), width=6 * s)

    bulle(c.m, 1022, W - 230, 140, "Ah oui ! Je regarde ça ce soir.", "3 semaines plus tard", (24, 44, 36), (126, 160, 146))
    c.footer(H - 70, right="tag celui qui a tout lâché")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
