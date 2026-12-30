"""Post léger du samedi : les vœux envoyés à tout le répertoire, avec le [PRÉNOM] oublié.

    python modeles/humour_prenom.py

Sortie : calendrier/2027-01-02-humour-voeux-prenom/visuel.png (1080 × 1350). Une seule discussion, en grand ; la réponse fait la même faute.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import MUTED, ROOT, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2027-01-02-humour-voeux-prenom"
W, H = 1080, 1350
JAUNE = (255, 206, 92)


def visuel():
    c = Canvas(W, H, s=3)
    c.header(70, "LA VIE EN LIGNE")
    c.tag((c.m, 160), "bonne_année")
    c.para((c.m, 210), "Un message écrit rien que pour toi.", c.display(54), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)

    s = c.s

    def bulle(x0, y, x1, lignes, heure, moi):
        pas, h = 66, 48 + 66 * len(lignes) + 40
        c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=30 * s, fill=(12, 64, 45) if moi else (24, 44, 36))
        for k, morceaux in enumerate(lignes):
            x, m = x0 + 34, y + 58 + pas * k
            for t, coul in morceaux:
                f = c.mono(37, 500 if coul == JAUNE else 400)
                if coul == JAUNE:
                    c.d.rounded_rectangle(c._p(x - 7, m - 28, x + c.length(t, f) + 7, m + 28), radius=9 * s, fill=(74, 57, 14))
                c.text((x, m), t, f, coul, anchor="lm")
                x += c.length(t, f)
        c.text((x1 - 28, y + h - 28), heure, c.mono(23), MUTED, anchor="rm")
        return y + h

    x0, x1, y0, y1 = c.m, W - c.m, 330, 1190
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=36 * s, fill=(8, 22, 16), outline=(126, 160, 146), width=4 * s)
    c.text((x0 + 44, y0 + 62), "Un vieux contact", c.display(40, 600), WHITE, anchor="lm")
    c.text((x1 - 44, y0 + 62), "1er janvier", c.mono(25), MUTED, anchor="rm")
    c.hline(y0 + 118, x0 + 30, x1 - 30)
    T, J = TEXT, JAUNE
    y = bulle(x0 + 34, y0 + 156, x1 - 150, [[("Bonne année ", T), ("[PRÉNOM]", J), (" !", T)], [("Je pense très fort à toi", T)], [("et à ta famille.", T)]], "00:01", False)
    y = bulle(x0 + 170, y + 34, x1 - 34, [[("Merci ", WHITE), ("[PRÉNOM]", J), (" !", WHITE)], [("Ça me touche beaucoup.", WHITE)]], "00:02", True)
    c.text((W / 2, y1 - 54), "Deux messages venus du fond du cœur.", c.mono(26), MUTED, anchor="mm")
    c.footer(H - 70, right="tag [PRÉNOM]")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
