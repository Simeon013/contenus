"""Actu : mardi 21 octobre 2026, journée noire pour la sécurité du web (PHP, GitLab, certificats).

    python modeles/actu_journee_noire.py

Sortie : 6 slides 1080 × 1350 et un PDF, dans calendrier/2026-10-23-actu-journee-noire/.
Mise en page « fiche d'alerte » : une faille par slide, son image simple, sa note, qui est touché.
On explique le principe, jamais le mode d'emploi : aucun détail qui aiderait une attaque.
Faits (sources dans le post.yml) : PHP 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35 (21/10), versions 5.4
à 8.5.11 touchées, 9,2/10, fuite la veille, ~70 % des sites (W3Techs) ; GitLab 19.5.1 et
suivantes (21/10), 10/10, depuis la 7.0 (juin 2014), GitLab.com déjà corrigé ; eMudhra :
8 certificats intermédiaires aux clés devinables, bloqués par Firefox (17/10), Chrome, Apple,
Microsoft ; eMudhra quitte le marché mondial des certificats.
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
    """La note de gravité : une barre de 10 cases."""
    pas = largeur / sur
    for k in range(sur):
        plein = k < round(note)
        c.d.rectangle(c._p(x + k * pas, y, x + (k + 1) * pas - 6, y + 30), fill=RED if plein else None,
                      outline=RED if plein else LINE, width=2 * c.s)
    c.text((x + largeur + 24, y + 15), f"{note:g}/10".replace(".", ","), c.display(36), RED, anchor="lm")


def fiche(c, i, nom, sous_titre, note, image, quoi, qui):
    c.tag((c.m, 160), f"faille_{i}")
    y = c.para((c.m, 210), nom, c.display(80), fill=WHITE, leading=1.05, glitch=True, slice=0, width=W - 2 * c.m)
    c.text((c.m, y + 14), sous_titre, c.mono(25), MUTED)
    y += 76
    c.text((c.m, y), "gravité", c.mono(20), FAINT)
    jauge(c, c.m + 120, y - 8, note)
    y += 70
    lignes = len(c.wrap(image, c.display(36, 500), W - 2 * c.m - 72))
    hb = 90 + lignes * 44
    c.box(c.m, y, W - c.m, y + hb, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + hb, pad=4)
    c.text((c.m + 36, y + 26), "L'IMAGE", c.mono(19, 500), VIOLET_SOFT)
    c.para((c.m + 36, y + 62), image, c.display(36, 500), fill=WHITE, leading=1.2, width=W - 2 * c.m - 72)
    y += hb + 40
    c.text((c.m, y), "CE QUI SE PASSE", c.mono(19, 500), GREEN)
    y = c.para((c.m, y + 34), quoi, c.mono(26), fill=TEXT, width=W - 2 * c.m) + 30
    c.text((c.m, y), "QUI EST TOUCHÉ", c.mono(19, 500), GREEN)
    c.para((c.m, y + 34), qui, c.mono(26), fill=TEXT, width=W - 2 * c.m)


def accroche(c):
    c.tag((c.m, 170), "actu")
    y = c.para((c.m, 226), "Mardi 21 octobre : journée noire pour la sécurité du web.", c.display(72), fill=WHITE,
               leading=1.1, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), "Trois failles critiques en quelques jours. Expliquées simplement, sans jargon.", c.mono(28),
               fill=MUTED, width=W - 2 * c.m) + 60
    for k, (nom, detail, note) in enumerate([("PHP", "le moteur de 7 sites sur 10", "9,2"), ("GitLab", "le coffre à code des entreprises", "10"),
                                             ("Certificats", "le cadenas des sites web", "!")]):
        c.box(c.m, y, W - c.m, y + 120, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 120, pad=4)
        c.d.ellipse(c._p(c.m + 34, y + 48, c.m + 58, y + 72), fill=RED)
        c.text((c.m + 86, y + 22), nom, c.display(40), WHITE)
        c.text((c.m + 86, y + 92), detail, c.mono(22), MUTED, anchor="lm")
        c.text((W - c.m - 36, y + 60), note if note == "!" else f"{note}/10", c.display(40), RED, anchor="rm")
        y += 140
    c.tear(640, 12, -26)


def php(c):
    fiche(c, 1, "PHP", "21 octobre · surnommée « PHP2Shell »", 9.2,
          "Pas une porte mal fermée dans un appartement : une faille dans les fondations de millions d'immeubles.",
          "Deux failles dans PHP lui-même permettent de prendre la main sur un serveur, sans mot de passe. Les détails ont fuité la veille du correctif.",
          "Environ 7 sites sur 10 tournent sur PHP (dont WordPress). Versions 5.4 à 8.5.11.")


def gitlab(c):
    fiche(c, 2, "GitLab", "21 octobre · note maximale", 10,
          "Un passe-partout pour le coffre où une entreprise range tous ses plans.",
          "GitLab, c'est là que beaucoup d'entreprises gardent le code de leurs logiciels. La faille permet d'y entrer et d'y lancer ses propres commandes, sans compte.",
          "Les GitLab installés par les entreprises elles-mêmes, depuis la version 7.0 (2014) : 12 ans. GitLab.com est déjà corrigé.")


def certificats(c):
    c.tag((c.m, 160), "faille_3")
    y = c.para((c.m, 210), "Les certificats", c.display(80), fill=WHITE, leading=1.05, glitch=True, slice=0, width=W - 2 * c.m)
    c.text((c.m, y + 14), "17-21 octobre · l'autorité eMudhra", c.mono(25), MUTED)
    y += 80
    c.box(c.m, y, W - c.m, y + 190, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 190, pad=4)
    c.text((c.m + 36, y + 26), "L'IMAGE", c.mono(19, 500), VIOLET_SOFT)
    c.para((c.m + 36, y + 62), "La mairie qui délivre les cartes d'identité avait un tampon que n'importe qui pouvait copier.",
           c.display(36, 500), fill=WHITE, leading=1.2, width=W - 2 * c.m - 72)
    y += 230
    c.text((c.m, y), "CE QUI SE PASSE", c.mono(19, 500), GREEN)
    y = c.para((c.m, y + 34), "Le certificat, c'est la carte d'identité d'un site : c'est lui qui donne le cadenas. eMudhra, une autorité qui en délivre, avait 8 « tampons » dont la clé secrète se devinait en quelques secondes. De quoi fabriquer un faux certificat pour n'importe quel site.",
               c.mono(25), fill=TEXT, width=W - 2 * c.m) + 30
    c.text((c.m, y), "LA RÉPONSE", c.mono(19, 500), GREEN)
    c.para((c.m, y + 34), "Firefox les a bloqués en moins de 3 heures, puis Chrome, Apple et Microsoft. eMudhra quitte le marché mondial des certificats.",
           c.mono(25), fill=TEXT, width=W - 2 * c.m)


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


def sources(c):
    c.tag((c.m, 170), "sources")
    y = c.para((c.m, 226), "Pourquoi tout le même\u00a0jour\u00a0?", c.display(68), fill=WHITE, leading=1.1, glitch=True, slice=0,
               width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Les éditeurs publient souvent leurs correctifs à date prévue, le temps de les préparer en secret. Le 21 octobre, PHP, GitLab et aussi Node.js ont publié les leurs.",
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    c.box(c.m, y, W - c.m, y + 150, fill=SURFACE, outline=AMBRE)
    c.protect(c.m, y, W - c.m, y + 150, pad=4)
    c.para((c.m + 36, y + 32), "Pour PHP, le secret n'a pas tenu : les détails ont fuité la veille. D'où l'urgence.",
           c.mono(27, 500), fill=AMBRE, width=W - 2 * c.m - 72)
    y += 210
    c.text((c.m, y), "SOURCES", c.mono(19, 500), FAINT)
    c.para((c.m, y + 34), "php.net · CISA (agence américaine de cybersécurité) · GitLab · Mozilla · W3Techs",
           c.mono(22), fill=MUTED, width=W - 2 * c.m)
    c.tear(y + 160, 14, -24)


SLIDES = [accroche, php, gitlab, certificats, sources, pourquoi]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="partage-le à ton équipe" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
