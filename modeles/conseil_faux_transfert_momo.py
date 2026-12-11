"""Sécurité (sujet béninois) : l'arnaque au faux transfert Mobile Money,
« je me suis trompé de numéro, renvoie-moi l'argent ».

    python modeles/conseil_faux_transfert_momo.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-12-21-conseil-faux-transfert-momo/.
Mise en page « fausse interface » : les écrans sont redessinés dans la DA, sans logo ni couleur
d'opérateur ; le numéro, le nom et les montants sont inventés. Aucun mode d'emploi pour l'escroc :
seulement les signes et le bon réflexe.
Faits : alerte du CNIN (Centre national d'investigations numériques), relayée par la presse
béninoise (faux message de transfert puis appel « erreur de destinataire » ; seuls les messages de
l'opérateur prouvent un transfert ; en cas de vraie erreur, c'est à l'expéditeur de contacter son
opérateur ; ne jamais rembourser après l'appel d'un inconnu). Service client MTN : 111 (mtn.bj).
Vérifié le 9/12 : les pages de MTN et de Moov ne donnent ni code de solde ni numéro Moov
confirmé, donc aucun code dans le visuel.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-21-conseil-faux-transfert-momo"
W, H = 1080, 1350
TOTAL = 5
AMBRE = (242, 184, 75)
NUMERO = "+229 01 •• •• •• ••"
BULLE = (14, 40, 28)


def nb(s):
    """Espaces insécables : dans les montants (25 000) et autour de la ponctuation française."""
    s = re.sub(r"(\d) (\d{3})", "\\1\u00a0\\2", s)
    s = re.sub(r" ([:;!?»])", "\u00a0\\1", s)
    return s.replace("« ", "«\u00a0").replace("MTN : 111", "MTN\u00a0:\u00a0111")


def slide(i):
    c = Canvas(W, H)
    c.header(70, "SÉCURITÉ · MOBILE MONEY", f"{i:02d}/{TOTAL:02d}")
    return c


def bulle(c, x0, y, x1, texte, taille=18, fond=BULLE, couleur=WHITE, contour=None):
    """Une bulle de message ; renvoie l'ordonnée sous la bulle."""
    f = c.mono(taille)
    lignes = c.wrap(nb(texte), f, x1 - x0 - 28)
    pas = taille * 1.4
    h = len(lignes) * pas + 24
    c.d.rounded_rectangle(c._p(x0, y, x1, y + h), radius=14 * c.s, fill=fond,
                          outline=contour, width=(2 * c.s) if contour else 0)
    for i, ligne in enumerate(lignes):
        c.text((x0 + 14, y + 12 + i * pas), ligne, f, couleur)
    return y + h


def barre_appli(c, ex0, ey0, ex1, titre, sous_titre=None):
    c.text((ex0 + 18, ey0 + 22), "‹", c.mono(26, 500), MUTED, anchor="lm")
    c.text((ex0 + 44, ey0 + 16), titre, c.mono(17, 500), WHITE, anchor="lm")
    if sous_titre:
        c.text((ex0 + 44, ey0 + 38), sous_titre, c.mono(13), MUTED, anchor="lm")
    c.d.line(c._p(ex0, ey0 + 56, ex1, ey0 + 56), fill=LINE, width=c.s)
    return ey0 + 76


SMS = "Transfert reçu : 25 000 FCFA de KOFFI A. Nouveau solde : 31 500 FCFA. Réf. 88410273."


def ecran_sms(c, ex0, ey0, ex1, ey1, contour=None):
    y = barre_appli(c, ex0, ey0, ex1, NUMERO, "SMS · aujourd'hui 14:02")
    bulle(c, ex0 + 14, y, ex1 - 30, SMS, contour=contour)


def ecran_appel(c, ex0, ey0, ex1, ey1):
    y = barre_appli(c, ex0, ey0, ex1, NUMERO, "SMS · aujourd'hui 14:04")
    y = bulle(c, ex0 + 14, y, ex1 - 30, SMS) + 14
    c.text(((ex0 + ex1) / 2, y + 10), "appel manqué · 14:03", c.mono(13), RED, anchor="mm")
    y += 34
    y = bulle(c, ex0 + 14, y, ex1 - 30, "Pardon, je me suis trompé de numéro. C'est l'argent de l'hôpital de ma mère.") + 10
    bulle(c, ex0 + 14, y, ex1 - 30, "Renvoie vite les 25 000 stp, je t'en supplie !", couleur=AMBRE, contour=RED)


def ecran_solde(c, ex0, ey0, ex1, ey1):
    y = barre_appli(c, ex0, ey0, ex1, "Mon compte", "appli Mobile Money")
    mx = (ex0 + ex1) / 2
    c.text((mx, y + 20), "solde disponible", c.mono(15), MUTED, anchor="mm")
    c.text((mx, y + 70), "6 500 FCFA", c.display(36), GREEN, anchor="mm")
    y += 130
    c.d.line(c._p(ex0 + 14, y, ex1 - 14, y), fill=LINE, width=c.s)
    c.text((ex0 + 18, y + 26), "dernières opérations", c.mono(14, 500), MUTED, anchor="lm")
    for i, (libelle, montant) in enumerate((("Achat crédit", "- 1 000"), ("Retrait", "- 10 000"), ("Dépôt", "+ 17 500"))):
        yy = y + 64 + i * 46
        c.text((ex0 + 18, yy), libelle, c.mono(15), TEXT, anchor="lm")
        c.text((ex1 - 18, yy), montant, c.mono(15, 500), WHITE, anchor="rm")
    yy = y + 64 + 3 * 46
    c.text((mx, yy + 10), "aucun transfert de 25 000", c.mono(15, 500), RED, anchor="mm")


TEL = dict(cx=290, cy=800, hauteur=700)
DROITE = 520


def texte_droite(c, y, morceaux):
    """Colonne de droite : liste de (texte, police, couleur, espace après)."""
    for texte, f, couleur, apres in morceaux:
        y = c.para((DROITE, y), nb(texte), f, width=W - c.m - DROITE, fill=couleur) + apres
    return y


def couverture(c):
    c.tag((c.m, 160), "faux_transfert")
    c.para((c.m, 214), "« Je me suis trompé de numéro, renvoie-moi l'argent. »", c.display(58),
           fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.telephone(**TEL, contenu=lambda *e: ecran_appel(c, *e))
    texte_droite(c, 560, [
        ("Un SMS t'annonce 25 000 FCFA. Puis un inconnu t'appelle, paniqué : c'était une erreur, il faut lui rendre.", c.mono(26), TEXT, 30),
        ("Sauf que l'argent n'est jamais arrivé.", c.mono(27, 500), AMBRE, 30),
        ("L'arnaque en 3 temps, et le réflexe qui la fait tomber.", c.mono(24), MUTED, 0),
    ])
    c.para((c.m, 1170), "Numéro, nom et montants inventés pour l'exemple.", c.mono(19), fill=FAINT)


def temps(c, n, titre):
    c.tag((c.m, 160), f"temps_{n}")
    c.text((W - c.m, 178), f"{n}/3", c.mono(24, 500), RED, anchor="rm")
    return c.para((c.m, 214), titre, c.display(58), fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)


def faux_sms(c):
    temps(c, 1, "Un faux SMS de transfert.")
    c.telephone(**TEL, contenu=lambda *e: ecran_sms(c, *e, contour=RED))
    texte_droite(c, 440, [
        ("Il imite une vraie notification : le montant, un nom, un « nouveau solde », une référence.", c.mono(25), TEXT, 30),
        ("Regarde l'expéditeur : un numéro ordinaire, comme le tien.", c.mono(26, 500), AMBRE, 30),
        ("N'importe qui peut écrire ce texte et l'envoyer. Seuls les messages envoyés par ton opérateur prouvent un transfert.", c.mono(24), TEXT, 0),
    ])


def appel(c):
    temps(c, 2, "L'appel qui presse.")
    c.telephone(**TEL, contenu=lambda *e: ecran_appel(c, *e))
    texte_droite(c, 380, [
        ("Une minute après, le même numéro appelle, puis écrit.", c.mono(25), TEXT, 30),
        ("Erreur de numéro, argent de l'hôpital, supplications : tout est fait pour que tu agisses vite, sans vérifier.", c.mono(25), TEXT, 30),
        ("Si tu renvoies 25 000, c'est TON argent qui part. Les 25 000 annoncés, eux, n'ont jamais existé.", c.mono(26, 500), RED, 0),
    ])


def reflexe(c):
    c.tag((c.m, 160), "le_reflexe")
    c.para((c.m, 214), "Vérifie ton vrai solde, jamais le SMS.", c.display(58),
           fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.telephone(**TEL, contenu=lambda *e: ecran_solde(c, *e))
    y = texte_droite(c, 440, [
        ("Ouvre toi-même ton appli Mobile Money ou le menu de ton opérateur. Pas un lien, pas un numéro qu'on te donne.", c.mono(25), TEXT, 36),
    ])
    for etiquette, montant, couleur in (("le SMS annonce", "31 500 FCFA", RED), ("ton vrai solde", "6 500 FCFA", GREEN)):
        c.box(DROITE, y, W - c.m, y + 100, fill=SURFACE, outline=couleur)
        c.text((DROITE + 24, y + 30), etiquette, c.mono(20), MUTED, anchor="lm")
        c.text((DROITE + 24, y + 68), montant, c.display(32), couleur, anchor="lm")
        c.protect(DROITE, y, W - c.m, y + 100, pad=4)
        y += 120
    c.para((DROITE, y + 10), nb("Pas de 25 000 sur ton compte ? C'est une arnaque."), c.mono(25, 500),
           fill=AMBRE, width=W - c.m - DROITE)


def quoi_faire(c):
    c.tag((c.m, 160), "quoi_faire")
    y = c.para((c.m, 214), "Les bons réflexes.", c.display(62), fill=WHITE, leading=1.12, glitch=True, slice=0,
               width=W - 2 * c.m) + 40
    regles = (
        (False, "Ne renvoie jamais d'argent après l'appel d'un inconnu, même s'il pleure, même s'il insiste."),
        (True, "Une vraie erreur ? C'est à celui qui a envoyé l'argent de contacter son opérateur pour annuler. Pas à toi de « rembourser »."),
        (True, "Signale le numéro au service client de ton opérateur (MTN : 111)."),
        (True, "Et si un jour tu reçois vraiment de l'argent par erreur : ne le garde pas, passe par l'opérateur."),
    )
    for bon, texte in regles:
        (c.check if bon else c.cross)(c.m + 22, y + 20, size=24)
        y = c.para((c.m + 70, y), nb(texte), c.mono(26), fill=TEXT if bon else WHITE, width=W - 2 * c.m - 70) + 34
    c.para((c.m, y + 10), "Partage-le à ta famille : ce sont souvent les parents qu'on vise.", c.mono(25, 500),
           fill=AMBRE, width=W - 2 * c.m)
    c.para((c.m, 1150), "Sources : alerte du CNIN (Centre national d'investigations numériques), relayée par la presse béninoise ; mtn.bj.",
           c.mono(19), fill=FAINT, width=W - 2 * c.m)


SLIDES = [couverture, faux_sms, appel, reflexe, quoi_faire]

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
