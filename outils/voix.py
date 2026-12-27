"""La voix off des vidéos : générée par l'API Gemini (voix « Puck »), en un seul appel par vidéo.

    from voix import generer, decouper, charger

    textes = ["Le petit cadenas…", "Regarde. Deux sites…", …]   # un paragraphe par étape
    generer(textes, OUT / "voix.wav")       # un seul appel : le quota gratuit est de 10 par jour
    pauses = decouper(OUT / "voix.wav", textes)   # fin de chaque paragraphe (s), sauf le dernier
    piste = charger(OUT / "voix.wav", taux)       # tableau numpy, prêt à mixer (son.mixer)

Règles (docs/ton.md, « Animations ») :
- c'est la vidéo qui suit la voix : la durée de chaque étape vient de `decouper`, les
  événements tombent sur les mots qui les décrivent ;
- n'envoyer que le texte à lire : ce modèle lit tout ce qu'on lui envoie, consignes comprises.
  Le ton vient de la ponctuation (points de suspension pour les pauses, questions) ;
- la légende Instagram et le texte LinkedIn disent « Voix générée par IA » (règle de Meta
  pour une voix off IA réaliste).
La clé n'apparaît jamais ici : l'environnement ajoute l'en-tête x-goog-api-key aux appels
vers generativelanguage.googleapis.com.
"""

import base64
import re
import subprocess
import wave
from pathlib import Path

import numpy as np
import requests

MODELE = "gemini-3.8-flash-tts"
VOIX = "Puck"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


def generer(textes, sortie, voix=VOIX, modele=MODELE):
    """Lit tous les paragraphes en un seul appel et écrit le WAV (mono, 24 kHz)."""
    corps = {"contents": [{"role": "user", "parts": [{"text": "\n\n".join(t.strip() for t in textes)}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voix}}}}}
    r = requests.post(URL.format(modele), json=corps, timeout=480)
    if r.status_code == 429:
        raise RuntimeError("quota gratuit de la voix atteint (10 appels par jour) : réessayer après 8 h, heure de Cotonou")
    r.raise_for_status()
    part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    donnees = base64.b64decode(part["data"])
    sortie = Path(sortie)
    if part["mimeType"].startswith("audio/wav"):
        sortie.write_bytes(donnees)
    else:  # PCM brut 16 bits, 24 kHz, mono
        with wave.open(str(sortie), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(donnees)
    return sortie


def silences(wav, seuil_db=-35, duree_min=0.3):
    """Les silences du fichier, en (début, fin), repérés par ffmpeg."""
    from animation import ffmpeg
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(wav), "-af", f"silencedetect=n={seuil_db}dB:d={duree_min}",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    debuts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", err)]
    fins = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", err)]
    return list(zip(debuts, fins))


def duree(wav):
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def decouper(wav, textes):
    """La fin de chaque paragraphe (milieu de la pause qui le suit), sauf le dernier.

    La voix lit à un débit à peu près régulier : on estime où tombe chaque fin de paragraphe
    d'après la longueur des textes, puis on prend la pause réelle la plus proche."""
    pauses, total = silences(wav), duree(wav)
    longueurs = [len(t.strip()) for t in textes]
    cumul, fins = 0, []
    for n in longueurs[:-1]:
        cumul += n
        estime = cumul / sum(longueurs) * total
        # la pause la plus proche, en préférant les longues : entre deux paragraphes, la voix respire
        debut, fin = min(pauses, key=lambda p: abs((p[0] + p[1]) / 2 - estime) - 1.5 * (p[1] - p[0]))
        fins.append(round((debut + fin) / 2, 2))
    return fins


def charger(wav, taux):
    """La voix en tableau numpy (-1 à 1), rééchantillonnée à `taux`."""
    with wave.open(str(wav)) as w:
        origine, brut = w.getframerate(), w.readframes(w.getnframes())
    v = np.frombuffer(brut, dtype=np.int16).astype(np.float64) / 32768
    return np.interp(np.arange(int(len(v) * taux / origine)) * origine / taux, np.arange(len(v)), v)


def _lettres(texte):
    """Les lettres et chiffres du texte, en minuscules, avec leur position d'origine."""
    import unicodedata
    sortie = []
    for i, ch in enumerate(texte):
        base = unicodedata.normalize("NFD", ch.lower())[0]
        if base.isalnum():
            sortie.append((base, i))
    return sortie


def transcrire(wav, sortie_json):
    """Les mots réellement prononcés, avec leur instant (début, fin, mot), écrits en JSON.

    Siméon (03/12) : « la voix et la vidéo sont souvent en décalé ». Estimer la place d'un mot d'après
    sa position dans le texte ne suffit pas : le débit de la voix varie. On transcrit donc la voix
    (faster-whisper, modèle « small », sur la machine) pour connaître l'instant de chaque mot.
    pip install faster-whisper ; le modèle se télécharge une fois depuis huggingface.co."""
    import json
    from faster_whisper import WhisperModel
    modele = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = modele.transcribe(charger(wav, 16000).astype(np.float32), language="fr", word_timestamps=True)
    mots = [(round(float(m.start), 3), round(float(m.end), 3), m.word.strip()) for s in segments for m in s.words]
    Path(sortie_json).write_text(json.dumps(mots, ensure_ascii=False), encoding="utf-8")
    return mots


def instants(textes, mots):
    """Pour chaque paragraphe, une fonction position (indice de caractère) -> instant (s) dans la voix.

    On aligne, lettre à lettre, le texte envoyé à la voix et la transcription ; les passages non
    reconnus (les nombres écrits en lettres, transcrits en chiffres) sont interpolés entre leurs voisins."""
    from difflib import SequenceMatcher
    script = []                                     # (lettre, paragraphe, position)
    for k, t in enumerate(textes):
        script += [(ch, k, i) for ch, i in _lettres(t.strip())]
    dit = []                                        # (lettre, instant)
    for debut, fin, mot in mots:
        lettres = [ch for ch, _ in _lettres(mot)]
        for n, ch in enumerate(lettres):
            dit.append((ch, debut + (fin - debut) * n / max(1, len(lettres))))
    a, b = "".join(x[0] for x in script), "".join(x[0] for x in dit)
    temps = [None] * len(script)
    for bloc in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for n in range(bloc.size):
            temps[bloc.a + n] = dit[bloc.b + n][1]
    connus = [n for n, v in enumerate(temps) if v is not None]
    for n in range(len(temps)):                     # interpolation des trous
        if temps[n] is None:
            avant = max((m for m in connus if m < n), default=None)
            apres = min((m for m in connus if m > n), default=None)
            if avant is None:
                temps[n] = temps[apres]
            elif apres is None:
                temps[n] = temps[avant]
            else:
                temps[n] = temps[avant] + (temps[apres] - temps[avant]) * (n - avant) / (apres - avant)
    par_paragraphe = {}
    for (ch, k, i), v in zip(script, temps):
        par_paragraphe.setdefault(k, []).append((i, v))

    def fabrique(liste):
        def instant(position):
            for i, v in liste:
                if i >= position:
                    return v
            return liste[-1][1]
        return instant
    return [fabrique(par_paragraphe[k]) for k in range(len(textes))]
