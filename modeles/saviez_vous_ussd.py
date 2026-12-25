"""« Le saviez-vous » : les codes USSD (*880#, *855#…), le menu qui marche sans Internet.

    python modeles/saviez_vous_ussd.py

Sortie : 5 slides et un PDF dans calendrier/2027-01-19-saviez-vous-ussd/.
Prévu en vidéo avec voix (proposition du 28/12) ; fait en carrousel pour prendre de l'avance (Siméon, 22/12).
Mise en page « écran partagé » : le téléphone à gauche, le serveur de l'opérateur à droite.
Faits : documentation de Microsoft sur l'USSD (Windows, pilotes réseau mobile) et rapport du groupe de travail
de l'UIT sur les services financiers numériques (2017) ; longueur maximale de 182 caractères, session en temps
réel (pas stockée comme un SMS), codes qui commencent par * et finissent par #. Aucun mode d'emploi d'opérateur :
les codes cités sont des exemples connus, et la règle de sécurité est rappelée.
"""

from pathlib import Path

from carrousel_simple import AMBRE, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, encadre, nb, rendre, source, texte, titre

OUT = ROOT / "calendrier" / "2027-01-19-saviez-vous-ussd"
SOURCES = "Sources : documentation Microsoft (USSD) ; UIT, groupe de travail sur les services financiers numériques."


def ecran(c, x, y, lignes, titre_ecran="*880#", h=460):
    c.telephone(x, y, h, contenu=lambda a, b, d, e: _menu(c, a, b, d, e, lignes, titre_ecran))


def _menu(c, x0, y0, x1, y1, lignes, entete):
    c.text(((x0 + x1) / 2, y0 + 26), entete, c.mono(18, 500), AMBRE, anchor="mm")
    y = y0 + 60
    for l in lignes:
        c.text((x0 + 14, y), l, c.mono(15), WHITE)
        y += 26


def serveur(c, x, y):
    for k in range(3):
        c.d.rounded_rectangle(c._p(x - 80, y + k * 56, x + 80, y + k * 56 + 46), radius=8 * c.s, fill=SURFACE, outline=GREEN, width=2 * c.s)
        c.d.ellipse(c._p(x + 50, y + k * 56 + 18, x + 62, y + k * 56 + 30), fill=GREEN)
    c.text((x, y + 190), "serveur de", c.mono(20), MUTED, anchor="mm")
    c.text((x, y + 216), "l'opérateur", c.mono(20), MUTED, anchor="mm")


def fleche(c, x0, x1, y, etiquette, vers_droite=True, couleur=GREEN):
    c.d.line(c._p(x0, y, x1, y), fill=couleur, width=3 * c.s)
    pointe = x1 if vers_droite else x0
    sens = -1 if vers_droite else 1
    c.d.polygon([tuple(v * c.s for v in p) for p in ((pointe, y), (pointe + sens * 18, y - 10), (pointe + sens * 18, y + 10))], fill=couleur)
    c.text(((x0 + x1) / 2, y - 22), etiquette, c.mono(18, 500), couleur, anchor="mm")


def couverture(c):
    y = titre(c, "le_saviez_vous", "*880# : un menu qui marche sans Internet.")
    texte(c, y + 20, "Pas d'appli, pas de données mobiles, même sur un téléphone à touches. Comment ?", MUTED)
    ecran(c, 300, 860, ["1. Transfert", "2. Retrait", "3. Paiements", "4. Mon compte", "", "Répondre : _"])
    serveur(c, 820, 720)
    fleche(c, 440, 720, 800, "*880#")
    fleche(c, 440, 720, 900, "le menu", vers_droite=False, couleur=AMBRE)


def canal(c):
    y = titre(c, "le_chemin", "Le code passe par le même réseau que les appels.") + 24
    y = texte(c, y, "Quand tu tapes *880# puis Appel, le code ne part pas sur Internet : il passe par le réseau téléphonique lui-même, celui qui sert aux appels et aux SMS.") + 30
    y = texte(c, y, "C'est pour ça que ça marche sur n'importe quel téléphone, partout où il y a du réseau, même sans forfait Internet.", AMBRE, 27, 500) + 40
    for i, (lab, coul) in enumerate((("Internet (données mobiles)", MUTED), ("réseau téléphonique : appels, SMS, USSD", GREEN))):
        yy = y + i * 120
        c.box(c.m, yy, c.w - c.m, yy + 90, fill=SURFACE, outline=coul)
        c.text((c.m + 30, yy + 45), lab, c.mono(26, 500), coul, anchor="lm")
        c.protect(c.m, yy, c.w - c.m, yy + 90, pad=4)
    source(c, SOURCES)


def session(c):
    y = titre(c, "en_direct", "Une vraie conversation, pas un SMS.") + 24
    y = texte(c, y, "Un SMS est déposé puis livré, parfois plus tard. L'USSD ouvre une session en direct avec le serveur de l'opérateur : il répond tout de suite, écran par écran.") + 30
    etapes = (("toi", "*880#"), ("serveur", "1. Transfert  2. Retrait…"), ("toi", "1"), ("serveur", "Numéro du destinataire ?"))
    for qui, msg in etapes:
        droite = qui == "serveur"
        coul = AMBRE if droite else GREEN
        larg = c.length(msg, c.mono(24, 500)) + 50
        x0 = c.w - c.m - larg if droite else c.m
        c.d.rounded_rectangle(c._p(x0, y, x0 + larg, y + 64), radius=18 * c.s, fill=SURFACE, outline=coul, width=2 * c.s)
        c.text((x0 + 25, y + 32), msg, c.mono(24, 500), coul, anchor="lm")
        c.protect(x0, y, x0 + larg, y + 64, pad=4)
        y += 88
    y += 10
    texte(c, y, "Chaque écran fait au plus 182 caractères. Et si tu tardes trop à répondre, la session se ferme.", MUTED, 25)
    source(c, SOURCES)


def afrique(c):
    y = titre(c, "chez_nous", "Pourquoi c'est partout en Afrique de l'Ouest.") + 30
    for t, d in (("Un téléphone à touches suffit", "pas besoin de smartphone ni d'appli à installer."),
                 ("Pas de données mobiles", "le code passe sur le réseau téléphonique, même sans forfait Internet."),
                 ("C'est simple", "des chiffres et un menu : tout le monde peut s'en servir.")):
        c.check(c.m + 6, y + 8, 24)
        c.text((c.m + 52, y), nb(t), c.mono(30, 500), WHITE)
        y = texte(c, y + 48, d, TEXT, 26, x=c.m + 52) + 34
    encadre(c, y + 10, "C'est comme ça que le Mobile Money a pu toucher tout le monde, bien avant les applis.")
    source(c, SOURCES)


def regle(c):
    y = titre(c, "la_regle", "Un code USSD, c'est toi qui le tapes. Jamais un inconnu.") + 30
    y = texte(c, y, "Un code USSD peut valider une opération sur ton compte. Si quelqu'un te dicte un code « pour débloquer un transfert » ou « recevoir un bonus », c'est une arnaque.") + 40
    encadre(c, y, "Les codes officiels sont sur le site ou en agence de ton opérateur. En cas de doute, raccroche et appelle le service client.", couleur=AMBRE)
    source(c, SOURCES)


if __name__ == "__main__":
    rendre(OUT, "LE SAVIEZ-VOUS · USSD", [couverture, canal, session, afrique, regle])
