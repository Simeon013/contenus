"""« Le bug de la semaine » : une section cachée avec `hidden` qui s'affiche quand même.

    python modeles/bug_hidden_css.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-16-bug-hidden-css/.
Remplace la vidéo de la charge sans fil (Siméon : « parlons d'autres choses qui ont plus à voir avec la
programmation »). Un vrai bug rencontré en construisant l'admin du jeu de l'Avent : les 7 onglets
s'affichaient tous en même temps. Cause : l'attribut `hidden` ne fait que `display: none` dans la feuille
de style du navigateur, la plus faible ; une règle du site qui fixe `display` (ici `display: grid`) l'emporte.
Correctif : `[hidden] { display: none !important; }`.
Mise en page « code » (le vendredi d'avant était en « archive », le samedi en « BD »).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-16-bug-hidden-css"
W, H = 1080, 1350
TOTAL = 5
ONGLETS = ["Ensemble", "Joueurs", "Rétention", "Grilles", "Entraînement", "Classement", "Avis"]


def slide(i):
    c = Canvas(W, H, s=3)
    c.header(70, "LE BUG DE LA SEMAINE", f"{i:02d}/{TOTAL:02d}")
    return c


def admin(c, x0, y0, x1, y1, tout_visible):
    """Une petite page d'admin : une barre d'onglets, puis les sections (une seule, ou toutes empilées)."""
    s = c.s
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * s, fill=SURFACE, outline=LINE, width=2 * s)
    x = x0 + 20
    f = c.mono(17, 500)
    for i, nom in enumerate(ONGLETS[:4]):
        l = c.length(nom, f) + 28
        actif = i == 1
        c.d.rounded_rectangle(c._p(x, y0 + 20, x + l, y0 + 58), radius=10 * s,
                              fill=(14, 60, 42) if actif else None, outline=GREEN if actif else LINE, width=2 * s)
        c.text((x + l / 2, y0 + 39), nom, f, GREEN if actif else MUTED, anchor="mm")
        x += l + 10
    c.text((x + 6, y0 + 39), "…", f, MUTED, anchor="lm")
    yy = y0 + 80
    sections = ONGLETS if tout_visible else ["Joueurs"]
    hauteur = (y1 - yy - 16) / len(sections) - 10 if tout_visible else y1 - yy - 20
    for nom in sections:
        bon = nom == "Joueurs"
        c.d.rounded_rectangle(c._p(x0 + 20, yy, x1 - 20, yy + hauteur), radius=10 * s,
                              fill=(10, 34, 26) if bon else (40, 14, 14), outline=GREEN if bon else RED, width=2 * s)
        c.text((x0 + 40, yy + min(hauteur / 2, 34)), f"section « {nom} »", c.mono(18, 500), GREEN if bon else RED, anchor="lm")
        if not tout_visible:
            for k in range(4):
                c.d.rounded_rectangle(c._p(x0 + 40, yy + 70 + k * 40, x0 + 40 + (x1 - x0 - 120) * (0.9 - k * 0.15), yy + 86 + k * 40),
                                      radius=7 * s, fill=(20, 60, 45))
        yy += hauteur + 10


def couverture(c):
    c.tag((c.m, 170), "bug_de_la_semaine")
    y = c.para((c.m, 226), "J'avais caché 6 sections. Elles s'affichaient quand même.", c.display(60), fill=WHITE,
               leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    admin(c, c.m + 60, y + 60, W - c.m - 60, 1130, tout_visible=True)


def symptome(c):
    c.tag((c.m, 170), "le_symptome")
    y = c.para((c.m, 226), "Un clic sur un onglet devait n'afficher que sa section.", c.display(54), fill=WHITE,
               leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "L'admin du jeu de l'Avent a 7 onglets. Les sections inactives portent l'attribut hidden, qui sert justement à cacher un élément :",
               c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y = c.code(c.m, y + 30, [
        '<section class="contenu">…</section>',
        '<section class="contenu" hidden>…</section>',
        '<section class="contenu" hidden>…</section>',
    ], size=24, title="admin.html")
    c.cross(c.m, y + 54, 22)
    c.para((c.m + 40, y + 40), "Résultat : les 7 sections s'empilent à l'écran, l'une sous l'autre.", c.mono(26), fill=RED,
           width=W - 2 * c.m - 40, leading=1.4)


def cause(c):
    c.tag((c.m, 170), "la_cause")
    y = c.para((c.m, 226), "Une seule ligne de CSS l'emportait sur hidden.", c.display(56), fill=WHITE,
               leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    y += 40
    c.text((c.m, y), "CE QUE FAIT LE NAVIGATEUR, EN SECRET", c.mono(22, 500), MUTED)
    y = c.code(c.m, y + 44, ['[hidden] { display: none; }'], size=26, title="feuille de style du navigateur")
    y += 40
    c.text((c.m, y), "CE QUE J'AVAIS ÉCRIT", c.mono(22, 500), GREEN)
    y = c.code(c.m, y + 44, ['.contenu { display: grid; }'], size=26, title="style.css")
    y = c.para((c.m, y + 40), "Les deux règles se disputent display. Et le style du site gagne toujours sur celui du navigateur : display: grid efface le display: none de hidden.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y += 50                                          # le match, en un coup d'œil
    for x0, titre, valeur, gagne in ((c.m, "NAVIGATEUR", "display: none", False), (W / 2 + 12, "STYLE.CSS", "display: grid", True)):
        x1 = x0 + (W - 2 * c.m) / 2 - 12
        coul = GREEN if gagne else RED
        c.d.rounded_rectangle(c._p(x0, y, x1, y + 150), radius=14 * c.s, fill=SURFACE, outline=coul, width=3 * c.s)
        c.text((x0 + 26, y + 24), titre, c.mono(20, 500), MUTED)
        c.text((x0 + 26, y + 66), valeur, c.mono(28, 500), WHITE)
        (c.check if gagne else c.cross)(x0 + 34, y + 120, 18)
        c.text((x0 + 62, y + 108), "gagne" if gagne else "perd", c.mono(22, 500), coul)


def correctif(c):
    c.tag((c.m, 170), "le_correctif")
    y = c.para((c.m, 226), "Une ligne, et chaque onglet retrouve sa place.", c.display(58), fill=WHITE,
               leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.code(c.m, y + 50, [
        '/* hidden doit gagner, toujours */',
        '[hidden] { display: none !important; }',
    ], size=26, title="style.css")
    y = c.para((c.m, y + 36), "!important fait passer cette règle devant les autres. Ici, c'est voulu : un élément marqué hidden ne doit jamais s'afficher.",
               c.mono(25), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    admin(c, c.m + 120, y + 40, W - c.m - 120, 1150, tout_visible=False)


def lecon(c):
    c.tag((c.m, 170), "la_lecon")
    y = c.para((c.m, 226), "hidden cache… tant qu'aucun style ne dit le contraire.", c.display(62), fill=WHITE,
               leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    points = [
        ("Le symptôme", "des éléments « cachés » restent à l'écran."),
        ("Le réflexe", "chercher qui fixe display sur ces éléments (l'inspecteur le montre)."),
        ("Le correctif", "[hidden] { display: none !important; } dans le CSS de base."),
    ]
    y += 60
    for titre, texte in points:
        c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 160), radius=14 * c.s, fill=SURFACE, outline=LINE, width=2 * c.s)
        c.text((c.m + 30, y + 26), titre.upper(), c.mono(20, 500), GREEN)
        c.para((c.m + 30, y + 62), texte, c.mono(25), fill=TEXT, width=W - 2 * c.m - 60, leading=1.3)
        y += 180
    c.para((c.m, y + 30), "Et toi, ton bug CSS le plus bête ?", c.display(40, 600), fill=VIOLET_SOFT, width=W - 2 * c.m)
    c.text((c.m, 1150), "Bug rencontré en construisant l'admin du jeu de l'Avent.", c.mono(20), FAINT)


SLIDES = [couverture, symptome, cause, correctif, lecon]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
