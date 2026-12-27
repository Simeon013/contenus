"""Une empreinte invisible dans une image, pour de vrai : la poser, la montrer, la retrouver après des dégâts.

C'est notre marque de démonstration, pas SynthID (sa recette n'est pas publique). Principe classique de l'étalement : un motif
fixé par une clé, de fréquences moyennes, ajouté très faiblement ; on le retrouve en comparant l'image à ce motif, à tous les décalages.

    python modeles/marque_cachee.py        # les mesures affichées dans la vidéo du 29 janvier 2027
"""

import io
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

DOSSIER = Path(__file__).resolve().parent / "photos" / "ia-lion"
N, CLE = 640, 2027


def _bande(x, bas=0.05, haut=0.19):
    """Garde seulement les fréquences moyennes : ni les aplats (visibles), ni le plus fin (effacé par la compression)."""
    F = np.fft.fft2(x)
    fy, fx = np.meshgrid(np.fft.fftfreq(x.shape[0]), np.fft.fftfreq(x.shape[1]), indexing="ij")
    r = np.hypot(fx, fy)
    return np.real(np.fft.ifft2(F * ((r > bas) & (r < haut))))


@lru_cache(maxsize=2)
def motif(cle=CLE):
    m = _bande(np.random.default_rng(cle).normal(size=(N, N)))
    return m / m.std()


def gris(im):
    return np.asarray(im.convert("L"), float)


def poser(im, force=2.2):
    """Ajoute la marque ; un peu plus forte là où l'image est riche (poils, sable), presque nulle dans le ciel."""
    a = np.asarray(im.convert("RGB"), float)
    g = gris(im)
    d = np.abs(g - np.asarray(im.convert("L").resize((80, 80), Image.BOX).resize((N, N), Image.BICUBIC), float))
    d = np.asarray(Image.fromarray(np.clip(d, 0, 255).astype("uint8")).resize((40, 40), Image.BOX).resize((N, N), Image.BICUBIC), float)
    poids = 0.55 + np.clip(d / 14, 0, 1) * 0.9
    return Image.fromarray(np.clip(np.round(a + (motif() * poids * force)[..., None]), 0, 255).astype("uint8"))


def chercher(im, echelles=(1.0,)):
    """La force de la marque : le pic de ressemblance, compté en écarts-types au-dessus du hasard (au-delà de 7 : trouvée)."""
    mieux = 0.0
    for e in echelles:
        t = im if e == 1 else im.resize((round(im.width * e), round(im.height * e)), Image.BICUBIC)
        g = gris(t)[:N, :N]
        z = np.zeros((N, N))
        z[:g.shape[0], :g.shape[1]] = _bande(g - g.mean())
        z = np.clip(z, -3 * z.std(), 3 * z.std())
        c = np.real(np.fft.ifft2(np.fft.fft2(motif()) * np.conj(np.fft.fft2(z))))
        mieux = max(mieux, float((c.max() - c.mean()) / c.std()))
    return mieux


def jpeg(im, q):
    b = io.BytesIO()
    im.convert("RGB").save(b, "JPEG", quality=q)
    return Image.open(io.BytesIO(b.getvalue())).convert("RGB")


def degats(im):
    """Ce qu'on fait subir à l'image : (nom, image obtenue, échelles à essayer pour la chercher)."""
    recadree = im.crop((110, 60, 560, 510))
    capture = jpeg(im.resize((560, 560), Image.LANCZOS), 80)
    return {"intacte": (im, (1.0,)), "recadrée": (recadree, (1.0,)), "compressée": (jpeg(im, 40), (1.0,)),
            "capture": (capture, (1.0, 640 / 560)), "abîmée": (jpeg(im.resize((110, 110), Image.LANCZOS), 25), (640 / 110,))}


if __name__ == "__main__":
    sans = Image.open(DOSSIER / "lion-30.jpg").convert("RGB")
    avec = poser(sans)
    diff = np.abs(np.asarray(avec, float) - np.asarray(sans, float))
    print(f"changement moyen {diff.mean():.2f} sur 255, maximum {diff.max():.0f}")
    print("sans marque", round(chercher(sans), 1), "autre image", round(chercher(Image.open(DOSSIER / "elephant.jpg")), 1))
    for nom, (im, e) in degats(avec).items():
        print(nom, round(chercher(im, e), 1), "| sans marque, mêmes dégâts :", round(chercher(*degats(sans)[nom]), 1))
