"""Tableau de bord des contenus : une page privée qui montre le calendrier, l'aperçu de
chaque post par réseau, son état, et la banque d'idées.

    python outils/tableau.py            # écrit tableau/index.html et tableau/m/…

La page est générée depuis le dépôt, donc fidèle à ce qui partira :
- posts de main : validés (ou publiés, avec les liens de publie.yml) ;
- posts présents seulement sur une autre branche (une pull request ouverte) : en attente ;
- idées : lues dans idees.md.
On la publie ensuite comme Artifact (voir docs/routine-hebdo.md, « Tableau de bord »).
Les images sont réduites (aperçus). Les vidéos à venir sont copiées telles quelles ; celles des posts déjà publiés sont
allégées (720 px de large), car la page est limitée à 256 Mo en tout. Les originaux restent dans calendrier/.
"""

import hashlib
import io
import json
import re
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import yaml
from PIL import Image

import posts

ROOT = Path(__file__).resolve().parent.parent
SORTIE = ROOT / "tableau"
DEPOT = "https://github.com/Simeon013/contenus"
IMAGES = (".png", ".jpg", ".jpeg", ".webp")


def git(*args, ok=False):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if r.returncode and not ok:
        raise RuntimeError(r.stderr.decode())
    return r.stdout if r.returncode == 0 else b""


def branches_en_attente():
    """Branches du dépôt distant (hors main), récupérées pour lire leurs posts."""
    noms = []
    for ligne in git("ls-remote", "--heads", "origin", ok=True).decode().splitlines():
        nom = ligne.split("refs/heads/", 1)[-1]
        if nom == "main":
            continue
        git("fetch", "-q", "--force", "origin", f"{nom}:refs/tableau/{nom}", ok=True)
        # une branche déjà fusionnée dans main n'attend plus rien
        deja_fusionnee = subprocess.run(["git", "merge-base", "--is-ancestor", f"refs/tableau/{nom}", "HEAD"], cwd=ROOT).returncode == 0
        if not deja_fusionnee:
            noms.append(nom)
    return noms


def media(fichier: Path, dossier_post: str, contenu: bytes | None = None) -> str:
    """Copie (ou réduit) un média dans tableau/m/ et renvoie son chemin publié."""
    dest_dir = SORTIE / "m" / dossier_post
    dest_dir.mkdir(parents=True, exist_ok=True)
    if fichier.suffix.lower() in IMAGES:
        dest = dest_dir / (fichier.stem + ".jpg")
        im = Image.open(io.BytesIO(contenu) if contenu is not None else fichier).convert("RGB")
        # pleine taille (1080 px) et sans sous-échantillonnage des couleurs : l'aperçu
        # doit être aussi net que ce qui part sur les réseaux
        im.save(dest, "JPEG", quality=93, subsampling=0, optimize=True)
    else:
        dest = dest_dir / fichier.name
        if contenu is None:
            shutil.copy(fichier, dest)
        else:
            dest.write_bytes(contenu)
        if dest.suffix == ".mp4":  # image fixe de la vidéo, pour les vignettes et la médiathèque
            from animation import ffmpeg
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(dest), "-frames:v", "1",
                            "-vf", "scale=540:-2", "-q:v", "3", str(dest.with_name(dest.stem + "-vignette.jpg"))], check=False)
    return str(dest.relative_to(SORTIE))


def lire_post(nom, donnees, lire_fichier, fichiers, etat, branche=None, publie=None):
    """Prépare un post pour la page : textes par réseau, médias, état."""
    date = posts.lire_date(donnees.get("date"))
    p = {"nom": nom, "titre": donnees.get("titre", nom), "pilier": donnees.get("pilier", ""),
         "date": date.isoformat(), "etat": etat, "branche": branche, "sources": donnees.get("sources", []),
         "publie": publie or {}, "reseaux": {}}

    def medias_de(liste):
        sortie = []
        for m in liste or []:
            if m.lower().endswith(".pdf"):
                continue  # le PDF LinkedIn reprend les slides, montrées à part
            contenu = lire_fichier(m)
            if contenu is not None:
                sortie.append(media(Path(m), nom, contenu))
        return sortie

    if "linkedin" in donnees:
        li = donnees["linkedin"]
        meds = li.get("medias", [])
        forme = "texte"
        if any(m.endswith(".pdf") for m in meds):
            forme = "carrousel PDF"
            # le PDF lui-même, pour pouvoir le télécharger depuis la médiathèque
            for m in meds:
                contenu = lire_fichier(m) if m.endswith(".pdf") else None
                if contenu is not None:
                    p["pdf"] = media(Path(m), nom, contenu)
            # les slides du PDF : les images numérotées du dossier (01-…, 02-…)
            slides = sorted(f for f in fichiers if re.match(r"^\d\d-.*\.png$", f))
            meds = slides or meds
        elif any(m.endswith(".mp4") for m in meds):
            forme = "vidéo"
        elif meds:
            forme = "image"
        p["reseaux"]["linkedin"] = {"texte": li.get("texte", ""), "medias": medias_de(meds), "forme": forme}
    if "instagram" in donnees:
        ig = donnees["instagram"]
        p["reseaux"]["instagram"] = {"texte": ig.get("legende", ""), "medias": medias_de(ig.get("medias")), "forme": ig.get("type", "")}
        if ig.get("miniature") and lire_fichier(ig["miniature"]) is not None:
            p["miniature"] = media(Path(ig["miniature"]), nom, lire_fichier(ig["miniature"]))
    if "threads" in donnees:
        th = donnees["threads"]
        p["reseaux"]["threads"] = {"texte": th.get("texte", ""), "suite": th.get("suite", []),
                                   "medias": medias_de(th.get("medias")),
                                   "forme": "mini-fil" if th.get("suite") else "post"}
    p["vignette"] = vignette(p)
    return p


def vignette(p):
    """Petite image carrée-ish du post pour le calendrier et les listes : la première image,
    ou une image tirée de la vidéo (à 1,5 s, quand le texte est en place)."""
    for nom in ("instagram", "linkedin", "threads"):
        # la miniature du reel, s'il en a une : c'est elle qu'on verra sur le profil
        for m in ([p["miniature"]] if nom == "instagram" and p.get("miniature") else []) + p["reseaux"].get(nom, {}).get("medias", []):
            source = SORTIE / m
            dest = source.with_name(source.stem + "-vignette.jpg")
            if dest.exists():
                return str(dest.relative_to(SORTIE))
            if m.endswith(".mp4"):
                from animation import ffmpeg
                subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(source),
                                "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", str(dest)], check=False)
                if not dest.exists():
                    continue
            else:
                im = Image.open(source).convert("RGB")
                im.thumbnail((540, 960), Image.LANCZOS)
                im.save(dest, "JPEG", quality=82, optimize=True)
            return str(dest.relative_to(SORTIE))
    return None


def posts_de_main():
    sortie = []
    for dossier in sorted((ROOT / "calendrier").iterdir()):
        f = dossier / "post.yml"
        if not f.exists():
            continue
        donnees = yaml.safe_load(f.read_text(encoding="utf-8"))
        publie = yaml.safe_load((dossier / "publie.yml").read_text(encoding="utf-8")) if (dossier / "publie.yml").exists() else {}

        def lire(m, d=dossier):
            chemin = d / m
            return chemin.read_bytes() if chemin.exists() else None

        etat = "publie" if publie else "valide"
        noms = [f.name for f in dossier.iterdir()]
        sortie.append(lire_post(dossier.name, donnees, lire, noms, etat, publie=publie))
    return sortie


def posts_en_attente(deja, publies=frozenset()):
    """Posts nouveaux d'une branche non fusionnée, et posts de main qu'une branche modifie
    (pas encore publiés) : ceux-là remplacent la version de main, « À valider »."""
    sortie, remplaces = [], set()
    for branche in branches_en_attente():
        ref = f"refs/tableau/{branche}"
        # dossiers renommés sur la branche (un post déplacé à une autre date) : nouveau → ancien
        deplaces = {}
        for l in git("diff", "--name-status", "-M", f"HEAD...{ref}", "--", "calendrier", ok=True).decode().splitlines():
            parts = l.split("\t")
            if parts[0].startswith("R") and len(parts) == 3 and parts[1].endswith("/post.yml"):
                ancien, nouveau = parts[1].split("/")[1], parts[2].split("/")[1]
                if ancien != nouveau and ancien in deja and ancien not in publies:
                    deplaces[nouveau] = ancien
        for ligne in git("ls-tree", "--name-only", f"{ref}:calendrier", ok=True).decode().splitlines():
            if ligne.startswith(".") or ligne in remplaces:
                continue
            # ajouté ou modifié sur la branche depuis qu'elle est partie de main ? Sinon, ce n'est
            # qu'un reste d'une branche plus ancienne (ex. un post que main a depuis mis en réserve).
            change = git("diff", "--name-only", f"HEAD...{ref}", "--", f"calendrier/{ligne}", ok=True)
            if not change.strip() or ligne in publies:
                continue
            if ligne in deja:
                remplaces.add(ligne)
            brut = git("show", f"{ref}:calendrier/{ligne}/post.yml", ok=True)
            if not brut:
                continue
            donnees = yaml.safe_load(brut.decode("utf-8"))

            def lire(m, r=ref, l=ligne):
                return git("show", f"{r}:calendrier/{l}/{m}", ok=True) or None

            noms = git("ls-tree", "--name-only", f"{ref}:calendrier/{ligne}", ok=True).decode().splitlines()
            p = lire_post(ligne, donnees, lire, noms, "attente", branche=branche)
            if ligne in remplaces:
                p["modifie"] = True  # nouvelle version d'un post déjà programmé
            if ligne in deplaces:
                # même post, à une autre date : on n'affiche que la nouvelle place
                p["deplace_de"] = posts.lire_date(yaml.safe_load(
                    (ROOT / "calendrier" / deplaces[ligne] / "post.yml").read_text(encoding="utf-8")).get("date")).isoformat()
                remplaces.add(deplaces[ligne])
            sortie.append(p)
            deja.add(ligne)
    return sortie, remplaces


def posts_en_reserve():
    """reserve/ : posts déjà créés, sans date ; Siméon les programme depuis l'app."""
    sortie = []
    dossier_reserve = ROOT / "reserve"
    if not dossier_reserve.exists():
        return sortie
    for dossier in sorted(dossier_reserve.iterdir()):
        f = dossier / "post.yml"
        if not f.exists():
            continue
        donnees = yaml.safe_load(f.read_text(encoding="utf-8"))

        def lire(m, d=dossier):
            chemin = d / m
            return chemin.read_bytes() if chemin.exists() else None

        noms = [x.name for x in dossier.iterdir()]
        sortie.append(lire_post(dossier.name, donnees, lire, noms, "reserve"))
    return sortie


def propositions():
    """propositions/semaine-*.yml (main) : les sujets proposés pour les semaines à venir."""
    sortie = []
    dossier = ROOT / "propositions"
    if not dossier.exists():
        return sortie
    lundi = (datetime.now(posts.FUSEAU) - timedelta(days=datetime.now(posts.FUSEAU).weekday())).date()
    for f in sorted(dossier.glob("semaine-*.yml")):
        try:
            p = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            print(f"{f.name} illisible : {e}")
            continue
        semaine = p.get("semaine")
        if not semaine or str(semaine) < lundi.isoformat():
            continue
        def propre(liste):
            return [{k: (str(v) if k == "date" else v) for k, v in (s or {}).items()} for s in (liste or [])]
        sortie.append({"semaine": str(semaine), "constats": p.get("constats", ""), "sujets": propre(p.get("sujets")),
                       "rechange": propre(p.get("rechange")), "actus": propre(p.get("actus"))})
    return sortie


def idees():
    """idees.md → sections (titre, intro, éléments cochés ou non, tableau)."""
    texte = (ROOT / "idees.md").read_text(encoding="utf-8")
    sections = []
    for bloc in re.split(r"^## ", texte, flags=re.M)[1:]:
        titre, _, corps = bloc.partition("\n")
        if titre.startswith("Règles"):
            continue
        s = {"titre": re.sub(r"^\d+\.\s*", "", titre.strip()), "intro": "", "items": [],
             "cle": re.sub(r"[^a-z]+", "-", titre.lower().split(".", 1)[-1]).strip("-")[:24]}
        for ligne in corps.splitlines():
            m = re.match(r"^- \[( |x)\] (.*)", ligne)
            if m:
                fait = m.group(1) == "x"
                txt = m.group(2)
                date = re.search(r"\*\(([^)]*\d{4})\)\*", txt)
                txt = re.sub(r"\s*\*\([^)]*\)\*", "", txt)
                s["items"].append({"texte": txt, "fait": fait, "date": date.group(1) if date else ""})
                continue
            m = re.match(r"^\| (.+?) \| (.+?) \|$", ligne)
            if m and not set(m.group(1)) <= set("-| ") and m.group(1) != "Projet":
                s["items"].append({"texte": m.group(1), "detail": m.group(2), "fait": False, "date": ""})
                continue
            m = re.match(r"^- (?!\[)(.*)", ligne)
            if m and not ligne.startswith("- **Règles") and not ligne.startswith("  "):
                s["items"].append({"texte": m.group(1), "fait": False, "date": ""})
            elif ligne.strip() and not ligne.startswith(("|", "  ", "-")) and not s["items"]:
                s["intro"] += (" " if s["intro"] else "") + ligne.strip()
        sections.append(s)
    return sections


def posts_avent(deja):
    """Les posts quotidiens du jeu de l'Avent (1er au 25 décembre, 7 h). Ils sont créés chaque matin à 6 h 07 par la
    routine (les grilles sont secrètes et le dépôt est public) ; d'ici là, l'app montre leur aperçu sans aucune
    grille, pour que le calendrier soit complet. Dès que le vrai post existe sur main, il remplace l'aperçu."""
    import sys
    import tempfile
    sys.path.insert(0, str(ROOT / "modeles"))
    import avent_quotidien as q
    sortie = []
    with tempfile.TemporaryDirectory() as tmp:
        for j, dossier, texte in q.apercus_secrets(tmp):
            nom = f"2026-12-{j:02d}-avent-jour-{j:02d}"
            if nom in deja:
                continue
            donnees = {"date": f"2026-12-{j:02d} {q.heure(j)}", "pilier": "coulisses",
                       "titre": f"Jeu de l'Avent — jour {j}/24 (créé à 6 h 07, avec la vraie grille)" if j <= 24 else "Jeu de l'Avent — c'est fini (créé à 6 h 07)",
                       "instagram": {"type": "story", "medias": ["story.png"]},
                       "threads": {"medias": ["visuel.png"], "texte": texte}}
            lire = lambda m, d=dossier: (d / m).read_bytes() if (d / m).exists() else None  # noqa: E731
            sortie.append(lire_post(nom, donnees, lire, ["visuel.png", "story.png"], "valide"))
    return sortie


def alleger(noms):
    """Les vidéos des posts publiés, en 720 px de large : la page ne peut pas dépasser 256 Mo. Gardées en cache d'une fois sur l'autre."""
    from concurrent.futures import ThreadPoolExecutor
    from animation import ffmpeg
    cache = Path.home() / ".cache" / "tableau-videos"
    cache.mkdir(parents=True, exist_ok=True)

    def une(video):
        leger = cache / (hashlib.sha256(video.read_bytes()).hexdigest() + ".mp4")
        if not leger.exists():
            tmp = leger.with_suffix(".tmp.mp4")
            r = subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-vf", "scale=720:-2:flags=lanczos", "-c:v", "libx264", "-preset", "fast",
                                "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-threads", "2", str(tmp)], check=False)
            if r.returncode or not tmp.exists():
                return
            tmp.replace(leger)
        if leger.stat().st_size < video.stat().st_size:
            shutil.copy(leger, video)

    videos = [v for n in sorted(noms) for v in (SORTIE / "m" / n).glob("*.mp4") if v.stat().st_size > 1_500_000]
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(une, videos))


def construire():
    if SORTIE.exists():
        shutil.rmtree(SORTIE)
    SORTIE.mkdir()
    principaux = posts_de_main()
    attente, remplaces = posts_en_attente({p["nom"] for p in principaux}, {p["nom"] for p in principaux if p["etat"] == "publie"})
    principaux = [p for p in principaux if p["nom"] not in remplaces]
    tous = sorted(principaux + attente, key=lambda p: p["date"])
    tous = sorted(tous + posts_avent({p["nom"] for p in tous}), key=lambda p: p["date"])
    alleger({p["nom"] for p in tous if p["etat"] == "publie"})
    donnees = {"posts": tous, "idees": idees(), "propositions": propositions(), "reserve": posts_en_reserve(), "genere": datetime.now(posts.FUSEAU).isoformat(),
               "depot": DEPOT}
    gabarit = (ROOT / "outils" / "tableau.html").read_text(encoding="utf-8")
    js = json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/")
    (SORTIE / "index.html").write_text(gabarit.replace("/*DONNEES*/null", js), encoding="utf-8")
    fichiers = sorted(str(f.relative_to(SORTIE)) for f in (SORTIE / "m").rglob("*") if f.is_file()) if (SORTIE / "m").exists() else []
    print(f"tableau/index.html : {len(tous)} posts ({len(attente)} en attente), {len(fichiers)} médias, {sum((SORTIE / f).stat().st_size for f in fichiers) / 2 ** 20:.0f} Mo (limite de la page : 256)")
    return fichiers


if __name__ == "__main__":
    construire()
