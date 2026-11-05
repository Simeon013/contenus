"""Post léger du samedi : le mot de passe oublié, en BD de 3 cases.

    python modeles/humour_mot_de_passe_oublie.py

Sortie : calendrier/2026-11-14-humour-mot-de-passe-oublie/visuel.png (1080 × 1350).
Mise en page « BD en 3 cases » : dans chaque case, l'écran de connexion (redessiné dans la
DA, aucun vrai site) et ta tête qui réagit. Têtes reprises de humour_reunion_connexion.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from humour_reunion_connexion import case, tete  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-14-humour-mot-de-passe-oublie"
W, H = 1080, 1350


def ecran(c, x0, y0, x1, titre, champ, message, couleur_message, bouton):
    """Un mini formulaire : titre, champ de saisie, message sous le champ, bouton."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y0 + 236), radius=16 * c.s, fill=(8, 28, 20), outline=LINE, width=2 * c.s)
    c.text((x0 + 26, y0 + 22), titre, c.mono(21, 500), MUTED)
    c.d.rectangle(c._p(x0 + 26, y0 + 60, x1 - 26, y0 + 110), outline=couleur_message, width=2 * c.s)
    c.text((x0 + 42, y0 + 85), champ, c.mono(24, 500), WHITE, anchor="lm")
    fin = c.para((x0 + 26, y0 + 120), message, c.mono(20, 500), fill=couleur_message, width=x1 - x0 - 52, leading=1.3)
    yb = max(y0 + 178, fin + 8)
    c.d.rounded_rectangle(c._p(x0 + 26, yb, x0 + 230, yb + 38), radius=10 * c.s, fill=(10, 52, 36))
    c.text((x0 + 128, yb + 19), bouton, c.mono(19, 500), GREEN, anchor="mm")


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE NUMÉRIQUE")
    c.tag((c.m, 160), "mot_de_passe_oublié")
    c.para((c.m, 210), "Le mot de passe oublié.", c.display(58), fill=WHITE, leading=1.1, glitch=True,
           slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    hc = 280
    ys = [330, 330 + hc + 22, 330 + 2 * (hc + 22)]
    ex0 = x0 + 300

    # case 1 : trois essais, trois refus
    y = ys[0]
    case(c, y, y + hc, 1)
    tete(c, x0 + 150, y + 130, 62, "attend", WHITE)
    c.text((x0 + 150, y + 228), "3e essai", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Connexion", "••••••••••", "Mot de passe incorrect. (3 essais)", RED, "Se connecter")

    # case 2 : tu cliques sur « oublié » et tu en choisis un nouveau, plein d'espoir
    y = ys[1]
    case(c, y, y + hc, 2)
    tete(c, x0 + 150, y + 130, 62, "parle", WHITE)
    c.text((x0 + 150, y + 228), "« bon, un nouveau »", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Mot de passe oublié", "Soleil2024!", "Choisis ton nouveau mot de passe.", VIOLET_SOFT, "Valider")

    # case 3 : la chute
    y = ys[2]
    case(c, y, y + hc, 3)
    tete(c, x0 + 150, y + 130, 62, "grimace", WHITE)
    c.text((x0 + 150, y + 228), "toi", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Mot de passe oublié", "Soleil2024!",
          "Le nouveau mot de passe ne peut pas être identique à l'ancien.", RED, "Valider")

    c.tear(ys[1] - 12, 8, -22)
    c.tear(ys[2] - 12, 8, 22, color=GREEN, alpha=0.2)
    c.footer(H - 70, right="tag celui à qui c'est arrivé")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
