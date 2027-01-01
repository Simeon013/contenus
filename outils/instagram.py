"""Publication sur Instagram (API Instagram avec connexion Instagram, compte professionnel).

Jeton : INSTAGRAM_TOKEN, jeton longue durée avec instagram_business_basic et
instagram_business_content_publish. Il dure 60 jours et se prolonge :
outils/publier.py jetons le renouvelle chaque semaine.

Instagram va chercher les fichiers lui-même : ils doivent être en ligne à une
adresse publique (voir medias.py). Les images partent en JPEG, seul format accepté.
"""

import os
import time

import requests

VERSION = os.environ.get("INSTAGRAM_VERSION") or "v23.0"
API = f"https://graph.instagram.com/{VERSION}"


class ErreurInstagram(Exception):
    pass


def _appel(methode, chemin, quoi, **params):
    params["access_token"] = os.environ["INSTAGRAM_TOKEN"]
    r = requests.request(methode, f"{API}/{chemin}", params=params if methode == "GET" else None,
                         data=params if methode == "POST" else None, timeout=60)
    if r.status_code >= 400:
        raise ErreurInstagram(f"{quoi} : HTTP {r.status_code} {r.text[:400]}")
    return r.json()


def compte() -> dict:
    return _appel("GET", "me", "lecture du compte (jeton expiré ?)", fields="user_id,username")


def _attendre(conteneur: str, delai=600):
    """Les vidéos sont traitées par Instagram avant de pouvoir être publiées."""
    fin = time.time() + delai
    while time.time() < fin:
        etat = _appel("GET", conteneur, "état du média", fields="status_code").get("status_code")
        if etat in ("FINISHED", "PUBLISHED"):
            return
        if etat in ("ERROR", "EXPIRED"):
            raise ErreurInstagram(f"conteneur {conteneur} : {etat}")
        time.sleep(10)
    raise ErreurInstagram(f"conteneur {conteneur} : toujours en traitement après {delai} s")


def _deja_parti(conteneur: str) -> bool:
    try:
        return _appel("GET", conteneur, "état du média", fields="status_code").get("status_code") == "PUBLISHED"
    except (ErreurInstagram, requests.RequestException):
        return False


def _media(uid, url, **params):
    if url.lower().endswith(".mp4"):
        params.setdefault("media_type", "VIDEO")
        params["video_url"] = url
    else:
        params["image_url"] = url
    return _appel("POST", f"{uid}/media", "création du média", **params)["id"]


def publier(post, urls: list[str], miniature: str | None = None) -> dict:
    """`urls` : adresses publiques des fichiers, dans l'ordre de instagram.medias ; `miniature` : celle de la couverture du reel."""
    ig = post.donnees["instagram"]
    uid = compte()["user_id"]
    legende = ig.get("legende", "").strip()
    sorte = ig["type"]

    if sorte == "carrousel":
        enfants = [_media(uid, u, is_carousel_item="true") for u in urls]
        for e in enfants:
            _attendre(e)
        conteneur = _appel("POST", f"{uid}/media", "création du carrousel", media_type="CAROUSEL",
                           children=",".join(enfants), caption=legende)["id"]
    elif sorte == "reel":
        params = {"media_type": "REELS", "caption": legende, "share_to_feed": "true"}
        conteneur = None
        if miniature:
            try:
                conteneur = _media(uid, urls[0], cover_url=miniature, **params)
                _attendre(conteneur)
            except ErreurInstagram:  # la miniature est refusée : la vidéo part quand même, sans elle
                conteneur = None
        conteneur = conteneur or _media(uid, urls[0], **params)
    elif sorte == "story":
        conteneur = _media(uid, urls[0], media_type="STORIES")
    else:
        conteneur = _media(uid, urls[0], caption=legende)

    _attendre(conteneur)
    try:
        media_id = _appel("POST", f"{uid}/media_publish", "publication", creation_id=conteneur)["id"]
    except (ErreurInstagram, requests.RequestException):
        # Pas de réponse, ou une erreur : le post est peut-être parti quand même. Le relancer le publierait deux fois.
        if not _deja_parti(conteneur):
            raise
        return {"id": "", "url": "", "probleme": "parti, mais Instagram n'a pas donné son lien"}
    try:
        lien = _appel("GET", media_id, "lien du post", fields="permalink").get("permalink", "")
    except (ErreurInstagram, requests.RequestException):  # le post est parti : sans lien, mais pas en échec
        lien = ""
    return {"id": media_id, "url": lien}


def renouveler_jeton() -> tuple[str, float]:
    """Prolonge le jeton de 60 jours. Renvoie (nouveau jeton, jours de validité)."""
    r = requests.get("https://graph.instagram.com/refresh_access_token",
                     params={"grant_type": "ig_refresh_token", "access_token": os.environ["INSTAGRAM_TOKEN"]}, timeout=30)
    if r.status_code >= 400:
        raise ErreurInstagram(f"renouvellement du jeton : HTTP {r.status_code} {r.text[:300]}")
    d = r.json()
    return d["access_token"], d.get("expires_in", 0) / 86400
