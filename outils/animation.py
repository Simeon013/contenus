"""Petites animations dans la DA : un rendu image par image, encodé en MP4.

Règles (en plus de celles de content_kit) :
- courtes : 5 à 8 s, en boucle ; la première image se suffit à elle-même
  (c'est la miniature qu'affichent Instagram et Threads) ;
- le texte apparaît en « brouillage » comme les titres du site, puis reste immobile
  assez longtemps pour être lu ;
- pas de glitch à chaque transition : les étapes s'enchaînent en fondu ; quelques glitchs
  courts (0,1 s) à des moments tirés au hasard, au milieu de l'action (docs/ton.md).
"""

import random
import shutil
import subprocess

FPS = 30
BROUILLAGE = "!<>-_\\/[]{}=+*^?#01"


def brouiller(texte, p, graine):
    """Révèle `texte` de gauche à droite (p de 0 à 1) ; le reste est brouillé."""
    rnd = random.Random(graine)
    n = int(len(texte) * max(0, min(1, p)))
    return texte[:n] + "".join(ch if ch in "  " else rnd.choice(BROUILLAGE) for ch in texte[n:])


def adoucir(p):
    """Départ rapide, arrivée douce."""
    p = max(0, min(1, p))
    return 1 - (1 - p) ** 3


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return shutil.which("ffmpeg")


def video(image, duree, sortie, fps=FPS):
    """`image(t)` renvoie une image PIL RGB ; toutes de la même taille."""
    exe = ffmpeg()
    if not exe:
        raise RuntimeError("ffmpeg introuvable : pip install imageio-ffmpeg")
    premiere = image(0)
    w, h = premiere.size
    proc = subprocess.Popen(
        [exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
         # piste son muette : certains réseaux refusent ou traitent mal une vidéo sans audio
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
         "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(sortie)],
        stdin=subprocess.PIPE,
    )
    proc.stdin.write(premiere.tobytes())
    for i in range(1, int(duree * fps)):
        proc.stdin.write(image(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("échec de l'encodage vidéo")
