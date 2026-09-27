"""Mise en ligne des fichiers pour Instagram, dans un bucket public Supabase Storage.

Instagram ne reçoit pas les fichiers : il les télécharge depuis une adresse
publique. On les dépose donc dans le bucket SUPABASE_BUCKET (public, lecture seule
pour tous) avant de créer le post. Les PNG sont convertis en JPEG.

Secrets : SUPABASE_URL (https://<projet>.supabase.co) et SUPABASE_SERVICE_KEY
(clé « service_role », qui seule peut écrire dans le bucket).
"""

import io
import os
from pathlib import Path

import requests
from PIL import Image


class ErreurMedias(Exception):
    pass


def _base():
    return os.environ["SUPABASE_URL"].rstrip("/"), os.environ.get("SUPABASE_BUCKET") or "contenus"


def en_ligne(chemin: Path, dossier: str) -> str:
    """Dépose le fichier et renvoie son adresse publique."""
    url, bucket = _base()
    if chemin.suffix.lower() in (".png", ".jpg", ".jpeg"):
        tampon = io.BytesIO()
        Image.open(chemin).convert("RGB").save(tampon, "JPEG", quality=92, optimize=True)
        donnees, nom, type_ = tampon.getvalue(), chemin.stem + ".jpg", "image/jpeg"
    elif chemin.suffix.lower() == ".mp4":
        donnees, nom, type_ = chemin.read_bytes(), chemin.name, "video/mp4"
    else:
        raise ErreurMedias(f"{chemin.name} : format non pris en charge par Instagram")
    cle = os.environ["SUPABASE_SERVICE_KEY"]
    r = requests.post(
        f"{url}/storage/v1/object/{bucket}/{dossier}/{nom}",
        data=donnees,
        headers={"Authorization": f"Bearer {cle}", "apikey": cle, "Content-Type": type_, "x-upsert": "true"},
        timeout=300,
    )
    if r.status_code >= 400:
        raise ErreurMedias(f"dépôt de {nom} : HTTP {r.status_code} {r.text[:300]}")
    return f"{url}/storage/v1/object/public/{bucket}/{dossier}/{nom}"
