"""« Le saviez-vous » : pourquoi un @ dans toutes les adresses e-mail (Ray Tomlinson, 1971).

    python modeles/saviez_vous_arobase.py

Sortie : 5 slides 1080 × 1350 et un PDF, dans calendrier/2026-11-27-saviez-vous-arobase/.
Mise en page « archive » : les documents d'époque (listing sur papier à bandes perforées)
sont redessinés dans la DA, d'après la biographie officielle de l'Internet Hall of Fame.
Faits vérifiés : 1971, chez BBN ; SNDMSG + CPYNET ; le @ sépare l'utilisateur et la machine
(user@host) ; RFC 561 (septembre 1973), co-écrite par Tomlinson : From, Subject, Date.
On ne cite pas le contenu du premier e-mail : Tomlinson disait lui-même ne pas s'en souvenir.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import FAINT, GREEN, LINE, MUTED, ROOT, SURFACE, TEXT, VIOLET, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-11-27-saviez-vous-arobase"
W, H = 1080, 1350
TOTAL = 5
PAPIER = (232, 240, 228)
BANDE = (206, 224, 212)
ENCRE = (28, 40, 90)


def slide(i):
    c = Canvas(W, H)
    c.header(70, "LE SAVIEZ-VOUS · 06", f"{i:02d}/{TOTAL:02d}")
    return c


def listing(c, x0, y0, x1, y1):
    """Une feuille de listing d'époque : papier clair, bandes vertes, trous d'entraînement."""
    c.box(x0, y0, x1, y1, outline=LINE, fill=PAPIER, width=2)
    k, y = 0, y0 + 40
    while y + 44 < y1:
        if k % 2 == 0:
            c.d.rectangle(c._p(x0 + 50, y, x1 - 50, y + 44), fill=BANDE)
        y += 44
        k += 1
    for bord in (x0 + 24, x1 - 24):
        yy = y0 + 30
        while yy < y1 - 20:
            c.d.ellipse(c._p(bord - 8, yy - 8, bord + 8, yy + 8), fill=(4, 18, 12))
            yy += 48
    c.protect(x0, y0, x1, y1, pad=6)


def accroche(c):
    c.tag((c.m, 170), "le_saviez_vous")
    c.text((W / 2, 560), "@", c.display(560), GREEN, anchor="mm")
    c.protect(W / 2 - 300, 300, W / 2 + 300, 820, pad=4)
    y = c.para((c.m, 860), "Pourquoi un @ dans toutes les adresses e-mail ?", c.display(62),
               fill=WHITE, leading=1.12, glitch=True, slice=0, width=W - 2 * c.m)
    c.para((c.m, y + 24), "La réponse date de 1971.", c.mono(30), fill=MUTED)
    c.tear(250, 14, -24)


def programmes(c):
    c.tag((c.m, 170), "1971_bbn")
    y = c.para((c.m, 226), "1971 : envoyer un message à quelqu'un… sur un autre ordinateur.", c.display(56),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 26), "Ray Tomlinson est ingénieur chez BBN, une entreprise qui travaille sur ARPANET, le réseau ancêtre d'Internet.",
               c.mono(27), fill=TEXT) + 40
    # deux programmes qui existaient, assemblés
    bw, bh = 400, 190
    xa, xb = c.m, W - c.m - bw
    for x, nom, role in ((xa, "SNDMSG", "envoie un message\nsur la même machine"), (xb, "CPYNET", "copie un fichier\nd'une machine à l'autre")):
        c.box(x, y, x + bw, y + bh, fill=SURFACE, outline=VIOLET, width=3)
        c.text((x + 30, y + 30), nom, c.mono(34, 500), VIOLET_SOFT)
        c.para((x + 30, y + 90), role, c.mono(24), fill=TEXT, width=bw - 60, leading=1.3)
        c.protect(x, y, x + bw, y + bh, pad=4)
    c.text((W / 2, y + bh / 2), "+", c.display(80), WHITE, anchor="mm")
    y += bh + 40
    c.text((W / 2, y + 20), "↓", c.display(60), GREEN, anchor="mm")
    y += 70
    c.box(c.m, y, W - c.m, y + 180, fill=SURFACE)
    c.protect(c.m, y, W - c.m, y + 180, pad=4)
    c.bar(c.m, y, y + 180)
    c.para((c.m + 36, y + 30), "Il les combine : un message peut enfin partir vers une autre machine du réseau. L'e-mail en réseau est né.",
           c.mono(28, 500), width=W - 2 * c.m - 72, fill=GREEN)


def arobase(c):
    c.tag((c.m, 170), "qui_et_ou")
    y = c.para((c.m, 226), "Il fallait dire à qui… et sur quelle machine.", c.display(60),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 26), "Il choisit un signe pour séparer les deux : le @, qui se lit « at » en anglais. En français : « chez ».",
               c.mono(27), fill=TEXT) + 50
    # le listing d'époque : utilisateur @ machine
    x0, x1 = c.m, W - c.m
    listing(c, x0, y, x1, y + 380)
    c.text((W / 2, y + 170), "utilisateur@machine", c.mono(54, 500), ENCRE, anchor="mm")
    c.text((x0 + 120, y + 300), "qui", c.mono(26, 500), ENCRE, anchor="mm")
    c.text((W / 2, y + 300), "chez", c.mono(26, 500), (120, 40, 140), anchor="mm")
    c.text((x1 - 140, y + 300), "où", c.mono(26, 500), ENCRE, anchor="mm")
    y += 440
    c.para((c.m, y), "Aujourd'hui, c'est pareil : awa@exemple.bj, c'est « Awa, chez exemple.bj ».",
           c.mono(28, 500), fill=GREEN, width=W - 2 * c.m)
    c.para((c.m, y + 110), "(Listing redessiné dans le style des imprimantes de l'époque.)", c.mono(22), fill=FAINT)


def regles(c):
    c.tag((c.m, 170), "1973_les_regles")
    y = c.para((c.m, 226), "Deux ans plus tard, l'e-mail a ses premières règles.", c.display(58),
               fill=WHITE, leading=1.14, glitch=True, slice=0)
    y = c.para((c.m, y + 26), "En 1973, Tomlinson co-écrit la RFC 561, la première norme sur le format des e-mails. Elle fixe des champs qu'on utilise toujours :",
               c.mono(27), fill=TEXT) + 40
    x0, x1 = c.m, W - c.m
    listing(c, x0, y, x1, y + 360)
    for k, (champ, sens) in enumerate((("From:", "de qui"), ("Subject:", "l'objet"), ("Date:", "quand"))):
        yy = y + 80 + k * 100
        c.text((x0 + 90, yy), champ, c.mono(48, 500), ENCRE, anchor="lm")
        c.text((x1 - 90, yy), sens, c.mono(30, 500), (120, 40, 140), anchor="rm")
    y += 410
    c.para((c.m, y), "Regarde un e-mail sur ton téléphone : De, Objet, Date. Ils sont là depuis 1973.",
           c.mono(28, 500), fill=GREEN, width=W - 2 * c.m)


def fin(c):
    c.tag((c.m, 170), "aujourd_hui")
    y = c.para((c.m, 226), "Plus de 50 ans après, chaque adresse suit encore son idée.", c.display(60),
               fill=WHITE, leading=1.14, glitch=True, slice=1)
    y = c.para((c.m, y + 30), "Quelqu'un @ quelque part. En français, on l'appelle « arobase ».",
               c.mono(28), fill=TEXT) + 50
    c.box(c.m, y, W - c.m, y + 170, fill=SURFACE, outline=VIOLET)
    c.protect(c.m, y, W - c.m, y + 170, pad=4)
    c.text((c.m + 50, y + 85), "@", c.display(120), GREEN, anchor="lm")
    c.para((c.m + 190, y + 40), "La prochaine fois que tu tapes une adresse, tu sauras d'où vient ce petit signe.",
           c.display(32, 500), width=W - 2 * c.m - 230, fill=WHITE, leading=1.25)
    c.para((c.m, y + 230), "Enregistre ce post pour le ressortir au bon moment.", c.mono(26), fill=MUTED)
    c.para((c.m, 1120), "Source : Internet Hall of Fame, biographie officielle de Raymond Tomlinson.",
           c.mono(20), fill=FAINT)
    c.tear(y - 30, 12, -24)


SLIDES = [accroche, programmes, arobase, regles, fin]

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
