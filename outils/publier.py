"""Vérifie et publie les posts du calendrier.

    python outils/publier.py verifier            # contrôle tous les post.yml (lancé sur chaque pull request)
    python outils/publier.py publier             # publie ce qui est arrivé à son heure (lancé chaque heure)
    python outils/publier.py publier --essai     # dit ce qui partirait, sans rien publier
    python outils/publier.py jetons              # vérifie jetons et Supabase, prolonge les jetons Instagram et Threads

Chaque commande écrit rapport.md, repris par le workflow quand il ouvre une issue.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import instagram  # noqa: E402
import linkedin  # noqa: E402
import medias  # noqa: E402
import posts  # noqa: E402
import threads  # noqa: E402

ROOT = posts.ROOT
RAPPORT = ROOT / "rapport.md"


def ecrire_rapport(lignes: list[str]):
    RAPPORT.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))


def cmd_verifier(_args) -> int:
    lignes, total = ["## Vérification du calendrier", ""], 0
    for post in posts.tous():
        erreurs = posts.verifier(post)
        total += len(erreurs)
        etat = "ok" if not erreurs else f"{len(erreurs)} problème(s)"
        lignes.append(f"- **{post.nom}** ({post.date:%a %d/%m %H:%M}) : {etat}")
        lignes += [f"  - {e}" for e in erreurs]
    ecrire_rapport(lignes)
    return 1 if total else 0


def de_nuit(moment: datetime) -> bool:
    """Pas de publication entre 22 h et 7 h (heure du Bénin) : personne ne la verrait.
    Un post en retard attend alors la première vérification du matin."""
    return moment.hour >= 22 or moment.hour < 7


def cmd_publier(args) -> int:
    maintenant = datetime.now(posts.FUSEAU)
    lignes, echecs = [f"## Publication du {maintenant:%d/%m/%Y %H:%M} (heure du Bénin)", ""], 0
    for post in posts.tous():
        reseaux = [r for r in posts.RESEAUX if post.a_publier(r)]
        if not reseaux or post.date > maintenant:
            continue
        if de_nuit(maintenant):
            lignes.append(f"- **{post.nom}** : attend le matin (pas de publication entre 22 h et 7 h)")
            continue
        erreurs = posts.verifier(post, maintenant)
        if erreurs:
            echecs += 1
            lignes.append(f"- **{post.nom}** : pas publié, à corriger")
            lignes += [f"  - {e}" for e in erreurs]
            continue
        for reseau in reseaux:
            if args.essai:
                lignes.append(f"- **{post.nom}** → {reseau} : partirait maintenant (essai)")
                continue
            try:
                if reseau == "linkedin":
                    infos = linkedin.publier(post)
                else:
                    urls = [medias.en_ligne(post.fichier(m), post.nom) for m in post.donnees[reseau].get("medias", [])]
                    if reseau == "instagram":
                        m = post.donnees[reseau].get("miniature")
                        infos = instagram.publier(post, urls, medias.en_ligne(post.fichier(m), post.nom) if m else None)
                    else:
                        infos = threads.publier(post, urls)
                infos["date"] = datetime.now(posts.FUSEAU).strftime("%Y-%m-%d %H:%M")
                post.noter(reseau, infos)
                try:  # l'app voit le post parti, avec son lien, sans attendre sa mise à jour
                    medias.rpc("noter_publication", p_dossier=post.nom, p_reseau=reseau, p_url=infos.get("url"))
                except Exception:
                    pass
                lignes.append(f"- **{post.nom}** → {reseau} : publié, {infos['url']}")
            except Exception as e:  # un réseau en échec ne bloque pas les autres
                echecs += 1
                lignes.append(f"- **{post.nom}** → {reseau} : ÉCHEC, {e}")
    if len(lignes) == 2:
        lignes.append("Rien à publier.")
    ecrire_rapport(lignes)
    return 1 if echecs else 0


def cmd_jetons(_args) -> int:
    lignes, echecs = ["## Jetons d'accès", ""], 0
    # Un réseau pas encore branché (secret absent) n'est pas une erreur.
    if not os.environ.get("LINKEDIN_TOKEN"):
        lignes.append("- LinkedIn : non configuré (secret LINKEDIN_TOKEN absent)")
    else:
        try:
            lignes.append(f"- LinkedIn : {linkedin.etat_jeton()}")
        except Exception as e:
            echecs += 1
            lignes.append(f"- LinkedIn : À RENOUVELER, {e}")
    if not os.environ.get("SUPABASE_URL"):
        lignes.append("- Supabase : non configuré (secret SUPABASE_URL absent)")
    else:
        try:
            lignes.append(f"- Supabase : {medias.verifier()}")
        except Exception as e:
            echecs += 1
            lignes.append(f"- Supabase : PROBLÈME, {e}")
    # Instagram et Threads : jetons Meta de 60 jours, prolongés ici chaque semaine.
    for nom_reseau, module, secret, fichier in [
        ("Instagram", instagram, "INSTAGRAM_TOKEN", ".jeton_instagram"),
        ("Threads", threads, "THREADS_TOKEN", ".jeton_threads"),
    ]:
        if not os.environ.get(secret):
            lignes.append(f"- {nom_reseau} : non configuré (secret {secret} absent)")
            continue
        try:
            nom = module.compte().get("username", "?")
        except Exception as e:
            echecs += 1
            lignes.append(f"- {nom_reseau} : À RENOUVELER, {e}")
            continue
        try:
            jeton, jours = module.renouveler_jeton()
            # Le workflow enregistre ce fichier comme nouveau secret, puis le supprime.
            (ROOT / fichier).write_text(jeton, encoding="utf-8")
            lignes.append(f"- {nom_reseau} (@{nom}) : prolongé, valide {jours:.0f} jours")
        except Exception as e:
            # Meta refuse de prolonger un jeton de moins de 24 h : il reste valide, on réessaiera lundi prochain.
            lignes.append(f"- {nom_reseau} (@{nom}) : valide, pas prolongé cette fois ({e})")
    ecrire_rapport(lignes)
    return 1 if echecs else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sous = parser.add_subparsers(dest="commande", required=True)
    sous.add_parser("verifier")
    p = sous.add_parser("publier")
    p.add_argument("--essai", action="store_true", default=os.environ.get("ESSAI") == "1")
    sous.add_parser("jetons")
    args = parser.parse_args()
    sys.exit({"verifier": cmd_verifier, "publier": cmd_publier, "jetons": cmd_jetons}[args.commande](args))
