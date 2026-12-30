"""Modifier un post depuis l'app : son texte sur un réseau, sa date, ou le retirer du calendrier.

    python outils/modifier.py DOSSIER texte linkedin.texte VALEUR_BASE64
    python outils/modifier.py DOSSIER date  ""             VALEUR_BASE64   # « 2026-10-12 08:05 »
    python outils/modifier.py DOSSIER retirer ""           ""
    python outils/modifier.py NOM programmer ""            VALEUR_BASE64   # sortir reserve/NOM au calendrier

Lancé par le workflow « Modifier » (déclenché par Supabase quand Siméon agit dans l'app).
Refuse de toucher un post déjà publié. Après une modification, le post doit passer la
vérification habituelle (longueurs, médias, créneau) ; sinon rien n'est écrit.
Un post retiré part dans annules/, d'où on peut le remettre à la main.
"""

import base64
import shutil
import sys
from datetime import datetime
from pathlib import Path

import yaml

import posts

ROOT = Path(__file__).resolve().parent.parent

# Créneaux (heure du Bénin) : lundi=0 … dimanche=6 → [(début, fin), …] en minutes. Le soir en semaine : depuis le 30 décembre 2026.
MATIN, MIDI, SOIR = (7 * 60 + 30, 9 * 60 + 45), (12 * 60, 13 * 60 + 45), (18 * 60, 18 * 60 + 45)
CRENEAUX = {"principal": [MATIN, MIDI, SOIR], "threads": [MIDI],
            "samedi": [(10 * 60 + 5, 11 * 60 + 40)], "dimanche": [(17 * 60 + 5, 18 * 60 + 40)]}


class Echec(Exception):
    pass


class _Dumper(yaml.SafeDumper):
    pass


def _texte(dumper, valeur):
    # les textes sur plusieurs lignes restent en bloc « | », comme écrits à la main
    style = "|" if "\n" in valeur else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", valeur, style=style)


_Dumper.add_representer(str, _texte)


def creneau_de(jour: int, donnees: dict) -> str:
    if jour == 5:
        return "samedi"
    if jour == 6:
        return "dimanche"
    seul_threads = set(donnees) & {"linkedin", "instagram", "threads"} == {"threads"}
    return "threads" if seul_threads else "principal"


def verifier_date(valeur: str, donnees: dict) -> str:
    try:
        d = datetime.strptime(valeur.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=posts.FUSEAU)
    except ValueError:
        raise Echec(f"date illisible : « {valeur} » (attendu : 2026-10-12 08:05)")
    if d <= datetime.now(posts.FUSEAU):
        raise Echec("la nouvelle date est déjà passée")
    if d.weekday() == 5 or d.weekday() == 6:
        if "linkedin" in donnees:
            raise Echec("pas de LinkedIn le week-end : choisis un jour de semaine")
    nom = creneau_de(d.weekday(), donnees)
    minutes = d.hour * 60 + d.minute
    if not any(debut <= minutes <= fin for debut, fin in CRENEAUX[nom]):
        choix = " ou ".join(f"{a // 60} h {a % 60:02d} – {b // 60} h {b % 60:02d}" for a, b in CRENEAUX[nom])
        raise Echec(f"hors du créneau {nom} ({choix})")
    return d.strftime("%Y-%m-%d %H:%M")


def programmer(dossier: str, valeur: str) -> str:
    """Un post de la réserve (reserve/<dossier>) reçoit une date et entre au calendrier."""
    source = ROOT / "reserve" / dossier
    if not (source / "post.yml").exists():
        raise Echec(f"post introuvable dans la réserve : {dossier}")
    texte_avant = (source / "post.yml").read_text(encoding="utf-8")
    donnees = yaml.safe_load(texte_avant)
    date = verifier_date(valeur, donnees)
    dest = ROOT / "calendrier" / f"{date[:10]}-{dossier}"
    if dest.exists():
        raise Echec(f"un post porte déjà ce nom : {dest.name}")
    shutil.move(str(source), str(dest))
    # la date remplace la première ligne (« date: … # en réserve »), le reste du fichier ne bouge pas
    lignes = (dest / "post.yml").read_text(encoding="utf-8").splitlines(keepends=True)
    lignes = [f"date: {date}\n" if l.startswith("date:") else l for l in lignes]
    (dest / "post.yml").write_text("".join(lignes), encoding="utf-8")
    erreurs = posts.verifier(posts.charger(dest))
    if erreurs:
        shutil.move(str(dest), str(source))
        (source / "post.yml").write_text(texte_avant, encoding="utf-8")
        raise Echec("le post ne passe pas la vérification : " + " ; ".join(erreurs))
    return f"{dossier} programmé le {date} ({dest.name})"


def modifier(dossier: str, action: str, champ: str, valeur: str) -> str:
    if action == "programmer":
        return programmer(dossier, valeur)
    chemin = ROOT / "calendrier" / dossier
    if not (chemin / "post.yml").exists():
        raise Echec(f"post introuvable : {dossier}")
    if (chemin / "publie.yml").exists():
        raise Echec("ce post est déjà (en partie) publié : il ne se modifie plus")
    donnees = yaml.safe_load((chemin / "post.yml").read_text(encoding="utf-8"))

    if action == "retirer":
        dest = ROOT / "annules" / dossier
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(chemin), str(dest))
        return f"{dossier} retiré du calendrier (gardé dans annules/)"

    if action == "date":
        donnees["date"] = verifier_date(valeur, donnees)
    elif action == "texte":
        reseau, cle, *reste = champ.split(".")
        if reseau not in donnees:
            raise Echec(f"ce post ne part pas sur {reseau}")
        valeur = valeur.strip("\n") + "\n"
        if cle == "suite":
            i = int(reste[0])
            suite = donnees[reseau].get("suite", [])
            if i >= len(suite):
                raise Echec("réponse du fil introuvable")
            suite[i] = valeur
        else:
            donnees[reseau][cle] = valeur
    else:
        raise Echec(f"action inconnue : {action}")

    texte = yaml.dump(donnees, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=10_000)
    ancien = (chemin / "post.yml").read_text(encoding="utf-8")
    (chemin / "post.yml").write_text(texte, encoding="utf-8")
    erreurs = posts.verifier(posts.charger(chemin))
    if erreurs:
        (chemin / "post.yml").write_text(ancien, encoding="utf-8")
        raise Echec("la modification ne passe pas la vérification : " + " ; ".join(erreurs))
    return f"{dossier} : {action}{' ' + champ if champ else ''} modifié"


if __name__ == "__main__":
    dossier, action, champ, valeur64 = (sys.argv[1:] + ["", "", ""])[:4]
    valeur = base64.b64decode(valeur64).decode("utf-8") if valeur64 else ""
    try:
        print(modifier(dossier, action, champ, valeur))
    except Echec as e:
        print(f"Refusé : {e}")
        sys.exit(1)
