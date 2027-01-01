"""Publication sur Threads (API Threads de Meta).

Jeton : THREADS_TOKEN, jeton longue durée avec threads_basic et
threads_content_publish. Il dure 60 jours et se prolonge :
outils/publier.py jetons le renouvelle chaque semaine.

Un post Threads : un texte (500 caractères au plus), éventuellement des images
ou une vidéo (carrousel au-delà d'un fichier), et une `suite` facultative de
réponses publiées en chaîne sous le premier post : un mini-fil.
Comme pour Instagram, Threads télécharge les fichiers depuis une adresse publique.
"""

import os
import time

import requests

VERSION = os.environ.get("THREADS_VERSION") or "v1.0"
API = f"https://graph.threads.net/{VERSION}"


class ErreurThreads(Exception):
    pass


def _appel(methode, chemin, quoi, **params):
    params["access_token"] = os.environ["THREADS_TOKEN"]
    r = requests.request(methode, f"{API}/{chemin}", params=params if methode == "GET" else None,
                         data=params if methode == "POST" else None, timeout=60)
    if r.status_code >= 400:
        raise ErreurThreads(f"{quoi} : HTTP {r.status_code} {r.text[:400]}")
    return r.json()


def compte() -> dict:
    return _appel("GET", "me", "lecture du compte (jeton expiré ?)", fields="id,username")


def _attendre(conteneur: str, delai=600):
    """Threads traite les médias avant qu'on puisse publier."""
    fin = time.time() + delai
    while time.time() < fin:
        d = _appel("GET", conteneur, "état du média", fields="status,error_message")
        etat = d.get("status")
        if etat in ("FINISHED", "PUBLISHED"):
            return
        if etat in ("ERROR", "EXPIRED"):
            raise ErreurThreads(f"conteneur {conteneur} : {etat} {d.get('error_message', '')}")
        time.sleep(5)
    raise ErreurThreads(f"conteneur {conteneur} : toujours en traitement après {delai} s")


def _media(uid, url, **params):
    if url.lower().endswith(".mp4"):
        params.update(media_type="VIDEO", video_url=url)
    else:
        params.update(media_type="IMAGE", image_url=url)
    return _appel("POST", f"{uid}/threads", "création du média", **params)["id"]


def _deja_parti(conteneur: str) -> bool:
    try:
        return _appel("GET", conteneur, "état du média", fields="status").get("status") == "PUBLISHED"
    except (ErreurThreads, requests.RequestException):
        return False


def _publier(uid, conteneur, essais=4) -> str:
    """Renvoie l'id du post ; vide s'il est parti sans que Threads ait donné son id."""
    _attendre(conteneur)
    # Juste après « FINISHED », Threads répond parfois « Media Not Found » (sous-code 4279009)
    # le temps que le média soit vraiment prêt (échec du 7 octobre 2026) : on réessaie.
    for essai in range(essais):
        try:
            return _appel("POST", f"{uid}/threads_publish", "publication", creation_id=conteneur)["id"]
        except (ErreurThreads, requests.RequestException) as e:
            if _deja_parti(conteneur):  # parti malgré l'erreur : le relancer le publierait deux fois
                return ""
            if "4279009" not in str(e) or essai == essais - 1:
                raise
            time.sleep(15 * (essai + 1))


def publier(post, urls: list[str]) -> dict:
    """`urls` : adresses publiques des fichiers, dans l'ordre de threads.medias (liste vide si texte seul)."""
    th = post.donnees["threads"]
    uid = compte()["id"]
    texte = th["texte"].strip()

    if not urls:
        conteneur = _appel("POST", f"{uid}/threads", "création du post", media_type="TEXT", text=texte)["id"]
    elif len(urls) == 1:
        conteneur = _media(uid, urls[0], text=texte)
    else:
        enfants = [_media(uid, u, is_carousel_item="true") for u in urls]
        for e in enfants:
            _attendre(e)
        conteneur = _appel("POST", f"{uid}/threads", "création du carrousel", media_type="CAROUSEL",
                           children=",".join(enfants), text=texte)["id"]
    premier = _publier(uid, conteneur)

    # Le mini-fil : chaque réponse s'accroche à la précédente.
    # Le premier post est parti : une erreur à partir d'ici se signale, sans le republier.
    infos, precedent, suite = {"id": premier, "url": ""}, premier, th.get("suite", [])
    for i, reponse in enumerate(suite, 1):
        try:
            if not precedent:
                raise ErreurThreads("Threads n'a pas donné l'id du post précédent")
            c = _appel("POST", f"{uid}/threads", "création d'une réponse", media_type="TEXT",
                       text=reponse.strip(), reply_to_id=precedent)["id"]
            precedent = _publier(uid, c)
        except (ErreurThreads, requests.RequestException) as e:
            infos["probleme"] = f"post parti, mais pas la réponse {i} sur {len(suite)} du fil (à ajouter à la main) : {e}"
            break
    try:
        infos["url"] = _appel("GET", premier, "lien du post", fields="permalink").get("permalink", "") if premier else ""
    except (ErreurThreads, requests.RequestException):
        pass
    return infos


def renouveler_jeton() -> tuple[str, float]:
    """Prolonge le jeton de 60 jours. Renvoie (nouveau jeton, jours de validité)."""
    r = requests.get("https://graph.threads.net/refresh_access_token",
                     params={"grant_type": "th_refresh_token", "access_token": os.environ["THREADS_TOKEN"]}, timeout=30)
    if r.status_code >= 400:
        raise ErreurThreads(f"renouvellement du jeton : HTTP {r.status_code} {r.text[:300]}")
    d = r.json()
    return d["access_token"], d.get("expires_in", 0) / 86400
