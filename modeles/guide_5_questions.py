"""Guide client : 5 questions à te poser avant de faire développer ton appli (7 slides).

    python modeles/guide_5_questions.py

Sortie : 7 slides 1080 × 1350 et un PDF, dans calendrier/2026-10-23-guide-5-questions/.
Repris des exemples (modeles/exemples.py, carrousel_client), complété. Pas de chiffres :
que des questions et des exemples, rien à sourcer.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, MUTED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-23-guide-5-questions"
W, H = 1080, 1350
TOTAL = 7

QUESTIONS = [
    ("Qui va l'utiliser, et sur quel téléphone ?",
     "Un serveur debout, pressé, sur une tablette. Un client sur un petit Android en 3G. Ce ne sont pas les mêmes écrans.",
     "La taille des boutons, le poids des images, et parfois le choix entre un site et une appli."),
    ("Quel problème précis ça règle ?",
     "« Avoir une appli » n'est pas un problème. « Mes clients attendent 20 minutes pour commander » en est un.",
     "Un problème clair donne un projet clair : on sait quoi construire, et quoi laisser de côté."),
    ("Qu'est-ce qui doit marcher le jour 1 ?",
     "Tout ne sort pas en même temps. Choisis les 2 ou 3 choses sans lesquelles l'appli ne sert à rien.",
     "Tu lances plus tôt, tu apprends de vrais utilisateurs, et le reste suit."),
    ("Qui la fera vivre après la livraison ?",
     "Changer un prix, ajouter une photo, répondre aux messages : quelqu'un doit s'en charger, chaque semaine.",
     "Une appli sans personne pour s'en occuper vieillit vite. Prévois-le dès le début, budget compris."),
    ("Comment saura-t-on que ça marche ?",
     "Plus de commandes ? Moins d'appels ? Moins d'erreurs en caisse ? Choisis un signe simple, avant de commencer.",
     "Sans repère, impossible de dire si l'argent investi a servi. Avec, tu sais quoi améliorer."),
]


def slide(i):
    c = Canvas(W, H)
    c.header(70, "GUIDE · AVANT DE SE LANCER", f"{i:02d}/{TOTAL:02d}")
    return c


def couverture(c):
    c.tag((c.m, 190), "guide")
    c.glitch_slice((c.m - 4, 250), "5", c.display(260), dx=22, band=(0.5, 0.6), offset=8)
    y = c.para((c.m + 170, 300), "questions à te poser avant de faire développer ton appli", c.display(58),
               width=W - 2 * c.m - 170, fill=WHITE, leading=1.12)
    c.para((c.m, max(y, 560) + 60), "Et qui t'éviteront de payer deux fois le même projet.", c.mono(28), fill=MUTED)
    c.globe(W - 60, 1060, 260, spin=20)
    c.tear(980, 22, -30)
    c.tear(1090, 10, 24, color=GREEN, alpha=0.2)


def question(k):
    titre, texte, change = QUESTIONS[k]

    def dessiner(c):
        c.glitch_slice((c.m, 170), f"0{k + 1}", c.display(120), fill=VIOLET, dx=16, offset=0)
        y = c.para((c.m, 330), titre, c.display(60), fill=WHITE, leading=1.12, glitch=True)
        y = c.para((c.m, y + 30), texte, c.mono(28), fill=TEXT)
        c.box(c.m, y + 50, W - c.m, y + 270, fill=SURFACE)
        c.bar(c.m, y + 50, y + 270)
        c.text((c.m + 36, y + 80), "CE QUE ÇA CHANGE", c.mono(20), FAINT)
        c.para((c.m + 36, y + 124), change, c.mono(27, 500), width=W - 2 * c.m - 70, fill=GREEN)
        c.protect(c.m, y + 50, W - c.m, y + 270, pad=6)
        c.tear(y + 20, 14, -22)
        c.tear(1120, 24, 28, color=GREEN, alpha=0.18)
    dessiner.__name__ = f"question-{k + 1}"
    return dessiner


def recap(c):
    c.tag((c.m, 170), "récap")
    y = 250
    for i, (q, _, _) in enumerate(QUESTIONS, 1):
        c.text((c.m, y), f"0{i}", c.display(40), VIOLET)
        y = max(y + 110, c.para((c.m + 90, y + 4), q, c.mono(30, 500), width=W - 2 * c.m - 90, fill=WHITE) + 40)
    c.hline(y + 10)
    c.para((c.m, y + 50), "Tu as les réponses ? Mes contacts sont sur simeon013.github.io", c.display(40, 500),
           fill=GREEN, protect=True)
    c.tear(470, 14, -26)
    c.tear(1150, 20, 30, color=GREEN, alpha=0.18)


SLIDES = [couverture] + [question(k) for k in range(5)] + [recap]
NOMS = ["01-couverture"] + [f"{k + 2:02d}-question-{k + 1}" for k in range(5)] + ["07-recap"]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, (dessiner, nom) in enumerate(zip(SLIDES, NOMS), 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{nom}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
