"""Actu : le web a passé une sale semaine (PHP, GitLab, certificats eMudhra, et le reste).

    python modeles/actu_journee_noire.py

Sortie : 7 slides 1080 × 1350 et un PDF, dans calendrier/2026-10-23-actu-journee-noire/.
Mise en page « fiche d'alerte » : une faille par slide, son image, ce qui se passe concrètement,
son ampleur. On explique le principe, jamais le mode d'emploi : aucun détail qui aiderait une attaque.
Faits (sources dans le post.yml) :
- PHP « PHP2Shell » (21/10, 9,2/10) : une demande piégée qui fait manquer de mémoire PHP pendant
  qu'il prépare la requête laisse des données à moitié construites, qu'il suit ensuite ; ça se
  passe avant le code du site et ses protections. Versions 5.4 à 8.5.11 ; ~70 % des sites en PHP,
  WordPress ~43 % de tous les sites (W3Techs) ; TIME, NASA, Meta : clients de WordPress VIP.
- GitLab (21/10, 10/10) : dépassement d'entier dans le moteur d'expressions régulières (Onigmo) ;
  depuis la 7.0 (22 juin 2014) ; GitLab.com déjà corrigé.
- eMudhra (17-21/10) : 8 clés privées P-384 inférieures à 256, l'une valait 4 ; une clé normale
  est un nombre de 116 chiffres (2^384) ; bloquées par Firefox, Chrome, Apple, Microsoft.
- Et aussi : Node.js (21/10), Next.js (14/10), BeyondTrust Remote Support (exploitée depuis août).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-10-23-actu-journee-noire"
W, H = 1080, 1350
TOTAL = 9
AMBRE = (242, 184, 75)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "ACTU · SÉCURITÉ", f"{i:02d}/{TOTAL:02d}")
    return c


def jauge(c, x, y, note, sur=10, largeur=420):
    pas = largeur / sur
    for k in range(sur):
        plein = k < round(note)
        c.d.rectangle(c._p(x + k * pas, y, x + (k + 1) * pas - 6, y + 30), fill=RED if plein else None,
                      outline=RED if plein else LINE, width=2 * c.s)
    c.text((x + largeur + 24, y + 15), f"{note:g}/10".replace(".", ","), c.display(36), RED, anchor="lm")


def encadre(c, y, titre, texte, couleur=VIOLET, taille=36):
    """Un encadré dont la hauteur suit le texte ; renvoie le bas."""
    f = c.display(taille, 500)
    lignes = len(c.wrap(texte, f, W - 2 * c.m - 72))
    hb = 86 + lignes * taille * 1.22
    c.box(c.m, y, W - c.m, y + hb, fill=SURFACE, outline=couleur)
    c.protect(c.m, y, W - c.m, y + hb, pad=4)
    c.text((c.m + 36, y + 24), titre, c.mono(19, 500), VIOLET_SOFT if couleur == VIOLET else couleur)
    c.para((c.m + 36, y + 60), texte, f, fill=WHITE, leading=1.2, width=W - 2 * c.m - 72)
    return y + hb


def bloc(c, y, titre, texte, taille=24):
    c.text((c.m, y), titre, c.mono(19, 500), GREEN)
    return c.para((c.m, y + 32), texte, c.mono(taille), fill=TEXT, width=W - 2 * c.m) + 26


def entete(c, i, nom, sous_titre, note=None):
    c.tag((c.m, 160), f"faille_{i}")
    y = c.para((c.m, 206), nom, c.display(72), fill=WHITE, leading=1.05, glitch=True, slice=0, width=W - 2 * c.m)
    c.text((c.m, y + 10), sous_titre, c.mono(24), MUTED)
    y += 64
    if note is not None:
        c.text((c.m, y + 6), "gravité", c.mono(20), FAINT)
        jauge(c, c.m + 120, y - 2, note)
        y += 60
    return y


def accroche(c):
    c.tag((c.m, 170), "actu")
    y = c.para((c.m, 226), "Le web a passé une sale semaine.", c.display(84), fill=WHITE, leading=1.05, glitch=True,
               slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Trois failles critiques. Et une clé secrète qui valait… 4.", c.display(40, 500),
               fill=GREEN, leading=1.2, width=W - 2 * c.m) + 54
    for nom, detail, note in [("PHP", "le moteur de 7 sites sur 10", "9,2/10"), ("GitLab", "le coffre à code des entreprises", "10/10"),
                              ("Certificats", "le cadenas des sites web", "4 ?!")]:
        c.box(c.m, y, W - c.m, y + 120, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 120, pad=4)
        c.d.ellipse(c._p(c.m + 34, y + 48, c.m + 58, y + 72), fill=RED)
        c.text((c.m + 86, y + 22), nom, c.display(40), WHITE)
        c.text((c.m + 86, y + 92), detail, c.mono(22), MUTED, anchor="lm")
        c.text((W - c.m - 36, y + 60), note, c.display(40), RED, anchor="rm")
        y += 140
    c.para((c.m, y + 16), "Expliquées sans jargon. Glisse.", c.mono(24), fill=MUTED)
    c.tear(700, 12, -26)


def noeud(c, x, y, w, h, titre, sous=None, couleur=TEXT, fond=SURFACE, epais=3):
    """Une boîte du schéma, centrée sur (x, y)."""
    c.d.rounded_rectangle(c._p(x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=14 * c.s, fill=fond, outline=couleur, width=epais * c.s)
    if sous:
        c.text((x, y - 14), titre, c.display(28), couleur if couleur != LINE else FAINT, anchor="mm")
        c.text((x, y + 22), sous, c.mono(17), MUTED, anchor="mm")
    else:
        c.text((x, y), titre, c.display(28), couleur if couleur != LINE else FAINT, anchor="mm")


def trait(c, x0, y0, x1, y1, couleur, texte=None, dessus=True):
    """Flèche horizontale ou verticale, avec un libellé facultatif."""
    c.d.line(c._p(x0, y0, x1, y1), fill=couleur, width=4 * c.s)
    if abs(y1 - y0) < 1:
        s = 1 if x1 > x0 else -1
        c.d.polygon(c._p(x1, y1, x1 - s * 16, y1 - 9, x1 - s * 16, y1 + 9), fill=couleur)
        if texte:
            c.text(((x0 + x1) / 2, y0 + (-22 if dessus else 22)), texte, c.mono(18, 500), couleur, anchor="mm")
    else:
        s = 1 if y1 > y0 else -1
        c.d.polygon(c._p(x1, y1, x1 - 9, y1 - s * 16, x1 + 9, y1 - s * 16), fill=couleur)
        if texte:
            c.text((x0 + 16, (y0 + y1) / 2), texte, c.mono(18, 500), couleur, anchor="lm")


def comme(c, texte):
    """La comparaison : un plus, en bas de la slide."""
    y = H - 230
    c.box(c.m, y, W - c.m, y + 100, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 100, pad=4)
    c.text((c.m + 30, y + 22), "C'EST UN PEU COMME", c.mono(17, 500), VIOLET_SOFT)
    c.para((c.m + 30, y + 50), texte, c.display(28, 500), fill=WHITE, width=W - 2 * c.m - 60)


def serveur(c, x, y, couleur):
    """Une baie de serveur : trois tiroirs empilés."""
    for k in range(3):
        c.d.rounded_rectangle(c._p(x - 50, y - 48 + k * 34, x + 50, y - 20 + k * 34), radius=6 * c.s, outline=couleur, width=2 * c.s)
        c.d.ellipse(c._p(x - 38, y - 38 + k * 34, x - 30, y - 30 + k * 34), fill=couleur)


def php(c):
    y = entete(c, 1, "PHP", "21 octobre · surnommée « PHP2Shell »", 9.2)
    y = c.para((c.m, y + 6), "La faille est dans PHP, le programme qui reçoit les visites avant de les passer au site. Une seule demande piégée suffit pour donner des ordres au serveur.",
               c.mono(24), fill=TEXT, width=W - 2 * c.m) + 40
    # le serveur : PHP devant, le site derrière
    sx0, sx1, sy0, sy1 = c.m + 300, W - c.m, y, y + 440
    c.d.rounded_rectangle(c._p(sx0, sy0, sx1, sy1), radius=18 * c.s, outline=LINE, width=2 * c.s)
    c.text((sx0 + 20, sy0 + 16), "LE SERVEUR", c.mono(17, 500), FAINT)
    px, sx = sx0 + 120, sx1 - 120
    ligne_ok, ligne_ko = sy0 + 130, sy0 + 330
    c.d.rounded_rectangle(c._p(px - 90, sy0 + 60, px + 90, sy1 - 40), radius=14 * c.s, fill=(24, 12, 52), outline=VIOLET, width=4 * c.s)
    c.text((px, sy0 + 92), "PHP", c.display(34), WHITE, anchor="mm")
    c.d.rounded_rectangle(c._p(sx - 90, sy0 + 60, sx + 90, sy1 - 40), radius=14 * c.s, outline=LINE, width=3 * c.s)
    c.text((sx, sy0 + 92), "ton site", c.display(28), TEXT, anchor="mm")
    c.text((sx, sy0 + 124), "et ses", c.mono(16), MUTED, anchor="mm")
    c.text((sx, sy0 + 146), "protections", c.mono(16), MUTED, anchor="mm")
    # une visite normale traverse ; la demande piégée s'arrête dans PHP
    c.text((c.m, ligne_ok - 46), "une visite", c.mono(20, 500), GREEN)
    trait(c, c.m, ligne_ok, px - 92, ligne_ok, GREEN)
    trait(c, px + 92, ligne_ok, sx - 92, ligne_ok, GREEN, "transmise")
    c.text((c.m, ligne_ko - 46), "une demande piégée", c.mono(20, 500), RED)
    trait(c, c.m, ligne_ko, px - 92, ligne_ko, RED)
    c.d.ellipse(c._p(px - 30, ligne_ko - 30, px + 30, ligne_ko + 30), outline=RED, width=5 * c.s)
    c.text((px, ligne_ko), "!", c.display(36), RED, anchor="mm")
    c.d.rounded_rectangle(c._p(sx - 88, ligne_ko - 10, sx + 88, ligne_ko + 80), radius=10 * c.s, fill=(40, 12, 14), outline=RED, width=3 * c.s)
    c.text((sx, ligne_ko + 20), "> ordres de", c.mono(19, 500), RED, anchor="mm")
    c.text((sx, ligne_ko + 50), "  l'attaquant", c.mono(19, 500), RED, anchor="mm")
    trait(c, px + 34, ligne_ko + 20, sx - 90, ligne_ko + 30, RED)
    c.text((sx, ligne_ok + 100), "jamais atteint :", c.mono(16), FAINT, anchor="mm")
    c.text((sx, ligne_ok + 122), "pas de défense", c.mono(16), FAINT, anchor="mm")
    c.protect(c.m, y - 10, W - c.m, sy1 + 10, pad=6)
    y = sy1 + 24
    c.para((c.m, y), "PHP fait tourner environ 7 sites sur 10. WordPress, à lui seul, 4 sur 10 (TIME, la NASA, Meta…). Versions 5.4 à 8.5.11.",
           c.mono(21), fill=MUTED, width=W - 2 * c.m)
    comme(c, "un défaut dans le ciment utilisé par 7 maisons sur 10.")


def php_suite(c):
    c.tag((c.m, 160), "faille_1")
    y = c.para((c.m, 206), "Dans la mémoire de PHP.", c.display(58), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m) + 80
    # la demande, rangée champ par champ dans la mémoire
    champs = [("page demandée", "/contact", True), ("formulaire", "nom, message", True), ("pièce jointe", "▮▮▮▮▮▯▯▯▯", False)]
    for k, (nom, val, ok) in enumerate(champs):
        yy = y + k * 86
        c.d.rectangle(c._p(c.m, yy, c.m + 560, yy + 70), fill=(20, 70, 50) if ok else (60, 14, 18), outline=GREEN if ok else RED, width=2 * c.s)
        c.text((c.m + 20, yy + 35), nom, c.mono(21, 500), WHITE, anchor="lm")
        c.text((c.m + 300, yy + 35), val if ok else "à moitié", c.mono(21), TEXT if ok else RED, anchor="lm")
        if ok:
            c.check(c.m + 590, yy + 22, 26)
    c.text((c.m, y - 30), "LA MÉMOIRE DE PHP", c.mono(17, 500), FAINT)
    # mémoire saturée
    bx = c.m + 650
    c.d.rounded_rectangle(c._p(bx, y + 172, W - c.m, y + 242), radius=10 * c.s, fill=(60, 14, 18), outline=RED, width=3 * c.s)
    c.text(((bx + W - c.m) / 2, y + 207), "mémoire pleine !", c.mono(20, 500), RED, anchor="mm")
    trait(c, bx - 4, y + 207, c.m + 566, y + 207, RED)
    c.protect(c.m, y - 40, W - c.m, y + 260, pad=6)
    y += 300
    for n, texte in [("1", "Ton site reçoit une demande. Avant de la lui passer, PHP la range dans sa mémoire, morceau par morceau."),
                     ("2", "La demande piégée le pousse à manquer de mémoire en plein rangement. PHP s'arrête net : un morceau reste à moitié écrit."),
                     ("3", "En nettoyant, PHP se fie à ce morceau sans le vérifier. L'attaquant y avait caché ses propres instructions : le serveur les exécute.")]:
        c.text((c.m, y), n, c.display(44), VIOLET)
        y = c.para((c.m + 60, y + 6), texte, c.mono(24), fill=TEXT, width=W - 2 * c.m - 60) + 22
    c.para((c.m, y + 4), "Tout ça avant que ton site ne démarre : ses protections n'y peuvent rien. Les détails ont fuité la veille du correctif.",
           c.mono(24, 500), fill=GREEN, width=W - 2 * c.m)


def gitlab(c):
    y = entete(c, 2, "GitLab", "21 octobre · la note maximale", 10)
    y = c.para((c.m, y + 6), "GitLab range le code des logiciels de nombreuses entreprises. Une « règle de recherche » piégée y fait déborder un compteur, et ouvre la porte à n'importe qui, sans compte.",
               c.mono(24), fill=TEXT, width=W - 2 * c.m) + 40
    cx = W / 2
    noeud(c, c.m + 120, y + 60, 240, 100, "Quelqu'un", "sans compte", RED)
    noeud(c, W - c.m - 150, y + 60, 300, 100, "GitLab", "le code de l'entreprise", TEXT)
    trait(c, c.m + 244, y + 60, W - c.m - 302, y + 60, RED, "règle piégée")
    y += 150
    # le compteur qui déborde
    c.text((c.m, y), "DANS GITLAB, UN COMPTEUR (EXEMPLE)", c.mono(17, 500), FAINT)
    y += 34
    noeud(c, c.m + 130, y + 60, 260, 110, "70 000", "valeur à compter", TEXT)
    c.d.rounded_rectangle(c._p(cx - 90, y + 5, cx + 90, y + 115), radius=14 * c.s, outline=AMBRE, width=3 * c.s)
    c.text((cx, y + 40), "case prévue", c.mono(18, 500), AMBRE, anchor="mm")
    c.text((cx, y + 76), "max 32 767", c.mono(20, 500), AMBRE, anchor="mm")
    noeud(c, W - c.m - 130, y + 60, 260, 110, "4 464", "ce qui est gardé", RED)
    trait(c, c.m + 262, y + 60, cx - 92, y + 60, MUTED)
    trait(c, cx + 92, y + 60, W - c.m - 262, y + 60, RED)
    c.text(((cx + 92 + W - c.m - 262) / 2, y + 140), "déborde", c.mono(18, 500), RED, anchor="mm")
    y += 180
    c.para((c.m, y), "Le nombre ne tient pas dans sa case : il « fait le tour » et devient petit. GitLab réserve alors trop peu de mémoire, et la suite déborde (slide suivante).",
           c.mono(23), fill=TEXT, width=W - 2 * c.m)
    c.protect(c.m, y - 340, W - c.m, y, pad=6)
    comme(c, "un compteur kilométrique qui repasse à zéro.")


def gitlab_suite(c):
    c.tag((c.m, 160), "faille_2")
    y = c.para((c.m, 206), "Le programme écrit plus loin que prévu.", c.display(58), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m) + 50
    n, cw, ch = 10, (W - 2 * c.m) / 10, 90
    for k in range(n):  # la mémoire : des cases ; 4 réservées, puis la zone voisine
        x = c.m + k * cw
        reserve, deborde = k < 4, 4 <= k < 7
        fond = (20, 70, 50) if reserve else ((80, 20, 24) if deborde else SURFACE)
        c.d.rectangle(c._p(x + 3, y, x + cw - 3, y + ch), fill=fond, outline=GREEN if reserve else (RED if deborde else LINE), width=2 * c.s)
    c.text((c.m + 2 * cw, y + ch + 22), "la place réservée", c.mono(20, 500), GREEN, anchor="ma")
    c.text((c.m + 5.5 * cw, y + ch + 22), "écrit en trop", c.mono(20, 500), RED, anchor="ma")
    c.text((c.m + 8.5 * cw, y + ch + 22), "la suite", c.mono(20), FAINT, anchor="ma")
    c.d.line(c._p(c.m, y - 26, c.m + 7 * cw - 6, y - 26), fill=RED, width=3 * c.s)
    c.d.polygon(c._p(c.m + 7 * cw - 6, y - 26, c.m + 7 * cw - 22, y - 34, c.m + 7 * cw - 22, y - 18), fill=RED)
    c.protect(c.m, y - 40, W - c.m, y + ch + 60, pad=6)
    y += ch + 100
    for k, texte in [("1", "Pour chercher dans du texte, GitLab utilise des « règles de recherche » (ex. : « trouve tous les e-mails »)."),
                     ("2", "Une règle piégée, très longue, fait déborder un compteur. Comme le compteur kilométrique, il repasse à un petit nombre."),
                     ("3", "Le programme réserve donc trop peu de place, puis écrit la règle en entier : il déborde sur la mémoire d'à côté. C'est là que l'attaquant place ses commandes.")]:
        c.text((c.m, y), k, c.display(44), VIOLET)
        y = c.para((c.m + 60, y + 6), texte, c.mono(24), fill=TEXT, width=W - 2 * c.m - 60) + 22
    c.para((c.m, y + 4), "Sans compte, sans mot de passe. Présent depuis la version 7.0, en 2014 : 12 ans. GitLab.com est déjà corrigé.",
           c.mono(24, 500), fill=GREEN, width=W - 2 * c.m)


def cadenas(c, x, y, taille, couleur):
    c.d.arc(c._p(x + taille * 0.2, y, x + taille * 0.8, y + taille * 0.7), start=180, end=360, fill=couleur, width=int(taille * 0.09) * c.s)
    c.d.line(c._p(x + taille * 0.2, y + taille * 0.35, x + taille * 0.2, y + taille * 0.5), fill=couleur, width=int(taille * 0.09) * c.s)
    c.d.line(c._p(x + taille * 0.8, y + taille * 0.35, x + taille * 0.8, y + taille * 0.5), fill=couleur, width=int(taille * 0.09) * c.s)
    c.d.rounded_rectangle(c._p(x, y + taille * 0.45, x + taille, y + taille * 1.1), radius=int(taille * 0.1) * c.s, fill=couleur)


def certificats(c):
    y = entete(c, 3, "Une clé qui valait… 4", "17-21 octobre · l'autorité de certificats eMudhra")
    y = c.para((c.m, y + 6), "Le cadenas d'un site ne vaut que si la signature de son certificat est infalsifiable. Avec la clé d'eMudhra, n'importe qui pouvait en signer de faux.",
               c.mono(24), fill=TEXT, width=W - 2 * c.m) + 50
    colonnes = [c.m + 120, W / 2 - 10, W - c.m - 130]
    for rangee, (signataire, sous, couleur, verdict) in enumerate([
            ("eMudhra", "sa clé secrète", GREEN, "vrai site"),
            ("Un pirate", "a la clé : 4", RED, "faux site… cadenas !")]):
        yy = y + rangee * 270
        c.text((c.m, yy - 8), "NORMALEMENT" if rangee == 0 else "AVEC LA CLÉ RETROUVÉE", c.mono(17, 500), GREEN if rangee == 0 else RED)
        yy += 90
        noeud(c, colonnes[0], yy, 240, 110, signataire, sous, couleur)
        noeud(c, colonnes[1], yy, 200, 110, "certificat", "ton-site.com", couleur)
        c.d.rounded_rectangle(c._p(colonnes[2] - 130, yy - 55, colonnes[2] + 130, yy + 55), radius=14 * c.s, fill=SURFACE, outline=couleur, width=3 * c.s)
        cadenas(c, colonnes[2] - 104, yy - 32, 38, GREEN)
        c.text((colonnes[2] - 48, yy - 8), "navigateur", c.mono(19, 500), WHITE, anchor="lm")
        c.text((colonnes[2], yy + 34), verdict, c.mono(15), GREEN if rangee == 0 else RED, anchor="mm")
        trait(c, colonnes[0] + 122, yy, colonnes[1] - 102, yy, couleur)
        c.text(((colonnes[0] + colonnes[1]) / 2 + 10, yy + 74), "signe", c.mono(18, 500), couleur, anchor="mm")
        trait(c, colonnes[1] + 102, yy, colonnes[2] - 132, yy, couleur)
    c.protect(c.m, y - 20, W - c.m, y + 470, pad=6)
    y += 510
    c.para((c.m, y), "Le navigateur ne voit pas la différence : la signature est « valide ». Il affiche le cadenas sur un faux site.",
           c.mono(23), fill=TEXT, width=W - 2 * c.m)
    comme(c, "un coffre-fort dont le code était 4.")


def certificats_suite(c):
    c.tag((c.m, 160), "faille_3")
    y = c.para((c.m, 206), "4 au lieu de 116 chiffres.", c.display(62), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m) + 40
    c.text((c.m, y), "Une vraie clé secrète : un nombre de cette taille-là", c.mono(21, 500), GREEN)
    chiffres = str(2 ** 384)
    groupes = " ".join(chiffres[max(0, k - 3):k] for k in range(len(chiffres), 0, -3)[::-1])
    y = c.para((c.m, y + 34), groupes, c.mono(22), fill=MUTED, width=W - 2 * c.m, leading=1.3) + 20
    c.text((c.m, y), "Les 8 clés d'eMudhra : plus petites que 256. L'une valait…", c.mono(21, 500), RED)
    c.text((W / 2, y + 120), "4", c.display(170, 700), RED, anchor="mm")
    y += 230
    for k, texte in [("1", "Une clé aussi petite se retrouve en essayant 256 nombres. Moins d'une seconde pour un ordinateur."),
                     ("2", "Avec, on pouvait signer une fausse carte d'identité pour n'importe quel site, et ton navigateur y aurait cru."),
                     ("3", "17 octobre : un chercheur prévient. Firefox bloque les 8 clés en moins de 3 heures, puis Chrome, Apple et Microsoft. Aucun faux certificat repéré.")]:
        c.text((c.m, y), k, c.display(44), VIOLET)
        y = c.para((c.m + 60, y + 6), texte, c.mono(24), fill=TEXT, width=W - 2 * c.m - 60) + 22
    c.para((c.m, y + 4), "eMudhra quitte le marché mondial des certificats.", c.mono(24, 500), fill=GREEN, width=W - 2 * c.m)


def aussi(c):
    c.tag((c.m, 170), "et_aussi")
    y = c.para((c.m, 226), "Et ce n'est pas tout.", c.display(72), fill=WHITE, leading=1.1, glitch=True, slice=0,
               width=W - 2 * c.m)
    y = c.para((c.m, y + 20), "Les autres alertes de ces derniers jours :", c.mono(26), fill=MUTED, width=W - 2 * c.m) + 40
    for nom, date, texte in [
        ("Node.js", "21 oct.", "10 failles corrigées dans le moteur de beaucoup de sites et d'applis. La version 20 n'est plus corrigée."),
        ("Next.js", "14 oct.", "2 failles critiques dans un outil très utilisé pour faire des sites. Corrigées dans les versions 15.5.28 et 16.4.1."),
        ("BeyondTrust", "16 oct.", "L'outil qu'utilisent des services informatiques pour dépanner des ordinateurs à distance. Exploité par des espions depuis août, avant tout correctif."),
    ]:
        c.bar(c.m, y, y + 140, AMBRE if nom == "BeyondTrust" else VIOLET_SOFT)
        c.text((c.m + 36, y + 2), nom, c.display(38), WHITE)
        c.text((W - c.m, y + 14), date, c.mono(20), FAINT, anchor="ra")
        yy = c.para((c.m + 36, y + 56), texte, c.mono(23), fill=TEXT, width=W - 2 * c.m - 40)
        y = max(y + 160, yy + 34)
    c.box(c.m, y + 10, W - c.m, y + 140, fill=SURFACE, outline=AMBRE)
    c.protect(c.m, y + 10, W - c.m, y + 140, pad=4)
    c.para((c.m + 36, y + 36), "Pourquoi tout en même temps ? Les éditeurs publient leurs correctifs à date prévue, préparés en secret. Pour PHP, le secret a fuité la veille.",
           c.mono(23, 500), fill=AMBRE, width=W - 2 * c.m - 72)


def pourquoi(c):
    c.tag((c.m, 170), "et_maintenant")
    y = c.para((c.m, 226), "Ce que ça change pour toi.", c.display(70), fill=WHITE, leading=1.1, glitch=True, slice=1,
               width=W - 2 * c.m) + 50
    for titre, texte, couleur in [
        ("Tu as un site", "Demande à ton développeur ou à ton hébergeur si PHP est à jour : 8.2 ou plus récent, avec le correctif du 21 octobre. Une version plus ancienne ne sera pas corrigée.", GREEN),
        ("Ton entreprise a son propre GitLab", "La mise à jour est à faire maintenant, sans attendre.", GREEN),
        ("Tu es simple utilisateur", "Garde ton navigateur à jour. Pour les certificats, c'est déjà réglé de ton côté.", VIOLET_SOFT),
    ]:
        c.bar(c.m, y, y + 150, couleur)
        c.text((c.m + 36, y + 6), titre, c.display(38), WHITE)
        yy = c.para((c.m + 36, y + 60), texte, c.mono(25), fill=TEXT, width=W - 2 * c.m - 40)
        y = max(y + 170, yy + 40)
    c.para((c.m, y + 10), "La sécurité d'un site, ce n'est pas une fois pour toutes : ce sont des mises à jour, souvent.",
           c.display(34, 500), fill=GREEN, width=W - 2 * c.m, leading=1.2)
    c.para((c.m, H - 170), "Sources : php.net, CISA, GitLab, Mozilla, W3Techs, WordPress VIP.", c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [accroche, php, php_suite, gitlab, gitlab_suite, certificats, certificats_suite, aussi, pourquoi]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for vieux in OUT.glob("0*.png"):
        vieux.unlink()
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="partage-le à ton équipe" if i == len(SLIDES) else "glisse", arrow=i < len(SLIDES))
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
