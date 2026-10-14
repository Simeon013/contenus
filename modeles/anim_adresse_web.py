"""Illustration animée : ce qui se passe quand tu tapes une adresse web (version 2, plan-séquence).

    python modeles/anim_adresse_web.py            # les deux vidéos, avec le son
    python modeles/anim_adresse_web.py apercu     # une image fixe par étape et par format

Sortie dans calendrier/2026-10-28-anim-adresse-web/ (36 s) : adresse-web-4x5.mp4 (1080 × 1350,
LinkedIn) et adresse-web-9x16.mp4 (1080 × 1920, reel Instagram et Threads).

Refaite à la demande de Siméon (14 octobre 2026) pour ne pas ressembler à l'animation du
QR code : pas de titre fixe ni de légende numérotée en bas, mais un plan-séquence. Le
téléphone, l'annuaire (DNS) et le serveur sont posés sur une grande carte du réseau ; la
caméra suit le message d'un acteur à l'autre, recule pour montrer les paquets qui prennent
chacun leur chemin, puis plonge dans l'écran du téléphone où la page s'assemble. Les
légendes s'écrivent comme dans un terminal. Son : ambiance « réseau » (outils/son.py),
souffles aux mouvements de caméra, frappes au clavier, cloche à chaque arrivée.

Le déroulé suit MDN (How the web works, DNS) : demande au DNS, adresse IP, requête au
serveur, réponse en paquets qui peuvent arriver dans le désordre, page assemblée, adresse
gardée en mémoire. Le numéro affiché est présenté comme un exemple.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import (  # noqa: E402
    FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas,
)

OUT = ROOT / "calendrier" / "2026-10-28-anim-adresse-web"
NOM = "simeon013.github.io"
IP = "185.199.108.153"
FORMATS = {
    # haut : bandeau du terminal ; scene : centre vertical de la carte ; legende : bloc du bas
    "4x5": dict(W=1080, H=1350, haut=64, scene=600, legende=1080, titre_px=58),
    "9x16": dict(W=1080, H=1920, haut=180, scene=860, legende=1450, titre_px=66),
}

# La carte du réseau, en coordonnées « monde » (pixels à zoom 1).
TEL = (0, 0)
DNS = (900, -520)
SRV = (1000, 560)
ROUTEURS = [(330, 170), (560, 330), (760, 120), (300, 470), (640, 690), (180, -260), (520, -150)]
CABLES = [(TEL, ROUTEURS[0]), (ROUTEURS[0], ROUTEURS[1]), (ROUTEURS[1], SRV), (ROUTEURS[0], ROUTEURS[2]),
          (ROUTEURS[2], SRV), (TEL, ROUTEURS[3]), (ROUTEURS[3], ROUTEURS[4]), (ROUTEURS[4], SRV),
          (TEL, ROUTEURS[5]), (ROUTEURS[5], ROUTEURS[6]), (ROUTEURS[6], DNS), (ROUTEURS[1], ROUTEURS[4]),
          (ROUTEURS[6], ROUTEURS[2])]
PORTE_DNS = (DNS[0] - 260, DNS[1] + 40)   # bord gauche de l'annuaire
PORTE_SRV = (SRV[0] - 225, SRV[1] - 40)   # bord gauche du serveur
VERS_DNS = [TEL, ROUTEURS[5], ROUTEURS[6], PORTE_DNS]
# chemins des 5 paquets du serveur au téléphone (chacun le sien) : ils arrivent dans le désordre
CHEMINS = [[SRV, ROUTEURS[1], ROUTEURS[0], TEL], [SRV, ROUTEURS[4], ROUTEURS[3], TEL],
           [SRV, ROUTEURS[2], ROUTEURS[0], TEL], [SRV, ROUTEURS[4], ROUTEURS[1], ROUTEURS[0], TEL],
           [SRV, ROUTEURS[2], ROUTEURS[6], ROUTEURS[5], TEL]]
DEPARTS = [0.4, 0.7, 1.0, 1.3, 1.6]       # départ de chaque paquet (s après le début de l'étape 4)
DUREES = [2.4, 1.6, 2.9, 3.3, 2.0]        # durée de chaque voyage

INTRO, PAS = 3.0, 6.0
DEBUTS = [INTRO + i * PAS for i in range(5)]
DUREE = DEBUTS[-1] + PAS + 3.0             # 36 s
ETAPES = [
    ("demander le chemin", "Le navigateur ne connaît que des numéros. Il demande à l'annuaire du web, le DNS : où est ce nom ?"),
    ("l'annuaire répond", f"Le DNS renvoie un numéro, l'adresse IP du serveur qui garde le site (ici, par exemple, {IP})."),
    ("frapper à la porte", "Le navigateur envoie sa demande au serveur : « La page d'accueil, s'il te plaît. »"),
    ("recevoir en morceaux", "La réponse part en petits paquets. Chacun prend son chemin : ils arrivent dans le désordre."),
    ("assembler, afficher", "Le navigateur les remet dans l'ordre et dessine la page. Le numéro est gardé en mémoire pour la prochaine fois."),
]


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")


# --- caméra ----------------------------------------------------------------------
def cles():
    """Points de passage de la caméra : (instant, x, y, zoom). Le zoom final remplit l'écran
    avec le téléphone, selon le format."""
    zf = (F["legende"] - F["haut"] - 220) / 560
    d1, d2, d3, d4, d5 = DEBUTS
    return [(0, 0, -130, 1.0), (d1 + 0.2, 0, -130, 1.0), (d1 + 3.2, *DNS, 1.0), (d2 + 0.6, *DNS, 1.0),
            (d2 + 3.4, *TEL, 0.95), (d3 + 0.6, *TEL, 0.95), (d3 + 3.2, *SRV, 1.0), (d4 + 0.2, *SRV, 1.0),
            (d4 + 1.6, 500, 80, 0.62), (d5 + 0.2, 500, 80, 0.62), (d5 + 1.8, *TEL, zf), (DUREE, *TEL, zf)]


def camera(t):
    k = cles()
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(k, k[1:]):
        if t0 <= t <= t1:
            p = adoucir((t - t0) / (t1 - t0)) if t1 > t0 else 1
            return x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, z0 + (z1 - z0) * p
    return k[-1][1:]


class Vue:
    """Passe du monde à l'écran : la caméra regarde (cx, cy) avec un zoom."""

    def __init__(self, t):
        self.cx, self.cy, self.z = camera(t)

    def __call__(self, x, y):
        return W / 2 + (x - self.cx) * self.z, F["scene"] + (y - self.cy) * self.z

    def n(self, v):  # une longueur
        return v * self.z

    def px(self, taille):  # une taille de police, jamais trop petite
        return max(8, int(round(taille * self.z)))


# --- décor --------------------------------------------------------------------------
def grille(c, v):
    """Le fond de carte : des points réguliers qui bougent avec la caméra."""
    pas = 120
    x0 = math.floor((v.cx - W / 2 / v.z) / pas) * pas
    y0 = math.floor((v.cy - F["scene"] / v.z) / pas) * pas
    for gx in range(int(x0), int(x0 + W / v.z + 2 * pas), pas):
        for gy in range(int(y0), int(y0 + H / v.z + 2 * pas), pas):
            x, y = v(gx, gy)
            c.d.ellipse(c._p(x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=LINE)


def cable(c, v, a, b, actif=False):
    (x0, y0), (x1, y1) = v(*a), v(*b)
    n = max(6, int(math.hypot(x1 - x0, y1 - y0) / 14))
    for k in range(0, n, 2):
        u0, u1 = k / n, (k + 1) / n
        c.d.line(c._p(x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1),
                 fill=GREEN if actif else LINE, width=max(1, int(2 * c.s * min(1, v.z))))


def routeur(c, v, p, allume=False):
    x, y = v(*p)
    r = v.n(14)
    c.d.ellipse(c._p(x - r, y - r, x + r, y + r), fill=SURFACE, outline=GREEN if allume else LINE, width=max(1, int(3 * c.s)))
    c.d.ellipse(c._p(x - r / 3, y - r / 3, x + r / 3, y + r / 3), fill=GREEN if allume else FAINT)


def telephone(c, v, t, contenu):
    """Le téléphone, vu de face : barre d'adresse, puis l'écran (contenu(zone) dessine dedans)."""
    x, y = v(*TEL)
    w, h = v.n(300), v.n(560)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=v.n(36) * c.s, fill=SURFACE, outline=GREEN, width=int(3 * c.s))
    c.d.rounded_rectangle(c._p(x - v.n(40), y0 + v.n(16), x + v.n(40), y0 + v.n(26)), radius=v.n(5) * c.s, fill=LINE)
    bx0, by0, bx1, by1 = x0 + v.n(18), y0 + v.n(46), x1 - v.n(18), y0 + v.n(94)
    c.d.rounded_rectangle(c._p(bx0, by0, bx1, by1), radius=v.n(12) * c.s, fill=(6, 40, 27), outline=LINE, width=int(2 * c.s))
    tape = NOM if t == 0 else NOM[:int(max(0, t - 0.5) * 16)]  # première image : l'adresse est déjà écrite
    f = c.mono(v.px(19), 500)
    c.text((bx0 + v.n(14), (by0 + by1) / 2), tape, f, WHITE, anchor="lm")
    if 0 < t < INTRO and int(t * 3) % 2 == 0:
        cx = bx0 + v.n(16) + c.length(tape, f)
        c.d.rectangle(c._p(cx, (by0 + by1) / 2 - v.n(11), cx + v.n(9), (by0 + by1) / 2 + v.n(11)), fill=GREEN)
    zone = (x0 + v.n(18), y0 + v.n(112), x1 - v.n(18), y1 - v.n(28))
    contenu(zone)
    c.protect(x0, y0, x1, y1, pad=8)


def annuaire(c, v, actif, trouve):
    x, y = v(*DNS)
    w, h = v.n(470), v.n(250)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=SURFACE, outline=VIOLET if actif else LINE, width=int(3 * c.s))
    c.text((x0 + v.n(22), y0 + v.n(24)), "DNS · L'ANNUAIRE DU WEB", c.mono(v.px(19), 500), VIOLET_SOFT)
    for k, (n, ip) in enumerate([("google.com", "142.250…"), (NOM, IP), ("wikipedia.org", "185.15…"), ("whatsapp.com", "157.240…")]):
        yy = y0 + v.n(72 + k * 40)
        vu = trouve and n == NOM
        if vu:
            c.d.rectangle(c._p(x0 + v.n(12), yy - v.n(6), x1 - v.n(12), yy + v.n(28)), fill=(28, 10, 60))
        c.text((x0 + v.n(22), yy), n, c.mono(v.px(17), 500 if vu else 400), WHITE if vu else FAINT)
        c.text((x1 - v.n(22), yy), ip, c.mono(v.px(17)), GREEN if vu else FAINT, anchor="ra")
    c.protect(x0, y0, x1, y1, pad=6)


def serveur(c, v, actif, t):
    x, y = v(*SRV)
    w, h = v.n(400), v.n(300)
    x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2
    c.d.rectangle(c._p(x0, y0, x1, y1), fill=SURFACE, outline=GREEN if actif else LINE, width=int(3 * c.s))
    c.text((x0 + v.n(22), y0 + v.n(24)), "SERVEUR", c.mono(v.px(19), 500), GREEN if actif else MUTED)
    c.text((x1 - v.n(22), y0 + v.n(24)), IP, c.mono(v.px(16)), FAINT, anchor="ra")
    for k in range(4):
        yy = y0 + v.n(70 + k * 52)
        c.d.rectangle(c._p(x0 + v.n(22), yy, x1 - v.n(22), yy + v.n(36)), outline=LINE, width=int(2 * c.s))
        clign = actif and int(t * 6 + k) % 3 == 0
        c.d.ellipse(c._p(x1 - v.n(52), yy + v.n(12), x1 - v.n(40), yy + v.n(24)), fill=GREEN if clign else FAINT)
    c.protect(x0, y0, x1, y1, pad=6)


def bulle(c, v, p, texte, couleur):
    x, y = v(*p)
    f = c.mono(v.px(21), 500)
    w = c.length(texte, f) + v.n(34)
    hh = v.n(26)
    c.d.rounded_rectangle(c._p(x - w / 2, y - hh, x + w / 2, y + hh), radius=v.n(12) * c.s, fill=(3, 16, 10), outline=couleur,
                          width=int(2 * c.s))
    c.text((x, y), texte, f, couleur, anchor="mm")
    c.protect(x - w / 2, y - hh, x + w / 2, y + hh, pad=4)


def le_long(chemin, p):
    """Point à la fraction p (0 à 1) d'un chemin fait de segments."""
    longueurs = [math.dist(a, b) for a, b in zip(chemin, chemin[1:])]
    reste = max(0, min(1, p)) * sum(longueurs)
    for (a, b), L in zip(zip(chemin, chemin[1:]), longueurs):
        if reste <= L:
            u = reste / L if L else 0
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        reste -= L
    return chemin[-1]


def paquet(c, xy, n, taille):
    x, y = xy
    c.d.rounded_rectangle(c._p(x - taille, y - taille, x + taille, y + taille), radius=taille * 0.3 * c.s, fill=GREEN)
    c.text((x, y + 1), str(n), c.display(max(8, int(taille * 1.1))), (3, 16, 10), anchor="mm")


# --- l'image à l'instant t ----------------------------------------------------------
def image(t):
    c = Canvas(W, H)
    v = Vue(t)
    etape = max([0] + [i + 1 for i, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)

    grille(c, v)
    vers_dns = list(zip(VERS_DNS, VERS_DNS[1:]))
    cable(c, v, ROUTEURS[6], PORTE_DNS, etape in (1, 2))
    for a, b in CABLES:
        cable(c, v, a, b, etape in (1, 2) and ((a, b) in vers_dns or (b, a) in vers_dns))
    if etape == 3:  # la demande va droit au serveur
        cable(c, v, TEL, PORTE_SRV, True)
    for r in ROUTEURS:
        allume = etape == 4 and any(math.dist(le_long(ch, adoucir((u - d) / du)), r) < 40
                                    for ch, d, du in zip(CHEMINS, DEPARTS, DUREES) if 0 < (u - d) / du < 1)
        routeur(c, v, r, allume)

    annuaire(c, v, etape in (1, 2), etape > 2 or (etape == 2 and u > 0.4))
    serveur(c, v, etape in (3, 4), t)

    def ecran(zone):
        x0, y0, x1, y1 = zone
        arrivee = lambda k: DEPARTS[k] + DUREES[k]  # noqa: E731
        ordre = sorted(range(5), key=arrivee)        # ordre d'arrivée des paquets
        taille = v.n(20)
        if etape == 4:
            for rang, k in enumerate(k for k in ordre if u > arrivee(k)):
                paquet(c, (x0 + (rang + 0.5) * (x1 - x0) / 5, y1 - v.n(40)), k + 1, taille)
        elif etape == 5:  # les paquets se remettent dans l'ordre, puis la page se dessine
            q = adoucir((u - 1.6) / 1.4)
            if u < 3.3:
                for rang, k in enumerate(ordre):
                    a = x0 + (rang + 0.5) * (x1 - x0) / 5
                    b = x0 + (k + 0.5) * (x1 - x0) / 5
                    paquet(c, (a + (b - a) * q, y1 - v.n(40) - v.n(30) * math.sin(math.pi * q)), k + 1, taille)
            p = (u - 3.3) / 1.2
            blocs = [(10, 46, GREEN, 0.55), (66, 84, MUTED, 0.9), (96, 114, MUTED, 0.75), (140, 290, VIOLET, 1.0),
                     (310, 328, MUTED, 0.85), (340, 358, MUTED, 0.6)]
            for k, (a, b, coul, larg) in enumerate(blocs):
                if p * len(blocs) > k:
                    c.d.rounded_rectangle(c._p(x0 + v.n(10), y0 + v.n(a), x0 + v.n(10) + (x1 - x0 - v.n(20)) * larg, y0 + v.n(b)),
                                          radius=v.n(6) * c.s, fill=coul)
            if u > 4.6:
                c.text((x0 + v.n(10), y1 - v.n(18)), f"en mémoire : {IP}", c.mono(v.px(15), 500), GREEN)

    telephone(c, v, t, ecran)

    # ce qui voyage
    if etape == 1 and 0.6 < u < 3.2:
        bulle(c, v, le_long(VERS_DNS, (u - 0.6) / 2.6), f"{NOM} ?", VIOLET_SOFT)
    elif etape == 2 and 0.8 < u < 3.4:
        bulle(c, v, le_long(VERS_DNS[::-1], (u - 0.8) / 2.6), IP, GREEN)
    elif etape == 3 and 0.6 < u < 3.2:
        bulle(c, v, le_long([TEL, PORTE_SRV], (u - 0.6) / 2.6), "GET /  la page, stp", GREEN)
    elif etape == 4:
        for k, (ch, d, du) in enumerate(zip(CHEMINS, DEPARTS, DUREES)):
            q = (u - d) / du
            if 0 < q < 1:
                paquet(c, v(*le_long(ch, adoucir(q))), k + 1, v.n(22))

    # bandeau du haut : un terminal, et l'avancement en 5 cases
    hy = F["haut"]
    c.d.rectangle(c._p(0, 0, W, hy + 54), fill=(0, 0, 0))
    c.text((c.m, hy + 18), "~/web $ open " + NOM, c.mono(22, 500), GREEN, anchor="lm")
    for k in range(5):
        x = W - c.m - (5 - k) * 34
        c.d.rectangle(c._p(x, hy + 8, x + 26, hy + 28), fill=GREEN if k < etape else None,
                      outline=GREEN if k < etape else LINE, width=int(2 * c.s))
    c.protect(0, 0, W, hy + 54, pad=0)

    # le titre, seulement pendant l'intro (donc sur la miniature)
    if t < INTRO - 0.2:
        ty = hy + 110
        c.d.rectangle(c._p(0, ty - 30, W, ty + 2.6 * F["titre_px"] + 20), fill=(0, 0, 0))
        c.para((c.m, ty), "Ce qui se passe quand tu tapes une adresse web", c.display(F["titre_px"]), fill=WHITE,
               leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)

    # la légende, écrite comme dans un terminal
    ly = F["legende"]
    c.d.rectangle(c._p(0, ly - 30, W, H), fill=(0, 0, 0))
    c.hline(ly - 30)
    if etape == 0:
        ligne1, ligne2, depuis = "> suis l'adresse", "Entre le moment où tu valides et celui où la page s'affiche : 5 étapes.", 0.0
    else:
        nom, detail = ETAPES[etape - 1]
        ligne1, ligne2, depuis = f"> {etape}/5 {nom}", detail, DEBUTS[etape - 1]
    ecoule = t - depuis
    n1 = len(ligne1) if t == 0 else int(ecoule * 45)
    n2 = len(ligne2) if t == 0 else int(max(0, ecoule - len(ligne1) / 45) * 70)
    c.text((c.m, ly + 6), ligne1[:n1], c.display(40), GREEN)
    y2 = c.para((c.m, ly + 70), ligne2[:n2], c.mono(25), width=W - 2 * c.m, fill=TEXT)
    if n2 >= len(ligne2) and int(t * 2) % 2 == 0:
        c.d.rectangle(c._p(c.m, y2 + 8, c.m + 13, y2 + 36), fill=GREEN)
    c.text((W - c.m, H - 40), "simeon013.github.io", c.mono(18), FAINT, anchor="rm")

    for d0 in DEBUTS:  # un glitch bref aux changements d'étape
        if 0 <= t - d0 < 0.12:
            rnd = random.Random(int(t * FPS))
            c.protected.clear()
            for _ in range(3):
                c.tear(rnd.randint(F["haut"] + 80, F["legende"] - 60), rnd.randint(10, 36), rnd.randint(-40, 40),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.25)
    return c.render()


# --- le son -------------------------------------------------------------------------
def bande_son(sortie):
    import son
    effets = [(0.5 + j / 16, son.touche(graine=j)) for j in range(len(NOM))]  # l'adresse se tape
    cl = cles()
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(cl, cl[1:]):  # un souffle à chaque mouvement de caméra
        if (x0, y0, z0) != (x1, y1, z1):
            effets.append((t0, son.souffle(min(1.2, t1 - t0), graine=int(t0 * 10), monte=z1 >= z0)))
    for k, d in enumerate(DEBUTS, 1):  # la légende s'écrit
        effets += [(d + j * 0.06, son.touche(graine=100 * k + j) * 0.6) for j in range(10)]
    d1, d2, d3, d4, d5 = DEBUTS
    effets += [(d1 + 3.2, son.ping(84)), (d2 + 3.4, son.ping(88)), (d3 + 3.2, son.ping(91))]
    effets += [(d4 + d + du, son.ping(79 + 2 * k, 0.35)) for k, (d, du) in enumerate(zip(DEPARTS, DUREES))]
    effets += [(d5 + 3.3, son.reussite()), (d5 + 4.6, son.ping(96, 0.6))]
    son.ecrire_wav(sortie, son.mixer(DUREE, son.musique(DUREE, ambiance="reseau"), effets))
    return sortie


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for nom in FORMATS:
        regler(nom)
        if sys.argv[1:] == ["apercu"]:
            for k, t in enumerate([0, 2.0] + [d + 3.0 for d in DEBUTS] + [DEBUTS[3] + 2.2, DUREE - 0.5]):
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
