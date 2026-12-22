"""« Le saviez-vous » : pourquoi le clavier est en AZERTY et pas dans l'ordre de l'alphabet.

    python modeles/saviez_vous_azerty.py

Sortie : 5 slides et un PDF dans calendrier/2027-01-08-saviez-vous-azerty/.
Prévu en vidéo avec voix (proposition du 04/01) ; fait en carrousel pour prendre de l'avance (Siméon, 22/12).
Mise en page « archive » : la machine à écrire redessinée, puis le clavier d'aujourd'hui.
Faits : Smithsonian Magazine, « Fact or Fiction? The Legend of the QWERTY Keyboard » : brevet de Christopher Latham
Sholes en 1868 avec un clavier alphabétique ; accord avec Remington au début des années 1870, ventes dès 1874 ;
la théorie des tiges qui se coincent est « contestée » ; des chercheurs de l'université de Kyoto (2011) y voient
plutôt l'influence des opérateurs du télégraphe. AFNOR : norme volontaire NF Z71-300 (2019), deux dispositions,
l'AZERTY amélioré et le BÉPO, pour taper les majuscules accentuées, les guillemets « », œ et Œ.
"""

from carrousel_simple import AMBRE, GREEN, MUTED, ROOT, SURFACE, TEXT, WHITE, encadre, nb, rendre, source, texte, titre

OUT = ROOT / "calendrier" / "2027-01-08-saviez-vous-azerty"
SOURCES = "Sources : Smithsonian Magazine ; AFNOR (norme NF Z71-300)."


def rangee(c, x, y, lettres, taille=64, couleur=WHITE, fond=SURFACE, mise=None):
    for i, l in enumerate(lettres):
        x0 = x + i * (taille + 10)
        coul = mise.get(i, couleur) if mise else couleur
        c.d.rounded_rectangle(c._p(x0, y, x0 + taille, y + taille), radius=10 * c.s, fill=fond, outline=coul, width=2 * c.s)
        c.text((x0 + taille / 2, y + taille / 2), l, c.display(int(taille * 0.5)), coul, anchor="mm")
    c.protect(x, y, x + len(lettres) * (taille + 10), y + taille, pad=4)


def couverture(c):
    y = titre(c, "le_saviez_vous", "Pourquoi ton clavier ne commence pas par A B C D ?") + 50
    rangee(c, c.m + 40, y + 60, "AZERTY", 110, AMBRE)
    rangee(c, c.m + 40, y + 260, "ABCDEF", 110, MUTED)
    texte(c, y + 440, "La réponse remonte à une machine à écrire américaine des années 1870.", MUTED)


def machine(c):
    y = titre(c, "1868", "Au début, les touches étaient… dans l'ordre.") + 26
    y = texte(c, y, "En 1868, l'Américain Christopher Latham Sholes fait breveter une machine à écrire. Son premier clavier est rangé par ordre alphabétique.") + 30
    rangee(c, c.m, y + 20, "ABCDEFGHI", 82, MUTED)
    y += 150
    y = texte(c, y, "Au fil des essais, les lettres changent de place. Au début des années 1870, il s'associe avec le fabricant Remington, qui commence à vendre la machine en 1874, avec un clavier qui commence par Q W E R T Y.") + 30
    rangee(c, c.m, y, "QWERTY", 82, AMBRE)
    source(c, SOURCES)


def pourquoi(c):
    y = titre(c, "pourquoi_cet_ordre", "Pourquoi cet ordre ? Les historiens en débattent.") + 30
    c.text((c.m, y), "L'explication la plus connue", c.mono(28, 500), AMBRE)
    y = texte(c, y + 46, "Les tiges des lettres voisines se coinçaient quand on tapait vite : on aurait éloigné les paires fréquentes.") + 34
    c.text((c.m, y), "Une autre piste", c.mono(28, 500), GREEN)
    y = texte(c, y + 46, "En 2011, des chercheurs de l'université de Kyoto y voient plutôt l'influence des premiers clients : les opérateurs du télégraphe.") + 34
    encadre(c, y, "Ce qui est sûr : la théorie des tiges coincées est contestée. On ne sait pas tout.", couleur=AMBRE)
    source(c, SOURCES)


def azerty(c):
    y = titre(c, "et_en_france", "La France l'adapte : A Z E R T Y.") + 30
    y = texte(c, y, "Le A et le Z changent de place avec le Q et le W, et le M part au bout de la ligne du milieu.") + 40
    rangee(c, c.m, y, "QWERTY", 96, MUTED)
    rangee(c, c.m, y + 140, "AZERTY", 96, WHITE, mise={0: AMBRE, 1: AMBRE})
    y += 290
    texte(c, y, "Puis les ordinateurs, et enfin les téléphones, ont gardé la même disposition : tout le monde l'avait déjà dans les doigts.", TEXT, 26)
    source(c, SOURCES)


def norme(c):
    y = titre(c, "depuis_2019", "Il existe un AZERTY « amélioré ». Presque personne ne l'utilise.") + 30
    y = texte(c, y, "En 2019, l'AFNOR publie une norme volontaire (NF Z71-300) avec deux claviers : l'AZERTY amélioré et le BÉPO.") + 30
    for ch in ("É", "À", "Ç", "«", "»", "Œ"):
        pass
    rangee(c, c.m, y, ["É", "À", "Ç", "«", "»", "Œ"], 96, GREEN)
    y += 140
    y = texte(c, y, "Le but : taper facilement les majuscules accentuées, les guillemets français, œ et Œ.", WHITE, 27, 500) + 30
    encadre(c, y, "Mais une norme volontaire n'oblige personne : 150 ans d'habitude, ça ne se change pas en un jour.", couleur=AMBRE)
    source(c, SOURCES)


if __name__ == "__main__":
    rendre(OUT, "LE SAVIEZ-VOUS · CLAVIER", [couverture, machine, pourquoi, azerty, norme])
