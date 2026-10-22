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


def maison(c, x, y, w, php=False, fissure=False, wp=False):
    """Une petite maison : toit, murs, et sa dalle de fondation (le « ciment »)."""
    h = w * 0.8
    c.d.polygon([c._p(x - 6, y + h * 0.42), c._p(x + w / 2, y), c._p(x + w + 6, y + h * 0.42)], outline=TEXT, width=3 * c.s)
    c.d.rectangle(c._p(x, y + h * 0.42, x + w, y + h), outline=TEXT, width=3 * c.s)
    c.d.rectangle(c._p(x + w * 0.4, y + h * 0.66, x + w * 0.6, y + h), outline=TEXT, width=2 * c.s)
    dalle = VIOLET if php else (40, 60, 52)
    c.d.rectangle(c._p(x - 10, y + h, x + w + 10, y + h + 18), fill=dalle)
    if wp:
        c.text((x + w * 0.22, y + h * 0.56), "W", c.mono(18, 500), MUTED, anchor="mm")
    if fissure:
        pts = [(x + w * 0.15, y + h), (x + w * 0.3, y + h + 9), (x + w * 0.45, y + h + 2), (x + w * 0.6, y + h + 14), (x + w * 0.8, y + h + 4)]
        c.d.line([c._p(*p) for p in pts], fill=RED, width=4 * c.s)


def php(c):
    y = entete(c, 1, "PHP", "21 octobre · surnommée « PHP2Shell »", 9.2)
    y = encadre(c, y, "L'IMAGE", "Un défaut dans le ciment utilisé par 7 maisons sur 10.") + 50
    w, ecart = 120, 46
    x0 = (W - (5 * w + 4 * ecart)) / 2
    for k in range(10):
        ligne, col = divmod(k, 5)
        maison(c, x0 + col * (w + ecart), y + ligne * 175, w, php=k < 7, fissure=k < 7, wp=k < 4)
    c.protect(x0 - 20, y, x0 + 5 * w + 4 * ecart + 20, y + 330, pad=6)
    y += 360
    c.d.rectangle(c._p(c.m, y + 4, c.m + 30, y + 22), fill=VIOLET)
    c.text((c.m + 44, y + 13), "PHP : environ 7 sites sur 10", c.mono(23, 500), WHITE, anchor="lm")
    c.text((c.m + 44, y + 55), "W  = WordPress : 4 sites sur 10 (TIME, la NASA, Meta…)", c.mono(21), MUTED, anchor="lm")
    c.text((c.m + 44, y + 95), "Versions 5.4 à 8.5.11 : des années de sites concernés.", c.mono(21), MUTED, anchor="lm")


def tiroirs(c, x, y, w, h, piege=False):
    c.d.rounded_rectangle(c._p(x, y, x + w, y + h), radius=12 * c.s, fill=SURFACE, outline=VIOLET, width=3 * c.s)
    for k in range(3):
        yy = y + 18 + k * (h - 30) / 3
        plein = 0.45 if (piege and k == 1) else 1
        c.d.rectangle(c._p(x + 18, yy, x + w - 18, yy + (h - 30) / 3 - 12), outline=TEXT, width=2 * c.s)
        c.d.rectangle(c._p(x + 24, yy + 6, x + 24 + (w - 48) * plein, yy + (h - 30) / 3 - 18),
                      fill=RED if (piege and k == 1) else (20, 70, 50))


def php_suite(c):
    c.tag((c.m, 160), "faille_1 · concrètement")
    y = c.para((c.m, 206), "Le piège se joue avant le site.", c.display(60), fill=WHITE, leading=1.1, glitch=True, slice=0, width=W - 2 * c.m) + 50
    # trois étapes : la demande, PHP qui prépare, le site
    bw, bh = 250, 190
    xs = [c.m, (W - bw) / 2, W - c.m - bw]
    # la demande : une enveloppe piégée
    x = xs[0]
    c.d.rectangle(c._p(x + 30, y + 40, x + bw - 30, y + 150), outline=RED, width=3 * c.s)
    c.d.line(c._p(x + 30, y + 40, x + bw / 2, y + 100, x + bw - 30, y + 40), fill=RED, width=3 * c.s)
    c.text((x + bw / 2, y + bh + 20), "la demande piégée", c.mono(20, 500), RED, anchor="ma")
    tiroirs(c, xs[1], y, bw, bh, piege=True)
    c.text((xs[1] + bw / 2, y + bh + 20), "PHP la prépare", c.mono(20, 500), WHITE, anchor="ma")
    c.text((xs[1] + bw / 2, y + bh + 50), "un tiroir à moitié rempli", c.mono(18), RED, anchor="ma")
    x = xs[2]
    c.d.rounded_rectangle(c._p(x, y, x + bw, y + bh), radius=12 * c.s, outline=LINE, width=3 * c.s)
    c.text((x + bw / 2, y + 70), "le site", c.display(32), FAINT, anchor="mm")
    c.text((x + bw / 2, y + 115), "+ ses protections", c.mono(19), FAINT, anchor="mm")
    c.text((x + bw / 2, y + bh + 20), "pas encore démarrés", c.mono(20, 500), FAINT, anchor="ma")
    for a, b in [(0, 1), (1, 2)]:
        c.arrow(xs[a] + bw + 8, y + bh / 2, xs[b] - xs[a] - bw - 18, fill=MUTED)
    c.protect(c.m, y, W - c.m, y + bh + 70, pad=6)
    y += bh + 120
    for n, texte in [("1", "Ton site reçoit une demande : une page, un formulaire. Avant de la lui donner, PHP la range en mémoire, comme dans des tiroirs."),
                     ("2", "Une demande piégée le fait manquer de mémoire en plein rangement. Il s'arrête, et laisse un tiroir à moitié rempli."),
                     ("3", "En faisant le ménage, il se sert de ce tiroir sans vérifier. L'attaquant y avait glissé ses propres ordres : le serveur les exécute.")]:
        c.text((c.m, y), n, c.display(44), VIOLET)
        y = c.para((c.m + 60, y + 6), texte, c.mono(24), fill=TEXT, width=W - 2 * c.m - 60) + 24
    c.para((c.m, y + 6), "Les protections du site n'y peuvent rien : elles n'ont pas encore démarré.", c.mono(24, 500), fill=GREEN, width=W - 2 * c.m)


def compteur(c, x, y, chiffres, couleur, taille=86):
    case_w = taille * 0.75
    for k, ch in enumerate(chiffres):
        c.d.rounded_rectangle(c._p(x + k * (case_w + 10), y, x + k * (case_w + 10) + case_w, y + taille * 1.2), radius=8 * c.s,
                              fill=SURFACE, outline=couleur, width=3 * c.s)
        c.text((x + k * (case_w + 10) + case_w / 2, y + taille * 0.6), ch, c.display(taille, 700), couleur, anchor="mm")
    return x + len(chiffres) * (case_w + 10)


def gitlab(c):
    y = entete(c, 2, "GitLab", "21 octobre · la note maximale", 10)
    y = encadre(c, y, "L'IMAGE", "Le compteur kilométrique qui repasse à zéro.") + 70
    largeur = 5 * (70 * 0.75 + 10)
    xc = (W - largeur) / 2
    x = compteur(c, xc, y, "99999", TEXT, 70)
    c.text((x + 20, y + 42), "+1", c.display(44), GREEN, anchor="lm")
    y += 130
    c.arrow(W / 2, y, 50, down=True, fill=MUTED)
    y += 70
    compteur(c, xc, y, "00000", RED, 70)
    c.protect(c.m, y - 200, W - c.m, y + 90, pad=6)
    y += 130
    c.para((c.m, y), "Ta voiture n'a pas fait zéro kilomètre. Mais le compteur n'avait que 5 cases : arrivé au bout, il repart à 0. Un programme peut se tromper exactement de la même façon.",
           c.mono(24), fill=TEXT, width=W - 2 * c.m)
    c.para((c.m, H - 200), "GitLab, c'est le coffre où beaucoup d'entreprises rangent le code de leurs logiciels.", c.mono(22, 500), fill=GREEN, width=W - 2 * c.m)


def gitlab_suite(c):
    c.tag((c.m, 160), "faille_2 · concrètement")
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
    y = encadre(c, y, "L'IMAGE", "Un coffre-fort dont le code était 4.") + 50
    # la barre d'adresse et son cadenas
    c.d.rounded_rectangle(c._p(c.m, y, W - c.m, y + 80), radius=40 * c.s, fill=SURFACE, outline=LINE, width=2 * c.s)
    cadenas(c, c.m + 34, y + 18, 40, GREEN)
    c.text((c.m + 96, y + 40), "ton-site.com", c.mono(28, 500), WHITE, anchor="lm")
    y += 120
    # la carte d'identité du site
    x0, x1 = c.m + 60, W - c.m - 60
    c.d.rounded_rectangle(c._p(x0, y, x1, y + 250), radius=18 * c.s, fill=(10, 30, 22), outline=TEXT, width=3 * c.s)
    c.text((x0 + 36, y + 30), "CARTE D'IDENTITÉ DU SITE", c.mono(20, 500), MUTED)
    c.text((x0 + 36, y + 80), "ton-site.com", c.display(40), WHITE)
    c.text((x0 + 36, y + 140), "certifié par : eMudhra", c.mono(22), TEXT)
    cx, cy = x1 - 110, y + 150
    c.d.ellipse(c._p(cx - 70, cy - 70, cx + 70, cy + 70), outline=RED, width=5 * c.s)
    c.text((cx, cy - 12), "TAMPON", c.mono(18, 500), RED, anchor="mm")
    c.text((cx, cy + 22), "code : 4", c.mono(20, 500), RED, anchor="mm")
    c.protect(c.m, y - 120, W - c.m, y + 250, pad=6)
    y += 290
    c.para((c.m, y), "Le certificat, c'est la carte d'identité d'un site : c'est lui qui donne le cadenas. Une autorité la signe avec son tampon secret. Si le tampon se copie, n'importe qui peut fabriquer une fausse carte.",
           c.mono(24), fill=TEXT, width=W - 2 * c.m)


def certificats_suite(c):
    c.tag((c.m, 160), "faille_3 · concrètement")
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
