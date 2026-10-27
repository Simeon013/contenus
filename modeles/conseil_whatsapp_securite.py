"""Conseil grand public : 3 réglages pour que personne ne vole ton compte WhatsApp.

    python modeles/conseil_whatsapp_securite.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-02-conseil-whatsapp-securite/.
Mise en page « fausse interface » : les écrans sont redessinés dans la DA (aucun logo ni
couleur de WhatsApp). Faits tirés du centre d'aide et du blog officiels de WhatsApp
(sources dans le post.yml) : le code d'inscription ne se partage jamais ; vérification en
deux étapes dans Paramètres › Compte, désormais avec un mot de passe (et non plus un code
à 6 chiffres) ; adresse e-mail de récupération ; clés d'accès (Paramètres › Compte › Clés d'accès).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-02-conseil-whatsapp-securite"
W, H = 1080, 1350
TOTAL = 5


def slide(i):
    c = Canvas(W, H)
    c.header(70, "CONSEIL · SÉCURITÉ", f"{i:02d}/{TOTAL:02d}")
    return c


def telephone(c, x0, y0, x1, y1):
    """Un cadre de téléphone : coins arrondis, encoche, fond sombre."""
    c.d.rounded_rectangle(c._p(x0, y0, x1, y1), radius=46 * c.s, fill=SURFACE, outline=LINE, width=3 * c.s)
    mx = (x0 + x1) / 2
    c.d.rounded_rectangle(c._p(mx - 60, y0 + 18, mx + 60, y0 + 38), radius=10 * c.s, fill=(0, 0, 0))
    c.protect(x0, y0, x1, y1, pad=8)


def bulle(c, x, y, w, texte, f, gauche=True, couleur=(14, 40, 30), trait=LINE):
    lignes = c.wrap(texte, f, w - 48)
    h = len(lignes) * f.size / c.s * 1.4 + 40
    c.d.rounded_rectangle(c._p(x, y, x + w, y + h), radius=22 * c.s, fill=couleur, outline=trait, width=2 * c.s)
    for k, l in enumerate(lignes):
        c.text((x + 24, y + 20 + k * f.size / c.s * 1.4), l, f, TEXT)
    return y + h


def ligne_reglage(c, x0, x1, y, titre, detail=None, actif=None, surligne=False):
    """Une ligne de menu de réglages, avec un interrupteur facultatif."""
    h = 104 if detail else 84
    if surligne:
        c.d.rectangle(c._p(x0, y, x1, y + h), fill=(10, 52, 36))
        c.bar(x0, y, y + h, GREEN, 6)
    c.text((x0 + 34, y + (24 if detail else h / 2)), titre, c.mono(27, 500), WHITE if surligne else TEXT,
           anchor="la" if detail else "lm")
    if detail:
        c.text((x0 + 34, y + 64), detail, c.mono(21), MUTED)
    if actif is not None:
        cx, cy = x1 - 70, y + h / 2
        fond = GREEN if actif else (40, 60, 52)
        c.d.rounded_rectangle(c._p(cx - 36, cy - 20, cx + 36, cy + 20), radius=20 * c.s, fill=fond)
        bx = cx + 16 if actif else cx - 16
        c.d.ellipse(c._p(bx - 15, cy - 15, bx + 15, cy + 15), fill=WHITE)
    else:
        c.arrow(x1 - 70, y + h / 2, 20, fill=FAINT)
    c.hline(y + h, x0 + 20, x1 - 20)
    return y + h


def chemin(c, y, etapes):
    """Le chemin dans les menus, en petites étiquettes reliées par des flèches."""
    f = c.mono(22, 500)
    larg = lambda e: c.length(e, f) + 36 + 4
    x = c.m
    for k, e in enumerate(etapes):
        x = c.chip(x, y, e, color=GREEN if k == len(etapes) - 1 else MUTED, size=22)
        if k < len(etapes) - 1:
            if x + 42 + larg(etapes[k + 1]) > W - c.m:  # la suite ne tient pas : à la ligne, sans flèche orpheline
                x, y = c.m, y + 70
            else:
                c.arrow(x + 10, y + 25, 18, fill=FAINT)
                x += 42
    return y + 60


def accroche(c):
    c.tag((c.m, 170), "whatsapp")
    y = c.para((c.m, 226), "Ton compte WhatsApp peut se voler avec 6 chiffres.", c.display(70),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "3 réglages pour l'en empêcher. 2 minutes, une fois pour toutes.", c.mono(27), fill=MUTED,
           width=W - 2 * c.m)
    x0, x1, y0 = 170, W - 170, 660
    telephone(c, x0, y0, x1, y0 + 440)
    # la notification du code, puis le message qui le réclame
    c.d.rounded_rectangle(c._p(x0 + 30, y0 + 80, x1 - 30, y0 + 200), radius=20 * c.s, fill=(12, 34, 26), outline=LINE, width=2 * c.s)
    c.text((x0 + 56, y0 + 100), "SMS · maintenant", c.mono(19), FAINT)
    c.text((x0 + 56, y0 + 138), "Ton code de vérification : 482 913", c.mono(24, 500), WHITE)
    c.text((x0 + 56, y0 + 172), "Ne le partage avec personne.", c.mono(19), MUTED)
    c.text((x0 + 40, y0 + 244), "Un ami", c.mono(20, 500), VIOLET_SOFT)
    y2 = bulle(c, x0 + 30, y0 + 276, x1 - x0 - 110, "Je t'ai envoyé un code par erreur, tu peux me le renvoyer stp ?", c.mono(23))
    c.cross(x1 - 66, y2 - 50, 26)
    c.tear(610, 12, -24)
    c.tear(1170, 10, 22, color=GREEN, alpha=0.2)


def code(c):
    c.tag((c.m, 170), "avant_tout")
    y = c.para((c.m, 226), "Ce code-là ne se donne jamais.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 30), "Le code reçu par SMS sert à installer WhatsApp sur un téléphone. Celui qui l'a peut prendre ton compte.",
               c.mono(28), fill=TEXT, width=W - 2 * c.m) + 50
    for bon, texte in [(False, "Le donner à « un ami », à « WhatsApp », à qui que ce soit."),
                       (False, "Le taper sur un site ou dans un lien reçu par message."),
                       (True, "Un proche te le réclame ? Appelle-le : son compte a peut-être été volé.")]:
        c.box(c.m, y, W - c.m, y + 132, fill=SURFACE, outline=GREEN if bon else LINE)
        c.protect(c.m, y, W - c.m, y + 132, pad=4)
        (c.check if bon else c.cross)(c.m + 32, y + 52, 26)
        c.para((c.m + 90, y + 30), texte, c.mono(25, 500 if bon else 400), fill=GREEN if bon else TEXT, width=W - 2 * c.m - 130)
        y += 156
    c.tear(y + 40, 16, -26)


def deux_etapes(c):
    c.tag((c.m, 170), "réglage_1")
    y = c.para((c.m, 226), "Active la vérification en deux étapes.", c.display(64), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = chemin(c, y + 30, ["Paramètres", "Compte", "Vérification en deux étapes", "Activer"]) + 30
    x0, x1 = 150, W - 150
    telephone(c, x0, y, x1, y + 420)
    c.text((x0 + 40, y + 70), "Compte", c.display(34), WHITE)
    yy = y + 120
    yy = ligne_reglage(c, x0, x1, yy, "Clés d'accès")
    yy = ligne_reglage(c, x0, x1, yy, "Adresse e-mail")
    ligne_reglage(c, x0, x1, yy, "Vérification en deux étapes", "mot de passe que toi seul connais", actif=True, surligne=True)
    y += 460
    c.para((c.m, y), "Même avec le code SMS, le voleur reste bloqué : il lui faut aussi ton mot de passe. Désormais, c'est un vrai mot de passe, plus seulement 6 chiffres.",
           c.mono(26), fill=TEXT, width=W - 2 * c.m)


def email(c):
    c.tag((c.m, 170), "réglage_2")
    y = c.para((c.m, 226), "Ajoute ton adresse e-mail.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m)
    y = chemin(c, y + 30, ["Paramètres", "Compte", "Vérification en deux étapes", "Adresse e-mail"]) + 40
    c.box(c.m, y, W - c.m, y + 230, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 230, pad=4)
    c.bar(c.m, y, y + 230)
    c.para((c.m + 40, y + 34), "Le jour où tu oublies ton mot de passe, c'est elle qui te permet de retrouver ton compte.",
           c.mono(28, 500), fill=GREEN, width=W - 2 * c.m - 80)
    y += 290
    c.para((c.m, y), "Mets une adresse que tu ouvres vraiment, et vérifie qu'elle est bien écrite. Une adresse fausse, c'est comme pas d'adresse.",
           c.mono(26), fill=TEXT, width=W - 2 * c.m)
    c.tear(y + 230, 14, 24)


def cle(c):
    c.tag((c.m, 170), "réglage_3")
    y = c.para((c.m, 226), "Crée une clé d'accès.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=1, width=W - 2 * c.m)
    y = chemin(c, y + 30, ["Paramètres", "Compte", "Clés d'accès", "Créer"]) + 30
    y = c.para((c.m, y), "Ton téléphone te reconnaît (empreinte, visage ou code de l'écran) : plus besoin du code SMS pour te connecter, donc plus rien à voler.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 20
    c.text((c.m, y), "Sur Android 9 ou plus récent, et sur iPhone.", c.mono(21), FAINT)
    y += 80
    c.box(c.m, y, W - c.m, y + 200, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 200, pad=4)
    c.para((c.m + 40, y + 36), "Fais-le aussi pour tes parents : deux minutes, et leur compte est à l'abri.", c.display(38, 500),
           fill=WHITE, width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, y + 240), "Sources : centre d'aide et blog de WhatsApp.", c.mono(20), fill=FAINT)


SLIDES = [accroche, code, deux_etapes, email, cle]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, dessiner in enumerate(SLIDES, 1):
        c = slide(i)
        dessiner(c)
        c.footer(H - 70, right="enregistre ce post" if i == TOTAL else "glisse", arrow=i < TOTAL)
        pages.append(c.save(OUT / f"{i:02d}-{dessiner.__name__}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
