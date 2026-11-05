"""Conseil grand public : le code SMS de WhatsApp ne se donne jamais, et le réglage qui protège quand même.

    python modeles/conseil_whatsapp_securite.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-16-conseil-whatsapp-securite/.
Réécrit le 28/10 pour être plus simple (demande n° 3 : « on ne comprend pas ce qui est dit ») :
l'arnaque racontée en 3 temps, une règle, un seul réglage, sans les clés d'accès.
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

OUT = ROOT / "calendrier" / "2026-11-16-conseil-whatsapp-securite"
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
    y = c.para((c.m, 226), "Le code reçu par SMS, c'est la clé de ton WhatsApp.", c.display(68),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "Celui qui l'a peut ouvrir ton compte sur son téléphone à lui. Voici comment on te le vole.", c.mono(27),
           fill=MUTED, width=W - 2 * c.m)
    x0, x1, y0 = 170, W - 170, 680
    telephone(c, x0, y0, x1, y0 + 440)
    c.d.rounded_rectangle(c._p(x0 + 30, y0 + 80, x1 - 30, y0 + 200), radius=20 * c.s, fill=(12, 34, 26), outline=LINE, width=2 * c.s)
    c.text((x0 + 56, y0 + 100), "SMS de WhatsApp", c.mono(19), FAINT)
    c.text((x0 + 56, y0 + 138), "Ton code : 482 913", c.mono(26, 500), WHITE)
    c.text((x0 + 56, y0 + 172), "Ne le partage avec personne.", c.mono(19), MUTED)
    c.text((x0 + 40, y0 + 244), "« Un ami »", c.mono(20, 500), VIOLET_SOFT)
    y2 = bulle(c, x0 + 30, y0 + 276, x1 - x0 - 110, "Je t'ai envoyé un code par erreur, tu peux me le renvoyer stp ?", c.mono(23))
    c.cross(x1 - 66, y2 - 50, 26)
    c.tear(630, 12, -24)
    c.tear(1170, 10, 22, color=GREEN, alpha=0.2)


def arnaque(c):
    c.tag((c.m, 170), "l_arnaque")
    y = c.para((c.m, 226), "L'arnaque, en 3 temps.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m) + 40
    etapes = [("Le voleur installe WhatsApp", "sur son téléphone, et tape TON numéro."),
              ("WhatsApp t'envoie un code", "par SMS, à toi, le vrai propriétaire du numéro."),
              ("Il te le réclame", "en se faisant passer pour un ami. Tu le donnes : il entre dans ton compte.")]
    for k, (titre, texte) in enumerate(etapes):
        c.box(c.m, y, W - c.m, y + 190, fill=SURFACE, outline=RED if k == 2 else LINE)
        c.protect(c.m, y, W - c.m, y + 190, pad=4)
        c.text((c.m + 30, y + 28), f"0{k + 1}", c.display(52), VIOLET)
        c.text((c.m + 130, y + 30), titre, c.display(36, 500), WHITE)
        c.para((c.m + 130, y + 84), texte, c.mono(24), fill=TEXT, width=W - 2 * c.m - 160)
        y += 190
        if k < 2:
            c.arrow(W / 2, y + 6, 30, down=True, fill=MUTED)
            y += 50
    c.para((c.m, y + 30), "Ensuite, il peut écrire à tous tes contacts en ton nom, par exemple pour leur demander de l'argent.",
           c.mono(25, 500), fill=RED, width=W - 2 * c.m)


def code(c):
    c.tag((c.m, 170), "la_règle")
    y = c.para((c.m, 226), "Ce code ne se donne jamais. À personne.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m) + 50
    for bon, texte in [(False, "Ni à un ami, ni à un parent, ni à « WhatsApp » : WhatsApp ne te le demandera jamais."),
                       (False, "Ni sur un site, ni dans un lien reçu par message."),
                       (True, "Un proche te le réclame ? Appelle-le : son compte a peut-être déjà été volé.")]:
        c.box(c.m, y, W - c.m, y + 150, fill=SURFACE, outline=GREEN if bon else LINE)
        c.protect(c.m, y, W - c.m, y + 150, pad=4)
        (c.check if bon else c.cross)(c.m + 32, y + 56, 26)
        c.para((c.m + 90, y + 34), texte, c.mono(25, 500 if bon else 400), fill=GREEN if bon else TEXT, width=W - 2 * c.m - 130)
        y += 174
    c.tear(y + 40, 16, -26)


def deux_etapes(c):
    c.tag((c.m, 170), "le_réglage")
    y = c.para((c.m, 226), "Et même si tu te fais avoir : un mot de passe en plus.", c.display(62), fill=WHITE, leading=1.12,
               glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Active la « vérification en deux étapes » : avec le code SMS, WhatsApp demandera aussi un mot de passe que toi seul connais. Le voleur reste bloqué.",
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 30
    y = chemin(c, y, ["Paramètres", "Compte", "Vérification en deux étapes", "Activer"]) + 30
    x0, x1 = 150, W - 150
    telephone(c, x0, y, x1, y + 330)
    c.text((x0 + 40, y + 66), "Compte", c.display(34), WHITE)
    yy = ligne_reglage(c, x0, x1, y + 110, "Vérification en deux étapes", "un mot de passe en plus du code", actif=True, surligne=True)
    ligne_reglage(c, x0, x1, yy, "Adresse e-mail", "pour le retrouver si tu l'oublies")


def parents(c):
    c.tag((c.m, 170), "à_retenir")
    y = c.para((c.m, 226), "Deux minutes, et ton compte est à l'abri.", c.display(66), fill=WHITE, leading=1.12, glitch=True,
               slice=0, width=W - 2 * c.m) + 50
    for k, texte in enumerate(["Je ne donne jamais le code reçu par SMS.", "J'active la vérification en deux étapes.",
                               "J'ajoute mon adresse e-mail, au cas où j'oublie le mot de passe."]):
        c.check(c.m + 6, y + 8, 30)
        y = c.para((c.m + 70, y), texte, c.display(36, 500), fill=WHITE, width=W - 2 * c.m - 70, leading=1.2) + 40
    y += 20
    c.box(c.m, y, W - c.m, y + 200, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 200, pad=4)
    c.para((c.m + 40, y + 36), "Fais-le aussi pour tes parents : deux minutes, et leur compte est à l'abri.", c.display(36, 500),
           fill=WHITE, width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, y + 240), "Source : centre d'aide de WhatsApp.", c.mono(20), fill=FAINT)


SLIDES = [accroche, arnaque, code, deux_etapes, parents]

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
