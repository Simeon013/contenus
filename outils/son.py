"""Habillage sonore maison, généré par programme : aucun morceau ni bruitage emprunté,
donc aucun droit à vérifier.

- `musique(duree, ambiance=…)` : une boucle très en retrait ; « jeu » (petit jeu vidéo),
  « reseau » (pulsations électroniques calmes), « marimba » (lames boisées, chaleureuses)
  « studio » (piano électrique feutré, accords de septième, très posé) ou « boite_a_musique » (valse de boîte
  à musique et grelots de traîneau, pour les fêtes) ;
- les effets : `glitch()` aux transitions, `tic()` quand le texte s'écrit, `blip()` pour
  un élément qui s'allume, `reussite()` à la fin ;
- `mixer(...)` assemble le tout et `ajouter_son(video, pistes)` remplace la piste muette.

Règles : la musique reste discrète (le texte porte le message, beaucoup regardent sans le
son) ; les effets ponctuent, ils ne bavardent pas ; fondu au début et à la fin.
"""

import subprocess
import wave
from pathlib import Path

import numpy as np

TAUX = 48000


def _t(duree):
    return np.arange(int(duree * TAUX)) / TAUX


def note(n):
    """Fréquence d'une note MIDI (69 = la 440 Hz)."""
    return 440.0 * 2 ** ((n - 69) / 12)


def adoucir(signal, coupure=2500.0):
    """Filtre passe-bas simple : enlève l'aigreur des ondes « 8 bits »."""
    a = np.exp(-2 * np.pi * coupure / TAUX)
    sortie = np.empty_like(signal)
    y = 0.0
    for i, x in enumerate(signal):
        y = (1 - a) * x + a * y
        sortie[i] = y
    return sortie


def enveloppe(n, attaque=0.01, relache=0.1):
    e = np.ones(n)
    a, r = int(attaque * TAUX), int(relache * TAUX)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def triangle(f, duree):
    t = _t(duree)
    return 2 * np.abs(2 * ((t * f) % 1) - 1) - 1


def carre_doux(f, duree, cycle=0.25):
    t = _t(duree)
    return np.where((t * f) % 1 < cycle, 1.0, -1.0) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5


# Ambiances : une par vidéo, pour qu'elles ne se ressemblent pas (docs/ton.md, « Animations »).
AMBIANCES = ("jeu", "reseau", "marimba", "studio", "boite_a_musique", "contrebasse")


def musique(duree, tempo=84, ambiance="jeu"):
    """Musique de fond. « jeu » : boucle la-mineur / fa / do / sol, nappe, arpège carré et basse
    (petit jeu vidéo). « reseau » : voir musique_reseau."""
    if ambiance == "reseau":
        return musique_reseau(duree)
    if ambiance == "marimba":
        return musique_marimba(duree)
    if ambiance == "studio":
        return musique_studio(duree)
    if ambiance == "boite_a_musique":
        return musique_boite(duree)
    if ambiance == "contrebasse":
        return musique_contrebasse(duree)
    temps = 60 / tempo
    mesure = 4 * temps
    accords = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [62, 67, 71])]
    piste = np.zeros(int((duree + 2 * mesure) * TAUX))
    debut, k = 0.0, 0
    while debut < duree:
        basse, notes = accords[k % 4]
        i0 = int(debut * TAUX)
        # nappe : accord tenu, attaque lente
        nappe = sum(np.sin(2 * np.pi * note(n) * _t(mesure)) for n in notes) / len(notes)
        nappe *= enveloppe(len(nappe), attaque=0.6, relache=0.6) * 0.30
        # basse ronde : deux notes par mesure
        b = np.concatenate([triangle(note(basse - 12), mesure / 2) * enveloppe(int(mesure / 2 * TAUX), 0.01, 0.3)] * 2)
        b = b[:len(nappe)] * 0.35
        piste[i0:i0 + len(nappe)] += nappe
        piste[i0:i0 + len(b)] += b
        # arpège feutré, en croches, pas sur toutes les mesures (respiration)
        if k % 2 == 0 or k > 3:
            for j in range(8):
                n = notes[j % 3] + (12 if j % 4 == 3 else 0)
                a = carre_doux(note(n), temps / 2) * enveloppe(int(temps / 2 * TAUX), 0.005, 0.18) * 0.16
                j0 = i0 + int(j * temps / 2 * TAUX)
                piste[j0:j0 + len(a)] += a
        debut += mesure
        k += 1
    piste = adoucir(piste[:int(duree * TAUX)], 1800)
    fondu = int(1.5 * TAUX)
    piste[:fondu] *= np.linspace(0, 1, fondu)
    piste[-fondu:] *= np.linspace(1, 0, fondu)
    return piste


def musique_reseau(duree, tempo=100):
    """Ambiance « réseau » : ré mineur dorien, pulsations douces (sinus pincés en croches, avec
    écho), nappe très lente, basse ronde sur les temps. Plus calme et plus « électronique »
    que l'ambiance « jeu », sans onde carrée."""
    temps = 60 / tempo
    mesure = 4 * temps
    accords = [(50, [62, 65, 69, 72]), (46, [62, 65, 70, 74]), (48, [64, 67, 72, 76]), (45, [61, 64, 69, 73])]
    piste = np.zeros(int((duree + 2 * mesure) * TAUX))
    debut, k = 0.0, 0
    while debut < duree:
        basse, notes = accords[(k // 2) % 4]  # chaque accord dure deux mesures : plus posé
        i0 = int(debut * TAUX)
        nappe = sum(np.sin(2 * np.pi * note(n - 12) * _t(mesure)) for n in notes[:3]) / 3
        nappe *= enveloppe(len(nappe), attaque=1.2, relache=1.0) * 0.22
        piste[i0:i0 + len(nappe)] += nappe
        for j in range(4):  # basse : une note ronde par temps
            b = np.sin(2 * np.pi * note(basse - 12) * _t(temps)) * enveloppe(int(temps * TAUX), 0.01, 0.4) * 0.30
            j0 = i0 + int(j * temps * TAUX)
            piste[j0:j0 + len(b)] += b
        motif = [0, 2, 1, 3, 2, 1, 3, 0] if k % 2 == 0 else [3, 1, 2, 0, 1, 2, 0, 3]
        for j, m in enumerate(motif):  # pulsations : sinus pincés, avec un écho à 3/8 de temps
            p = np.sin(2 * np.pi * note(notes[m]) * _t(temps / 2)) * np.exp(-_t(temps / 2) * 9) * 0.13
            j0 = i0 + int(j * temps / 2 * TAUX)
            piste[j0:j0 + len(p)] += p
            e0 = j0 + int(0.375 * temps * TAUX)
            piste[e0:e0 + len(p)] += p * 0.35
        debut += mesure
        k += 1
    piste = adoucir(piste[:int(duree * TAUX)], 2200)
    fondu = int(2.0 * TAUX)
    piste[:fondu] *= np.linspace(0, 1, fondu)
    piste[-fondu:] *= np.linspace(1, 0, fondu)
    return piste


def lame(f, duree, brillance=4.0):
    """Une lame de marimba : fondamentale + partiel à 4 fois, attaque sèche, déclin rapide."""
    t = _t(duree)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 18)
    return s * np.exp(-t * brillance) * enveloppe(len(t), 0.002, 0.04)


def musique_marimba(duree, tempo=96):
    """Ambiance « marimba » : lames boisées sur une gamme pentatonique (fa majeur), motif
    syncopé léger, basse ronde et nappe à peine audible. Chaleureuse, posée, sans onde carrée
    ni pulsation électronique : pour les sujets du quotidien (paiement, téléphone)."""
    temps = 60 / tempo
    mesure = 4 * temps
    accords = [(41, [65, 69, 72]), (46, [65, 70, 74]), (48, [67, 72, 76]), (41, [65, 69, 72])]
    penta = [65, 67, 69, 72, 74, 77, 79]
    motifs = [[0, None, 2, 3, None, 2, 4, None], [3, None, 4, 2, None, 3, 1, None],
              [4, 5, None, 3, 2, None, 3, None], [2, None, 1, 0, None, 1, None, None]]
    piste = np.zeros(int((duree + 2 * mesure) * TAUX))
    debut, k = 0.0, 0
    while debut < duree:
        basse, notes = accords[k % 4]
        i0 = int(debut * TAUX)
        nappe = sum(np.sin(2 * np.pi * note(n - 12) * _t(mesure)) for n in notes) / 3
        nappe *= enveloppe(len(nappe), attaque=0.8, relache=0.8) * 0.10
        piste[i0:i0 + len(nappe)] += nappe
        for j in (0, 2):  # basse : deux notes rondes par mesure
            b = np.sin(2 * np.pi * note(basse) * _t(temps * 1.5)) * np.exp(-_t(temps * 1.5) * 3) * 0.32
            j0 = i0 + int(j * temps * TAUX)
            piste[j0:j0 + len(b)] += b
        for j, m in enumerate(motifs[k % 4]):  # le motif de lames, en croches
            if m is None or (k < 2 and j % 2):  # le début respire
                continue
            l = lame(note(penta[m]), temps * 1.2) * 0.16
            j0 = i0 + int(j * temps / 2 * TAUX)
            piste[j0:j0 + len(l)] += l
        debut += mesure
        k += 1
    piste = adoucir(piste[:int(duree * TAUX)], 2600)
    fondu = int(1.5 * TAUX)
    piste[:fondu] *= np.linspace(0, 1, fondu)
    piste[-fondu:] *= np.linspace(1, 0, fondu)
    return piste


def electrique(f, duree):
    """Une note de piano électrique : sinus modulé en fréquence (une petite cloche à l'attaque),
    léger trémolo, déclin lent."""
    t = _t(duree)
    mod = np.sin(2 * np.pi * f * 2 * t) * 1.2 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.6) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t))
    return s * enveloppe(len(t), 0.004, 0.2)


def musique_studio(duree, tempo=78):
    """Ambiance « studio » : piano électrique feutré sur des accords de septième (do majeur 7,
    la mineur 7, fa majeur 7, sol 6), accords plaqués en blanches, une note de mélodie de temps
    en temps, basse très douce. Plus lente et plus « réfléchie » que les autres : pour les
    sujets qui expliquent (l'IA)."""
    temps = 60 / tempo
    mesure = 4 * temps
    accords = [(48, [64, 67, 71, 74]), (45, [60, 64, 67, 72]), (41, [60, 64, 69, 72]), (43, [62, 64, 67, 71])]
    melodie = [76, None, 74, None, 72, None, 71, 74]
    piste = np.zeros(int((duree + 2 * mesure) * TAUX))
    debut, k = 0.0, 0
    while debut < duree:
        basse, notes = accords[k % 4]
        i0 = int(debut * TAUX)
        for j in (0, 2):  # l'accord, plaqué deux fois par mesure
            for n in notes:
                a = electrique(note(n), temps * 2) * 0.075
                j0 = i0 + int((j * temps + 0.012 * notes.index(n)) * TAUX)
                piste[j0:j0 + len(a)] += a
            b = np.sin(2 * np.pi * note(basse - 12) * _t(temps * 2)) * enveloppe(int(temps * 2 * TAUX), 0.02, 0.6) * 0.26
            j0 = i0 + int(j * temps * TAUX)
            piste[j0:j0 + len(b)] += b
        m = melodie[k % len(melodie)]
        if m is not None and k >= 2:  # le début respire
            a = electrique(note(m), temps * 3) * 0.11
            j0 = i0 + int(1.5 * temps * TAUX)
            piste[j0:j0 + len(a)] += a
        debut += mesure
        k += 1
    piste = adoucir(piste[:int(duree * TAUX)], 2400)
    fondu = int(1.8 * TAUX)
    piste[:fondu] *= np.linspace(0, 1, fondu)
    piste[-fondu:] *= np.linspace(1, 0, fondu)
    return piste


def vibre(duree=0.9):
    """Un téléphone qui vibre : deux salves de grondement grave."""
    t = _t(duree)
    grondement = np.sin(2 * np.pi * 150 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    salves = ((t % 0.45) < 0.3).astype(float)
    return adoucir(grondement * salves * enveloppe(len(t), 0.01, 0.05), 900) * 0.45


def souffle(duree=0.7, graine=0, monte=True):
    """Passage de caméra : bruit filtré dont la brillance monte (ou descend)."""
    rnd = np.random.default_rng(graine)
    n = int(duree * TAUX)
    bruit = rnd.uniform(-1, 1, n)
    a = np.linspace(0.97, 0.80, n) if monte else np.linspace(0.80, 0.97, n)
    sortie, y = np.empty(n), 0.0
    for i in range(n):
        y = (1 - a[i]) * bruit[i] + a[i] * y
        sortie[i] = y
    forme = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return sortie * forme * 0.55


def ping(n=88, duree=0.5):
    """Petite cloche claire : un message arrive."""
    t = _t(duree)
    s = (np.sin(2 * np.pi * note(n) * t) + 0.4 * np.sin(2 * np.pi * note(n) * 2.01 * t)) * np.exp(-t * 7)
    return s * enveloppe(len(t), 0.002, 0.05) * 0.22


def touche(graine=0):
    """Frappe de clavier, plus grave et plus « mécanique » que tic."""
    rnd = np.random.default_rng(graine)
    n = int(0.03 * TAUX)
    t = np.arange(n) / TAUX
    clic = rnd.uniform(-1, 1, n) * np.exp(-t * 400) * 0.25
    corps = np.sin(2 * np.pi * (180 + rnd.integers(0, 60)) * t) * np.exp(-t * 120) * 0.2
    return clic + corps


def glitch(duree=0.16, graine=0):
    """Grésillement court : bruit haché, comme un écran qui saute."""
    rnd = np.random.default_rng(graine)
    n = int(duree * TAUX)
    bruit = rnd.uniform(-1, 1, n)
    bloc = 120  # réduction d'échantillonnage : le côté « numérique »
    bruit = np.repeat(bruit[::bloc], bloc)[:n]
    hache = (np.arange(n) // int(0.02 * TAUX)) % 2
    return adoucir(bruit * hache * enveloppe(n, 0.002, 0.06), 5000) * 0.35


def tic(graine=0):
    """Petit cliquetis de frappe, très court."""
    rnd = np.random.default_rng(graine)
    n = int(0.018 * TAUX)
    return rnd.uniform(-1, 1, n) * np.linspace(1, 0, n) ** 3 * 0.18


def blip(n=84, duree=0.09):
    """Bip de jeu : un élément s'allume."""
    return carre_doux(note(n), duree) * enveloppe(int(duree * TAUX), 0.002, 0.05) * 0.30


def reussite():
    """Petit arpège montant : c'est gagné."""
    sons = [blip(n, 0.11) for n in (72, 76, 79, 84)]
    pas = int(0.09 * TAUX)
    sortie = np.zeros(pas * 3 + len(sons[-1]))
    for i, s in enumerate(sons):
        sortie[i * pas:i * pas + len(s)] += s
    return sortie


MUSIQUE_DB = -24  # niveau moyen de la musique de fond : en retrait, audible sur un téléphone
EFFETS = 1.8      # gain des effets, au-dessus de la musique


def mixer(duree, musique_piste, effets):
    """`effets` : liste de (instant en s, signal). La musique est ramenée à MUSIQUE_DB
    (moyenne), les effets gardent leur niveau propre (crêtes vers -10 dB)."""
    piste = musique_piste[:int(duree * TAUX)].copy()
    rms = np.sqrt(np.mean(piste ** 2)) or 1
    piste *= 10 ** (MUSIQUE_DB / 20) / rms
    for instant, s in effets:
        i0 = int(instant * TAUX)
        if i0 >= len(piste):
            continue
        fin = min(len(piste), i0 + len(s))
        piste[i0:fin] += s[:fin - i0] * EFFETS
    piste = np.tanh(piste * 1.1) / 1.1  # écrête en douceur si deux sons se cumulent
    return np.stack([piste, piste], axis=1)


def ecrire_wav(chemin, stereo):
    donnees = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(TAUX)
        w.writeframes(donnees.tobytes())


def ajouter_son(video, wav):
    """Remplace la piste son de `video` par `wav`, sans réencoder l'image."""
    from animation import ffmpeg
    video = Path(video)
    tmp = video.with_suffix(".tmp.mp4")
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(video)


# ---------- ambiance « boîte à musique » (les fêtes) ----------
def peigne(f, duree=1.6):
    """Une lame de boîte à musique : partiels légèrement inharmoniques, attaque nette, longue extinction."""
    t = _t(duree)
    son = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
           + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 4.5)
           + 0.18 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 7.0)
           + 0.08 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 12.0))
    a = int(0.003 * TAUX)
    son[:a] *= np.linspace(0, 1, a)
    return son


def grelot(graine=0, duree=0.22):
    """Un coup de grelots de traîneau : bruit très aigu, filtré par quelques résonances, qui s'éteint vite."""
    rnd = np.random.default_rng(graine)
    t = _t(duree)
    bruit = rnd.standard_normal(len(t))
    tintement = sum(np.sin(2 * np.pi * f * t + rnd.uniform(0, 6)) for f in (5200, 6300, 7400, 8900)) / 4
    return (0.35 * bruit * np.exp(-t * 40) + tintement * np.exp(-t * 16)) * 0.5


def musique_boite(duree, tempo=138):
    """Une valse originale à trois temps jouée par une boîte à musique, une basse douce sur le premier temps,
    une nappe d'orgue très loin, et des grelots légers sur les deuxième et troisième temps (une mesure sur deux)."""
    temps = 60 / tempo
    mesure = 3 * temps
    # mélodie originale (MIDI), une note par temps ; 0 = silence ; huit mesures qui bouclent
    melodie = [79, 0, 76, 77, 79, 84, 83, 0, 79, 81, 79, 76, 74, 0, 77, 76, 74, 71,
               72, 0, 0, 76, 79, 84, 86, 84, 83, 81, 79, 77, 76, 74, 71, 72, 0, 0]
    basses = [48, 53, 55, 48, 45, 50, 55, 48]                      # do, fa, sol, do, la, ré, sol, do
    accords = [(60, 64, 67), (60, 65, 69), (59, 62, 67), (60, 64, 67), (57, 60, 64), (57, 62, 65), (59, 62, 67), (60, 64, 67)]
    piste = np.zeros(int((duree + 3 * mesure) * TAUX))
    k, debut = 0, 0.0
    while debut < duree:
        m = k % 8
        i0 = int(debut * TAUX)
        # nappe d'orgue lointaine
        nappe = sum(np.sin(2 * np.pi * note(n) * _t(mesure)) for n in accords[m]) / 3
        nappe *= enveloppe(len(nappe), attaque=0.25, relache=0.3) * 0.07
        piste[i0:i0 + len(nappe)] += nappe
        # basse sur le premier temps, accord en peigne sur les deux autres
        b = peigne(note(basses[m]), 1.4) * 0.45
        piste[i0:i0 + len(b)] += b
        for j in (1, 2):
            for n in accords[m][1:]:
                a = peigne(note(n), 0.9) * 0.10
                j0 = i0 + int(j * temps * TAUX)
                piste[j0:j0 + len(a)] += a
        # la mélodie
        for j in range(3):
            n = melodie[(m * 3 + j) % len(melodie)]
            if n:
                a = peigne(note(n), 1.6) * 0.34
                j0 = i0 + int(j * temps * TAUX)
                piste[j0:j0 + len(a)] += a
        # grelots, une mesure sur deux
        if k % 2 == 1:
            for j in (1, 2):
                g = grelot(k * 3 + j) * 0.22
                j0 = i0 + int(j * temps * TAUX)
                piste[j0:j0 + len(g)] += g
        debut += mesure
        k += 1
    piste = piste[:int(duree * TAUX)]
    fondu = int(1.5 * TAUX)
    piste[:fondu] *= np.linspace(0, 1, fondu)
    piste[-fondu:] *= np.linspace(1, 0, fondu)
    return piste


def clochette(n=88, duree=0.45):
    """Une petite clochette de verre (une ampoule qui s'allume) : partiels inharmoniques, très brève."""
    f = note(n)
    t = _t(duree)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 14)
            + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 22)) * 0.45


def etincelles(duree=1.2, graine=7):
    """Une pluie d'étincelles : des clochettes aiguës très rapides qui montent, puis un accord de cloches."""
    rnd = np.random.default_rng(graine)
    sortie = np.zeros(int((duree + 2.0) * TAUX))
    gamme = [84, 86, 88, 91, 93, 96, 98, 100, 103]                  # pentatonique, de plus en plus haut
    for i in range(22):
        instant = duree * (i / 22) ** 1.3
        n = gamme[min(len(gamme) - 1, int(i / 22 * len(gamme) + rnd.integers(0, 2)))]
        c = clochette(n, 0.35) * 0.35
        j0 = int(instant * TAUX)
        sortie[j0:j0 + len(c)] += c
    for n in (72, 76, 79, 84):                                     # l'accord final, en cloches
        c = peigne(note(n), 2.0) * 0.32
        j0 = int(duree * TAUX)
        sortie[j0:j0 + len(c)] += c
    return sortie


# ---------- ambiance « contrebasse » (les petites histoires drôles) ----------
def pincee(f, duree=0.7):
    """Une corde de contrebasse pincée au doigt : attaque sourde, corps rond, extinction rapide."""
    t = _t(duree)
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 2.6 * k)) / k for k in (1, 2, 3, 4, 5))
    rnd = np.random.default_rng(int(f))
    doigt = adoucir(rnd.uniform(-1, 1, len(t)) * np.exp(-t * 90), 1200) * 0.8
    return (s + doigt) * enveloppe(len(t), 0.003, 0.08)


def claquement(graine=0):
    """Un claquement de doigts : deux petits éclats de bruit très rapprochés."""
    rnd = np.random.default_rng(graine)
    t = _t(0.09)
    b = rnd.uniform(-1, 1, len(t))
    b = b - adoucir(b, 1500)
    return b * (np.exp(-t * 90) + 0.6 * np.exp(-np.abs(t - 0.012) * 260)) * 0.5


def musique_contrebasse(duree, tempo=112):
    """Une contrebasse qui marche sur la pointe des pieds et des doigts qui claquent sur 2 et 4 :
    l'ambiance « il se trame quelque chose », pour l'humour."""
    temps = 60 / tempo
    marche = [n + 12 for n in (38, 41, 43, 44, 45, 44, 43, 41, 36, 40, 43, 45, 46, 45, 43, 40)]   # audible sur un téléphone
    piste = np.zeros(int((duree + 2) * TAUX))
    k = 0
    while k * temps < duree:
        j = int(k * temps * TAUX)
        a = pincee(note(marche[k % len(marche)]), 0.6) * 0.5
        piste[j:j + len(a)] += a
        if k % 8 == 7:                                   # une note de passage, en croche
            a = pincee(note(marche[k % len(marche)] + 1), 0.4) * 0.35
            j2 = j + int(temps * 0.66 * TAUX)
            piste[j2:j2 + len(a)] += a
        if k % 2:
            a = claquement(k) * 0.5
            piste[j:j + len(a)] += a
        k += 1
    piste = piste[:int(duree * TAUX)]
    f = int(0.8 * TAUX)
    piste[-f:] *= np.linspace(1, 0, f)
    return piste


# ---------- bruitages d'objets : un par idée, plutôt que toujours le même bip ----------
def rature(graine=0, duree=0.42):
    """Un feutre qui barre une ligne : deux allers de frottement."""
    rnd = np.random.default_rng(graine)
    t = _t(duree)
    b = rnd.uniform(-1, 1, len(t))
    b = adoucir(b, 5200) - adoucir(b, 1100)
    return b * np.abs(np.sin(np.pi * 2 * t / duree)) ** 0.6 * enveloppe(len(t), 0.01, 0.05) * 0.5


def papier(graine=0, duree=0.8):
    """Une feuille qu'on froisse : une pluie de petits craquements."""
    rnd = np.random.default_rng(graine)
    n = int(duree * TAUX)
    s = np.zeros(n + 2000)
    for i in rnd.integers(0, n, 90):
        m = int(rnd.integers(150, 1100))
        s[i:i + m] += rnd.uniform(-1, 1, m) * np.linspace(1, 0, m) ** 2 * rnd.uniform(0.1, 0.5)
    s = s[:n]
    return (s - adoucir(s, 900)) * np.sin(np.linspace(0.15, np.pi, n)) * 0.55


def clic_souris(graine=0):
    """Un clic de souris : appui et relâche."""
    rnd = np.random.default_rng(graine)
    s = np.zeros(int(0.11 * TAUX))
    for d, g in ((0, 1.0), (0.065, 0.6)):
        t = _t(0.02)
        c = (np.sin(2 * np.pi * 2600 * t) * 0.5 + rnd.uniform(-1, 1, len(t))) * np.exp(-t * 420) * g
        i = int(d * TAUX)
        s[i:i + len(c)] += c
    return s * 0.35


def buzzer(duree=0.6):
    """Mauvaise réponse : un grésillement grave de jeu télévisé."""
    t = _t(duree)
    s = np.sign(np.sin(2 * np.pi * 98 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 103 * t)) * 0.5
    return adoucir(s, 1300) * enveloppe(len(t), 0.005, 0.06) * 0.3


def fusee(duree=1.5):
    """Un départ en production : ça monte… puis ça tombe par terre."""
    m = int(duree * 0.62 * TAUX)
    f = np.concatenate([np.linspace(260, 1300, m // 2) , np.linspace(1300, 180, m - m // 2)])
    siffle = np.sin(2 * np.pi * np.cumsum(f) / TAUX) * enveloppe(m, 0.02, 0.03) * 0.18
    t = _t(duree * 0.38)
    rnd = np.random.default_rng(3)
    boum = (np.sin(2 * np.pi * 62 * t) + adoucir(rnd.uniform(-1, 1, len(t)), 700) * 2) * np.exp(-t * 11) * 0.5
    return np.concatenate([siffle, boum])


def ronflement(duree=1.9):
    """Quelqu'un dort : l'inspiration qui râpe, puis l'expiration qui siffle."""
    a, b = int(duree * 0.55 * TAUX), int(duree * 0.45 * TAUX)
    rnd = np.random.default_rng(8)
    t = np.arange(a) / TAUX
    rale = adoucir(rnd.uniform(-1, 1, a), 650) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.linspace(0, np.pi, a)) ** 0.8 * 2.2
    t = np.arange(b) / TAUX
    siffle = np.sin(2 * np.pi * (900 - 260 * t / t[-1]) * t) * np.sin(np.linspace(0, np.pi, b)) * 0.10
    return np.concatenate([adoucir(rale, 900), siffle]) * 0.6
