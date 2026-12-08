"""Conseil du mardi 15 décembre : site web, appli mobile ou PWA, lequel pour ton business ?

    python modeles/conseil_site_appli_pwa.py

Sortie : calendrier/2026-12-15-conseil-site-appli-pwa/ (5 slides 1080 × 1350 et carrousel.pdf).
Remplace le sujet « mar » de la semaine du 14/12 (coulisses anti-triche du jeu de l'Avent, déjà couvertes le 7/12) ;
validé par Siméon le 08/12. Mise en page : comparatif (une fiche par solution, puis le tableau qui les compare).
Fait vérifié : les notifications des web apps installées sur l'écran d'accueil de l'iPhone depuis iOS 16.4 (WebKit).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import GREEN, LINE, MUTED, RED, ROOT, SURFACE, TEXT, VIOLET_SOFT, WHITE, Canvas  # noqa: E402

OUT = ROOT / "calendrier" / "2026-12-15-conseil-site-appli-pwa"
W, H = 1080, 1350
N = 5
OR = (255, 206, 92)


def cadre(n, tag, titre, taille=62):
    c = Canvas(W, H, s=3)
    c.header(70, "CONSEIL · POUR TON BUSINESS", f"{n:02d}/{N:02d}")
    c.tag((c.m, 160), tag)
    y = c.para((c.m, 214), titre, c.display(taille), fill=WHITE, leading=1.06, glitch=True, slice=0, width=W - 2 * c.m)
    return c, y


def navigateur(c, x, y, w, h, couleur):
    s = c.s
    c.d.rounded_rectangle(c._p(x, y, x + w, y + h), radius=14 * s, fill=SURFACE, outline=couleur, width=3 * s)
    c.d.line(c._p(x, y + 40, x + w, y + 40), fill=couleur, width=2 * s)
    for k in range(3):
        c.d.ellipse(c._p(x + 16 + k * 22, y + 14, x + 28 + k * 22, y + 26), fill=couleur)
    c.d.rounded_rectangle(c._p(x + 90, y + 10, x + w - 16, y + 30), radius=10 * s, outline=LINE, width=2 * s)
    for k in range(3):
        c.d.rounded_rectangle(c._p(x + 20, y + 62 + k * 34, x + w - 20 - k * 60, y + 80 + k * 34), radius=6 * s, fill=LINE)


def icones(c, ex0, ey0, ex1, ey1, couleur, n=9, surligner=None):
    """Une grille d'icônes d'appli sur l'écran d'accueil ; `surligner` : l'indice de l'icône mise en avant."""
    cols = 3
    pas = (ex1 - ex0 - 30) / cols
    for k in range(n):
        i, j = k % cols, k // cols
        x, y = ex0 + 15 + i * pas + pas * 0.18, ey0 + 60 + j * pas
        cl = couleur if k == surligner else LINE
        c.d.rounded_rectangle(c._p(x, y, x + pas * 0.64, y + pas * 0.64), radius=int(pas * 0.16 * c.s), fill=cl)


def fiche(c, y, pour, contre):
    """Deux colonnes : ce qu'elle fait bien (✓), ce qui coince (✗)."""
    x2 = W / 2 + 10
    c.text((c.m, y), "Ses forces", c.display(30, 700), GREEN)
    c.text((x2, y), "Ses limites", c.display(30, 700), RED)
    for col, (x, lignes, ok) in enumerate([(c.m, pour, True), (x2, contre, False)]):
        yy = y + 60
        for l in lignes:
            if ok:
                c.check(x, yy + 6, 20)
            else:
                c.cross(x, yy + 6, 18)
            yy = c.para((x + 36, yy), l, c.mono(22), fill=TEXT, width=W / 2 - c.m - 50, leading=1.35) + 16


def slide1():
    c, y = cadre(1, "conseil", "Site web, appli ou PWA : lequel pour ton business ?", 66)
    c.para((c.m, y + 24), "Trois façons d'être sur le téléphone de tes clients. Elles ne coûtent pas pareil et ne servent pas à la même chose.",
           c.mono(26), fill=TEXT, width=W - 2 * c.m, leading=1.4)
    y0 = 690
    larg = (W - 2 * c.m - 60) / 3
    noms = [("Le site web", GREEN), ("L'appli", VIOLET_SOFT), ("La PWA", OR)]
    for k, (nom, cl) in enumerate(noms):
        x = c.m + k * (larg + 30)
        cx = x + larg / 2
        if k == 0:
            navigateur(c, x + 10, y0 + 60, larg - 20, 220, cl)
        else:
            c.telephone(cx, y0 + 170, 320, contenu=lambda a, b, d, e, cl=cl, k=k: icones(c, a, b, d, e, cl, surligner=4 if k else None))
        c.text((cx, y0 + 380), nom, c.display(32, 700), cl, anchor="mm")
    c.footer(H - 70, right="glisse", arrow=True)
    return c


def slide2():
    c, y = cadre(2, "solution_1", "Le site web")
    c.para((c.m, y + 18), "Une adresse qu'on ouvre dans le navigateur, sur n'importe quel téléphone ou ordinateur.",
           c.mono(25), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    navigateur(c, W / 2 - 230, 450, 460, 230, GREEN)
    fiche(c, 740, ["on le trouve sur Google", "un seul lien à partager", "le moins cher des trois", "mis à jour pour tout le monde, tout de suite"],
          ["pas d'icône sur le téléphone : il faut y revenir", "peu de choses hors connexion", "les notifications : limitées"])
    c.footer(H - 70)
    return c


def slide3():
    c, y = cadre(3, "solution_2", "L'appli mobile")
    c.para((c.m, y + 18), "Ce qu'on télécharge sur Play Store ou App Store, et qui s'installe sur le téléphone.",
           c.mono(25), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    c.telephone(W / 2, 560, 260, contenu=lambda a, b, d, e: icones(c, a, b, d, e, VIOLET_SOFT, surligner=4))
    fiche(c, 740, ["tout le téléphone : appareil photo, GPS, notifications", "marche bien sans connexion", "une icône, et une présence dans les stores"],
          ["la plus chère : souvent deux versions, Android et iPhone", "il faut convaincre de la télécharger (place, données)", "chaque mise à jour passe par les stores"])
    c.footer(H - 70)
    return c


def slide4():
    c, y = cadre(4, "solution_3", "La PWA : le site qui s'installe")
    c.para((c.m, y + 18), "Un site web qu'on peut « ajouter à l'écran d'accueil » : il a son icône et s'ouvre comme une appli.",
           c.mono(25), fill=MUTED, width=W - 2 * c.m, leading=1.4)
    navigateur(c, c.m + 20, 470, 340, 200, OR)
    x0, x1, ym = c.m + 380, W - c.m - 230, 570
    c.d.line(c._p(x0, ym, x1, ym), fill=MUTED, width=3 * c.s)
    c.d.polygon([v * c.s for v in (x1, ym, x1 - 14, ym - 8, x1 - 14, ym + 8)], fill=MUTED)
    c.text(((x0 + x1) / 2, ym - 30), "installer", c.mono(20), MUTED, anchor="mm")
    c.telephone(W - c.m - 110, 570, 250, contenu=lambda a, b, d, e: icones(c, a, b, d, e, OR, surligner=4))
    fiche(c, 740, ["un seul code pour tous les téléphones", "pas de store, pas de gros téléchargement", "une partie marche hors connexion", "notifications, y compris sur iPhone une fois installée"],
          ["moins d'accès au téléphone qu'une vraie appli", "beaucoup de gens ne savent pas qu'on peut l'installer"])
    c.footer(H - 70)
    return c


def slide5():
    c, y = cadre(5, "comparatif", "Comment choisir")
    lignes = [("", "Site", "Appli", "PWA"),
              ("Coût", "€", "€€€", "€€"),
              ("Trouvé sur Google", "oui", "non", "oui"),
              ("Icône sur le téléphone", "non", "oui", "oui"),
              ("Hors connexion", "peu", "oui", "en partie"),
              ("Tout le téléphone", "non", "oui", "en partie")]
    x_cols = [c.m, c.m + 400, c.m + 570, c.m + 740]
    y0 = 380
    for i, ligne in enumerate(lignes):
        yy = y0 + i * 62
        if i:
            c.d.line(c._p(c.m, yy - 14, W - c.m, yy - 14), fill=LINE, width=1 * c.s)
        for k, v in enumerate(ligne):
            if i == 0:
                c.text((x_cols[k], yy), v, c.display(28, 700), [WHITE, GREEN, VIOLET_SOFT, OR][k])
            else:
                c.text((x_cols[k], yy), v, c.mono(22, 500 if k == 0 else 400), TEXT if k == 0 else WHITE)
    regles = [("Tu veux être trouvé et présenter ton activité", "le site web", GREEN),
              ("Tes clients reviennent souvent (commandes, fidélité)", "la PWA d'abord", OR),
              ("Il te faut le GPS en continu, la caméra avancée, le store", "l'appli", VIOLET_SOFT)]
    yr = y0 + len(lignes) * 62 + 40
    for k, (si, alors, cl) in enumerate(regles):
        yy = yr + k * 92
        c.text((c.m, yy), si, c.mono(22), TEXT)
        c.arrow(c.m, yy + 54, length=28, fill=cl)        # flèche dessinée : la police n'a pas de « → »
        c.text((c.m + 44, yy + 36), alors, c.display(28, 700), cl)
    c.para((c.m, 1170), "Un projet en tête ? Mes contacts sont sur simeon013.github.io", c.mono(22), fill=MUTED, width=W - 2 * c.m)
    c.footer(H - 70)
    return c


SLIDES = [("couverture", slide1), ("site", slide2), ("appli", slide3), ("pwa", slide4), ("choisir", slide5)]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for vieux in OUT.glob("0*.png"):
        vieux.unlink()
    pages = []
    for i, (nom, dessiner) in enumerate(SLIDES, 1):
        pages.append(dessiner().save(OUT / f"{i:02d}-{nom}.png"))
    pages[0].save(OUT / "carrousel.pdf", save_all=True, append_images=pages[1:], resolution=144)
    print(f"{len(pages)} slides dans {OUT.relative_to(ROOT)}")
