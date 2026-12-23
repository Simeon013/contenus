"""Conseil commerçants : ta fiche Google (Google Business Profile) à jour avant janvier, en 10 minutes.

    python modeles/conseil_fiche_google.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-28-conseil-fiche-google/.
Mise en page « liste à cocher » : une case par réglage, et le chemin exact dans les menus
(libellés de l'aide officielle de Google, en français, lue le 16/12/2026) :
horaires exceptionnels (jusqu'à 6 jours d'affilée ; au-delà « temporairement fermé »),
photos (JPG ou PNG, 720 × 720 px conseillés, 24 à 48 h avant d'apparaître), contact
(numéros, site en https, bouton WhatsApp selon les pays), réponses aux avis, posts.
Aucun logo ni couleur de Google : les menus sont écrits en texte, dans la DA.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from conseil_site_telephone import case_a_cocher  # noqa: E402
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-28-conseil-fiche-google"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
SOURCE = "Source : aide officielle de Google pour les fiches d'établissement (support.google.com/business)."


def nb(s):
    return s.replace(" :", " :").replace(" ›", " ›").replace("« ", "« ").replace(" »", " »")


def slide(i):
    c = Canvas(W, H)
    c.header(70, "COMMERÇANTS · FICHE GOOGLE", f"{i:02d}/{TOTAL:02d}")
    return c


def chemin(c, y, etapes):
    """Le chemin dans les menus : des étiquettes reliées par des flèches, sur plusieurs lignes si besoin."""
    x, f = c.m, c.mono(25, 500)
    for k, e in enumerate(etapes):
        larg = c.length(e, f) + 36
        if x + larg > W - c.m:
            x, y = c.m, y + 76
        c.d.rounded_rectangle(c._p(x, y, x + larg, y + 54), radius=10 * c.s, fill=SURFACE, outline=LINE, width=2 * c.s)
        c.text((x + 18, y + 27), e, f, WHITE, anchor="lm")
        c.protect(x, y, x + larg, y + 54, pad=4)
        x += larg
        if k < len(etapes) - 1:
            c.arrow(x + 14, y + 27, length=22, fill=GREEN)
            x += 50
    return y + 54


def entete(c, n, titre):
    case_a_cocher(c, c.m, 160, taille=56, cochee=True)
    c.text((c.m + 80, 188), f"réglage {n}/4", c.mono(26, 500), GREEN, anchor="lm")
    return c.para((c.m, 250), nb(titre), c.display(60), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)


def encadre(c, y, texte, couleur=AMBRE, h=130):
    c.box(c.m, y, W - c.m, y + h, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + h, pad=4)
    c.bar(c.m, y, y + h, color=couleur)
    c.para((c.m + 36, y + 28), nb(texte), c.mono(26, 500), width=W - 2 * c.m - 72, fill=couleur)
    return y + h


def couverture(c):
    c.tag((c.m, 170), "fiche_google")
    y = c.para((c.m, 226), "Ta fiche Google, à jour avant janvier.", c.display(70),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 26), nb("Quand on cherche ta boutique, c'est souvent elle qu'on voit en premier, avant ton site : horaires, photos, numéro, avis. 4 réglages, 10 minutes."),
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 50
    for texte in ("Les horaires des fêtes", "Des photos récentes", "Le bon numéro, et WhatsApp", "Une réponse à chaque avis"):
        case_a_cocher(c, c.m, y, taille=52, cochee=False)
        c.text((c.m + 80, y + 26), texte, c.mono(32, 500), WHITE, anchor="lm")
        y += 96
    c.para((c.m, y + 30), "Enregistre-le, et coche au fur et à mesure.", c.mono(25), fill=MUTED, width=W - 2 * c.m)


def horaires(c):
    y = entete(c, 1, "Les horaires des fêtes.") + 34
    y = c.para((c.m, y), nb("Fermé le 1er janvier ? Ouvert plus tard le 31 ? Sans « horaires exceptionnels », Google affiche tes horaires habituels, et des clients trouvent porte close."),
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = chemin(c, y, ["Modifier", "Informations", "Horaires", "Horaires exceptionnels"]) + 46
    y = c.para((c.m, y), nb("Choisis la date, coche « Fermé » ou indique les heures, puis Enregistrer."),
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 40
    encadre(c, y, "Jusqu'à 6 jours d'affilée. Au-delà, il existe l'option « temporairement fermé ».", h=150)
    c.para((c.m, 1130), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def photos(c):
    y = entete(c, 2, "Des photos récentes.") + 34
    y = c.para((c.m, y), nb("La devanture (pour qu'on te reconnaisse dans la rue), tes produits, l'intérieur. Une photo d'il y a 3 ans, c'est une boutique qui a l'air fermée."),
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = chemin(c, y, ["Ta fiche", "Photos", "Ajouter des photos"]) + 46
    for texte in ("JPG ou PNG, de 10 Ko à 5 Mo", "720 × 720 pixels conseillés", "24 à 48 h avant qu'elles apparaissent"):
        c.check(c.m + 6, y + 6, 22)
        c.text((c.m + 50, y), texte, c.mono(27), WHITE)
        y += 56
    encadre(c, y + 24, "Ta fiche doit être validée par Google pour que les photos s'affichent.", couleur=MUTED, h=130)
    c.para((c.m, 1130), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def contact(c):
    y = entete(c, 3, "Le bon numéro, et WhatsApp.") + 34
    y = c.para((c.m, y), nb("Un numéro qui ne répond plus, et le client appelle le concurrent. Vérifie le numéro, ajoute-en jusqu'à 2 de plus, et l'adresse de ton site (en https://)."),
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = chemin(c, y, ["Modifier", "Contact", "Chat", "WhatsApp"]) + 46
    y = c.para((c.m, y), nb("Le bouton « Chat » ouvre une discussion WhatsApp avec toi, directement depuis la fiche."),
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 40
    encadre(c, y, "Pas encore proposé dans tous les pays : si l'option n'apparaît pas, c'est normal.", couleur=MUTED, h=130)
    c.para((c.m, 1130), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


def avis(c):
    y = entete(c, 4, "Une réponse à chaque avis.") + 34
    y = c.para((c.m, y), nb("Un merci pour les bons, une réponse calme pour les mauvais. Celui qui lit les avis lit aussi tes réponses."),
               c.mono(27), fill=TEXT, width=W - 2 * c.m) + 40
    y = chemin(c, y, ["Voir les avis", "Répondre"]) + 50
    y = encadre(c, y, "Google le dit lui-même : répondre « montre que vous êtes à l'écoute de vos clients ».", couleur=GREEN, h=130) + 40
    y = c.para((c.m, y), nb("Bonus : un post « Actualité » ou « Offre » (Posts › Ajouter un post) pour annoncer tes horaires de janvier."),
               c.mono(26), fill=AMBRE, width=W - 2 * c.m) + 30
    c.para((c.m, y), "Partage-le à un commerçant qui en a besoin.", c.mono(25), fill=MUTED, width=W - 2 * c.m)
    c.para((c.m, 1130), SOURCE, c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, horaires, photos, contact, avis]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
