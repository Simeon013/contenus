"""Étude de cas : la refonte du site de Layers-Tec, racontée par sa démarche.

    python modeles/etude_layers_tec.py

Sortie : 8 slides 1080 × 1350 et un PDF, dans calendrier/2026-10-14-refonte-layers-tec/.
Chiffres tirés de l'historique du dépôt layer-technology/layers-tec (commits du 23 au
25/09/2026), où chacun est mesuré. Les failles corrigées restent décrites en termes
généraux : on ne publie pas le détail d'anciennes failles, même fermées.
Les captures (sources/layers-tec/) viennent des deux versions du site lancées en local
(avant : commit cfe4193 ; après : main), sur un écran de téléphone de 390 px.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, WHITE, Canvas  # noqa: E402

SOURCES = ROOT / "sources" / "layers-tec"
OUT = ROOT / "calendrier" / "2026-10-14-refonte-layers-tec"
W, H = 1080, 1350
TOTAL = 8


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LAYERS-TEC · LA REFONTE", f"{i:02d}/{TOTAL:02d}")
    return c


def avant_apres(c, y, avant, apres, legende):
    """Deux valeurs face à face : l'ancienne barrée en rouge, la nouvelle en vert."""
    lignes = c.wrap(legende, c.mono(24), W - 2 * c.m - 72)
    hauteur = 124 + len(lignes) * 24 * 1.45 + 26
    c.box(c.m, y, W - c.m, y + hauteur, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + hauteur, pad=4)
    f = c.display(64)
    c.text((c.m + 36, y + 30), avant, f, MUTED)
    c.strike(c.m + 30, c.m + 42 + c.length(avant, f), y + 70)
    c.arrow(c.m + 70 + c.length(avant, f), y + 70, length=50, fill=GREEN)
    c.text((c.m + 150 + c.length(avant, f), y + 30), apres, f, GREEN)
    c.para((c.m + 36, y + 124), legende, c.mono(24), width=W - 2 * c.m - 72, fill=TEXT)
    return y + hauteur


def accroche(c):
    c.tag((c.m, 170), "étude_de_cas")
    c.glitch_slice((c.m - 4, 230), "4,2 Mo", c.display(170), dx=22, band=(0.46, 0.58), offset=7)
    c.arrow(c.m + 20, 470, length=80, fill=GREEN)
    c.glitch((c.m + 130, 420), "100 Ko", c.display(110), fill=GREEN, offset=6)
    y = c.para((c.m, 600), "On a refait le site de Layers-Tec. Voici la démarche, sans jargon.",
               c.display(46, 500), fill=WHITE, leading=1.2, protect=True)
    c.para((c.m, y + 30), "Le poids de la page d'accueil, avant et après.", c.mono(24), fill=MUTED)
    c.tear(560, 16, -26)
    c.tear(1100, 20, 26, color=GREEN, alpha=0.2)


def pourquoi(c):
    c.tag((c.m, 170), "pourquoi")
    y = c.para((c.m, 226), "Le site tournait sur un thème acheté. Et ça se voyait.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y += 40
    for ligne in [
        "Lourd : 60 fichiers à charger pour la page d'accueil. Long en 3G.",
        "Des chiffres de démonstration jamais remplacés («\u00a0100\u00a0% satisfaction\u00a0»).",
        "Des failles de sécurité dans le code et ses dépendances.",
        "Des pages qui ne se ressemblaient pas entre elles.",
    ]:
        c.cross(c.m, y + 8, 22)
        y = c.para((c.m + 48, y), ligne, c.mono(27), width=W - 2 * c.m - 48) + 26
    c.tear(y + 40, 20, -26)


def ecrans(c):
    c.tag((c.m, 170), "avant_après")
    y = c.para((c.m, 226), "La première impression.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 10), "Le haut de la page d'accueil, sur un téléphone.", c.mono(27), fill=TEXT) + 50
    largeur, ecart = 400, W - 2 * c.m - 2 * 400
    for i, (nom, fichier, couleur) in enumerate([("AVANT", "avant-mobile.png", MUTED), ("APRÈS", "apres-mobile.png", GREEN)]):
        x = c.m + i * (largeur + ecart)
        c.text((x, y), nom, c.mono(24, 500), couleur)
        c.shot(SOURCES / fichier, x + 10, y + 56, largeur - 20, h=H - 250 - (y + 56), glitch=i == 1)
    c.tear(H - 200, 16, 24, color=GREEN, alpha=0.2)


def fondations(c):
    c.tag((c.m, 170), "étape_1_les_fondations")
    y = c.para((c.m, 226), "On répare les fondations avant de repeindre.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = avant_apres(c, y + 50, "57", "3", "alertes de sécurité dans les briques du site, après leur mise à jour. Les 3 restantes demandent un changement de version majeur, prévu à part.")
    y += 30
    for ligne in ["Les failles du site fermées.", "Des tests automatiques, lancés à chaque changement."]:
        c.check(c.m, y + 6, 24)
        y = c.para((c.m + 48, y), ligne, c.mono(27), width=W - 2 * c.m - 48) + 22
    c.tear(y + 40, 16, 24, color=GREEN, alpha=0.2)


def legerete(c):
    c.tag((c.m, 170), "étape_2_alléger")
    y = c.para((c.m, 226), "Moins à télécharger, un site qui s'ouvre vite.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = avant_apres(c, y + 40, "60", "8", "fichiers à charger pour la page d'accueil : le thème chargeait tout, partout.")
    y = avant_apres(c, y + 24, "206 Ko", "7 Ko", "par image de couverture, servie au bon format (WebP) et à la bonne taille pour chaque écran.")
    c.tear(y + 40, 18, -26)


def couches(c):
    c.tag((c.m, 170), "étape_3_la_cohérence")
    y = c.para((c.m, 226), "Layers, ça veut dire «\u00a0couches\u00a0».", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 10), "Alors chaque service est présenté comme une couche d'un même ensemble.",
               c.mono(27), fill=TEXT) + 40
    # pile de couches, comme sur le nouveau site
    for i, (nom, couleur) in enumerate([("Sites web", GREEN), ("Applications", VIOLET), ("Réseaux sociaux", GREEN),
                                        ("Serveurs et cloud", VIOLET), ("Cybersécurité", GREEN)]):
        x0, yy = c.m + i * 26, y + i * 76
        c.box(x0, yy, x0 + 560, yy + 60, outline=couleur, fill=SURFACE)
        c.text((x0 + 24, yy + 30), nom, c.mono(24, 500), couleur, anchor="lm")
    c.protect(c.m, y, c.m + 700, y + 5 * 76, pad=6)
    c.text((c.m + 700, y + 150), "…14 services", c.mono(24), MUTED)
    y += 5 * 76 + 40
    for ligne in ["9 pages de services, 1 seul gabarit.", "Des textes réécrits : phrases courtes, aucun chiffre sans source."]:
        c.check(c.m, y + 6, 24)
        y = c.para((c.m + 48, y), ligne, c.mono(26), width=W - 2 * c.m - 48) + 18


def tester(c):
    c.tag((c.m, 170), "étape_4_tester_puis_basculer")
    y = c.para((c.m, 226), "Jamais de travaux sur le site en ligne.", c.display(62),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y += 40
    etapes = [
        ("Un site de test", "sur une adresse à part, caché de Google et protégé par mot de passe"),
        ("Vérifié page par page", "12 pages, sur téléphone, tablette et ordinateur"),
        ("Une sauvegarde", "de la base juste avant la mise en ligne"),
        ("Rien de cassé", "les anciennes adresses redirigent vers les nouvelles"),
    ]
    for i, (titre, detail) in enumerate(etapes, 1):
        c.text((c.m, y), f"0{i}", c.display(44), VIOLET)
        c.text((c.m + 90, y + 2), titre, c.display(34), WHITE)
        y = c.para((c.m + 90, y + 52), detail, c.mono(25), width=W - 2 * c.m - 90, fill=TEXT) + 30
    c.tear(y + 20, 18, -26)


def resultat(c):
    c.globe(W - 190, 930, 210)  # au-dessus du pied de page
    c.tear(880, 22, -30)
    c.tag((c.m, 170), "le_résultat")
    y = c.para((c.m, 226), "Un site rapide, sûr, et qui dit vrai.", c.display(72),
               fill=WHITE, leading=1.1, glitch=True, slice=1)
    y = c.para((c.m, y + 30), "En ligne depuis le 25 septembre 2026 : layers-tec.com", c.mono(28, 500), fill=GREEN) + 50
    c.para((c.m, y), "Et le tien ? S'il est lent, lourd ou plus à jour, parlons-en.", c.display(40, 500),
           width=680, fill=WHITE, leading=1.25, protect=True)


SLIDES = [accroche, pourquoi, ecrans, fondations, legerete, couches, tester, resultat]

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
