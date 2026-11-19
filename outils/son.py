"""Habillage sonore maison, généré par programme : aucun morceau ni bruitage emprunté,
donc aucun droit à vérifier.

- `musique(duree, ambiance=…)` : une boucle très en retrait ; « jeu » (petit jeu vidéo),
  « reseau » (pulsations électroniques calmes), « marimba » (lames boisées, chaleureuses)
  ou « studio » (piano électrique feutré, accords de septième, très posé) ;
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
AMBIANCES = ("jeu", "reseau", "marimba", "studio")


def musique(duree, tempo=84, ambiance="jeu"):
    """Musique de fond. « jeu » : boucle la-mineur / fa / do / sol, nappe, arpège carré et basse
    (petit jeu vidéo). « reseau » : voir musique_reseau."""
    if ambiance == "reseau":
        return musique_reseau(duree)
    if ambiance == "marimba":
        return musique_marimba(duree)
    if ambiance == "studio":
        return musique_studio(duree)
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
