"""Relève les statistiques des posts publiés (Instagram, Threads) dans Supabase (app.stats).

    python outils/stats.py            # relève et enregistre
    python outils/stats.py --essai    # affiche seulement

Lancé chaque lundi par le workflow « Statistiques ». LinkedIn ne donne pas les chiffres
d'un profil personnel par son API : Siméon les saisit dans l'app (stats manuelles).
Un post dont les chiffres ne sont pas (encore) disponibles est signalé, sans bloquer les autres.
"""

import argparse
import sys

import yaml

import instagram
import medias
import posts
import threads

# Ce que chaque réseau sait donner, et le nom de la colonne de app.stats où on le range.
MESURES = {
    "instagram": {"views": "vues", "reach": "portee", "likes": "likes", "comments": "commentaires",
                  "shares": "partages", "saved": "enregistrements"},
    "threads": {"views": "vues", "likes": "likes", "replies": "commentaires", "reposts": "reposts",
                "shares": "partages", "quotes": None},
}


def _valeur(entree: dict):
    if "total_value" in entree:
        return entree["total_value"].get("value")
    valeurs = entree.get("values") or []
    return valeurs[0].get("value") if valeurs else None


def lire(reseau: str, media_id: str) -> dict:
    module = instagram if reseau == "instagram" else threads
    noms = MESURES[reseau]
    try:
        d = module._appel("GET", f"{media_id}/insights", "statistiques", metric=",".join(noms))
    except Exception:
        # une mesure refusée pour ce type de média (ex. une vidéo) : on les demande une par une
        d = {"data": []}
        for nom in noms:
            try:
                d["data"] += module._appel("GET", f"{media_id}/insights", "statistiques", metric=nom).get("data", [])
            except Exception:
                pass
        if not d["data"]:
            raise
    sortie = {}
    for entree in d.get("data", []):
        colonne = noms.get(entree.get("name"))
        if colonne:
            sortie[colonne] = _valeur(entree)
    return sortie


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--essai", action="store_true")
    args = p.parse_args()
    lignes, echecs = ["## Statistiques", ""], 0
    for post in posts.tous():
        f = post.dossier / "publie.yml"
        if not f.exists():
            continue
        publie = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for reseau in ("instagram", "threads"):
            if reseau not in publie:
                continue
            try:
                mesures = lire(reseau, str(publie[reseau]["id"]))
            except Exception as e:
                echecs += 1
                lignes.append(f"- {post.nom} → {reseau} : pas de chiffres ({str(e)[:160]})")
                continue
            if reseau == "threads" and mesures.get("commentaires"):
                # les réponses de notre propre mini-fil (suite) ne sont pas des commentaires du public
                propres = len(post.donnees.get("threads", {}).get("suite", []))
                mesures["commentaires"] = max(0, mesures["commentaires"] - propres)
            lignes.append(f"- {post.nom} → {reseau} : " + ", ".join(f"{k} {v}" for k, v in mesures.items()))
            if not args.essai:
                medias.rpc("noter_stats", p_dossier=post.nom, p_reseau=reseau, p_mesures=mesures)
    print("\n".join(lignes))
    return 1 if echecs and len(lignes) == 2 + echecs else 0


if __name__ == "__main__":
    sys.exit(main())
