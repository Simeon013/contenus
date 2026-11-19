"""Post léger du samedi : « Ça marche sur mon PC. », en BD de 3 cases.

    python modeles/humour_ca_marche_sur_mon_pc.py

Sortie : calendrier/2026-11-28-humour-ca-marche-sur-mon-pc/visuel.png (1080 × 1350).
Mise en page « BD en 3 cases » : dans chaque case, un écran redessiné dans la DA (aucun vrai
site) et une tête qui réagit. Écran et têtes repris de humour_mot_de_passe_oublie.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, MUTED, RED, ROOT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402
from humour_mot_de_passe_oublie import ecran  # noqa: E402
from humour_reunion_connexion import case, tete  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-28-humour-ca-marche-sur-mon-pc"
W, H = 1080, 1350


def visuel():
    c = Canvas(W, H)
    c.header(70, "VIE DE DEV")
    c.tag((c.m, 160), "ça_marche_sur_mon_pc")
    c.para((c.m, 210), "« Ça marche sur mon PC. »", c.display(58), fill=WHITE, leading=1.1, glitch=True,
           slice=0, width=W - 2 * c.m)
    x0, x1 = c.m, W - c.m
    hc = 280
    ys = [330, 330 + hc + 22, 330 + 2 * (hc + 22)]
    ex0 = x0 + 300

    # case 1 : chez le développeur, tout va bien
    y = ys[0]
    case(c, y, y + hc, 1)
    tete(c, x0 + 150, y + 130, 62, "parle", WHITE)
    c.text((x0 + 150, y + 228), "le dev", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Sur mon PC", "Tests : 48 / 48", "Tout fonctionne. Je livre.", GREEN, "Mettre en ligne")

    # case 2 : chez le client, le jour de la mise en ligne
    y = ys[1]
    case(c, y, y + hc, 2)
    tete(c, x0 + 150, y + 130, 62, "attend", WHITE)
    c.text((x0 + 150, y + 228), "le client", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "Le site, en ligne", "Erreur 500", "Une erreur est survenue. Réessaie plus tard.", RED, "Réessayer")

    # case 3 : la chute
    y = ys[2]
    case(c, y, y + hc, 3)
    tete(c, x0 + 150, y + 130, 62, "grimace", WHITE)
    c.text((x0 + 150, y + 228), "le dev", c.mono(20), MUTED, anchor="mm")
    ecran(c, ex0, y + 26, x1 - 30, "La solution du dev", "On lui livre mon PC.", "Puisque ça marche dessus…", VIOLET_SOFT, "Emballer")

    c.tear(ys[1] - 12, 8, -22)
    c.tear(ys[2] - 12, 8, 22, color=GREEN, alpha=0.2)
    c.footer(H - 70, right="tag le dev qui l'a déjà dit")
    return c.save(OUT / "visuel.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    visuel()
    print(f"{(OUT / 'visuel.png').relative_to(ROOT)}")
