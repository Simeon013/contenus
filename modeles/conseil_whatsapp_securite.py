"""Conseil grand public : le code SMS de WhatsApp ne se donne jamais, et le réglage qui protège quand même.

    python modeles/conseil_whatsapp_securite.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-16-conseil-whatsapp-securite/.
Réécrit le 28/10 pour être plus simple (demande n° 3 : « on ne comprend pas ce qui est dit ») :
l'arnaque racontée en 3 temps, une règle, un seul réglage, sans les clés d'accès.
Revu le 5/11 (« on ne comprend pas de quel code on parle ») : le SMS exact, à quoi sert ce code
(ouvrir son compte sur un téléphone), puis pourquoi le recevoir sans rien demander est une alerte.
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
    y = c.para((c.m, 226), "WhatsApp t'envoie un code par SMS, et tu n'as rien demandé ?", c.display(64),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 22), "Quelqu'un est en train d'essayer d'ouvrir ton compte WhatsApp sur son téléphone. Voici comment, et comment l'en empêcher.",
           c.mono(26), fill=MUTED, width=W - 2 * c.m)
    x0, x1, y0 = 170, W - 170, 700
    telephone(c, x0, y0, x1, y0 + 400)
    c.text(((x0 + x1) / 2, y0 + 80), "09:41", c.display(56, 600), WHITE, anchor="mm")
    c.d.rounded_rectangle(c._p(x0 + 30, y0 + 140, x1 - 30, y0 + 290), radius=20 * c.s, fill=(12, 34, 26), outline=GREEN, width=2 * c.s)
    c.text((x0 + 56, y0 + 160), "SMS · WhatsApp", c.mono(19, 500), GREEN)
    c.text((x0 + 56, y0 + 200), "Ton code WhatsApp : 482-913", c.mono(25, 500), WHITE)
    c.text((x0 + 56, y0 + 240), "Ne partage ce code avec personne.", c.mono(19), MUTED)
    c.text(((x0 + x1) / 2, y0 + 340), "… et tu n'as rien demandé.", c.mono(22, 500), RED, anchor="mm")
    c.tear(650, 12, -24)
    c.tear(1170, 10, 22, color=GREEN, alpha=0.2)


def a_quoi_sert(c):
    c.tag((c.m, 170), "ce_code")
    y = c.para((c.m, 226), "Ce code sert à une seule chose : ouvrir ton compte sur un téléphone.", c.display(58), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m) + 40
    etapes = [("Sur un téléphone, on installe WhatsApp", "et on tape un numéro."),
              ("WhatsApp envoie un code par SMS", "au propriétaire de ce numéro."),
              ("On tape le code", "et le compte s'ouvre sur ce téléphone.")]
    for k, (titre, texte) in enumerate(etapes):
        c.box(c.m, y, W - c.m, y + 150, fill=SURFACE, outline=LINE)
        c.protect(c.m, y, W - c.m, y + 150, pad=4)
        c.text((c.m + 30, y + 26), f"0{k + 1}", c.display(48), VIOLET)
        c.text((c.m + 120, y + 30), titre, c.display(32, 500), WHITE)
        c.text((c.m + 120, y + 86), texte, c.mono(23), TEXT)
        y += 150
        if k < 2:
            c.arrow(W / 2, y + 6, 28, down=True, fill=MUTED)
            y += 44
    c.para((c.m, y + 30), "Quand c'est toi qui changes de téléphone, c'est normal de le recevoir. Sinon, attention.",
           c.mono(25, 500), fill=GREEN, width=W - 2 * c.m)


def arnaque(c):
    c.tag((c.m, 170), "l_arnaque")
    y = c.para((c.m, 226), "Si tu n'as rien demandé, quelqu'un a tapé TON numéro sur SON téléphone.", c.display(56), fill=WHITE,
               leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    y = c.para((c.m, y + 24), "Le code t'arrive à toi, pas à lui. Il ne lui manque plus que ça. Alors il te le réclame, en se faisant passer pour un proche :",
               c.mono(26), fill=TEXT, width=W - 2 * c.m) + 30
    x0, x1 = 170, W - 170
    telephone(c, x0, y, x1, y + 330)
    c.text((x0 + 40, y + 70), "« Ta cousine »", c.mono(20, 500), VIOLET_SOFT)
    y2 = bulle(c, x0 + 30, y + 100, x1 - x0 - 110, "Je t'ai envoyé un code par erreur, tu peux me le renvoyer stp ? C'est urgent", c.mono(23))
    c.cross(x1 - 66, y2 - 50, 26)
    c.para((c.m, y + 360), "Tu le donnes : il ouvre ton compte, et peut écrire à tous tes contacts en ton nom.",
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
    yy = y + 350
    c.box(c.m, yy, W - c.m, yy + 130, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, yy, W - c.m, yy + 150, pad=4)
    c.para((c.m + 40, yy + 34), "Deux minutes. Fais-le aussi pour tes parents.", c.display(36, 500), fill=WHITE,
           width=W - 2 * c.m - 80, leading=1.2)
    c.para((c.m, yy + 150), "Source : centre d'aide de WhatsApp.", c.mono(20), fill=FAINT)


SLIDES = [accroche, a_quoi_sert, arnaque, code, deux_etapes]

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
