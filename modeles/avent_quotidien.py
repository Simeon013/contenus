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
JSON [{"nom": "Awa", "temps_ms": 38200}, ...]. Le post part à 7 h jusqu'au 13 décembre ; à partir du lundi 14, il part à
8 h 30 en semaine (test demandé par Siméon le 13/12), sauf si le post principal du matin part déjà vers 8 h 30 ;
il reste à 7 h le week-end, seul créneau du matin ce jour-là.
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from avent_coulisses import OR, ROUGE_BOULE, grille  # noqa: E402
from content_kit import GREEN, MUTED, ROOT, TEXT, WHITE, Canvas  # noqa: E402

CAL = ROOT / "calendrier"
LIEN = "simeon013.github.io/avent"
HEURE = "07:00"            # week-end, et tous les jours jusqu'au 13 décembre
HEURE_SEMAINE = "08:30"    # du lundi au vendredi, à partir du 14 décembre (test de Siméon, 13/12)


def heure(jour: int) -> str:
    """L'heure du post du jour : 8 h 30 en semaine à partir du 14 décembre, 7 h sinon.

    Si un autre post part déjà à moins d'une heure de 8 h 30 ce jour-là (le post principal du matin), on garde 7 h :
    deux posts Threads à quelques minutes d'écart se font concurrence (docs/routine-hebdo.md)."""
    if jour < 14 or date(2026, 12, jour).weekday() >= 5:
        return HEURE
    for autre in (ROOT / "calendrier").glob(f"2026-12-{jour:02d}-*/post.yml"):
        if "avent-jour" in autre.parent.name:
            continue
        m = re.search(r"^date:\s*\S+\s+(\d{1,2}):(\d{2})", autre.read_text(encoding="utf-8"), re.M)
        if m and abs(int(m[1]) * 60 + int(m[2]) - (8 * 60 + 30)) < 60:
            return HEURE
    return HEURE_SEMAINE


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


def grille_cachee(c, x0, y0, taille, w, h, jour):
    """Aperçu sans rien dévoiler : la taille de la grille, des cases vides, et la date d'ouverture."""
    from avent_coulisses import CASE
    pas = taille / max(w, h)
    ox, oy = x0 + (taille - pas * w) / 2, y0 + (taille - pas * h) / 2
    for y in range(h):
        for x in range(w):
            c.d.rounded_rectangle(c._p(ox + x * pas + pas * .05, oy + y * pas + pas * .05, ox + (x + 1) * pas - pas * .05, oy + (y + 1) * pas - pas * .05),
                                  radius=int(pas * .15 * c.s), fill=CASE)
    c.d.rounded_rectangle(c._p(x0 + taille * .12, y0 + taille * .4, x0 + taille * .88, y0 + taille * .6), radius=14 * c.s, fill=(5, 11, 14))
    c.text((x0 + taille / 2, y0 + taille / 2), f"secrète jusqu'au {jour} déc.", c.mono(20, 500), MUTED, anchor="mm")


def appel(c, y, jour):
    """Le bandeau d'appel en bas du visuel : où jouer et la règle du classement."""
    W = c.w
    c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 96), radius=16 * c.s, outline=GREEN, width=2 * c.s)
    if jour <= 24:
        l1, l2 = "Un seul essai compte, classé jusqu'à demain 6 h", "Joue sur " + LIEN
    else:
        l1, l2 = "Les 24 grilles restent jouables pour le plaisir", LIEN
    c.text((c.m + 28, y + 22), l1, c.mono(24, 500), WHITE)
    c.text((c.m + 28, y + 56), l2, c.mono(24, 500), GREEN)


def visuel(jour, podium=None, format_story=False, secret=False):
    """`secret` : aperçu pour l'app de calendrier, sans aucune grille (elles restent secrètes jusqu'à leur jour)."""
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
        taille = 520 if not format_story else 600
        y0 = 400 + dy * 2
        if secret:
            grille_cachee(c, (W - taille) / 2, y0, taille, niv["w"], niv["h"], 1)
        else:
            grille(c, (W - taille) / 2, y0, taille, niv)
        y = y0 + taille + 50
        for i, texte in enumerate(["Relie l'éclair à l'étoile d'un seul trait,", "en passant par toutes les cases.",
                                   "Demain, les boules de Noël arrivent."]):
            c.text((c.m, y + i * 40), texte, c.mono(25), TEXT if i < 2 else MUTED)
        fin = y + 3 * 40
    else:
        hier, auj = G[jour - 1], (G[jour] if jour <= 24 else None)
        c.tag((c.m, 150 + dy), f"jour {jour}" if auj else "c'est fini")
        titre = auj["titre"] if auj else "Merci d'avoir joué"
        c.para((c.m, 200 + dy), titre, c.display(58), fill=WHITE, leading=1.08, glitch=True, slice=0, width=W - 2 * c.m)
        y0 = (700 if format_story else 470)
        taille = (440 if format_story else 420) if auj else (560 if format_story else 400)
        colonnes = [("Hier", f"la solution du jour {jour - 1}", MUTED, hier, True)]
        if auj:
            colonnes.append(("Aujourd'hui", f"{auj['w']} × {auj['h']}, à toi", GREEN, auj, False))
        for k, (t, sous, couleur, niv, solution) in enumerate(colonnes):
            x0 = c.m + k * (W - 2 * c.m - taille) if auj else (W - taille) / 2
            c.text((x0, y0 - 74), t, c.display(34, 700), couleur)
            c.text((x0, y0 - 32), sous, c.mono(21), MUTED)
            if secret:
                grille_cachee(c, x0, y0, taille, niv["w"], niv["h"], niv["jour"])
            else:
                grille(c, x0, y0, taille, niv, chemin=niv["solution"] if solution else None)
        y = y0 + taille + 60
        fin = y - 20
        if podium:
            c.text((c.m, y), "Le podium d'hier", c.display(30, 700), WHITE)
            for i, p in enumerate(podium[:3]):
                c.text((c.m, y + 52 + i * 42), f"{i + 1}.  {p['nom']}", c.mono(26, 500), [OR, TEXT, TEXT][i])
                c.text((W - c.m, y + 52 + i * 42), fmt(p["temps_ms"]), c.mono(26, 500), MUTED, anchor="ra")
            y += 52 + 3 * 42 + 50
            fin = y - 30
        if (not podium or format_story) and auj:      # la règle en rappel, là où il reste de la place
            for i, (rond, t) in enumerate([(ROUGE_BOULE, "boule rouge : le fil tourne"), (OR, "boule dorée : le fil va tout droit")]):
                c.d.ellipse(c._p(c.m, y + i * 46 + 4, c.m + 26, y + i * 46 + 30), fill=rond)
                c.text((c.m + 44, y + i * 46), t, c.mono(25), TEXT)
            fin = y + 2 * 46
    appel(c, min(fin + 40, H - 205), jour)       # juste sous le contenu, jamais sur le pied de page
    c.footer(H - 60, left=LIEN, right="à toi de jouer" if jour <= 24 else "à l'année prochaine")
    c.save(dossier(jour) / ("story.png" if format_story else "visuel.png"))


def apercus_secrets(dest_dir):
    """Les 25 posts tels qu'ils seront, mais sans aucune grille : pour l'app de calendrier (dépôt public)."""
    import json as _j
    titres = {n["jour"]: dict(n) for n in _j.loads((ROOT / "assets" / "avent" / "titres.json").read_text())}
    GRILLES.clear(); GRILLES.update(titres)
    global dossier
    ancien = dossier
    dossier = lambda j: Path(dest_dir) / f"jour-{j:02d}"  # noqa: E731
    try:
        for j in range(1, 26):
            dossier(j).mkdir(parents=True, exist_ok=True)
            visuel(j, secret=True); visuel(j, format_story=True, secret=True)
            yield j, dossier(j), texte(j)
    finally:
        dossier = ancien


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
        f"date: 2026-12-{jour:02d} {heure(jour)}\n"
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
