"""« Le saviez-vous » du jour de l'an : le bug de l'an 2000.

    python modeles/saviez_vous_an_2000.py

Sortie : 5 slides et un PDF dans calendrier/2027-01-01-saviez-vous-an-2000/.
Prévu en vidéo avec voix (proposition du 28/12) ; fait en carrousel pour prendre de l'avance (Siméon, 22/12).
Mise en page « code » : des lignes de terminal où l'année passe de 99 à 00.
Faits : rapport final de la commission spéciale du Sénat américain sur le problème de l'an 2000 (environ
100 milliards de dollars dépensés aux États-Unis, « bien dépensés ») ; années stockées sur deux chiffres pour
économiser une mémoire chère ; « 00 » indiscernable de 1900 ; peu de pannes graves le 1er janvier 2000 ;
le « bug de 2038 » : un compteur de secondes sur 32 bits, parti du 1er janvier 1970, déborde le 19 janvier 2038
à 03:14:07 UTC. Le coût mondial (les estimations varient beaucoup) est laissé de côté.
"""

from carrousel_simple import AMBRE, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, encadre, rendre, source, texte, titre
from content_kit import RED

OUT = ROOT / "calendrier" / "2027-01-01-saviez-vous-an-2000"
SOURCES = "Sources : rapport de la commission du Sénat américain sur l'an 2000 ; encyclopédie Wikipédia (an 2000, 2038)."


def terminal(c, y, lignes, h=None):
    h = h or 70 + len(lignes) * 52
    c.box(c.m, y, c.w - c.m, y + h, fill=(4, 16, 11), outline=GREEN)
    for i, col in enumerate(((235, 95, 87), (242, 184, 75), (98, 200, 110))):
        c.d.ellipse(c._p(c.m + 22 + i * 26, y + 18, c.m + 36 + i * 26, y + 32), fill=col)
    yy = y + 56
    for texte_ligne, coul in lignes:
        c.text((c.m + 30, yy), texte_ligne, c.mono(28, 500), coul)
        yy += 52
    c.protect(c.m, y, c.w - c.m, y + h, pad=4)
    return y + h


def couverture(c):
    y = titre(c, "le_saviez_vous", "31 décembre 1999, 23 h 59. Le monde retient son souffle.") + 48
    y = terminal(c, y, [("> date", MUTED), ("31/12/99 23:59:59", WHITE), ("> date", MUTED), ("01/01/00 00:00:00", AMBRE), ("> annee_complete", MUTED), ("1900 ?", RED)]) + 40
    texte(c, y, "Le bug de l'an 2000 : ce qui aurait pu arriver, et pourquoi presque rien n'est arrivé.", MUTED)


def deux_chiffres(c):
    y = titre(c, "pourquoi", "Pour économiser de la mémoire, on écrivait l'année sur 2 chiffres.") + 26
    y = texte(c, y, "Dans les années 60 et 70, la mémoire des ordinateurs coûtait très cher. Alors « 1975 » s'écrivait « 75 », et le programme ajoutait « 19 » devant.") + 36
    y = terminal(c, y, [("naissance = 75", WHITE), ("annee     = 99", WHITE), ("age       = 99 - 75 = 24", GREEN)]) + 30
    texte(c, y, "Pendant 30 ans, aucun problème.", AMBRE, 28, 500)
    source(c, SOURCES)


def minuit(c):
    y = titre(c, "a_minuit", "Puis 99 + 1 = 00. Et 00, pour la machine, c'est 1900.") + 48
    y = terminal(c, y, [("naissance = 75", WHITE), ("annee     = 00", AMBRE), ("age       = 00 - 75 = -75", RED)]) + 34
    y = texte(c, y, "Un âge négatif, des intérêts calculés sur un siècle, une facture datée de 1900 : les banques, les avions, l'électricité, les hôpitaux utilisaient souvent ces vieux programmes.") + 20
    source(c, SOURCES)


def travail(c):
    y = titre(c, "le_travail", "Presque rien n'a planté. Parce que le travail avait été fait.") + 26
    y = texte(c, y, "Pendant les années 90, des milliers de développeurs ont relu et corrigé des millions de lignes de code. Rien qu'aux États-Unis, environ 100 milliards de dollars.") + 30
    y = encadre(c, y, "Le 1er janvier 2000 : quelques pannes mineures, pas de catastrophe. Le Sénat américain a conclu que l'argent avait été bien dépensé.") + 30
    texte(c, y, "Un bug évité, ça ne se voit pas. C'est souvent le meilleur travail d'un développeur.", AMBRE, 27, 500)
    source(c, SOURCES)


def an_2038(c):
    y = titre(c, "et_ensuite", "Rendez-vous le 19 janvier 2038.") + 26
    y = texte(c, y, "Beaucoup de systèmes comptent le temps en secondes depuis le 1er janvier 1970. Sur les plus anciens, ce compteur n'a que 32 bits de place.") + 30
    y = terminal(c, y, [("secondes = 2 147 483 647", WHITE), ("# 19/01/2038 03:14:07 UTC", MUTED), ("secondes + 1", AMBRE), ("# 13/12/1901 ?!", RED)]) + 30
    texte(c, y, "La plupart des systèmes sont déjà passés à 64 bits. Le travail continue pour les autres.", MUTED, 26)
    source(c, SOURCES)


if __name__ == "__main__":
    rendre(OUT, "LE SAVIEZ-VOUS · AN 2000", [couverture, deux_chiffres, minuit, travail, an_2038])
