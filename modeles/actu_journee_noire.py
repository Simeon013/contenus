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
TOTAL = 6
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


def php(c):
    y = entete(c, 1, "PHP", "21 octobre · surnommée « PHP2Shell »", 9.2)
    y = encadre(c, y, "L'IMAGE", "Un défaut dans le ciment utilisé par 7\u00a0maisons sur\u00a010.") + 34
    y = bloc(c, y, "CONCRÈTEMENT", "Quand un site reçoit une demande (une page, un formulaire), PHP la prépare d'abord en mémoire. Une demande piégée le fait «\u00a0craquer\u00a0» en plein rangement : il laisse un tiroir à moitié rempli, puis s'en sert sans vérifier. L'attaquant y glisse ses propres ordres. Et tout ça avant même que le site et ses protections ne démarrent.")
    bloc(c, y, "L'AMPLEUR", "PHP fait tourner environ 7 sites sur 10. WordPress, à lui seul, c'est 4 sites sur 10 : TIME, la NASA, le site d'actualités de Meta… Versions 5.4 à 8.5.11. Les détails ont fuité la veille du correctif.")


def gitlab(c):
    y = entete(c, 2, "GitLab", "21 octobre · la note maximale", 10)
    y = encadre(c, y, "L'IMAGE", "Le compteur kilométrique qui repasse à zéro.") + 34
    y = bloc(c, y, "CONCRÈTEMENT", "GitLab, c'est le coffre où beaucoup d'entreprises rangent le code de leurs logiciels. Pour chercher dans du texte, il utilise des «\u00a0règles de recherche\u00a0». Une règle piégée fait déborder un compteur : comme un compteur kilométrique qui repasse à 0, le programme croit avoir de la place et écrit plus loin que prévu. C'est là que l'attaquant place ses commandes. Sans compte, sans mot de passe.")
    bloc(c, y, "L'AMPLEUR", "Les GitLab installés par les entreprises elles-mêmes, depuis la version 7.0, sortie en 2014 : 12 ans. GitLab.com est déjà corrigé.")


def certificats(c):
    y = entete(c, 3, "Une clé qui valait… 4", "17-21 octobre · l'autorité de certificats eMudhra")
    y = encadre(c, y, "L'IMAGE", "Un coffre-fort dont le code était 4.") + 34
    y = bloc(c, y, "CONCRÈTEMENT", "Le certificat, c'est la carte d'identité d'un site : c'est lui qui donne le cadenas dans ton navigateur. Pour signer ces cartes, une autorité garde une clé secrète : un nombre de 116 chiffres, plus de possibilités que d'atomes dans l'univers. eMudhra en avait 8 plus petites que 256. L'une valait 4. Retrouvées en moins d'une seconde, de quoi fabriquer un faux cadenas pour n'importe quel site.")
    bloc(c, y, "LA RÉPONSE", "Firefox les a bloquées en moins de 3 heures, puis Chrome, Apple et Microsoft. Aucun faux certificat repéré. eMudhra quitte le marché mondial des certificats.")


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


SLIDES = [accroche, php, gitlab, certificats, aussi, pourquoi]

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
