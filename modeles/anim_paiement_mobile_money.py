"""Illustration animée : ce qui se passe quand tu paies en Mobile Money sur un site, en 7 étapes.

    python modeles/anim_paiement_mobile_money.py            # les deux vidéos
    python modeles/anim_paiement_mobile_money.py apercu     # une image fixe par étape et par format
    python modeles/anim_paiement_mobile_money.py son        # refait seulement le son

Sortie dans calendrier/2026-11-04-anim-paiement-mobile-money/ (41 s) :
paiement-mobile-money-4x5.mp4 (1080 × 1350, LinkedIn) et paiement-mobile-money-9x16.mp4
(1080 × 1920, reel Instagram et Threads ; rien d'important dans le bas, caché par les reels).

Style « schéma qui se construit » : les quatre acteurs (le site, la plateforme de paiement,
l'opérateur, ton téléphone) apparaissent un par un, la demande voyage de l'un à l'autre.
Ambiance sonore « marimba » (nouvelle, après « reseau » pour l'adresse web).
Le parcours est le schéma général d'un paiement par « push » Mobile Money via une plateforme
(FedaPay, KkiaPay…) : le site ne voit jamais le code secret, tapé sur le téléphone. Le
montant (5 000 F) est un exemple.
"""

import random
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from animation import FPS, adoucir, video  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-04-anim-paiement-mobile-money"
NOM = "paiement-mobile-money"

FORMATS = {
    "4x5": dict(W=1080, H=1350, tag=150, titre=200, titre_px=54, haut=530, bas=940, gauche=250, droite=830,
                bw=260, bh=170, legende=1100, dechirures=(380, 1060), nom_px=40, texte_px=25),
    "9x16": dict(W=1080, H=1920, tag=280, titre=330, titre_px=62, haut=740, bas=1230, gauche=250, droite=830,
                 bw=280, bh=200, legende=1440, dechirures=(520, 1420), nom_px=46, texte_px=29),
}


def regler(nom):
    global F, W, H
    F = FORMATS[nom]
    W, H = F["W"], F["H"]


regler("4x5")

ETAPES = [
    ("Tu cliques sur « Payer »", "Tu choisis Mobile Money et tu donnes ton numéro."),
    ("Le site passe la main", "Il envoie la demande à une plateforme de paiement. Il ne touche pas ton argent."),
    ("La plateforme appelle ton opérateur", "MTN, Moov… reçoit la demande : ce montant, ce numéro."),
    ("Ton téléphone vibre", "Tu tapes ton code secret sur ton téléphone. Jamais sur le site."),
    ("L'opérateur valide", "Il débite ton compte et prévient la plateforme."),
    ("Le site est prévenu", "La plateforme lui confirme le paiement. Le site affiche « Paiement réussi »."),
    ("Retiens une chose", "Un site ne te demande jamais ton code Mobile Money. S'il le fait, ferme la page."),
]
INTRO = 3.0
DUREES = [5.0, 5.5, 5.0, 6.5, 5.0, 5.0, 6.0]
DEBUTS = [INTRO + sum(DUREES[:k]) for k in range(len(DUREES))]
DUREE = DEBUTS[-1] + DUREES[-1]

# Glitchs : pas à chaque changement d'étape (trop régulier), mais quelques-uns, courts, à des
# moments tirés au hasard au milieu de l'action, loin des changements d'étape (docs/ton.md).
def _glitchs(n=4, graine=11):
    rnd, sortie = random.Random(graine), []
    while len(sortie) < n:
        t = rnd.uniform(INTRO + 1.0, DUREE - 1.0)
        if all(abs(t - d) > 1.0 for d in DEBUTS) and all(abs(t - g) > 4.0 for g in sortie):
            sortie.append(round(t, 2))
    return sorted(sortie)


GLITCHS = _glitchs()


def apparait(couleur, p):
    """Le texte apparaît en fondu (du fond vers sa couleur) : une suite simple, sans effet."""
    p = max(0.0, min(1.0, p))
    return tuple(int(c * p) for c in couleur)


def centre(acteur):
    return {"site": (F["gauche"], F["haut"]), "plateforme": (F["droite"], F["haut"]),
            "operateur": (F["droite"], F["bas"]), "telephone": (F["gauche"], F["bas"])}[acteur]


def boite(c, acteur, actif):
    cx, cy = centre(acteur)
    bw, bh = F["bw"], F["bh"]
    x0, y0 = cx - bw / 2, cy - bh / 2
    c.d.rounded_rectangle(c._p(x0, y0, x0 + bw, y0 + bh), radius=18 * c.s, fill=SURFACE,
                          outline=GREEN if actif else LINE, width=(4 if actif else 2) * c.s)
    c.protect(x0, y0, x0 + bw, y0 + bh, pad=8)
    return x0, y0, bw, bh


def etiquette(c, acteur, nom, detail=None):
    cx, cy = centre(acteur)
    y = cy + F["bh"] / 2 + 14
    c.text((cx, y), nom, c.mono(22, 500), WHITE, anchor="ma")
    if detail:
        c.text((cx, y + 32), detail, c.mono(18), FAINT, anchor="ma")


def site(c, actif, etat, u):
    x0, y0, bw, bh = boite(c, "site", actif)
    c.d.line(c._p(x0, y0 + 36, x0 + bw, y0 + 36), fill=LINE, width=2 * c.s)
    for k in range(3):
        c.d.ellipse(c._p(x0 + 18 + k * 18, y0 + 13, x0 + 28 + k * 18, y0 + 23), fill=FAINT)
    cx = x0 + bw / 2
    if etat == "reussi":
        c.check(cx - 104, y0 + 84, 22)
        c.text((cx - 72, y0 + 96), "Paiement réussi", c.mono(19, 500), GREEN, anchor="lm")
        c.text((cx, y0 + 140), "5 000 F", c.mono(20), MUTED, anchor="mm")
        return
    c.text((cx, y0 + 66), "Total : 5 000 F", c.mono(20), TEXT, anchor="mm")
    presse = etat == "presse"
    c.d.rounded_rectangle(c._p(cx - 80, y0 + 96, cx + 80, y0 + 146), radius=12 * c.s,
                          fill=GREEN if presse else None, outline=GREEN, width=3 * c.s)
    c.text((cx, y0 + 121), "Payer", c.mono(22, 500), (0, 0, 0) if presse else GREEN, anchor="mm")


def plateforme(c, actif):
    x0, y0, bw, bh = boite(c, "plateforme", actif)
    for k in range(3):  # des serveurs empilés
        y = y0 + 40 + k * 44
        c.d.rounded_rectangle(c._p(x0 + 60, y, x0 + bw - 60, y + 32), radius=8 * c.s, outline=VIOLET_SOFT, width=2 * c.s)
        c.d.ellipse(c._p(x0 + 76, y + 11, x0 + 86, y + 21), fill=GREEN if actif else FAINT)
        c.d.line(c._p(x0 + 100, y + 16, x0 + bw - 80, y + 16), fill=LINE, width=3 * c.s)


def operateur(c, actif, u_debit=None):
    x0, y0, bw, bh = boite(c, "operateur", actif)
    cx, base = x0 + bw / 2, y0 + bh - 26
    sommet = y0 + 42
    c.d.line(c._p(cx - 34, base, cx, sommet, cx + 34, base), fill=TEXT, width=3 * c.s)
    c.d.line(c._p(cx - 20, base - 40, cx + 20, base - 40), fill=TEXT, width=3 * c.s)
    for k, r in enumerate((26, 46)):  # ondes
        couleur = GREEN if actif else FAINT
        c.d.arc(c._p(cx - r, sommet - r, cx + r, sommet + r), start=-60, end=-120 + 360, fill=None, width=1)
        c.d.arc(c._p(cx - r, sommet - r, cx + r, sommet + r), start=-50, end=50, fill=couleur, width=3 * c.s)
        c.d.arc(c._p(cx - r, sommet - r, cx + r, sommet + r), start=130, end=230, fill=couleur, width=3 * c.s)
    if u_debit is not None:
        c.text((x0 + 14, y0 + bh - 14), "-5 000 F", c.mono(19, 500), VIOLET_SOFT, anchor="ld")


def telephone(c, actif, etat, u):
    x0, y0, bw, bh = boite(c, "telephone", actif)
    cx, cy = x0 + bw / 2, y0 + bh / 2
    pw, ph = 96, bh - 30
    if etat == "vibre":  # le téléphone tremble
        cx += 4 * ((int(u * 40) % 2) * 2 - 1)
    c.d.rounded_rectangle(c._p(cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2), radius=14 * c.s, outline=WHITE, width=3 * c.s)
    if etat == "vibre":
        for sx in (-1, 1):
            for k in range(2):
                xx = cx + sx * (pw / 2 + 14 + k * 12)
                c.d.line(c._p(xx, cy - 24, xx, cy + 24), fill=GREEN, width=3 * c.s)
    if etat in ("demande", "code", "ok"):
        # la demande de confirmation, en surimpression à côté du téléphone
        pw2, ph2 = 230, 116
        px0, py0 = x0 + bw / 2 - pw2 / 2, y0 - ph2 - 18
        c.d.rounded_rectangle(c._p(px0, py0, px0 + pw2, py0 + ph2), radius=12 * c.s, fill=(12, 34, 26), outline=GREEN, width=3 * c.s)
        c.d.polygon(c._p(cx - 12, py0 + ph2, cx + 12, py0 + ph2, cx, py0 + ph2 + 14), fill=GREEN)
        c.text((px0 + pw2 / 2, py0 + 24), "Payer 5 000 F ?", c.mono(20, 500), WHITE, anchor="mm")
        c.text((px0 + pw2 / 2, py0 + 54), "ton code secret :", c.mono(17), MUTED, anchor="mm")
        n = 4 if etat == "ok" else (min(4, int(u)) if etat == "code" else 0)
        for k in range(4):
            xx = px0 + pw2 / 2 - 64 + k * 34
            c.d.ellipse(c._p(xx, py0 + 74, xx + 22, py0 + 96), fill=GREEN if k < n else None, outline=GREEN, width=2 * c.s)
        c.protect(px0, py0, px0 + pw2, py0 + ph2, pad=6)


def fleche(c, a, b, decalage, p, texte, couleur=GREEN):
    """Flèche de `a` vers `b` (acteurs), sur sa voie (`decalage` px), tracée jusqu'à `p` ; un jeton la parcourt."""
    (ax, ay), (bx, by) = centre(a), centre(b)
    horizontale = abs(ay - by) < 1
    if horizontale:
        sens = 1 if bx > ax else -1
        x0, x1 = ax + sens * F["bw"] / 2 + sens * 10, bx - sens * F["bw"] / 2 - sens * 10
        y0 = y1 = ay + decalage
    else:
        sens = 1 if by > ay else -1
        haut_bas = min(ay, by) + F["bh"] / 2 + 76   # sous le nom et le détail de la boîte du haut
        bas_haut = max(ay, by) - F["bh"] / 2 - 10
        y0, y1 = (haut_bas, bas_haut) if sens > 0 else (bas_haut, haut_bas)
        x0 = x1 = ax + decalage
    p = max(0.0, min(1.0, p))
    if p <= 0:
        return
    xe, ye = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    c.d.line(c._p(x0, y0, xe, ye), fill=couleur, width=4 * c.s)
    if p < 1:
        c.d.ellipse(c._p(xe - 11, ye - 11, xe + 11, ye + 11), fill=WHITE, outline=couleur, width=3 * c.s)
    else:
        if horizontale:
            c.d.polygon(c._p(x1, y1, x1 - sens * 18, y1 - 10, x1 - sens * 18, y1 + 10), fill=couleur)
        else:
            c.d.polygon(c._p(x1, y1, x1 - 10, y1 - sens * 18, x1 + 10, y1 - sens * 18), fill=couleur)
    if p > 0.5 and texte:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if horizontale:
            c.text((mx, my + (-30 if decalage < 0 else 14)), texte, c.mono(18, 500), couleur, anchor="ma" if decalage >= 0 else "mm")
        else:
            c.text((mx + (16 if decalage > 0 else -16), my), texte, c.mono(18, 500), couleur, anchor="lm" if decalage > 0 else "rm")


def avance(u, debut, duree):
    return adoucir((u - debut) / duree)


def schema(c, etape, u):
    """Le schéma à l'étape `etape` (1 à 7), `u` secondes après son début."""
    # flèches déjà jouées : complètes ; celle de l'étape : en cours
    voies = [  # (étape, de, vers, voie, texte, début, durée)
        (2, "site", "plateforme", -24, "5 000 F", 0.4, 1.4),
        (3, "plateforme", "operateur", -26, "même demande", 0.4, 1.4),
        (4, "operateur", "telephone", -24, "confirme ?", 0.2, 1.1),
        (4, "telephone", "operateur", 24, "code OK", 4.2, 1.0),
        (5, "operateur", "plateforme", 26, "payé", 0.4, 1.4),
        (6, "plateforme", "site", 24, "payé", 0.4, 1.4),
    ]
    for e, a, b, voie, texte, d0, dd in voies:
        if etape > e or etape == 7:
            fleche(c, a, b, voie, 1, texte, GREEN if etape < 7 else LINE)
        elif etape == e:
            fleche(c, a, b, voie, avance(u, d0, dd), texte)

    # le site
    if etape >= 1:
        etat = "reussi" if (etape == 6 and u >= 1.9) or etape == 7 else ("presse" if etape > 1 or u >= 1.6 else "attend")
        site(c, etape in (1, 2, 6), etat, u)
        etiquette(c, "site", "Le site")
        if etape == 4 and u >= 2.6:  # « ici, jamais de code »
            cx, cy = centre("site")
            yy = cy + F["bh"] / 2 + 52
            c.cross(cx - 110, yy, 18)
            c.text((cx - 82, yy + 9), "ici : jamais de code", c.mono(18, 500), RED, anchor="lm")
    if etape >= 2:
        plateforme(c, etape in (2, 3, 5, 6))
        etiquette(c, "plateforme", "Plateforme de paiement", "FedaPay, KkiaPay…")
    if etape >= 3:
        operateur(c, etape in (3, 4, 5), u_debit=0 if etape >= 5 else None)
        etiquette(c, "operateur", "Ton opérateur", "MTN, Moov…")
    if etape >= 4:
        if etape == 4:
            etat = "vibre" if 1.3 <= u < 2.1 else ("demande" if 2.1 <= u < 2.6 else ("code" if 2.6 <= u < 4.2 else ("ok" if u >= 4.2 else "rien")))
            telephone(c, True, etat, (u - 2.6) * 3 if etat == "code" else u)
        else:
            telephone(c, False, "rien", 0)
        etiquette(c, "telephone", "Ton téléphone")


def image(t):
    etape = max([0] + [k + 1 for k, d in enumerate(DEBUTS) if t >= d])
    u = t - (DEBUTS[etape - 1] if etape else 0)
    i = int(t * FPS)
    c = Canvas(W, H)
    c.header(70, "COMMENT ÇA MARCHE", f"{etape:02d}/07" if etape else "")
    c.tag((c.m, F["tag"]), "mobile_money")
    c.para((c.m, F["titre"]), "Ce qui se passe quand tu paies en Mobile Money sur un site", c.display(F["titre_px"]),
           fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)

    if etape == 0:  # la miniature : le site et son bouton, rien d'autre
        site(c, True, "attend", 0)
        etiquette(c, "site", "Le site")
        c.para((c.m, F["legende"] + 10), "En quelques secondes, ta demande fait tout un voyage. Suis-la.", c.display(36, 500),
               fill=TEXT, leading=1.25, width=W - 2 * c.m)
    else:
        schema(c, etape, u)
        if etape == 7:  # tout s'efface derrière le message à retenir
            voile = Image.new("RGBA", (c.w * c.s, c.h * c.s), (0, 0, 0, int(200 * adoucir(u / 0.6))))
            c.img.paste(voile, (0, 0), voile)
            c.header(70, "COMMENT ÇA MARCHE", "07/07")
            yy = (F["haut"] + F["bas"]) / 2 - 80
            c.box(c.m, yy, W - c.m, yy + 200, fill=(3, 16, 10), outline=VIOLET)
            c.para((c.m + 40, yy + 40), "Ton code Mobile Money : sur ton téléphone. Jamais sur un site.",
                   c.display(40, 600), fill=apparait(WHITE, u / 0.5), leading=1.2, width=W - 2 * c.m - 80)
        nom, detail = ETAPES[etape - 1]
        y = F["legende"]
        c.text((c.m, y), f"0{etape}", c.display(48), apparait(VIOLET, u / 0.3))
        c.text((c.m + 96, y + 4), nom, c.display(F["nom_px"]), apparait(WHITE, u / 0.3))
        c.para((c.m + 96, y + 20 + F["nom_px"] * 1.15), detail, c.mono(F["texte_px"]),
               width=W - 2 * c.m - 96, fill=apparait(TEXT, (u - 0.15) / 0.35))

    for g in GLITCHS:  # quelques glitchs courts, au hasard (pas aux changements d'étape)
        if 0 <= t - g < 0.12:
            rnd = random.Random(i)
            c.protected.clear()
            for _ in range(4):
                c.tear(rnd.randint(*F["dechirures"]), rnd.randint(12, 48), rnd.randint(-50, 50),
                       color=rnd.choice([VIOLET, GREEN]), alpha=0.3)
    c.footer(H - 70, right="partage-le à tes proches" if etape == 7 else "")
    return c.render()


def bande_son(sortie):
    """Ambiance « marimba » en fond + effets calés sur l'image (mêmes temps que schema())."""
    import son
    d = DEBUTS
    effets = []
    effets += [(g, son.glitch(duree=0.12, graine=k) * 0.6) for k, g in enumerate(GLITCHS, 1)]  # les glitchs au hasard
    effets.append((d[0] + 1.6, son.blip(84)))                    # « Payer »
    effets.append((d[1] + 1.8, son.blip(79, 0.12)))              # la demande arrive à la plateforme
    effets.append((d[2] + 1.8, son.blip(81, 0.12)))              # puis à l'opérateur
    effets.append((d[3] + 1.3, son.vibre()))                     # le téléphone vibre
    effets += [(d[3] + 2.6 + j / 3, son.tic(graine=700 + j) * 1.4) for j in range(4)]  # le code se tape
    effets.append((d[3] + 2.65, son.blip(72, 0.08)))             # « ici : jamais de code »
    effets.append((d[3] + 5.2, son.blip(86, 0.12)))              # code accepté
    effets.append((d[4] + 1.8, son.blip(83, 0.12)))              # « payé » vers la plateforme
    effets.append((d[5] + 1.9, son.reussite()))                  # « Paiement réussi »
    effets.append((d[6] + 0.1, son.ping(84, 0.7)))               # le message à retenir
    piste = son.mixer(DUREE, son.musique(DUREE, ambiance="marimba"), effets)
    son.ecrire_wav(sortie, piste)
    return sortie


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["son"]:
        import son
        wav = bande_son(OUT / "bande-son.wav")
        for nom in FORMATS:
            son.ajouter_son(OUT / f"{NOM}-{nom}.mp4", wav)
        wav.unlink()
        sys.exit()
    for nom in FORMATS:
        regler(nom)
        if sys.argv[1:] == ["apercu"]:
            instants = [0] + [d0 + (5.6 if k == 3 else 2.6) for k, d0 in enumerate(DEBUTS)]
            for k, t in enumerate(instants):
                image(t).save(OUT / f"apercu-{nom}-{k}.png")
        else:
            video(image, DUREE, OUT / f"{NOM}-{nom}.mp4")
            print(f"{(OUT / f'{NOM}-{nom}.mp4').relative_to(ROOT)} ({DUREE} s)")
    if sys.argv[1:] != ["apercu"]:
        import son
        wav = bande_son(OUT / "bande-son.wav")
        for nom in FORMATS:
            son.ajouter_son(OUT / f"{NOM}-{nom}.mp4", wav)
        wav.unlink()
