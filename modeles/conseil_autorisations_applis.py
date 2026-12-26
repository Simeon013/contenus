"""Conseil de janvier : qui a accès à ton micro, ta caméra et ta position ? Le tour des autorisations.

    python modeles/conseil_autorisations_applis.py

Sortie : 5 slides et un PDF dans calendrier/2027-01-12-conseil-autorisations-applis/.
Mise en page « fausse interface » : l'écran des autorisations redessiné dans la DA, sans logo.
Faits : aide Android de Google en français (support.google.com/android/answer/9431959) : chemin
Paramètres › Sécurité et confidentialité › Confidentialité › Gestionnaire d'autorisations, et les choix
« Autoriser seulement si l'appli est en cours d'utilisation », « Toujours demander », « Ne pas autoriser » ;
iPhone : Réglages › Confidentialité et sécurité (guide d'Apple « Contrôler l'accès aux informations des apps »).
Les libellés peuvent varier selon la marque et la version : c'est écrit sur la slide.
"""

from carrousel_simple import AMBRE, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, encadre, nb, rendre, source, texte, titre
from content_kit import LINE, RED

OUT = ROOT / "calendrier" / "2027-01-12-conseil-autorisations-applis"
SOURCES = "Sources : aide Android (Google) ; guide de l'iPhone (Apple). Les libellés varient selon la marque et la version."


def ecran_autorisations(c, x, y, h, lignes, entete):
    def contenu(x0, y0, x1, y1):
        c.text((x0 + 16, y0 + 24), entete, c.mono(17, 500), WHITE, anchor="lm")
        c.d.line(c._p(x0, y0 + 48, x1, y0 + 48), fill=LINE, width=c.s)
        yy = y0 + 70
        for nom, etat, coul in lignes:
            c.text((x0 + 16, yy), nom, c.mono(16, 500), WHITE, anchor="lm")
            c.text((x0 + 16, yy + 24), etat, c.mono(13), coul, anchor="lm")
            yy += 62
    c.telephone(x, y, h, contenu=contenu)


def couverture(c):
    y = titre(c, "janvier", "Qui a accès à ton micro, ta caméra et ta position ?")
    texte(c, y + 20, "Chaque appli a demandé une autorisation un jour. Tu as dit oui. 5 minutes pour faire le tri.", MUTED)
    ecran_autorisations(c, 540, 880, 640, [("Lampe torche", "Position : toujours", RED), ("Jeu de cartes", "Micro : autorisé", RED),
                                           ("WhatsApp", "Micro : si appli utilisée", GREEN), ("Cartes", "Position : si utilisée", GREEN),
                                           ("Retouche photo", "Contacts : autorisé", AMBRE)], "Autorisations")


def android(c):
    y = titre(c, "android", "Le gestionnaire d'autorisations.") + 26
    y = texte(c, y, "Paramètres › Sécurité et confidentialité › Confidentialité › Gestionnaire d'autorisations.", WHITE, 27, 500) + 24
    y = texte(c, y, "Tu choisis une autorisation (Position, Micro, Caméra) et tu vois toutes les applis qui l'ont.") + 30
    for choix, coul, note in (("Autoriser seulement si l'appli est en cours d'utilisation", GREEN, "le bon réglage par défaut"),
                              ("Toujours demander", AMBRE, "pour ce que tu utilises rarement"),
                              ("Ne pas autoriser", RED, "si l'appli n'en a aucun besoin")):
        c.box(c.m, y, c.w - c.m, y + 118, fill=SURFACE, outline=coul)
        c.para((c.m + 28, y + 18), nb(choix), c.mono(24, 500), fill=coul, width=c.w - 2 * c.m - 56)
        c.text((c.m + 28, y + 92), note, c.mono(20), MUTED, anchor="lm")
        c.protect(c.m, y, c.w - c.m, y + 118, pad=4)
        y += 136
    source(c, SOURCES)


def iphone(c):
    y = titre(c, "iphone", "Réglages › Confidentialité et sécurité.") + 26
    y = texte(c, y, "Tu y trouves Service de localisation, Micro, Caméra, Contacts, Photos : pour chacun, la liste des applis qui y ont accès.") + 30
    encadre(c, y, "Pour la position, préfère « lorsque l'app est active » plutôt que « toujours ». Et pour une appli de météo, la position approximative suffit.", couleur=GREEN)
    source(c, SOURCES)


def les_trois(c):
    y = titre(c, "a_retirer", "Les 3 qu'on retire presque toujours.") + 30
    for t, d in (("La position « toujours »", "presque aucune appli n'en a besoin quand tu ne t'en sers pas."),
                 ("Le micro des jeux et des lampes torches", "une appli qui n'enregistre rien n'a pas à écouter."),
                 ("Les contacts des applis de retouche", "ton carnet d'adresses n'a rien à faire dans un filtre photo.")):
        c.cross(c.m + 16, y + 20, 22)
        c.text((c.m + 52, y), nb(t), c.mono(29, 500), WHITE)
        y = texte(c, y + 48, d, TEXT, 25, x=c.m + 52) + 36
    encadre(c, y, "Si une appli en a vraiment besoin, elle te redemandera. Tu ne casses rien.", couleur=AMBRE)
    source(c, SOURCES)


def fin(c):
    y = titre(c, "bonne_resolution", "5 minutes en janvier, et ton téléphone t'écoute un peu moins.") + 36
    for t in ("Position : « seulement si l'appli est utilisée »", "Micro et caméra : seulement les applis qui appellent ou filment",
              "Contacts et photos : au cas par cas"):
        c.check(c.m + 6, y + 8, 24)
        y = texte(c, y, t, WHITE, 27, 500, x=c.m + 52) + 26
    texte(c, y + 20, "Partage-le à quelqu'un qui dit oui à tout.", MUTED, 25)
    source(c, SOURCES)


if __name__ == "__main__":
    rendre(OUT, "CONSEIL · TÉLÉPHONE", [couverture, android, iphone, les_trois, fin])
