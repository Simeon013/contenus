"""Lecture et vérification des posts du calendrier.

Un post = un dossier calendrier/AAAA-MM-JJ-sujet/ avec un post.yml (format décrit
dans le README) et ses fichiers. Après publication, publie.yml garde la trace de
ce qui est parti, réseau par réseau : un réseau déjà noté n'est jamais republié.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CALENDRIER = ROOT / "calendrier"
FUSEAU = ZoneInfo("Africa/Porto-Novo")  # heure du Bénin, UTC+1 toute l'année
RESEAUX = ("linkedin", "instagram", "threads")
TYPES_INSTAGRAM = ("image", "carrousel", "reel", "story")
IMAGES = (".png", ".jpg", ".jpeg")
PILIERS = ("conseil", "outil", "guide-client", "terrain", "coulisses", "etude-de-cas", "actu", "saviez-vous", "humour")
SOURCES_OBLIGATOIRES = ("actu", "saviez-vous")


@dataclass
class Post:
    dossier: Path
    date: datetime
    donnees: dict
    publie: dict = field(default_factory=dict)

    @property
    def nom(self) -> str:
        return self.dossier.name

    def fichier(self, nom: str) -> Path:
        return self.dossier / nom

    def a_publier(self, reseau: str) -> bool:
        return reseau in self.donnees and reseau not in self.publie

    def noter(self, reseau: str, infos: dict):
        self.publie[reseau] = infos
        with open(self.dossier / "publie.yml", "w", encoding="utf-8") as f:
            yaml.safe_dump(self.publie, f, allow_unicode=True, sort_keys=False)


def lire_date(valeur) -> datetime:
    if isinstance(valeur, datetime):
        d = valeur
    else:
        d = datetime.strptime(str(valeur), "%Y-%m-%d %H:%M")
    return d.replace(tzinfo=FUSEAU) if d.tzinfo is None else d


def charger(dossier: Path) -> Post:
    donnees = yaml.safe_load((dossier / "post.yml").read_text(encoding="utf-8")) or {}
    publie_path = dossier / "publie.yml"
    publie = (yaml.safe_load(publie_path.read_text(encoding="utf-8")) or {}) if publie_path.exists() else {}
    return Post(dossier, lire_date(donnees.get("date")), donnees, publie)


def tous() -> list[Post]:
    return [charger(d) for d in sorted(CALENDRIER.iterdir()) if (d / "post.yml").exists()]


def hashtags(texte: str) -> int:
    return sum(1 for mot in texte.split() if mot.startswith("#") and len(mot) > 1)


def verifier(post: Post, maintenant: datetime | None = None) -> list[str]:
    """Renvoie la liste des problèmes du post (vide si tout va bien)."""
    erreurs = []
    d = post.donnees
    try:
        lire_date(d.get("date"))
    except (TypeError, ValueError):
        return [f"date illisible : « {d.get('date')} » (format attendu : 2026-10-05 08:30)"]

    if not any(r in d for r in RESEAUX):
        erreurs.append("aucun réseau : ajouter une section linkedin, instagram ou threads")
    if d.get("pilier") not in PILIERS:
        erreurs.append(f"pilier inconnu : « {d.get('pilier')} » (choix : {', '.join(PILIERS)})")
    if d.get("pilier") in SOURCES_OBLIGATOIRES and not d.get("sources"):
        erreurs.append(f"un post « {d.get('pilier')} » doit citer ses sources (clé sources)")
    for credit in d.get("credits", []):
        manque = [k for k in ("fichier", "auteur", "licence", "lien") if not str(credit.get(k, "")).strip()]
        if manque:
            erreurs.append(f"crédit incomplet pour {credit.get('fichier', '?')} : manque {', '.join(manque)}")

    maintenant = maintenant or datetime.now(FUSEAU)
    en_attente = [r for r in RESEAUX if post.a_publier(r)]
    if en_attente and post.date < maintenant - timedelta(hours=24):
        erreurs.append(f"date passée depuis plus de 24 h et pas encore publié sur {', '.join(en_attente)} : changer la date")

    for nom in sum((d.get(r, {}).get("medias", []) for r in RESEAUX), []):
        if not post.fichier(nom).exists():
            erreurs.append(f"fichier introuvable : {nom}")
    if erreurs:
        return erreurs

    if "linkedin" in d:
        li = d["linkedin"]
        texte = li.get("texte", "")
        if not texte.strip():
            erreurs.append("linkedin : texte vide")
        if len(texte) > 3000:
            erreurs.append(f"linkedin : texte trop long ({len(texte)} / 3000 caractères)")
        medias = li.get("medias", [])
        sortes = {Path(m).suffix.lower() for m in medias}
        if len(sortes) > 1 and not sortes <= set(IMAGES):
            erreurs.append("linkedin : ne pas mélanger PDF, images et vidéo")
        elif ".pdf" in sortes and (len(medias) > 1 or not li.get("titre_document")):
            erreurs.append("linkedin : un seul PDF, avec un titre_document")
        elif ".mp4" in sortes and len(medias) > 1:
            erreurs.append("linkedin : une seule vidéo par post")
        elif sortes <= set(IMAGES) and len(medias) > 20:
            erreurs.append("linkedin : 20 images au maximum")

    if "instagram" in d:
        ig = d["instagram"]
        sorte = ig.get("type")
        medias = ig.get("medias", [])
        legende = ig.get("legende", "")
        if sorte not in TYPES_INSTAGRAM:
            erreurs.append(f"instagram : type inconnu « {sorte} » (choix : {', '.join(TYPES_INSTAGRAM)})")
            return erreurs
        if sorte != "story":
            if not legende.strip():
                erreurs.append("instagram : légende vide")
            if len(legende) > 2200:
                erreurs.append(f"instagram : légende trop longue ({len(legende)} / 2200)")
            if hashtags(legende) > 30:
                erreurs.append(f"instagram : {hashtags(legende)} hashtags, 30 au maximum")
        attendu = {"image": (1, 1), "reel": (1, 1), "story": (1, 1), "carrousel": (2, 10)}[sorte]
        if not attendu[0] <= len(medias) <= attendu[1]:
            erreurs.append(f"instagram : un {sorte} prend {attendu[0]} à {attendu[1]} fichier(s), {len(medias)} donné(s)")
        if sorte == "reel" and any(not m.lower().endswith(".mp4") for m in medias):
            erreurs.append("instagram : un reel est une vidéo .mp4")
        mini = ig.get("miniature")
        if mini and sorte != "reel":
            erreurs.append("instagram : une miniature ne sert qu'à un reel")
        elif mini and not post.fichier(mini).exists():
            erreurs.append(f"fichier introuvable : {mini}")
        elif mini:
            with Image.open(post.fichier(mini)) as im:
                if im.size != (1080, 1920):
                    erreurs.append(f"instagram : la miniature est en {im.size[0]}×{im.size[1]}, il la faut en 1080×1920")
        for m in medias:
            if Path(m).suffix.lower() in IMAGES and sorte != "story":
                with Image.open(post.fichier(m)) as im:
                    w, h = im.size
                if not 0.8 <= w / h <= 1.91:
                    erreurs.append(f"instagram : {m} est en {w}×{h}, le fil accepte du 4:5 au 1,91:1")
    if "threads" in d:
        th = d["threads"]
        texte = th.get("texte", "")
        if not texte.strip():
            erreurs.append("threads : texte vide")
        if len(texte.strip()) > 500:
            erreurs.append(f"threads : texte trop long ({len(texte.strip())} / 500 caractères)")
        for i, rep in enumerate(th.get("suite", []), 1):
            if not str(rep).strip() or len(str(rep).strip()) > 500:
                erreurs.append(f"threads : réponse {i} vide ou de plus de 500 caractères")
        if len(th.get("medias", [])) > 20:
            erreurs.append("threads : 20 fichiers au maximum")
    return erreurs
