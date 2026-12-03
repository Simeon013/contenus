"""Vidéo avec voix : « Le bug de la semaine », des sections cachées avec `hidden` qui s'affichent quand même.

    python modeles/anim_bug_hidden.py voix       # génère la voix (un seul appel) et affiche les pauses
    python modeles/anim_bug_hidden.py apercu     # quelques images fixes par format
    python modeles/anim_bug_hidden.py            # les deux vidéos, puis le son
    python modeles/anim_bug_hidden.py son        # refait seulement le son

Sortie dans calendrier/2026-12-16-bug-hidden-css/ : bug-voix-4x5.mp4 (1080 × 1350) et bug-voix-9x16.mp4
(1080 × 1920, reel). Remplace le carrousel du 16/12 (Siméon, 03/12 : « 3 vidéos par semaine, convertis
mercredi et vendredi »). Style d'animation « terminal » : le code se tape caractère par caractère, curseur
compris ; ambiance sonore « studio » (la précédente vidéo, l'écran tactile, était en « réseau »), avec des
frappes de clavier pendant que le code s'écrit.
Le bug est vrai (admin du jeu de l'Avent) : l'attribut hidden ne fait qu'un display: none dans la feuille de
style du navigateur, la plus faible ; `.contenu { display: grid; }` passait devant. Correctif :
`[hidden] { display: none !important; }` (MDN, attribut global hidden).
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-16-bug-hidden-css"
NOM = "bug-voix"
VOIX = OUT / "voix-bug.wav"

TEXTES = [
    "J'avais caché six sections… et elles s'affichaient quand même. Voici le bug de la semaine.",
    "Pour l'admin de mon jeu de l'Avent, j'ai fait sept onglets. Un clic sur un onglet affiche sa section, et cache les autres, avec l'attribut hidden.",
    "Sauf que… les sept sections s'affichaient toutes, l'une sous l'autre. Comme si hidden ne servait à rien.",
    "En fait, hidden ne fait qu'une chose : il demande au navigateur un display none. Et cette règle-là est la plus faible de toutes.",
    "Or, dans mon CSS, j'avais écrit : point contenu, display grid. Mon style passe devant celui du navigateur… et display grid efface le display none.",
    "Le correctif tient en une ligne : crochet hidden, display none, important. Cette fois, un élément caché reste caché, quoi qu'il arrive.",
    "Retiens ça : si un élément caché reste visible, ouvre l'inspecteur, et cherche qui fixe display dessus. Et toi, c'était quoi ton bug le plus bête ?",
]

ETAPES = [
    ("Le contexte", "7 onglets, et l'attribut hidden pour cacher les sections inactives."),
    ("Le symptôme", "Les 7 sections s'affichent toutes, l'une sous l'autre."),
    ("Ce que fait hidden", "Un simple display: none, dans le style du navigateur : le plus faible."),
    ("La cause", "Mon .contenu { display: grid; } passe devant et l'efface."),
    ("Le correctif", "Une ligne : hidden doit toujours gagner."),
    ("Le réflexe", "Un élément caché reste visible ? Inspecteur, et cherche qui fixe display."),
]

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=300, bas=985, legende=1010, nom_px=38, texte_px=24),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=62, haut=450, bas=1400, legende=1440, nom_px=44, texte_px=28),
}

# Calage sur la voix : fins de paragraphes (voix.decouper) et fin de la voix. Valeurs provisoires
# données par voix.decouper (voix générée le 03/12).
DECALAGE = 0.5
PAUSES = [4.68, 12.21, 17.78, 24.07, 32.84, 39.89]
FIN_VOIX = 47.63
DEBUTS = [p + DECALAGE for p in PAUSES]
DUREE = FIN_VOIX + DECALAGE + 1.8
ONGLETS = ["Ensemble", "Joueurs", "Rétention", "Grilles", "Entraînement", "Classement", "Avis"]


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")


def _glitchs(n=3, graine=16):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(DEBUTS[0] + 1.0, DUREE - 2.0)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 8.0 for g in sortie):
            sortie.append(round(t, 2))
    return sorted(sortie)


GLITCHS = _glitchs()


def apparait(couleur, p):
    p = max(0.0, min(1.0, p))
    return tuple(int(c * p) for c in couleur)


def etape_de(t):
    return max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])


def progres(t, etape):
    """Avancement (0 à 1) dans l'étape en cours."""
    debut = DEBUTS[etape - 1] if etape else 0.0
    fin = DEBUTS[etape] if etape < len(DEBUTS) else FIN_VOIX + DECALAGE
    return max(0.0, min(1.0, (t - debut) / max(0.1, fin - debut)))


# ---------- les dessins ----------
def terminal(c, x0, y0, x1, titre, lignes, p, couleurs=None, taille=26):
    """Un éditeur sombre où les lignes se tapent l'une après l'autre (p : 0 à 1), curseur compris."""
    s = c.s
    pas = taille * 1.7
    h = 70 + pas * len(lignes) + 24
    c.d.rounded_rectangle(c._p(x0, y0, x1, y0 + h), radius=14 * s, fill=SURFACE, outline=LINE, width=2 * s)
    for k in range(3):
        c.d.ellipse(c._p(x0 + 22 + k * 22, y0 + 20, x0 + 34 + k * 22, y0 + 32), outline=LINE, width=2 * s)
    c.text((x0 + 104, y0 + 26), titre, c.mono(18), FAINT, anchor="lm")
    total = sum(len(l) for l in lignes)
    reste = int(total * p)
    y = y0 + 64
    f = c.mono(taille, 500)
    for n, ligne in enumerate(lignes):
        visible = ligne[:max(0, reste)]
        reste -= len(ligne)
        couleur = (couleurs or {}).get(n, TEXT)
        c.text((x0 + 28, y), visible, f, couleur)
        if 0 <= reste < 0 or (len(visible) < len(ligne) and len(visible) >= 0 and reste < 0):
            cx = x0 + 28 + c.length(visible, f)
            if int(p * 40) % 2 == 0 or p < 1:
                c.d.rectangle(c._p(cx + 2, y + 2, cx + 14, y + taille + 4), fill=GREEN)
            break
        y += pas
    c.protect(x0, y0, x1, y0 + h, pad=4)
    return y0 + h


def admin(c, x0, y0, x1, y1, n_visibles, actif=1, bon=True):
    """La page d'admin : une barre d'onglets, puis les sections affichées (une, ou plusieurs empilées)."""
    s = c.s
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=16 * s, fill=(4, 12, 9), outline=LINE, width=2 * s)
    x = x0 + 18
    f = c.mono(16, 500)
    for i, nom in enumerate(ONGLETS[:4]):
        l = c.length(nom, f) + 24
        on = i == actif
        c.d.rounded_rectangle(c._p(x, y0 + 18, x + l, y0 + 54), radius=9 * s, fill=(14, 60, 42) if on else None,
                              outline=GREEN if on else LINE, width=2 * s)
        c.text((x + l / 2, y0 + 36), nom, f, GREEN if on else MUTED, anchor="mm")
        x += l + 8
    if n_visibles <= 0:
        return
    yy = y0 + 74
    hauteur = min(120, (y1 - yy - 14) / n_visibles - 8)
    for k in range(n_visibles):
        nom = ONGLETS[actif] if k == 0 else ONGLETS[(actif + k) % 7]
        juste = bon or k == 0
        coul = GREEN if juste else RED
        c.d.rounded_rectangle(c._p(x0 + 18, yy, x1 - 18, yy + hauteur), radius=9 * s,
                              fill=(10, 34, 26) if juste else (40, 14, 14), outline=coul, width=2 * s)
        c.text((x0 + 36, yy + min(hauteur / 2, 28)), f"section « {nom} »", c.mono(17, 500), coul, anchor="lm")
        yy += hauteur + 8


def scene_intro(c, t):
    h0, h1 = F["haut"], F["bas"]
    n = 1 + int(6 * adoucir(t / 4.0))
    admin(c, c.m + 60, h0 + 10, W - c.m - 60, h1 - 60, n, bon=False)


def scene_contexte(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    y = terminal(c, c.m, h0, W - c.m, "admin.html", [
        '<section class="contenu">',
        '<section class="contenu" hidden>',
        '<section class="contenu" hidden>',
    ], adoucir(p / 0.7), couleurs={1: VIOLET_SOFT, 2: VIOLET_SOFT})
    admin(c, c.m + 120, y + 30, W - c.m - 120, h1, 1 if p > 0.75 else 0)


def scene_symptome(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    n = 1 + int(6 * adoucir(p / 0.6))
    admin(c, c.m + 40, h0, W - c.m - 40, h1 - 70, n, bon=False)
    if p > 0.65:
        c.cross(c.m + 50, h1 - 30, 20)
        c.text((c.m + 84, h1 - 30), "hidden ne cache rien", c.mono(F["texte_px"], 500), RED, anchor="lm")


def poids(c, x0, y, x1, titre, force, couleur, q):
    """Une barre de « force » : qui gagne la dispute sur display."""
    c.text((x0, y), titre, c.mono(20, 500), MUTED)
    c.d.rounded_rectangle(c._p(x0, y + 34, x1, y + 58), radius=12 * c.s, fill=(12, 26, 20))
    c.d.rounded_rectangle(c._p(x0, y + 34, x0 + max(24, (x1 - x0) * force * q), y + 58), radius=12 * c.s, fill=couleur)


def scene_hidden(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    y = terminal(c, c.m, h0, W - c.m, "feuille de style du navigateur", ['[hidden] { display: none; }'],
                 adoucir(p / 0.45), couleurs={0: MUTED})
    if p > 0.5:
        q = adoucir((p - 0.5) / 0.3)
        poids(c, c.m, y + 50, W - c.m, "FORCE DE LA RÈGLE", 0.12, RED, q)
        y = c.para((c.m, y + 140), "La plus faible de toutes : n'importe quel style du site passe devant.",
               c.mono(F["texte_px"]), fill=apparait(TEXT, q), width=W - 2 * c.m, leading=1.35)
        # l'ordre de priorité, en deux couches : le site au-dessus, le navigateur tout en bas
        r = adoucir((p - 0.7) / 0.2)
        if r > 0:
            y += 40
            for k, (texte, coul) in enumerate((("1. le style du site", GREEN), ("2. le style du navigateur", RED))):
                yy = y + k * 96
                c.d.rounded_rectangle(c._p(c.m + 60 * k, yy, W - c.m - 60 * k, yy + 80), radius=12 * c.s, fill=SURFACE,
                                      outline=apparait(coul, r), width=3 * c.s)
                c.text((c.m + 60 * k + 28, yy + 40), texte, c.mono(F["texte_px"], 500), apparait(coul, r), anchor="lm")
            c.text((W - c.m - 28, y + 40), "gagne", c.mono(20, 500), apparait(GREEN, r), anchor="rm")
            c.text((W - c.m - 88, y + 136), "perd", c.mono(20, 500), apparait(RED, r), anchor="rm")


def scene_cause(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    y = terminal(c, c.m, h0, W - c.m, "style.css", ['.contenu { display: grid; }'], adoucir(p / 0.4), couleurs={0: WHITE})
    if p > 0.45:
        q = adoucir((p - 0.45) / 0.3)
        y += 40
        moitie = (W - 2 * c.m) / 2 - 12
        for x0, titre, valeur, gagne in ((c.m, "NAVIGATEUR", "display: none", False), (c.m + moitie + 24, "STYLE.CSS", "display: grid", True)):
            coul = GREEN if gagne else RED
            c.d.rounded_rectangle(c._p(x0, y, x0 + moitie, y + 160), radius=14 * c.s, fill=SURFACE,
                                  outline=apparait(coul, q), width=3 * c.s)
            c.text((x0 + 24, y + 28), titre, c.mono(19, 500), apparait(MUTED, q))
            c.text((x0 + 24, y + 72), valeur, c.mono(28, 500), apparait(WHITE, q))
            if not gagne and p > 0.7:
                c.strike(x0 + 22, x0 + 24 + c.length(valeur, c.mono(28, 500)), y + 90)
            c.text((x0 + 24, y + 124), "gagne" if gagne else "perd", c.mono(22, 500), apparait(coul, q))


def scene_correctif(c, t, p):
    h0, h1 = F["haut"], F["bas"]
    y = terminal(c, c.m, h0, W - c.m, "style.css", ['/* hidden gagne, toujours */', '[hidden] { display: none !important; }'],
                 adoucir(p / 0.5), couleurs={0: FAINT, 1: GREEN}, taille=24)
    n = 7 if p < 0.6 else max(1, 7 - int(6 * adoucir((p - 0.6) / 0.25)))
    admin(c, c.m + 100, y + 30, W - c.m - 100, h1, n, bon=n == 1)


def scene_reflexe(c, t, p):
    h0 = F["haut"]
    points = [("1", "Un élément « caché » reste visible ?"), ("2", "Ouvre l'inspecteur du navigateur."),
              ("3", "Cherche qui fixe display sur cet élément.")]
    y = h0 + 10
    for k, (n, texte) in enumerate(points):
        q = adoucir((p - k * 0.18) / 0.15)
        if q <= 0:
            continue
        c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 110), radius=14 * c.s, fill=SURFACE, outline=apparait(GREEN, q), width=2 * c.s)
        c.text((c.m + 34, y + 55), n, c.display(48, 600), apparait(VIOLET_SOFT, q), anchor="lm")
        c.para((c.m + 100, y + 38), texte, c.mono(F["texte_px"] + 2, 500), fill=apparait(WHITE, q), width=W - 2 * c.m - 130)
        y += 130
    q = adoucir((p - 0.7) / 0.2)
    if q > 0:
        c.para((c.m, y + 30), "Et toi, ton bug le plus bête ?", c.display(42, 600), fill=apparait(VIOLET_SOFT, q), width=W - 2 * c.m)


SCENES = [scene_contexte, scene_symptome, scene_hidden, scene_cause, scene_correctif, scene_reflexe]


def image(t):
    etape = etape_de(t)
    p = progres(t, etape)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "LE BUG DE LA SEMAINE", f"{etape:02d}/06" if etape else "")
    c.tag((c.m, F["tag"]), "bug_de_la_semaine")
    c.para((c.m, F["titre"]), "hidden ne cachait rien", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    if etape == 0:
        scene_intro(c, t)
        c.para((c.m, F["legende"] + 10), "J'avais caché 6 sections. Elles s'affichaient quand même.",
               c.display(32, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        SCENES[etape - 1](c, t, p)
        nom, detail = ETAPES[etape - 1]
        u = t - DEBUTS[etape - 1]
        y = F["legende"]
        c.text((c.m, y), f"0{etape}", c.display(46), apparait(VIOLET, u / 0.3))
        c.text((c.m + 90, y + 4), nom, c.display(F["nom_px"]), apparait(WHITE, u / 0.3))
        c.para((c.m + 90, y + 18 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
               width=W - 2 * c.m - 90, fill=apparait(TEXT, (u - 0.15) / 0.35))
    for g in GLITCHS:
        if 0 <= t - g < 0.12:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(F["haut"], F["bas"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="enregistre-le" if etape == 6 else "")
    return c.render()


def frappes():
    """Les instants où le code se tape (étapes 1, 3, 4, 5) : des frappes de clavier, une sur deux lettres."""
    sortie = []
    for etape, part in ((1, 0.7), (3, 0.45), (4, 0.4), (5, 0.5)):
        debut = DEBUTS[etape - 1]
        fin = DEBUTS[etape] if etape < len(DEBUTS) else FIN_VOIX + DECALAGE
        d = (fin - debut) * part
        n = int(d / 0.13)
        sortie += [debut + k * d / n for k in range(n)]
    return sortie


def bande_son(sortie):
    import numpy as np
    import son
    import voix as v
    effets = [(g, son.glitch(duree=0.12, graine=n) * 0.6) for n, g in enumerate(GLITCHS, 1)]
    effets += [(t, son.touche(graine=k) * 0.35) for k, t in enumerate(frappes())]
    effets += [(DEBUTS[1] + 0.6 * (DEBUTS[2] - DEBUTS[1]), son.glitch(duree=0.14, graine=7)),
               (DEBUTS[3] + 0.45 * (DEBUTS[4] - DEBUTS[3]), son.blip(56, 0.2)),
               (DEBUTS[4] + 0.85 * (DEBUTS[5] - DEBUTS[4]), son.reussite())]
    effets = [(t, e * 0.5) for t, e in effets]
    voix = v.charger(VOIX, son.TAUX)
    voix *= 0.8 / (np.abs(voix).max() or 1) / son.EFFETS
    effets.append((DECALAGE, voix))
    db = son.MUSIQUE_DB
    son.MUSIQUE_DB = db - 9
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="studio"), effets)
    son.MUSIQUE_DB = db
    son.ecrire_wav(sortie, piste)
    return sortie


def sonoriser():
    import son
    wav = bande_son(OUT / "bande-son.wav")
    for nom in FORMATS:
        son.ajouter_son(OUT / f"{NOM}-{nom}.mp4", wav)
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    mode = sys.argv[1:]
    if mode == ["voix"]:
        import voix as v
        (OUT / "voix-bug.txt").write_text("\n\n".join(TEXTES) + "\n", encoding="utf-8")
        v.generer(TEXTES, VOIX)
        print("pauses :", v.decouper(VOIX, TEXTES), "durée :", round(v.duree(VOIX), 2))
        sys.exit()
    if mode == ["son"]:
        sonoriser()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if mode == ["apercu"]:
            instants = [3.5] + [d + (DEBUTS[k + 1] - d if k + 1 < len(DEBUTS) else 8) * 0.9 for k, d in enumerate(DEBUTS)]
            for n, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{n:02d}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE:.1f} s)")
    if mode != ["apercu"]:
        sonoriser()
