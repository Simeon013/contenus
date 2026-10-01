"""Logo : le globe du site, centré sur Cotonou, et le monogramme SD_ (Chakra Petch 700).

    python modeles/logo.py

Sortie dans profil/logo/ :
- avatar.png (1080 × 1080) : l'image à téléverser sur LinkedIn, Instagram et Threads.
  Une seule image sert à toutes les tailles (page de profil comme commentaires),
  donc le glitch se limite à ce qui reste lisible à 32 px : le décalage violet
  derrière les lettres, et une déchirure sur le globe, jamais sur les lettres.
- avatar-glitch.png (1080 × 1080) : la version affirmée, pour les grands formats
  (visuels, vidéo), où la tranche décalée ne gêne pas la lecture.
- monogramme.png (512 × 512) : SD_ sans globe, pour les très petits formats.
- favicon.ico (16, 32, 48 px) : à partir du monogramme.

Choix vérifiés (voir profil/profil.md, section Logo) : à 32 px, les lettres de SD_
font 7,3 px de haut et le D reste distinct du O ; avec </SD> elles tombent à 5,2 px
et le D se confond avec le O. Chakra Petch passe aussi le test S ≠ 5, que Tektur
échoue.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
from content_kit import BLACK, GREEN, ROOT, VIOLET, Canvas  # noqa: E402
from PIL import Image  # noqa: E402

OUT = ROOT / "profil" / "logo"
N, C = 1080, 540
TEXTE = "SD_"


def _placer(c: Canvas, largeur: float):
    """Police réglée pour que SD_ fasse `largeur` px, centrée sur les capitales."""
    essai = c.display(200, 700)
    b = essai.getbbox(TEXTE, anchor="la")
    f = c.display(int(200 * largeur / ((b[2] - b[0]) / c.s)), 700)
    b = f.getbbox(TEXTE, anchor="la")
    w, h = (b[2] - b[0]) / c.s, (b[3] - b[1]) / c.s
    return f, C - w / 2 - b[0] / c.s, C - h / 2 - b[1] / c.s, h


def avatar(glitch: bool) -> Canvas:
    c = Canvas(N, N)
    c.globe(C, C, 450, spin=-8, bright=(34, 200, 132), pulse=False)
    f, x, y, h = _placer(c, 640)
    # Bande noire : les lettres se détachent du globe sans le cacher.
    c.d.rectangle(c._p(0, C - h / 2 - 30, N, C + h / 2 + 30), fill=BLACK)
    c.protect(0, C - h / 2 - 30, N, C + h / 2 + 30, pad=0)
    if glitch:
        c.glitch_slice((x, y), TEXTE, f, dx=24, band=(0.46, 0.58), fill=GREEN, offset=12, color=VIOLET)
    else:
        c.glitch((x, y), TEXTE, f, fill=GREEN, offset=10)
    c.tear(C + h / 2 + 95, 14, -28, alpha=0.35)
    return c


def monogramme() -> Image.Image:
    c = Canvas(512, 512)
    essai = c.display(200, 700)
    b = essai.getbbox(TEXTE, anchor="la")
    f = c.display(int(200 * 430 / ((b[2] - b[0]) / c.s)), 700)
    b = f.getbbox(TEXTE, anchor="la")
    w, h = (b[2] - b[0]) / c.s, (b[3] - b[1]) / c.s
    c.text((256 - w / 2 - b[0] / c.s, 256 - h / 2 - b[1] / c.s), TEXTE, f, GREEN)
    return c.render()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    avatar(glitch=False).save(OUT / "avatar.png")
    avatar(glitch=True).save(OUT / "avatar-glitch.png")
    m = monogramme()
    m.save(OUT / "monogramme.png", optimize=True)
    m.save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    for f in sorted(OUT.iterdir()):
        print(f.relative_to(ROOT))
