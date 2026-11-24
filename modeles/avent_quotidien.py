"""Le post quotidien du jeu de l'Avent « Les guirlandes » (simeon013.github.io/avent), du 1er au 25 décembre.

    python modeles/avent_quotidien.py 4 --grilles /hors/du/depot/grilles.json [--podium podium.json]
    # crée calendrier/2026-12-04-avent-jour-04/

Les vraies grilles sont secrètes (table privée avent_grilles de Supabase) : la routine du matin les exporte dans un
fichier HORS du dépôt et le passe avec --grilles. Le post ne montre que la solution d'hier, une fois son classement
fermé (6 h), et la grille du jour, vide.

Toujours le même modèle, pour qu'on le reconnaisse au premier coup d'œil :
- en haut, le bandeau « LE JEU DE L'AVENT · JOUR n/24 » ;
- à gauche, la grille d'hier résolue (sa solution) ; à droite, la grille du jour, vide ;
- le podium d'hier n'apparaît que s'il y a eu au moins 3 vrais joueurs classés (jamais de lutins, jamais
  Siméon : le classement les écarte déjà). Sinon, on montre seulement la solution, sans parler de classement.
Le 1er décembre, pas de veille : la grille du jour seule, avec la règle. Le 25 : la solution du 24 et le mot de fin.

Le podium vient de la routine du matin (6 h 07, juste après la fermeture du classement de la veille) : un fichier
JSON [{"nom": "Awa", "temps_ms": 38200}, ...]. Le post part à 7 h, tous les jours à la même heure.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from avent_coulisses import OR, ROUGE_BOULE, grille  # noqa: E402
from content_kit import GREEN, MUTED, ROOT, TEXT, WHITE, Canvas  # noqa: E402

CAL = ROOT / "calendrier"
LIEN = "simeon013.github.io/avent"
HEURE = "07:00"
PODIUM_MINIMUM = 3          # en dessous, on ne parle pas de classement


GRILLES = {}


def charger_grilles():
    return GRILLES


def fmt(ms):
    s = round(ms / 1000)
    return f"{s // 60}:{s % 60:02d}"


def dossier(jour):
    return CAL / f"2026-12-{jour:02d}-avent-jour-{jour:02d}"


def podium_valable(podium):
    return podium if podium and len(podium) >= PODIUM_MINIMUM else None


def visuel(jour, podium=None, format_story=False):
    G = charger_grilles()
    W, H = (1080, 1920) if format_story else (1080, 1350)
    c = Canvas(W, H)
    dy = 130 if format_story else 0
    c.header(70, "LE JEU DE L'AVENT", page=f"JOUR {min(jour, 24)}/24")
    podium = podium_valable(podium)

    if jour == 1:                       # pas de veille : la grille du jour, en grand, et la règle
        niv = G[1]
        c.tag((c.m, 150 + dy), "jour 1")
        c.para((c.m, 200 + dy), "La première grille est ouverte", c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
        taille = 600
        y0 = 400 + dy * 2
        grille(c, (W - taille) / 2, y0, taille, niv)
        y = y0 + taille + 50
        for i, texte in enumerate(["Relie l'éclair à l'étoile d'un seul trait,", "en passant par toutes les cases.",
                                   "Demain, les boules de Noël arrivent."]):
            c.text((c.m, y + i * 40), texte, c.mono(25), TEXT if i < 2 else MUTED)
    else:
        hier, auj = G[jour - 1], (G[jour] if jour <= 24 else None)
        c.tag((c.m, 150 + dy), f"jour {jour}" if auj else "c'est fini")
        titre = auj["titre"] if auj else "Merci d'avoir joué"
        c.para((c.m, 200 + dy), titre, c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
        y0 = (700 if format_story else 470)
        taille = (440 if format_story else 420) if auj else 560
        colonnes = [("Hier", f"la solution du jour {jour - 1}", MUTED, hier, True)]
        if auj:
            colonnes.append(("Aujourd'hui", f"{auj['w']} × {auj['h']}, à toi", GREEN, auj, False))
        for k, (t, sous, couleur, niv, solution) in enumerate(colonnes):
            x0 = c.m + k * (W - 2 * c.m - taille) if auj else (W - taille) / 2
            c.text((x0, y0 - 74), t, c.display(34, 700), couleur)
            c.text((x0, y0 - 32), sous, c.mono(21), MUTED)
            grille(c, x0, y0, taille, niv, chemin=niv["solution"] if solution else None)
        y = y0 + taille + 60
        if podium:
            c.text((c.m, y), "Le podium d'hier", c.display(30, 700), WHITE)
            for i, p in enumerate(podium[:3]):
                c.text((c.m, y + 52 + i * 42), f"{i + 1}.  {p['nom']}", c.mono(26, 500), [OR, TEXT, TEXT][i])
                c.text((W - c.m, y + 52 + i * 42), fmt(p["temps_ms"]), c.mono(26, 500), MUTED, anchor="ra")
            y += 52 + 3 * 42 + 50
        if (not podium or format_story) and auj:      # la règle en rappel, là où il reste de la place
            for i, (rond, t) in enumerate([(ROUGE_BOULE, "boule rouge : le fil tourne"), (OR, "boule dorée : le fil va tout droit")]):
                c.d.ellipse(c._p(c.m, y + i * 46 + 4, c.m + 26, y + i * 46 + 30), fill=rond)
                c.text((c.m + 44, y + i * 46), t, c.mono(25), TEXT)
    c.footer(H - 60, left=LIEN, right="à toi de jouer" if jour <= 24 else "à l'année prochaine")
    c.save(dossier(jour) / ("story.png" if format_story else "visuel.png"))


def texte(jour, podium=None):
    G = charger_grilles()
    podium = podium_valable(podium)
    if jour == 1:
        return (f"Jour 1/24 du jeu de l'Avent : la première grille est ouverte.\n\n"
                f"Relie l'éclair à l'étoile d'un seul trait, en passant par toutes les cases. Une nouvelle grille chaque matin.\n\n{LIEN}")
    bravo = ""
    if podium:
        a, b, c = (p["nom"] for p in podium[:3])
        bravo = f"Hier, bravo à {a} ({fmt(podium[0]['temps_ms'])}), {b} et {c}.\n\n"
    if jour == 25:
        return (f"C'est fini : voici la solution de la dernière grille.\n\n{bravo}"
                f"Merci à tous ceux qui ont joué. Les grilles restent en ligne : {LIEN}")
    return f"Jour {jour}/24 du jeu de l'Avent : « {G[jour]['titre']} ».\n\n{bravo}La grille du jour : {LIEN}"


def creer(jour, podium=None):
    d = dossier(jour)
    d.mkdir(parents=True, exist_ok=True)
    visuel(jour, podium)
    visuel(jour, podium, format_story=True)
    corps = texte(jour, podium).replace("\n", "\n    ")
    titre = "c'est fini (solution du jour 24)" if jour == 25 else f"jour {jour}/24"
    (d / "post.yml").write_text(
        f"date: 2026-12-{jour:02d} {HEURE}\n"
        f"titre: Jeu de l'Avent — {titre}\n"
        f"pilier: coulisses\n\n"
        f"instagram:\n  type: story\n  medias: [story.png]\n\n"
        f"threads:\n  medias: [visuel.png]\n  texte: |\n    {corps}\n", encoding="utf-8")
    return d


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("jours", nargs="+", type=int)
    a.add_argument("--grilles", required=True, help="JSON secret hors du dépôt : [{jour, grille…, solution}, …]")
    a.add_argument("--podium", help="JSON : [{nom, temps_ms}, …] des vrais joueurs classés de la veille")
    args = a.parse_args()
    if Path(args.grilles).resolve().is_relative_to(ROOT.resolve()):
        sys.exit("les grilles secrètes ne doivent jamais être dans le dépôt")
    GRILLES.update({n["jour"]: n for n in json.loads(Path(args.grilles).read_text())})
    podium = json.loads(Path(args.podium).read_text()) if args.podium else None
    for j in args.jours:
        print(creer(j, podium))
