"""Illustration animée : ce qui se passe quand tu tapes une adresse web, en 5 étapes.

    python modeles/anim_adresse_web.py            # les deux vidéos, avec le son
    python modeles/anim_adresse_web.py apercu     # une image fixe par étape et par format

Sortie dans calendrier/2026-10-28-anim-adresse-web/ (environ 38 s) :
adresse-web-4x5.mp4 (1080 × 1350, LinkedIn) et adresse-web-9x16.mp4 (1080 × 1920, reel
Instagram et Threads ; rien d'important dans le bas, caché par l'interface des reels).

Le déroulé suit MDN (How the web works, DNS) : le navigateur demande au DNS l'adresse IP
du nom, envoie sa requête au serveur, reçoit la réponse en paquets qui peuvent arriver
dans le désordre, les remet dans l'ordre et affiche la page ; l'adresse IP est ensuite
gardée en mémoire (cache). Le numéro affiché est présenté comme un exemple.
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, brouiller, video  # noqa: E402
from content_kit import (  # noqa: E402
    FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas,
)

OUT = ROOT / "calendrier" / "2026-10-28-anim-adresse-web"
NOM = "simeon013.github.io"
IP = "185.199.108.153"

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=56, scene=400, haut=560, legende=1010, dechirures=(380, 990),
                nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=260, titre=310, titre_px=64, scene=520, haut=760, legende=1340, dechirures=(520, 1180),
                 nom_px=46, texte_px=30),
}

ETAPES = [
    ("Demander le chemin", "Le navigateur ne connaît que des numéros. Il demande à l'annuaire du web (le DNS) : où se trouve ce nom ?"),
    ("L'annuaire répond", "Le DNS renvoie un numéro : l'adresse IP du serveur qui garde le site."),
    ("Frapper à la porte", "Le navigateur envoie sa demande au serveur : « La page d'accueil, s'il te plaît. »"),
    ("Recevoir en morceaux", "Le serveur répond en petits paquets. Ils voyagent chacun de leur côté et arrivent dans le désordre."),
    ("Assembler, afficher", "Le navigateur remet les paquets dans l'ordre et dessine la page. Le numéro est gardé en mémoire pour la prochaine fois."),
]
# Rythme : intro 3 s, puis 6 s par étape (texte lisible en 0,6 s puis immobile), fin tenue 3 s de plus.
INTRO, PAS = 3.0, 6.0
DEBUTS = [INTRO + i * PAS for i in range(len(ETAPES))]
DUREE = DEBUTS[-1] + PAS + 3.0
PAQUETS = 5
ARRIVEE = [2, 0, 4, 1, 3]  # ordre d'arrivée des paquets 1 à 5 (dans le désordre)


def regler(nom):
    global F, W, H, SY, SH
    F = FORMATS[nom]
    W, H, SY, SH = F["W"], F["H"], F["scene"], F["haut"]


regler("4x5")


# --- les trois acteurs, dans une scène de 912 × SH ------------------------------
def pos():
    """Positions des acteurs, en pixels du visuel."""
    return dict(
        tel=(84 + 20, SY + 40, 84 + 310, SY + SH),  # téléphone (x0, y0, x1, y1)
        dns=(W - 84 - 430, SY + 20, W - 84, SY + 200),  # annuaire
        srv=(W - 84 - 430, SY + SH - 210, W - 84, SY + SH - 20),  # serveur
    )


def telephone(c, p, etape, u):
    x0, y0, x1, y1 = p["tel"]
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=36 * c.s, fill=SURFACE, outline=GREEN, width=3 * c.s)
    c.d.rounded_rectangle(c._p((x0 + x1) / 2 - 40, y0 + 18, (x0 + x1) / 2 + 40, y0 + 28), radius=5 * c.s, fill=LINE)
    # barre d'adresse
    bx0, by0, bx1, by1 = x0 + 18, y0 + 50, x1 - 18, y0 + 100
    c.d.rounded_rectangle(c._p(bx0, by0, bx1, by1), radius=12 * c.s, fill=(6, 40, 27), outline=LINE, width=2 * c.s)
    c.text((bx0 + 14, (by0 + by1) / 2), NOM, c.mono(19, 500), WHITE, anchor="lm")  # écrite dès la miniature
    zone = (x0 + 18, y0 + 120, x1 - 18, y1 - 30)
    c.protect(x0, y0, x1, y1, pad=8)
    return zone


def page_dessinee(c, zone, p):
    """La page qui se dessine (p de 0 à 1), bloc par bloc."""
    x0, y0, x1, y1 = zone
    blocs = [
        (y0 + 10, y0 + 46, GREEN, 0.55),
        (y0 + 66, y0 + 84, MUTED, 0.9),
        (y0 + 96, y0 + 114, MUTED, 0.75),
        (y0 + 140, y0 + 290, VIOLET, 1.0),
        (y0 + 310, y0 + 328, MUTED, 0.85),
        (y0 + 340, y0 + 358, MUTED, 0.6),
    ]
    for k, (a, b, coul, larg) in enumerate(blocs):
        if p * len(blocs) > k:
            c.d.rounded_rectangle(c._p(x0 + 10, a, x0 + 10 + (x1 - x0 - 20) * larg, b), radius=6 * c.s, fill=coul)


def annuaire(c, p, actif):
    x0, y0, x1, y1 = p["dns"]
    c.box(x0, y0, x1, y1, outline=VIOLET if actif else LINE, fill=SURFACE, width=3)
    c.text((x0 + 24, y0 + 22), "DNS · L'ANNUAIRE", c.mono(20, 500), VIOLET_SOFT)
    lignes = [("google.com", "142.250…"), (NOM, IP), ("wikipedia.org", "185.15…")]
    for k, (n, ip) in enumerate(lignes):
        y = y0 + 66 + k * 36
        coul = WHITE if (actif and n == NOM) else FAINT
        c.text((x0 + 24, y), n, c.mono(16, 500 if coul == WHITE else 400), coul)
        c.text((x1 - 20, y), ip, c.mono(16), GREEN if coul == WHITE else FAINT, anchor="ra")
    c.protect(x0, y0, x1, y1, pad=6)


def serveur(c, p, actif):
    x0, y0, x1, y1 = p["srv"]
    c.box(x0, y0, x1, y1, outline=GREEN if actif else LINE, fill=SURFACE, width=3)
    c.text((x0 + 24, y0 + 22), "SERVEUR", c.mono(20, 500), GREEN if actif else MUTED)
    c.text((x1 - 20, y0 + 22), IP, c.mono(17), FAINT, anchor="ra")
    for k in range(3):
        yy = y0 + 70 + k * 44
        c.d.rounded_rectangle(c._p(x0 + 24, yy, x1 - 24, yy + 30), radius=6 * c.s, outline=LINE, width=2 * c.s)
        c.d.ellipse(c._p(x1 - 56, yy + 9, x1 - 44, yy + 21), fill=GREEN if actif else FAINT)
    c.protect(x0, y0, x1, y1, pad=6)


def bulle(c, xy, texte, couleur, taille=20):
    f = c.mono(taille, 500)
    w = c.length(texte, f) + 32
    x, y = xy
    c.d.rounded_rectangle(c._p(x - w / 2, y - 24, x + w / 2, y + 24), radius=12 * c.s, fill=(3, 16, 10), outline=couleur, width=2 * c.s)
    c.text((x, y), texte, f, couleur, anchor="mm")
    c.protect(x - w / 2, y - 24, x + w / 2, y + 24, pad=4)


def trajet(a, b, p):
    p = adoucir(p)
    return a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p


def pointille(c, a, b, couleur=LINE):
    n = 24
    for k in range(0, n, 2):
        u, v = k / n, (k + 1) / n
        c.d.line(c._p(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v),
                 fill=couleur, width=2 * c.s)


def paquet(c, xy, n, couleur=GREEN):
    x, y = xy
    c.d.rounded_rectangle(c._p(x - 22, y - 22, x + 22, y + 22), radius=6 * c.s, fill=couleur)
    c.text((x, y + 1), str(n), c.display(26), (3, 16, 10), anchor="mm")


def scene(c, etape, u):
    p = pos()
    tx0, ty0, tx1, ty1 = p["tel"]
    dx0, dy0, dx1, dy1 = p["dns"]
    sx0, sy0, sx1, sy1 = p["srv"]
    bord_tel_haut = (tx1 + 6, ty0 + 120)
    bord_tel_bas = (tx1 + 6, ty1 - 140)
    bord_dns = (dx0 - 6, (dy0 + dy1) / 2)
    bord_srv = (sx0 - 6, (sy0 + sy1) / 2)
    pointille(c, bord_tel_haut, bord_dns, VIOLET if etape in (1, 2) else LINE)
    pointille(c, bord_tel_bas, bord_srv, GREEN if etape in (3, 4) else LINE)
    zone = telephone(c, p, etape, u)
    annuaire(c, p, etape in (1, 2))
    serveur(c, p, etape in (3, 4))

    if etape == 1:
        bulle(c, trajet(bord_tel_haut, bord_dns, (u - 0.6) / 2.2), f"{NOM} ?", VIOLET_SOFT)
    elif etape == 2:
        bulle(c, trajet(bord_dns, bord_tel_haut, (u - 0.8) / 2.2), IP, GREEN)
    elif etape == 3:
        bulle(c, trajet(bord_tel_bas, bord_srv, (u - 0.6) / 2.2), "GET /  (la page)", GREEN, 18)
    elif etape == 4:
        for rang, k in enumerate(ARRIVEE):  # le paquet k + 1 part en position rang
            depart = 0.6 + rang * 0.55
            q = (u - depart) / 1.6
            if q <= 0:
                continue
            fin = (zone[0] + 34 + rang * 56, zone[3] - 40)
            x, y = trajet(bord_srv, fin, min(q, 1))
            y -= 50 * (1 - abs(2 * min(q, 1) - 1)) * (1 if k % 2 else -1)  # chacun son chemin
            paquet(c, (x, y), k + 1)
    if etape == 5:
        q = adoucir((u - 0.3) / 1.2)
        for rang, k in enumerate(ARRIVEE):
            a = (zone[0] + 34 + rang * 56, zone[3] - 40)
            b = (zone[0] + 34 + k * 56, zone[3] - 40)
            if u < 2.2:
                paquet(c, (a[0] + (b[0] - a[0]) * q, a[1] - 40 * (1 - abs(2 * q - 1))), k + 1)
        page_dessinee(c, zone, (u - 2.2) / 1.5)
        if u >= 3.6:
            x0, y0, x1, y1 = p["dns"]
            c.text((x0, y1 + 30), "en mémoire : " + IP, c.mono(18, 500), GREEN)
    if etape > 5:
        page_dessinee(c, zone, 1)


def image(t):
    etape = max([0] + [i + 1 for i, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/05" if etape else "")
    c.tag((c.m, F["tag"]), "comment_ça_marche")
    c.para((c.m, F["titre"]), "Ce qui se passe quand tu tapes une adresse web", c.display(F["titre_px"]), fill=WHITE,
           leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    scene(c, etape, u if etape else t)

    y = F["legende"]
    if etape == 0:
        c.para((c.m, y + 20), "Entre le moment où tu valides et celui où la page s'affiche, 5 étapes.",
               c.display(36, 500), fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        nom, detail = ETAPES[etape - 1]
        c.text((c.m, y), f"0{etape}", c.display(48), VIOLET)
        c.text((c.m + 96, y + 4), brouiller(nom, u / 0.4, i), c.display(F["nom_px"]), WHITE)
        c.para((c.m + 96, y + 20 + F["nom_px"] * 1.1), brouiller(detail, (u - 0.1) / 0.5, i + 1), c.mono(F["texte_px"]),
               width=W - 2 * c.m - 96, fill=TEXT)

    for d0 in DEBUTS:  # glitch fort de 0,15 s aux changements d'étape
        if 0 <= t - d0 < 0.15:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="enregistre pour plus tard")
    return c.render()


def bande_son(sortie):
    import son
    effets = []
    for k, d in enumerate(DEBUTS, 1):
        effets.append((d, son.glitch(graine=k)))
        effets += [(d + 0.06 + j * 0.045, son.tic(graine=k * 100 + j)) for j in range(12)]
        if k in (1, 2, 3):  # le message arrive
            effets.append((d + (0.8 if k == 2 else 0.6) + 2.2, son.blip(79 + 2 * k)))
        elif k == 4:  # chaque paquet arrive
            effets += [(d + 0.6 + r * 0.55 + 1.6, son.blip(n, 0.07)) for r, n in enumerate((72, 76, 74, 79, 77))]
        elif k == 5:
            effets.append((d + 2.2, son.reussite()))
            effets.append((d + 3.6, son.blip(88, 0.1)))
    son.ecrire_wav(sortie, son.mixer(DUREE, son.musique(DUREE), effets))
    return sortie


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for nom in FORMATS:
        regler(nom)
        if sys.argv[1:] == ["apercu"]:
            for k, t in enumerate([1.0] + [d + 3.0 for d in DEBUTS] + [DUREE - 0.5]):
                image(t).save(OUT / f"apercu-{nom}-{k}.png")
        else:
            video(image, DUREE, OUT / f"adresse-web-{nom}.mp4")
            print(f"{(OUT / f'adresse-web-{nom}.mp4').relative_to(ROOT)} ({DUREE} s)")
    if sys.argv[1:] != ["apercu"]:
        import son
        wav = bande_son(OUT / "bande-son.wav")
        for nom in FORMATS:
            son.ajouter_son(OUT / f"adresse-web-{nom}.mp4", wav)
        wav.unlink()
