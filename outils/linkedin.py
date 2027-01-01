"""Publication sur le profil LinkedIn (API Posts, versionnée).

Jeton : LINKEDIN_TOKEN, avec les droits openid, profile et w_member_social
(produits « Sign In with LinkedIn using OpenID Connect » et « Share on LinkedIn »).
Il dure 60 jours : outils/publier.py jetons prévient avant l'échéance.
"""

import os
import re
import time
import urllib.parse
from pathlib import Path

import requests

API = "https://api.linkedin.com"
VERSION = os.environ.get("LINKEDIN_VERSION") or "202608"  # une version mensuelle vit environ un an

# Caractères réservés du « little text format » des posts : à échapper, sinon le texte est tronqué.
RESERVES = re.compile(r"([\\|{}@\[\]()<>#*_~])")
HASHTAG = re.compile(r"#(\w+)")


class ErreurLinkedIn(Exception):
    pass


def _entetes(json=True):
    h = {
        "Authorization": f"Bearer {os.environ['LINKEDIN_TOKEN']}",
        "LinkedIn-Version": VERSION,
        "X-Restli-Protocol-Version": "2.0.0",
    }
    if json:
        h["Content-Type"] = "application/json"
    return h


def _verifier(r: requests.Response, quoi: str):
    if r.status_code >= 400:
        raise ErreurLinkedIn(f"{quoi} : HTTP {r.status_code} {r.text[:400]}")
    return r


def texte_linkedin(texte: str) -> str:
    """Échappe les caractères réservés et transforme les #mots en vrais hashtags."""
    morceaux, fin = [], 0
    for m in HASHTAG.finditer(texte):
        morceaux.append(RESERVES.sub(r"\\\1", texte[fin:m.start()]))
        morceaux.append("{hashtag|\\#|" + m.group(1) + "}")
        fin = m.end()
    morceaux.append(RESERVES.sub(r"\\\1", texte[fin:]))
    return "".join(morceaux)


def auteur() -> str:
    r = requests.get(f"{API}/v2/userinfo", headers={"Authorization": f"Bearer {os.environ['LINKEDIN_TOKEN']}"}, timeout=30)
    _verifier(r, "lecture du profil (jeton expiré ?)")
    return f"urn:li:person:{r.json()['sub']}"


def _attendre(ressource: str, urn: str, delai=300):
    """Documents et vidéos sont traités par LinkedIn avant de pouvoir être publiés."""
    fin = time.time() + delai
    while time.time() < fin:
        r = _verifier(requests.get(f"{API}/rest/{ressource}/{urllib.parse.quote(urn)}", headers=_entetes(False), timeout=30), f"état de {urn}")
        etat = r.json().get("status")
        if etat == "AVAILABLE":
            return
        if etat in ("PROCESSING_FAILED", "FAILED"):
            raise ErreurLinkedIn(f"{urn} : traitement refusé par LinkedIn")
        time.sleep(5)
    raise ErreurLinkedIn(f"{urn} : toujours en traitement après {delai} s")


def envoyer_image(chemin: Path, proprietaire: str) -> str:
    r = _verifier(requests.post(f"{API}/rest/images?action=initializeUpload", headers=_entetes(),
                                json={"initializeUploadRequest": {"owner": proprietaire}}, timeout=30), "préparation image")
    v = r.json()["value"]
    _verifier(requests.put(v["uploadUrl"], data=chemin.read_bytes(), headers={"Authorization": _entetes()["Authorization"]}, timeout=120), f"envoi {chemin.name}")
    return v["image"]


def envoyer_document(chemin: Path, proprietaire: str) -> str:
    r = _verifier(requests.post(f"{API}/rest/documents?action=initializeUpload", headers=_entetes(),
                                json={"initializeUploadRequest": {"owner": proprietaire}}, timeout=30), "préparation document")
    v = r.json()["value"]
    _verifier(requests.put(v["uploadUrl"], data=chemin.read_bytes(), headers={"Authorization": _entetes()["Authorization"]}, timeout=300), f"envoi {chemin.name}")
    _attendre("documents", v["document"])
    return v["document"]


def envoyer_video(chemin: Path, proprietaire: str) -> str:
    donnees = chemin.read_bytes()
    r = _verifier(requests.post(f"{API}/rest/videos?action=initializeUpload", headers=_entetes(), json={"initializeUploadRequest": {
        "owner": proprietaire, "fileSizeBytes": len(donnees), "uploadCaptions": False, "uploadThumbnail": False}}, timeout=30), "préparation vidéo")
    v = r.json()["value"]
    etags = []
    for part in v["uploadInstructions"]:
        morceau = donnees[part["firstByte"]:part["lastByte"] + 1]
        rp = _verifier(requests.put(part["uploadUrl"], data=morceau, headers={"Content-Type": "application/octet-stream"}, timeout=300), "envoi vidéo")
        etags.append(rp.headers.get("etag") or rp.headers.get("ETag"))
    _verifier(requests.post(f"{API}/rest/videos?action=finalizeUpload", headers=_entetes(), json={"finalizeUploadRequest": {
        "video": v["video"], "uploadToken": v.get("uploadToken", ""), "uploadedPartIds": etags}}, timeout=60), "finalisation vidéo")
    _attendre("videos", v["video"])
    return v["video"]


def publier(post) -> dict:
    li = post.donnees["linkedin"]
    moi = auteur()
    medias = [post.fichier(m) for m in li.get("medias", [])]
    contenu = None
    if medias:
        suffixe = medias[0].suffix.lower()
        if suffixe == ".pdf":
            contenu = {"media": {"title": li["titre_document"], "id": envoyer_document(medias[0], moi)}}
        elif suffixe == ".mp4":
            contenu = {"media": {"title": li.get("titre_video", post.donnees.get("titre", "")), "id": envoyer_video(medias[0], moi)}}
        else:
            ids = [envoyer_image(m, moi) for m in medias]
            alts = li.get("textes_alternatifs", [])
            images = [{"id": i, "altText": alts[k] if k < len(alts) else ""} for k, i in enumerate(ids)]
            contenu = {"media": images[0]} if len(images) == 1 else {"multiImage": {"images": images}}

    corps = {
        "author": moi,
        "commentary": texte_linkedin(li["texte"].strip()),
        "visibility": "PUBLIC",
        "distribution": {"feedDistribution": "MAIN_FEED", "targetEntities": [], "thirdPartyDistributionChannels": []},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    if contenu:
        corps["content"] = contenu
    try:
        r = _verifier(requests.post(f"{API}/rest/posts", headers=_entetes(), json=corps, timeout=60), "publication du post")
    except requests.ReadTimeout:
        # Demande reçue, réponse jamais arrivée : LinkedIn ne permet pas de savoir si le post est parti.
        return {"id": "", "url": "", "probleme": "LinkedIn n'a pas répondu : vérifier sur le profil si le post est parti. "
                "Il n'est pas relancé, pour ne pas partir deux fois"}
    urn = r.headers.get("x-restli-id", "")
    return {"id": urn, "url": f"https://www.linkedin.com/feed/update/{urn}/"}


def etat_jeton() -> str:
    """Vérifie le jeton ; avec LINKEDIN_CLIENT_ID et LINKEDIN_CLIENT_SECRET, donne aussi son échéance."""
    auteur()
    cid, secret = os.environ.get("LINKEDIN_CLIENT_ID"), os.environ.get("LINKEDIN_CLIENT_SECRET")
    if not (cid and secret):
        return "valide (échéance inconnue : ajouter LINKEDIN_CLIENT_ID et LINKEDIN_CLIENT_SECRET pour la connaître)"
    r = _verifier(requests.post("https://www.linkedin.com/oauth/v2/introspectToken",
                                data={"client_id": cid, "client_secret": secret, "token": os.environ["LINKEDIN_TOKEN"]}, timeout=30), "échéance du jeton")
    jours = (r.json().get("expires_at", 0) - time.time()) / 86400
    if jours < 10:
        raise ErreurLinkedIn(f"le jeton expire dans {jours:.0f} jour(s) : le renouveler (docs/installation.md)")
    return f"valide encore {jours:.0f} jours"
