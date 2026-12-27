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


def mixer_voix(duree, musique_piste, effets, voix, instant, sous=9.0):
    """La musique et les bruitages sous une voix : dès que la voix parle, le fond s'efface pour rester `sous` dB plus bas
    qu'elle ; dans ses silences, il reprend sa place. `voix` : la piste mono (-1 à 1), qui commence à `instant`."""
    n = int(duree * TAUX)
    fond = musique_piste[:n] * 10 ** ((MUSIQUE_DB - 9) / 20) / (np.sqrt(np.mean(musique_piste[:n] ** 2)) or 1)
    for debut, x in effets:
        i = int(debut * TAUX)
        fin = min(n, i + len(x))
        if 0 <= i < n:
            fond[i:fin] += x[:fin - i] * EFFETS * 0.45
    v = np.zeros(n)
    i = int(instant * TAUX)
    fin = min(n, i + len(voix))
    v[i:fin] = voix[:fin - i] * 0.8 / (np.abs(voix).max() or 1)
    pas = TAUX // 50                                        # les niveaux, par tranches de 20 ms
    m = n // pas

    def niveau(x, large):
        e = (x[:m * pas].reshape(m, pas) ** 2).mean(axis=1)
        return np.sqrt(np.convolve(e, np.ones(large) / large, "same")) + 1e-6
    nv, nf = niveau(v, 25), niveau(fond, 9)
    gain = np.where(nv > 0.012, np.minimum(1.0, nv * 10 ** (-sous / 20) / nf), 1.0)
    gain = np.convolve(np.pad(np.minimum.reduce([np.roll(gain, k) for k in (-3, -2, -1, 0, 1, 2, 3)]), 4, mode="edge"), np.ones(9) / 9, "valid")
    fond *= np.interp(np.arange(n), (np.arange(m) + 0.5) * pas, gain)
    piste = np.tanh((fond + v) * 1.1) / 1.1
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


# ---------- ambiance « horloge » (l'attente, puis le soulagement) ----------
def musique_horloge(duree, bascule=None):
    """Un tic-tac régulier (une seconde), une nappe grave en mineur et une note qui insiste ; après `bascule`
    (en s), le tic-tac s'efface et la nappe passe en majeur, plus haute et plus claire."""
    bascule = duree if bascule is None else bascule
    n = int(duree * TAUX)
    piste = np.zeros(n + 6 * TAUX)

    def nappe(notes, debut, long, force):
        t = _t(long)
        s = sum(np.sin(2 * np.pi * note(k) * t + 0.6 * np.sin(2 * np.pi * 0.19 * t + k)) + 0.35 * np.sin(4 * np.pi * note(k) * 1.002 * t)
                for k in notes)
        i = int(debut * TAUX)
        piste[i:i + len(s)] += s * enveloppe(len(s), min(1.2, long / 3), min(1.4, long / 3)) * force

    mineur = [(50, 57, 60, 65), (46, 53, 58, 62), (48, 55, 60, 63), (45, 52, 57, 61)]
    majeur = [(53, 60, 65, 69), (55, 62, 67, 71), (57, 64, 67, 72), (53, 60, 65, 72)]
    x, k = 0.0, 0
    while x < bascule - 0.05:
        long = min(4.6, bascule - x + 0.3)
        nappe(mineur[k % 4], x, long, 0.055)
        x, k = x + 4.0, k + 1
    x, k = bascule, 0
    while x < duree:
        nappe(majeur[k % 4], x, 4.6, 0.055)
        for j, m in enumerate(majeur[k % 4]):                # un arpège clair, au piano électrique
            a = electrique(note(m + 12), 1.6) * 0.10
            i = int((x + j * 0.5) * TAUX)
            piste[i:i + len(a)] += a
        x, k = x + 4.0, k + 1
    for s in range(int(bascule)):                            # tic… tac…
        t = _t(0.05)
        f = 1900 if s % 2 else 1450
        a = np.sin(2 * np.pi * f * t) * np.exp(-t * 130) * 0.30
        piste[int(s * TAUX):int(s * TAUX) + len(a)] += a
        if s % 4 == 2:                                       # la note qui insiste
            b = electrique(note(81 if s % 8 == 2 else 77), 1.4) * 0.07
            piste[int((s + 0.5) * TAUX):int((s + 0.5) * TAUX) + len(b)] += b
    piste = piste[:n]
    f = int(1.6 * TAUX)
    piste[-f:] *= np.linspace(1, 0, f)
    return piste


def volet_tombe(graine=0):
    """Un volet d'horloge qui bascule : un petit claquement mat."""
    rnd = np.random.default_rng(graine)
    t = _t(0.05)
    return (adoucir(rnd.uniform(-1, 1, len(t)), 3200) * 1.6 + np.sin(2 * np.pi * 420 * t) * 0.5) * np.exp(-t * 130) * 0.4


def extinction(duree=1.3):
    """Le courant qui se coupe : un ronronnement qui descend et s'éteint."""
    t = _t(duree)
    f = 240 * np.exp(-t * 1.9) + 34
    ph = 2 * np.pi * np.cumsum(f) / TAUX
    return (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * enveloppe(len(t), 0.02, 0.5) * 0.35


def cloche(n=64, duree=2.6):
    """Une cloche de minuit : partiels inharmoniques, longue résonance."""
    t = _t(duree)
    f = note(n)
    s = sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, g, d in ((0.5, 0.5, 0.9), (1, 1, 1.2), (1.19, 0.5, 1.7), (2, 0.6, 2.2), (2.74, 0.35, 3.2), (3.76, 0.2, 4.5)))
    return s * enveloppe(len(t), 0.003, 0.3) * 0.22


def feu_artifice(graine=0):
    """Un feu d'artifice au loin : un coup sourd, puis des crépitements."""
    rnd = np.random.default_rng(graine)
    t = _t(1.3)
    s = adoucir(rnd.uniform(-1, 1, len(t)), 260) * np.exp(-t * 9) * 5
    for i in rnd.integers(int(0.18 * TAUX), int(1.0 * TAUX), 40):
        m = int(rnd.integers(60, 300))
        s[i:i + m] += rnd.uniform(-1, 1, m) * np.linspace(1, 0, m) * 0.25 * (1 - i / len(t))
    return s * 0.35


# ---------- ambiance « braise » (quelque chose qui chauffe) ----------
def musique_braise(duree, chaleur=None, tempo=92):
    """Une basse ronde syncopée, une grosse caisse feutrée et un shaker ; `chaleur(t)` (0 à 1) fait monter le shaker
    et une nappe épaisse : plus il fait chaud, plus la musique est dense."""
    chaleur = chaleur or (lambda t: 0.4)
    double = 60 / tempo / 4
    piste = np.zeros(int((duree + 3) * TAUX))
    lignes = [(45, 0, 45, 0, 0, 48, 0, 0, 50, 0, 0, 48, 45, 0, 43, 0), (41, 0, 41, 0, 0, 45, 0, 0, 48, 0, 0, 45, 43, 0, 40, 0)]
    rnd = np.random.default_rng(6)

    def pose(s, instant):
        i = int(instant * TAUX)
        piste[i:i + len(s)] += s

    k = 0
    while k * double < duree:
        instant, pas = k * double, k % 16
        n = lignes[(k // 32) % 2][pas]
        q = chaleur(instant)
        if n:
            t = _t(0.42)
            f = note(n)
            s = np.sin(2 * np.pi * f * t + 0.9 * np.exp(-t * 9) * np.sin(2 * np.pi * f * t)) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)
            pose(s * np.exp(-t * 5) * enveloppe(len(t), 0.006, 0.06) * 0.30, instant)
        if pas in (0, 8, 10):
            t = _t(0.22)
            pose(np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t * 30)))) * np.exp(-t * 15) * 0.5, instant)
        if k % 2 == 0 or q > 0.6:                            # le shaker, plus serré quand ça chauffe
            t = _t(0.05)
            b = rnd.uniform(-1, 1, len(t))
            pose((b - adoucir(b, 5000)) * np.sin(np.linspace(0, np.pi, len(t))) * (0.03 + 0.13 * q), instant)
        if pas == 0:                                         # la nappe : un accord tenu, plus présent à chaud
            t = _t(16 * double + 0.5)
            acc = (57, 60, 64, 67) if (k // 32) % 2 == 0 else (53, 57, 60, 64)
            s = sum(np.sin(2 * np.pi * note(x) * (1 + d) * t) for x in acc for d in (-0.002, 0.002))
            pose(s * enveloppe(len(t), 0.6, 0.6) * (0.010 + 0.045 * q), instant)
        k += 1
    piste = piste[:int(duree * TAUX)]
    f = int(1.6 * TAUX)
    piste[-f:] *= np.linspace(1, 0, f)
    return piste


def souffle_ventilateur(duree=3.0):
    """Un ventilateur : du bruit filtré qui bat, il démarre puis s'arrête en douceur."""
    t = _t(duree)
    rnd = np.random.default_rng(2)
    b = adoucir(rnd.uniform(-1, 1, len(t)), 900) * 2.4
    return b * (0.75 + 0.25 * np.sin(2 * np.pi * 21 * t)) * enveloppe(len(t), 0.5, 0.9) * 0.35


def vapeur(duree=1.4):
    """De l'eau sur une plaque chaude : un sifflement qui retombe."""
    t = _t(duree)
    rnd = np.random.default_rng(4)
    b = rnd.uniform(-1, 1, len(t))
    return (b - adoucir(b, 3500)) * np.exp(-t * 2.6) * enveloppe(len(t), 0.03, 0.4) * 0.30


def alerte_douce():
    """Une alerte d'appareil : deux notes, deux fois."""
    s = np.zeros(int(0.8 * TAUX))
    for i, n in enumerate((79, 74, 79, 74)):
        a = blip(n, 0.13) * 0.9
        j = int(i * 0.17 * TAUX)
        s[j:j + len(a)] += a
    return s


def descente(n=5):
    """Ça refroidit : quelques notes de verre qui descendent."""
    s = np.zeros(int((0.16 * n + 0.8) * TAUX))
    for i, k in enumerate((88, 84, 81, 76, 72)[:n]):
        a = ping(k, 0.7)
        j = int(i * 0.16 * TAUX)
        s[j:j + len(a)] += a
    return s


# ---------- ambiance « saloon » (une histoire du XIXe siècle) ----------
def piano_droit(f, duree=0.5):
    """Un vieux piano droit : deux cordes un peu désaccordées, marteau sec, extinction rapide."""
    t = _t(duree)
    s = np.zeros(len(t))
    for d in (0.9975, 1.0035):
        for k, g in ((1, 1.0), (2, 0.55), (3, 0.32), (4, 0.16), (5, 0.08)):
            s += g * np.sin(2 * np.pi * f * d * k * t) * np.exp(-t * (3.6 + 1.7 * k))
    marteau = np.random.default_rng(int(f)).uniform(-1, 1, len(t)) * np.exp(-t * 260) * 0.25
    return (s * 0.5 + marteau) * enveloppe(len(t), 0.002, 0.05)


def musique_saloon(duree, tempo=96):
    """Un ragtime original, tout doux : la main gauche alterne basse et accord, la droite syncope."""
    croche = 60 / tempo / 2
    accords = [(48, (60, 64, 67)), (45, (57, 61, 64)), (50, (57, 62, 65)), (43, (59, 62, 65)), (48, (60, 64, 67)), (41, (57, 60, 65)), (50, (60, 62, 66)), (43, (59, 62, 65))]
    droite = [(0, 76), (3, 79), (4, 76), (6, 72), None, (1, 73), (3, 76), (6, 69), None, (0, 74), (3, 77), (5, 74), None, (1, 71), (4, 74), (6, 67),
              None, (0, 72), (3, 76), (4, 79), None, (1, 81), (3, 77), (6, 72), None, (0, 74), (2, 78), (5, 81), None, (1, 79), (3, 77), (4, 74)]
    phrases, courante = [], []
    for n in droite:
        if n is None:
            phrases.append(courante)
            courante = []
        else:
            courante.append(n)
    phrases.append(courante)
    piste = np.zeros(int((duree + 6) * TAUX))

    def pose(s, instant):
        i = int(instant * TAUX)
        piste[i:i + len(s)] += s

    mesure = 0
    while mesure * 8 * croche < duree:
        d = mesure * 8 * croche
        basse, accord = accords[mesure % 8]
        for k in range(4):                                   # basse, accord, basse, accord
            if k % 2 == 0:
                pose(piano_droit(note(basse if k == 0 else basse + 7 - 12 * (basse > 45)), 0.55) * 0.34, d + k * 2 * croche)
            else:
                for n in accord:
                    pose(piano_droit(note(n), 0.30) * 0.11, d + k * 2 * croche)
        for c, n in phrases[mesure % len(phrases)]:
            pose(piano_droit(note(n), 0.5) * 0.17, d + c * croche)
        mesure += 1
    piste = adoucir(piste[:int(duree * TAUX)], 3000)
    f = int(1.8 * TAUX)
    piste[-f:] *= np.linspace(1, 0, f)
    return piste


def frappe_machine(graine=0):
    """Une touche de machine à écrire : le levier, puis le caractère qui claque sur le rouleau."""
    rnd = np.random.default_rng(graine)
    t = _t(0.12)
    levier = rnd.uniform(-1, 1, len(t)) * np.exp(-t * 300) * 0.25
    u = np.clip(t - 0.028, 0, None)
    actif = t >= 0.028
    claque = (rnd.uniform(-1, 1, len(t)) * np.exp(-u * 210) + 0.7 * np.sin(2 * np.pi * (310 + rnd.integers(0, 90)) * u) * np.exp(-u * 85)
              + 0.35 * np.sin(2 * np.pi * 2350 * u) * np.exp(-u * 140)) * actif
    return (levier + claque) * 0.42


def retour_chariot(duree=0.75):
    """Le chariot qui revient : un cliquetis de crémaillère, puis la butée."""
    n = int(duree * TAUX)
    s = np.zeros(n + 6000)
    for i in range(26):
        c = tic(i) * (0.5 + 0.5 * i / 26)
        j = int(n * (i / 26) ** 0.85)
        s[j:j + len(c)] += c
    f = frappe_machine(99)
    s[n - 200:n - 200 + len(f)] += f[:len(s) - n + 200]
    return s


def metal_coince():
    """Deux tiges de métal qui s'accrochent."""
    t = _t(0.7)
    s = sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, g, d in ((820, 1, 9), (1317, 0.8, 11), (2093, 0.6, 15), (3170, 0.4, 20)))
    u = np.clip(t - 0.09, 0, None)
    s += (t >= 0.09) * sum(g * np.sin(2 * np.pi * f * u) * np.exp(-u * d) for f, g, d in ((760, 0.8, 8), (1490, 0.6, 12)))
    return s * 0.14


def morse(code, point=0.075):
    """Un message en morse : « . » bref, « - » long, espace = silence."""
    morceaux = []
    for ch in code:
        d = point if ch == "." else 3 * point if ch == "-" else 0
        if d:
            t = _t(d)
            morceaux.append(np.sin(2 * np.pi * 640 * t) * enveloppe(len(t), 0.004, 0.006) * 0.22)
        morceaux.append(np.zeros(int((point if d else 2 * point) * TAUX)))
    return np.concatenate(morceaux)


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


# ---------- quatre ambiances de janvier 2027 ----------
def _partition(duree, evenements, fin=1.4):
    """Pose des sons (instant, signal) sur une piste, avec un fondu à la fin."""
    piste = np.zeros(int((duree + 6) * TAUX))
    for instant, x in evenements:
        i = int(instant * TAUX)
        if 0 <= i < len(piste) - len(x):
            piste[i:i + len(x)] += x
    piste = piste[:int(duree * TAUX)]
    f = int(fin * TAUX)
    piste[-f:] *= np.linspace(1, 0, f)
    return piste


def _echo(piste, retard, gain=0.45, fois=3):
    sortie = piste.copy()
    for k in range(1, fois + 1):
        n = int(retard * k * TAUX)
        sortie[n:] += piste[:-n] * gain ** k
    return sortie


def vibraphone(f, duree=2.2):
    """Une lame de métal : elle tient longtemps, et son moteur la fait trembler."""
    t = _t(duree)
    x = np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 7) + 0.06 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t * 20)
    return x * np.exp(-t * 1.5) * (1 + 0.28 * np.sin(2 * np.pi * 5.2 * t)) * enveloppe(len(t), 0.003, 0.25)


def musique_vibraphone(duree, tempo=88):
    """« L'enquête » : un vibraphone et une contrebasse feutrée, avec des balais ; pour chercher des indices."""
    b, e, rnd = 60 / tempo, [], np.random.default_rng(12)
    accords = [(38, (65, 69, 72, 76)), (43, (65, 71, 74, 76)), (36, (64, 67, 71, 74)), (45, (61, 67, 70, 76))]
    chant = [81, None, 79, 77, None, 76, None, 74, 76, None, 77, None, 74, None, None, 73]
    for k in range(int(duree / b) + 1):
        basse, notes = accords[(k // 4) % 4]
        if k % 4 == 0:
            e += [(k * b + 0.03 * i, vibraphone(note(n), 3 * b) * 0.10) for i, n in enumerate(notes)]
        e.append((k * b, pincee(note(basse + (0, 7, 12, 10)[k % 4]), 0.6) * 0.30))
        n = chant[k % 16]
        if n and k >= 8:
            e.append((k * b + b * 0.66 * (k % 2), vibraphone(note(n), 1.8) * 0.17))
        for d in (0, 0.66) if k % 2 else (0,):              # les balais
            t = _t(0.16)
            x = rnd.uniform(-1, 1, len(t))
            e.append(((k + d) * b, (x - adoucir(x, 4500)) * np.sin(np.linspace(0, np.pi, len(t))) ** 2 * 0.05))
    return _partition(duree, e)


def musique_ondes(duree, tempo=104):
    """« Les ondes » : des notes rondes qui se répètent en s'éloignant, comme un signal, sur une nappe qui respire."""
    b, e = 60 / tempo, []
    motif = [72, None, None, 79, None, 76, None, None, 74, None, 81, None, None, 76, None, None]
    fonds = [(48, 55, 64), (45, 52, 60), (41, 53, 60), (43, 50, 59)]
    for k in range(int(duree / (b / 2)) + 1):
        n = motif[k % 16]
        if n:
            t = _t(0.5)
            f = note(n - (12 if (k // 32) % 2 else 0))
            e.append((k * b / 2, (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 11) * enveloppe(len(t), 0.004, 0.05) * 0.30))
        if k % 4 == 0:
            t = _t(0.25)
            e.append((k * b / 2, np.sin(2 * np.pi * (48 * t + 6 * (1 - np.exp(-t * 28)))) * np.exp(-t * 14) * 0.30))
    piste = _echo(_partition(duree, e), b * 0.75, 0.5, 4)
    nappes = []
    for m in range(int(duree / (8 * b)) + 1):
        t = _t(8 * b + 0.8)
        x = sum(np.sin(2 * np.pi * note(n) * (1 + d) * t) for n in fonds[m % 4] for d in (-0.0015, 0.0015))
        nappes.append((m * 8 * b, x * enveloppe(len(t), 0.9, 0.9) * (0.7 + 0.3 * np.sin(2 * np.pi * t / (2 * b))) * 0.028))
    return piste + _partition(duree, nappes)


def clavecin(f, duree=0.9):
    """Une corde pincée de clavecin : beaucoup d'harmoniques, un petit accroc au départ."""
    t = _t(duree)
    x = sum(np.sin(2 * np.pi * f * k * (1 + 0.0002 * k * k) * t) * np.exp(-t * (2.4 + 0.9 * k)) / k ** 0.75 for k in range(1, 10) if f * k < 9000)
    return (x * 0.4 + np.random.default_rng(int(f)).uniform(-1, 1, len(t)) * np.exp(-t * 700) * 0.2) * enveloppe(len(t), 0.001, 0.08)


def musique_clavecin(duree, tempo=92):
    """« Le secret » : un clavecin en arpèges mineurs, une basse qui descend ; l'époque des lettres cachetées."""
    d, e = 60 / tempo / 2, []
    accords = [(50, (62, 65, 69, 74)), (49, (61, 64, 69, 73)), (48, (60, 65, 69, 72)), (47, (59, 62, 67, 74)),
               (46, (58, 62, 65, 74)), (45, (57, 62, 65, 69)), (43, (58, 62, 67, 70)), (45, (57, 61, 64, 69))]
    ordre = (0, 1, 2, 3, 2, 1, 2, 1)
    for k in range(int(duree / d) + 1):
        basse, notes = accords[(k // 8) % 8]
        e.append((k * d, clavecin(note(notes[ordre[k % 8]]), 0.8) * (0.17 if k % 4 else 0.23)))
        if k % 4 == 0:
            e.append((k * d, clavecin(note(basse), 1.2) * 0.26))
        if k % 16 == 14 and k > 32:                         # un petit ornement
            e += [(k * d + 0.07 * i, clavecin(note(notes[3] + j), 0.5) * 0.13) for i, j in enumerate((0, 2, 0))]
    return adoucir(_partition(duree, e), 5200)


def kalimba(f, duree=1.1):
    """Une lamelle de métal pincée au pouce sur une caisse en bois."""
    t = _t(duree)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 4.2) + 0.22 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 26)
    return (x + 0.25 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 60)) * enveloppe(len(t), 0.002, 0.08)


def musique_kalimba(duree, tempo=108):
    """« La maison » : deux motifs de kalimba croisés (trois contre deux), un hochet et une calebasse."""
    c, e, rnd = 60 / tempo / 3, [], np.random.default_rng(5)
    haut = [79, None, 76, None, 74, None, 72, None, 74, None, 76, None, 81, None, 79, None, 76, None, 74, None, 72, None, 69, None]
    bas = [60, None, None, 67, None, None, 57, None, None, 64, None, None, 53, None, None, 60, None, None, 55, None, None, 62, None, None]
    for k in range(int(duree / c) + 1):
        h, g = haut[k % 24], bas[k % 24]
        if h and (k // 24) % 4 != 3:
            e.append((k * c + 0.006 * (k % 3), kalimba(note(h)) * 0.24))
        if g:
            e.append((k * c, kalimba(note(g), 1.4) * 0.27))
        t = _t(0.05)
        x = rnd.uniform(-1, 1, len(t))
        e.append((k * c, (x - adoucir(x, 5500)) * np.exp(-t * 70) * (0.11 if k % 3 == 0 else 0.045)))
        if k % 12 in (0, 7):
            t = _t(0.3)
            e.append((k * c, np.sin(2 * np.pi * (78 * t + 5 * (1 - np.exp(-t * 35)))) * np.exp(-t * 13) * 0.42))
    return _partition(duree, e)


def verre(f, duree=2.6):
    """Le bord d'un verre qu'on frotte du doigt : le son monte lentement et tremble un peu."""
    t = _t(duree)
    x = np.sin(2 * np.pi * f * t + 0.5 * np.sin(2 * np.pi * 4.6 * t)) + 0.16 * np.sin(2 * np.pi * f * 2.02 * t) + 0.06 * np.sin(2 * np.pi * f * 3.9 * t)
    return x * enveloppe(len(t), duree * 0.3, duree * 0.45)


def musique_verre(duree, tempo=80):
    """« Le verre » : des accords de verres frottés, des gouttes et un pouls grave ; pour ce qui passe sans se voir."""
    b, e = 60 / tempo, []
    accords = [(38, (62, 69, 74, 78)), (35, (59, 66, 74, 78)), (43, (62, 67, 71, 78)), (45, (61, 64, 69, 76))]
    gouttes = [86, None, None, 81, None, 90, None, None, 85, None, 81, None, None, 88, None, None]
    for k in range(int(duree / (b / 2)) + 1):
        basse, notes = accords[(k // 16) % 4]
        if k % 8 == 0:
            e += [(k * b / 2 + 0.10 * i, verre(note(n), 5.2 * b) * 0.075) for i, n in enumerate(notes)]
        if k % 4 == 0:
            t = _t(0.7)
            e.append((k * b / 2, (np.sin(2 * np.pi * note(basse + 12) * t) + 0.3 * np.sin(4 * np.pi * note(basse + 12) * t)) * np.exp(-t * 5) * enveloppe(len(t), 0.01, 0.1) * 0.26))
        n = gouttes[k % 16]
        if n and k >= 8:
            t = _t(0.35)                                    # une goutte : la note glisse vers le haut
            f = note(n - 12) * (1 + 0.05 * (1 - np.exp(-t * 40)))
            e.append((k * b / 2, np.sin(2 * np.pi * np.cumsum(f) / TAUX) * np.exp(-t * 14) * enveloppe(len(t), 0.002, 0.05) * 0.20))
    return _echo(_partition(duree, e), b * 0.75, 0.35, 2)


# ---------- bruitages de ces quatre vidéos ----------
def balayage(duree=0.8, bas=400, haut=1800):
    """Un capteur qui lit : un filet de son qui glisse."""
    t = _t(duree)
    f = bas * (haut / bas) ** (t / duree)
    return np.sin(2 * np.pi * np.cumsum(f) / TAUX) * np.sin(np.linspace(0, np.pi, len(t))) ** 1.4 * 0.13


def serrure(graine=0):
    """Une serrure : deux crans, puis le pêne."""
    s = np.zeros(int(0.42 * TAUX))
    rnd = np.random.default_rng(graine)
    for d, f, g in ((0, 1900, 0.5), (0.10, 1500, 0.6), (0.21, 420, 1.0)):
        t = _t(0.14)
        x = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 2.7 * t) + rnd.uniform(-1, 1, len(t)) * 0.7) * np.exp(-t * 55) * g
        i = int(d * TAUX)
        s[i:i + len(x)] += x
    return s * 0.35


def disjoncteur():
    """Un interrupteur de puissance qui claque."""
    t = _t(0.3)
    x = np.random.default_rng(1).uniform(-1, 1, len(t))
    return (x * np.exp(-t * 120) * 0.7 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 26) * 0.9 + np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 60) * 0.25) * 0.55


def parasites(duree=1.0, graine=0):
    """Un signal brouillé : des grésillements irréguliers."""
    rnd = np.random.default_rng(graine)
    n = int(duree * TAUX)
    g = np.repeat((rnd.uniform(0, 1, n // 1200 + 1) > 0.45) * rnd.uniform(0.3, 1, n // 1200 + 1), 1200)[:n]
    x = rnd.uniform(-1, 1, n)
    return adoucir((x - adoucir(x, 1200)) * g, 6000) * enveloppe(n, 0.02, 0.1) * 0.32


def bourdon(duree=2.0, f=100):
    """Un appareil électrique qui tourne."""
    t = _t(duree)
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.3 * np.sin(6 * np.pi * f * t + 1)
    return x * (1 + 0.1 * np.sin(2 * np.pi * 3 * t)) * enveloppe(len(t), 0.25, 0.4) * 0.13


# ---------- ambiance « la chambre noire » (janvier 2027) ----------
def musique_vinyle(duree, tempo=74):
    """« La chambre noire » : un piano électrique un peu en retard, une caisse douce et le grésillement d'un vieux disque."""
    b, e, rnd = 60 / tempo, [], np.random.default_rng(21)
    accords = [(41, (60, 64, 67, 72)), (40, (59, 62, 67, 71)), (38, (60, 65, 69, 72)), (43, (59, 65, 69, 74))]
    chant = {5: 79, 7: 76, 13: 81, 14: 79, 21: 77, 23: 74, 30: 76}
    for k in range(int(duree / (b / 2)) + 1):
        basse, notes = accords[(k // 8) % 4]
        t0 = k * b / 2 + (0.045 if k % 2 else 0)            # le balancement
        if k % 8 in (0, 3):
            e += [(t0 + 0.018 * i, electrique(note(n), 1.9 * b) * 0.085) for i, n in enumerate(notes)]
        if k % 8 in (0, 5):
            e.append((t0, pincee(note(basse + 12), 0.8) * 0.30))
        if k % 32 in chant and k > 8:
            e.append((t0 + 0.02, electrique(note(chant[k % 32]), 1.4 * b) * 0.12))
        t = _t(0.2)
        if k % 8 in (0, 6):
            e.append((t0, np.sin(2 * np.pi * (54 * t + 6 * (1 - np.exp(-t * 32)))) * np.exp(-t * 16) * 0.40))
        if k % 8 == 4:
            x = rnd.uniform(-1, 1, len(t))
            e.append((t0, adoucir(x - adoucir(x, 900), 4200) * np.exp(-t * 24) * 0.17))
    piste = adoucir(_partition(duree, e), 3000)
    craque = np.zeros(len(piste))
    for i in rnd.integers(0, len(piste) - 200, int(duree * 9)):
        craque[i:i + 60] += rnd.uniform(-1, 1) * np.exp(-np.arange(60) / 9) * rnd.uniform(0.01, 0.05)
    return piste + craque


def declencheur():
    """Un appareil photo : le miroir monte, le rideau, le miroir retombe."""
    s = np.zeros(int(0.32 * TAUX))
    rnd = np.random.default_rng(5)
    for d, g, f in ((0, 0.8, 900), (0.035, 0.6, 2400), (0.15, 0.9, 700)):
        t = _t(0.09)
        x = (rnd.uniform(-1, 1, len(t)) * 0.8 + np.sin(2 * np.pi * f * t) * 0.5) * np.exp(-t * 75) * g
        i = int(d * TAUX)
        s[i:i + len(x)] += x
    return s * 0.4


# ---------- ambiance « le brouillard » (janvier 2027) ----------
def _ouvert(f, duree, ouverture):
    """Une note de synthé dont la brillance s'ouvre : `ouverture` de 0 (sourde) à 1 (claire)."""
    t = _t(duree)
    x = np.zeros(len(t))
    for k in range(1, 9):
        if f * k < 7000:
            x += np.sin(2 * np.pi * f * k * t + 0.3 * k) / k * np.exp(-(k - 1) * (1.5 - 1.25 * ouverture)) * np.exp(-t * (1.6 + 0.9 * k))
    return x * enveloppe(len(t), 0.006, 0.08)


def musique_brouillard(duree, tempo=98):
    """« Le brouillard » : un arpège sourd qui s'éclaircit puis se voile, sur une basse tenue ; quelque chose apparaît."""
    d, e = 60 / tempo / 2, []
    accords = [(45, (57, 60, 64, 67, 71)), (41, (57, 60, 64, 65, 72)), (48, (55, 60, 64, 67, 74)), (43, (55, 59, 62, 69, 74))]
    ordre = (0, 2, 1, 3, 2, 4, 3, 1)
    for k in range(int(duree / d) + 1):
        basse, notes = accords[(k // 16) % 4]
        o = 0.5 - 0.5 * np.cos(2 * np.pi * k / 64)
        e.append((k * d, _ouvert(note(notes[ordre[k % 8]] + (12 if k % 16 > 11 else 0)), 0.8, o) * (0.15 + 0.05 * o)))
        if k % 16 == 0:
            t = _t(16 * d + 0.5)
            e.append((k * d, (np.sin(2 * np.pi * note(basse) * t) + 0.5 * np.sin(2 * np.pi * note(basse) * 2 * t)) * enveloppe(len(t), 0.25, 0.6) * 0.09))
            e += [(k * d, np.sin(2 * np.pi * note(n + 12) * (1 + x) * t) * enveloppe(len(t), 1.0, 1.0) * 0.010) for n in notes[:3] for x in (-0.002, 0.002)]
        if k % 4 == 0:
            t = _t(0.24)
            e.append((k * d, np.sin(2 * np.pi * (50 * t + 6 * (1 - np.exp(-t * 30)))) * np.exp(-t * 15) * 0.30))
    return _echo(_partition(duree, e), d * 1.5, 0.35, 3)


def grains(duree=2.0, monte=True, graine=0):
    """Un nuage de grains de sable : il se remplit (`monte`) ou se dissipe."""
    rnd = np.random.default_rng(graine)
    n = int(duree * TAUX)
    x = rnd.uniform(-1, 1, n) * (np.repeat(rnd.uniform(0, 1, n // 90 + 1), 90)[:n] > 0.55)
    x = adoucir(x - adoucir(x, 1400), 6500)
    g = np.linspace(0, 1, n) ** 1.4
    return x * (g if monte else g[::-1]) * enveloppe(n, 0.03, 0.12) * 0.42


# ---------- ambiance « le scanner » (janvier 2027) ----------
def celesta(f, duree=1.6):
    """Une petite lame frappée, très claire et douce, comme une boîte à musique au loin."""
    t = _t(duree)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.0) + 0.35 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 9) + 0.12 * np.sin(2 * np.pi * f * 6.2 * t) * np.exp(-t * 22)
    return x * enveloppe(len(t), 0.002, 0.2)


def musique_scanner(duree, tempo=72):
    """« Le scanner » : un pouls grave et lent, un célesta qui cherche sa note, une nappe froide ; calme, un peu inquiet."""
    b, e = 60 / tempo, []
    accords = [(38, (62, 65, 69)), (34, (62, 65, 70)), (41, (60, 65, 69)), (36, (60, 64, 67))]
    chant = [81, None, None, 77, None, 76, None, None, 74, None, 77, None, None, None, 72, None, 81, None, 84, None, None, 79, None, None, 76, None, None, 74, None, None, None, None]
    for k in range(int(duree / (b / 2)) + 1):
        basse, notes = accords[(k // 8) % 4]
        if k % 8 == 0:
            t = _t(4 * b + 0.8)
            for n in notes:
                for x in (-0.003, 0.003):
                    e.append((k * b / 2, (np.sin(2 * np.pi * note(n) * (1 + x) * t) + 0.2 * np.sin(4 * np.pi * note(n) * (1 + x) * t)) * enveloppe(len(t), 0.9, 0.9) * 0.022))
        if k % 2 == 0:                                      # le pouls : deux battements
            for r, g in ((0, 0.30), (0.17, 0.17)):
                t = _t(0.3)
                e.append((k * b / 2 + r * b, (np.sin(2 * np.pi * note(basse) * t) + 0.5 * np.sin(2 * np.pi * note(basse + 12) * t)) * np.exp(-t * 11) * enveloppe(len(t), 0.006, 0.05) * g))
        n = chant[k % 32]
        if n:
            e.append((k * b / 2, celesta(note(n)) * 0.15))
    return _echo(_partition(duree, e), b * 0.75, 0.38, 3)


def sonar(n=81, duree=1.1):
    """Un scanner qui passe : une note claire et son reflet."""
    t = _t(duree)
    x = np.sin(2 * np.pi * note(n) * t) * np.exp(-t * 6)
    x[int(0.28 * TAUX):] += 0.45 * x[:-int(0.28 * TAUX)]
    return x * enveloppe(len(t), 0.004, 0.15) * 0.24
