"""Post léger du samedi : la coupure juste avant d'envoyer (BD en 3 cases).

    python modeles/humour_coupure_avant_envoi.py

Sortie : calendrier/2026-12-12-humour-coupure-avant-envoi/visuel.png (1080 × 1350).
Ce qui arrive à tout le monde, qu'il s'agisse d'une coupure de courant ou d'une connexion qui lâche (précision
de Siméon : pas de « délestage », on parle de coupure pour tout le monde, sans accuser personne).
Écran et têtes repris des BD précédentes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, RED, ROOT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from humour_mot_de_passe_oublie import ecran  # noqa: E402
from humour_reunion_connexion import case, tete  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-12-humour-coupure-avant-envoi"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H)
    c.header(70, "LA VIE EN LIGNE")
    c.tag((c.m, 160), "juste_avant_d_envoyer")
    c.para((c.m, 210), "Juste avant d'envoyer…", c.display(58), fill=WHITE, leading=1.1, glitch=True,
           slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    hc = 280
    ys = [330, 330 + hc + 22, 330 + 2 * (hc + 22)]
    ex0 = x0 + 300

    y = ys[0]
    case(c, y, y + hc, 1)
    tete(c, x0 + 150, y + 130, 62, "parle", WHITE)
    c.text((x0 + 150, y + 228), "2 h de travail", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Le dossier de candidature", "12 pages sur 12", "Tout est rempli. Il ne reste qu'à envoyer.", GREEN, "Envoyer")

    y = ys[1]
    case(c, y, y + hc, 2)
    tete(c, x0 + 150, y + 130, 62, "attend", WHITE)
    c.text((x0 + 150, y + 228), "le clic", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Envoi en cours…", "Connexion perdue", "Le courant ou le réseau vient de lâcher.", RED, "Réessayer")

    y = ys[2]
    case(c, y, y + hc, 3)
    tete(c, x0 + 150, y + 130, 62, "grimace", WHITE)
    c.text((x0 + 150, y + 228), "le retour", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "La page a expiré", "Page 1 sur 12", "Tout ce que tu avais saisi est effacé.", VIOLET_SOFT, "Recommencer")

    c.tear(ys[1] - 12, 8, -22)
    c.tear(ys[2] - 12, 8, 22, color=GREEN, alpha=0.2)
    c.footer(H - 70, right="tag celui à qui c'est arrivé")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
