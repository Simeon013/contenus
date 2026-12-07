"""Post léger du samedi : le groupe WhatsApp de la famille, 6 h du matin, en décembre.

    python modeles/humour_groupe_famille.py

Sortie : calendrier/2026-12-19-humour-groupe-famille/visuel.png (1080 × 1350).
Mise en page « fausse interface », dans la DA et sans personnage. Siméon (décision du 1er décembre) : « je ne
comprends pas la blague » ; la scène est donc racontée en clair : une phrase qui pose la situation, l'écran
verrouillé plein de notifications, et des étiquettes qui pointent ce qui fait rire (le même « Joyeux Noël »
envoyé trois fois, six jours avant Noël, un vocal de 8 minutes, 47 messages avant 6 h). Aucun vrai nom.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, MUTED, RED, ROOT, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-19-humour-groupe-famille"
W, H = 1080, 1350
JAUNE = (255, 206, 92)

NOTIFS = [
    ("Tonton", "Joyeux Noël à tous !!!", None),
    ("Tantie", "Photo · Joyeux Noël à tous", "photo"),
    ("Maman", "Message vocal (8:14)", "vocal"),
    ("Tonton", "Photo · Joyeux Noël à tous", "photo"),
    ("Cousin", "Photo · Joyeux Noël à tous", "photo"),
]


def visuel():
    c = Canvas(W, H, s=3)
    c.header(70, "LA VIE EN LIGNE")
    c.tag((c.m, 160), "groupe_famille")
    y = c.para((c.m, 210), "6 h du matin, un samedi de décembre.", c.display(56), fill=WHITE, leading=1.08,
               glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 20), "Tu dors encore. Le groupe de la famille, lui, est réveillé depuis longtemps.",
           c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)

    cx, cy, haut = c.m + 200, 845, 700
    points = {}

    def ecran(x0, y0, x1, y1):
        s = c.s
        c.text(((x0 + x1) / 2, y0 + 40), "samedi 19 décembre", c.mono(15), MUTED, anchor="mm")
        c.text(((x0 + x1) / 2, y0 + 100), "06:05", c.display(64, 600), WHITE, anchor="mm")
        yy = y0 + 160
        c.d.rounded_rectangle(c._p(x0 + 12, yy, x1 - 12, yy + 46), radius=12 * s, fill=(18, 60, 42))
        c.text((x0 + 26, yy + 23), "Famille", c.display(19, 600), WHITE, anchor="lm")
        c.text((x1 - 26, yy + 23), "47 messages", c.mono(15, 500), GREEN, anchor="rm")
        points["groupe"] = (x1, yy + 23)
        yy += 56
        for qui, quoi, genre in NOTIFS:
            c.d.rounded_rectangle(c._p(x0 + 12, yy, x1 - 12, yy + 66), radius=12 * s, fill=(16, 30, 24))
            c.text((x0 + 26, yy + 20), qui, c.display(17, 600), WHITE, anchor="lm")
            c.text((x1 - 26, yy + 20), "06:0" + str(1 + len(points)), c.mono(13), FAINT, anchor="rm")
            c.text((x0 + 26, yy + 46), quoi, c.mono(14), VIOLET_SOFT if genre == "vocal" else TEXT, anchor="lm")
            if genre == "vocal":
                points["vocal"] = (x1, yy + 33)
            if genre == "photo":
                points.setdefault("photos", []).append((x1, yy + 33))
            yy += 74
        c.text(((x0 + x1) / 2, yy + 14), "+ 41 autres", c.mono(15), MUTED, anchor="mm")

    c.telephone(cx, cy, haut, contenu=ecran)

    # les étiquettes qui disent ce qui fait rire, reliées à leur notification
    tx = cx + 250

    def etiquette(y, titre, texte, cibles, couleur):
        for px, py in cibles:
            c.d.line(c._p(px + 4, py, tx - 14, y + 22), fill=couleur, width=2 * c.s)
            c.d.ellipse(c._p(px - 2, py - 6, px + 10, py + 6), fill=couleur)
        c.text((tx, y), titre, c.display(30, 600), couleur)
        c.para((tx, y + 44), texte, c.mono(22), fill=TEXT, width=W - c.m - tx, leading=1.3)

    etiquette(540, "47 messages", "avant que ton réveil sonne.", [points["groupe"]], GREEN)
    etiquette(700, "3 fois la même photo", "« Joyeux Noël »… alors que Noël, c'est dans 6 jours.", points["photos"], JAUNE)
    etiquette(940, "Un vocal de 8 min", "que personne n'écoutera en entier.", [points["vocal"]], VIOLET_SOFT)

    c.para((tx, 1080), "Et toi, tu voulais juste dormir une heure de plus.", c.display(32, 600), fill=RED,
           width=W - c.m - tx, leading=1.15)
    c.footer(H - 70, right="tag ton groupe de famille")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
