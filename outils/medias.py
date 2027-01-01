"""Mise en ligne des fichiers pour Instagram, dans un bucket public Supabase Storage.

Instagram ne reçoit pas les fichiers : il les télécharge depuis une adresse
publique. On les dépose donc dans le bucket SUPABASE_BUCKET (public, lecture seule
pour tous) avant de créer le post. Les PNG sont convertis en JPEG.

Secrets : SUPABASE_URL (https://<projet>.supabase.co) et SUPABASE_SERVICE_KEY
(clé secrète `sb_secret_…`, ou ancienne clé `service_role` : seules à pouvoir écrire).
"""

import io
import os
import time
import urllib.parse
from pathlib import Path

import requests
from PIL import Image


class ErreurMedias(Exception):
    pass


def _base():
    # Seul https://<projet>.supabase.co compte : on retire un éventuel chemin collé avec (/rest/v1/…).
    u = urllib.parse.urlsplit(os.environ["SUPABASE_URL"].strip())
    return f"{u.scheme}://{u.netloc}", os.environ.get("SUPABASE_BUCKET") or "contenus"


def _entetes() -> dict:
    cle = os.environ["SUPABASE_SERVICE_KEY"]
    # Les nouvelles clés (sb_secret_…) ne sont pas des JWT : elles passent seulement par apikey.
    if cle.startswith("sb_"):
        return {"apikey": cle}
    return {"apikey": cle, "Authorization": f"Bearer {cle}"}


def verifier() -> str:
    """Vérifie que le bucket existe et qu'il est public. Garde aussi le projet gratuit éveillé."""
    url, bucket = _base()
    r = requests.get(f"{url}/storage/v1/bucket/{bucket}", headers=_entetes(), timeout=30)
    if r.status_code >= 400:
        raise ErreurMedias(f"bucket « {bucket} » : HTTP {r.status_code} {r.text[:300]}")
    if not r.json().get("public"):
        raise ErreurMedias(f"le bucket « {bucket} » n'est pas public : Instagram ne pourra pas lire les images")
    return f"bucket « {bucket} » public"


def en_ligne(chemin: Path, dossier: str) -> str:
    """Dépose le fichier et renvoie son adresse publique."""
    url, bucket = _base()
    if chemin.suffix.lower() in (".png", ".jpg", ".jpeg"):
        tampon = io.BytesIO()
        Image.open(chemin).convert("RGB").save(tampon, "JPEG", quality=95, subsampling=0, optimize=True)  # 4:4:4 : texte coloré net
        donnees, nom, type_ = tampon.getvalue(), chemin.stem + ".jpg", "image/jpeg"
    elif chemin.suffix.lower() == ".mp4":
        donnees, nom, type_ = chemin.read_bytes(), chemin.name, "video/mp4"
    else:
        raise ErreurMedias(f"{chemin.name} : format non pris en charge par Instagram")
    r = requests.post(
        f"{url}/storage/v1/object/{bucket}/{dossier}/{nom}",
        data=donnees,
        headers={**_entetes(), "Content-Type": type_, "x-upsert": "true"},
        timeout=300,
    )
    if r.status_code >= 400:
        raise ErreurMedias(f"dépôt de {nom} : HTTP {r.status_code} {r.text[:300]}")
    return f"{url}/storage/v1/object/public/{bucket}/{dossier}/{nom}"


def rpc(fonction: str, **params):
    """Appelle une fonction SQL publique de Supabase avec la clé service (app, boîte, publications)."""
    url, _ = _base()
    r = requests.post(f"{url}/rest/v1/rpc/{fonction}", headers={**_entetes(), "Content-Type": "application/json"},
                      json=params, timeout=30)
    r.raise_for_status()
    return r.json() if r.content else None


def rpc_insister(fonction: str, essais=3, **params):
    """rpc, en réessayant quand Supabase ne répond pas ou répond 5xx (pas sur un refus : il serait le même)."""
    for essai in range(essais):
        try:
            return rpc(fonction, **params)
        except requests.RequestException as e:
            if essai == essais - 1 or (e.response is not None and e.response.status_code < 500):
                raise
            time.sleep(3 * (essai + 1))


def fonction_absente(e: Exception) -> bool:
    """La fonction SQL n'est pas (encore) installée dans Supabase."""
    return isinstance(e, requests.HTTPError) and e.response is not None and e.response.status_code == 404
