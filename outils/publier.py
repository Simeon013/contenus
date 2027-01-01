"""Vérifie et publie les posts du calendrier.

    python outils/publier.py verifier            # contrôle tous les post.yml (lancé sur chaque pull request)
    python outils/publier.py publier             # publie ce qui est arrivé à son heure (lancé par Supabase quand un post est dû)
    python outils/publier.py publier --essai     # dit ce qui partirait, sans rien publier
    python outils/publier.py echeances           # donne à Supabase l'heure des posts validés encore à publier
    python outils/publier.py jetons              # vérifie jetons et Supabase, prolonge les jetons Instagram et Threads

Chaque commande écrit rapport.md, repris par le workflow quand il ouvre une issue.
"""

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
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


def version_du_depot() -> int:
    """Date du dernier commit : Supabase ignore une liste plus ancienne que celle qu'il a."""
    r = subprocess.run(["git", "log", "-1", "--format=%ct"], cwd=ROOT, capture_output=True, text=True)
    return int(r.stdout.strip() or time.time())


def cmd_echeances(_args) -> int:
    """Transmet l'heure de chaque post de main encore à publier (table app.echeances) : Supabase
    lance « Publier » à cette heure-là. La liste est complète à chaque fois, donc un post modifié,
    déplacé, annulé ou publié est à jour sans rien suivre ici."""
    liste = [{"dossier": p.nom, "quand": p.date.isoformat()} for p in posts.tous()
             if any(p.a_publier(r) for r in posts.RESEAUX)]
    try:
        prise = medias.rpc_insister("synchroniser_echeances", p_liste=liste, p_version=version_du_depot())
    except Exception as e:
        if medias.fonction_absente(e):
            print("::warning::Échéances non transmises : outils/supabase/1_echeances.sql n'est pas installé dans Supabase")
            return 0
        texte = f"- Échéances non transmises à Supabase ({e}) : le passage de secours du jour les transmettra."
        print(texte)
        with open(RAPPORT, "a", encoding="utf-8") as f:
            f.write(texte + "\n")
        return 1
    print(f"{len(liste)} post(s) programmé(s)" + ("" if prise else " : liste ignorée, Supabase en a une plus récente"))
    for e in sorted(liste, key=lambda e: e["quand"]):
        print(f"- {e['quand'][:16].replace('T', ' ')}  {e['dossier']}")
    return 0


def envois_connus() -> dict:
    """Ce que Supabase sait déjà parti, {dossier: {réseau: infos}}. C'est la deuxième trace, après
    publie.yml, qui n'arrive dans main que si le push du workflow réussit."""
    try:
        return medias.rpc_insister("envois_connus") or {}
    except Exception as e:
        if medias.fonction_absente(e):  # SQL pas encore installé : comme avant, sur la foi de publie.yml
            return {}
        raise


def noter_envoi(post, reseau: str, infos: dict):
    """Note l'envoi dans Supabase : l'app voit le post parti, et il ne repartira pas si publie.yml se perd."""
    try:
        medias.rpc_insister("noter_envoi", p_dossier=post.nom, p_reseau=reseau, p_infos=infos)
    except Exception as e:
        if not medias.fonction_absente(e):
            raise
        medias.rpc("noter_publication", p_dossier=post.nom, p_reseau=reseau, p_url=infos.get("url"))


def cmd_publier(args) -> int:
    maintenant = datetime.now(posts.FUSEAU)
    lignes, echecs = [f"## Publication du {maintenant:%d/%m/%Y %H:%M} (heure du Bénin)", ""], 0
    tous = posts.tous()
    connus = {}
    if any(p.date <= maintenant and p.a_publier(r) for p in tous for r in posts.RESEAUX):
        try:
            connus = envois_connus()
        except Exception as e:
            ecrire_rapport(lignes + [f"Supabase injoignable ({e}) : rien n'est publié, pour ne rien publier deux fois. "
                                     "Le prochain passage réessaiera."])
            return 1
    for post in tous:
        for reseau, infos in connus.get(post.nom, {}).items():
            if post.a_publier(reseau):  # parti, mais absent de publie.yml : on rétablit la trace
                post.publie[reseau] = infos
                if not args.essai:
                    post.noter(reseau, infos)
                lignes.append(f"- **{post.nom}** → {reseau} : déjà parti d'après Supabase, pas republié")
        reseaux = [r for r in posts.RESEAUX if post.a_publier(r)]
        if not reseaux or post.date > maintenant:
            continue
        # Le passage de secours ne devrait rien trouver : Supabase a déjà lancé ce qui était dû.
        if os.environ.get("SECOURS") == "1" and post.date < maintenant - timedelta(minutes=30):
            echecs += 1
            lignes.append(f"- **{post.nom}** : EN RETARD, prévu le {post.date:%d/%m à %H:%M}. Supabase ne l'a pas lancé, ou ses "
                          "lancements ont échoué (jeton GitHub expiré ? docs/installation.md, « Si un post part en retard »)")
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
                lignes.append(f"- **{post.nom}** → {reseau} : publié, {infos['url']}")
                if infos.get("probleme"):
                    echecs += 1
                    lignes.append(f"  - À VÉRIFIER : {infos['probleme']}")
                try:
                    noter_envoi(post, reseau, infos)
                except Exception as e:  # publie.yml garde la trace
                    lignes.append(f"  - pas noté dans Supabase ({e})")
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
    sous.add_parser("echeances")
    sous.add_parser("jetons")
    args = parser.parse_args()
    sys.exit({"verifier": cmd_verifier, "publier": cmd_publier, "echeances": cmd_echeances,
              "jetons": cmd_jetons}[args.commande](args))
