"""Tests de la publication, avec des API LinkedIn, Instagram et Supabase simulées.

    python -m unittest discover tests
"""

import os
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))

import requests  # noqa: E402
import yaml  # noqa: E402
from PIL import Image  # noqa: E402

import instagram  # noqa: E402
import linkedin  # noqa: E402
import posts  # noqa: E402
import publier  # noqa: E402
import threads  # noqa: E402

ENV = {"LINKEDIN_TOKEN": "li", "INSTAGRAM_TOKEN": "ig", "THREADS_TOKEN": "th",
       "SUPABASE_URL": "https://x.supabase.co", "SUPABASE_SERVICE_KEY": "k"}


class Reponse:
    def __init__(self, json=None, status=200, headers=None):
        self._json, self.status_code, self.headers, self.text = {} if json is None else json, status, headers or {}, ""

    @property
    def content(self):
        return b"" if self._json is None else b"x"

    def json(self):
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}", response=self)


class FausseAPI:
    """Répond comme les vraies API et garde la liste des appels."""

    def __init__(self):
        self.appels = []
        self.envois = {}  # ce que Supabase sait parti
        self.supabase = 200  # code HTTP de ses fonctions
        self.echeances = None

    def __call__(self, methode, url, **kw):
        if "/rest/v1/rpc/" in url:
            return self.rpc(url.rsplit("/", 1)[1], kw["json"])
        self.appels.append((methode, url, kw))
        if "userinfo" in url:
            return Reponse({"sub": "abc"})
        if "initializeUpload" in url:
            sorte = "image" if "images" in url else "document"
            return Reponse({"value": {"uploadUrl": "https://upload", sorte: f"urn:li:{sorte}:1"}})
        if "/rest/documents/" in url:
            return Reponse({"status": "AVAILABLE"})
        if url.endswith("/rest/posts"):
            return Reponse(status=201, headers={"x-restli-id": "urn:li:share:42"})
        if "graph.threads.net" in url:
            if url.endswith("/me"):
                return Reponse({"id": "t1", "username": "simeon"})
            if url.endswith("/threads"):
                return Reponse({"id": f"tc{len(self.appels)}"})
            if url.endswith("/threads_publish"):
                return Reponse({"id": f"tp{len(self.appels)}"})
            return Reponse({"status": "FINISHED", "permalink": "https://threads.net/@simeon/post/x"})
        if url.endswith("/me"):
            return Reponse({"user_id": "17", "username": "simeon"})
        if url.endswith("/media"):
            return Reponse({"id": f"c{len(self.appels)}"})
        if url.endswith("/media_publish"):
            return Reponse({"id": "m1"})
        if "graph.instagram.com" in url and methode == "GET":
            return Reponse({"status_code": "FINISHED", "permalink": "https://instagram.com/p/x"})
        return Reponse()

    def rpc(self, fonction, p):
        if self.supabase != 200:
            return Reponse(status=self.supabase)
        if fonction == "noter_envoi":
            self.envois.setdefault(p["p_dossier"], {})[p["p_reseau"]] = p["p_infos"]
        elif fonction == "synchroniser_echeances":
            self.echeances = {e["dossier"]: e["quand"] for e in p["p_liste"]}
            return Reponse(True)
        return Reponse(self.envois)


DE_NUIT = publier.de_nuit  # la vraie fonction, remplacée dans les autres tests


class Base(unittest.TestCase):
    """Un calendrier vide, des réseaux et un Supabase simulés."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.patch_cal = mock.patch.object(posts, "CALENDRIER", self.tmp)
        self.patch_cal.start()
        self.patch_env = mock.patch.dict(os.environ, ENV)
        self.patch_env.start()
        self.api = FausseAPI()
        self.patches = [
            mock.patch("requests.request", self.api),
            mock.patch("requests.get", lambda url, **kw: self.api("GET", url, **kw)),
            mock.patch("requests.post", lambda url, **kw: self.api("POST", url, **kw)),
            mock.patch("requests.put", lambda url, **kw: self.api("PUT", url, **kw)),
            mock.patch.object(publier, "de_nuit", lambda moment: False),  # tests lancés à toute heure
            mock.patch("time.sleep", lambda s: None),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches + [self.patch_cal, self.patch_env]:
            p.stop()
        shutil.rmtree(self.tmp)
        publier.RAPPORT.unlink(missing_ok=True)

    def post(self, nom, date, **donnees):
        d = self.tmp / nom
        d.mkdir()
        for i in range(3):
            Image.new("RGB", (1080, 1350)).save(d / f"0{i}.png")
        (d / "c.pdf").write_bytes(b"%PDF-1.4")
        base = {"date": date.strftime("%Y-%m-%d %H:%M"), "pilier": "conseil"}
        base.update(donnees)
        (d / "post.yml").write_text(yaml.safe_dump(base, allow_unicode=True), encoding="utf-8")
        return d

    def args(self, essai=False):
        return mock.Mock(essai=essai)

    def du(self, nom, **donnees):
        return self.post(nom, datetime.now(posts.FUSEAU) - timedelta(minutes=1), **donnees)

    def envois_a(self, fin):
        return [u for m, u, kw in self.api.appels if m == "POST" and u.endswith(fin)]


class TestPublication(Base):
    def test_publie_puis_ne_republie_pas(self):
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=5)
        d = self.post("p1", passe,
                      linkedin={"texte": "Salut (test) #NextJS", "medias": ["c.pdf"], "titre_document": "Doc"},
                      instagram={"type": "carrousel", "legende": "Légende", "medias": ["00.png", "01.png"]})
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        trace = yaml.safe_load((d / "publie.yml").read_text())
        self.assertEqual(trace["linkedin"]["id"], "urn:li:share:42")
        self.assertEqual(trace["instagram"]["url"], "https://instagram.com/p/x")

        corps = next(kw["json"] for m, u, kw in self.api.appels if u.endswith("/rest/posts"))
        self.assertEqual(corps["commentary"], "Salut \\(test\\) {hashtag|\\#|NextJS}")
        self.assertEqual(corps["content"]["media"]["id"], "urn:li:document:1")
        carrousel = next(kw["data"] for m, u, kw in self.api.appels if kw.get("data", {}) and isinstance(kw["data"], dict) and kw["data"].get("media_type") == "CAROUSEL")
        self.assertEqual(len(carrousel["children"].split(",")), 2)
        depots = [u for m, u, kw in self.api.appels if "storage/v1/object/contenus/p1/" in u]
        self.assertEqual([u.rsplit("/", 1)[1] for u in depots], ["00.jpg", "01.jpg"])

        n = len(self.api.appels)
        publier.cmd_publier(self.args())
        self.assertEqual(len(self.api.appels), n, "un post déjà publié ne doit pas repartir")

    def reel(self, nom, **instagram):
        d = self.post(nom, datetime.now(posts.FUSEAU) - timedelta(minutes=5),
                      instagram={"type": "reel", "legende": "Légende", "medias": ["v.mp4"], **instagram})
        (d / "v.mp4").write_bytes(b"video")
        Image.new("RGB", (1080, 1920)).save(d / "miniature.png")
        return d

    def reels_envoyes(self):
        return [kw["data"] for m, u, kw in self.api.appels if isinstance(kw.get("data"), dict) and kw["data"].get("media_type") == "REELS"]

    def test_miniature_d_un_reel(self):
        self.reel("r1", miniature="miniature.png")
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        envois = self.reels_envoyes()
        self.assertEqual(len(envois), 1)
        self.assertTrue(envois[0]["cover_url"].endswith("/r1/miniature.jpg"))
        self.assertTrue(envois[0]["video_url"].endswith("/r1/v.mp4"))

    def test_reel_sans_miniature(self):
        self.reel("r2")
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertNotIn("cover_url", self.reels_envoyes()[0])

    def test_miniature_refusee_la_video_part_quand_meme(self):
        d = self.reel("r3", miniature="miniature.png")
        vrai = publier.instagram._appel

        def refuse(methode, chemin, quoi, **params):
            if "cover_url" in params:
                raise publier.instagram.ErreurInstagram("couverture refusée")
            return vrai(methode, chemin, quoi, **params)

        with mock.patch.object(publier.instagram, "_appel", refuse):
            self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertIn("instagram", yaml.safe_load((d / "publie.yml").read_text()))
        self.assertEqual(len(self.reels_envoyes()), 1)

    def test_miniature_verifiee(self):
        d = self.reel("r4", miniature="miniature.png")
        Image.new("RGB", (1080, 1350)).save(d / "miniature.png")
        self.assertTrue(any("1080×1920" in e for e in posts.verifier(posts.charger(d))))
        (d / "miniature.png").unlink()
        self.assertTrue(any("introuvable" in e for e in posts.verifier(posts.charger(d))))

    def test_futur_et_essai(self):
        futur = datetime.now(posts.FUSEAU) + timedelta(hours=2)
        self.post("p2", futur, linkedin={"texte": "plus tard"})
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=1)
        d = self.post("p3", passe, linkedin={"texte": "maintenant"})
        self.assertEqual(publier.cmd_publier(self.args(essai=True)), 0)
        self.assertEqual(self.api.appels, [])
        self.assertFalse((d / "publie.yml").exists())
        self.assertIn("p3", publier.RAPPORT.read_text())
        self.assertNotIn("p2", publier.RAPPORT.read_text())

    def test_pas_de_publication_la_nuit(self):
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=1)
        d = self.post("p4", passe, linkedin={"texte": "la nuit"})
        with mock.patch.object(publier, "de_nuit", lambda moment: True):
            self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertEqual(self.api.appels, [])
        self.assertFalse((d / "publie.yml").exists())
        self.assertIn("attend le matin", publier.RAPPORT.read_text())

    def test_heures_de_nuit(self):
        jour = datetime(2026, 10, 5, tzinfo=posts.FUSEAU)
        nuit = [h for h in range(24) if DE_NUIT(jour.replace(hour=h))]
        self.assertEqual(nuit, [0, 1, 2, 3, 4, 5, 6, 22, 23])

    def test_echec_d_un_reseau_n_empeche_pas_l_autre(self):
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=1)
        d = self.post("p4", passe, linkedin={"texte": "ok"},
                      instagram={"type": "image", "legende": "x", "medias": ["00.png"]})
        with mock.patch.object(instagram, "publier", side_effect=instagram.ErreurInstagram("refus")):
            self.assertEqual(publier.cmd_publier(self.args()), 1)
        trace = yaml.safe_load((d / "publie.yml").read_text())
        self.assertIn("linkedin", trace)
        self.assertNotIn("instagram", trace)

    # ---- jamais deux fois

    def test_trace_perdue_pas_republie(self):
        d = self.du("perdu", linkedin={"texte": "ok"})
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        trace = (d / "publie.yml").read_text()
        (d / "publie.yml").unlink()  # le push de publie.yml a échoué : main ne le connaît pas
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertEqual(len(self.envois_a("/rest/posts")), 1)
        self.assertEqual((d / "publie.yml").read_text(), trace, "la trace est rétablie")

    def test_supabase_muet_rien_ne_part(self):
        self.du("muet", linkedin={"texte": "ok"})
        self.api.supabase = 503
        self.assertEqual(publier.cmd_publier(self.args()), 1)
        self.assertEqual(self.api.appels, [])

    def test_sql_pas_encore_installe(self):
        d = self.du("avant", linkedin={"texte": "ok"})
        self.api.supabase = 404
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertTrue((d / "publie.yml").exists())
        self.assertEqual(publier.cmd_echeances(None), 0)

    def panne(self, module, quand, erreur):
        """Une erreur sur certains appels seulement, comme une coupure réseau."""
        vrai = module._appel

        def appel(methode, chemin, quoi, **params):
            if quand(quoi, params):
                raise erreur
            return vrai(methode, chemin, quoi, **params)
        return mock.patch.object(module, "_appel", appel)

    def test_lien_illisible_n_est_pas_un_echec(self):
        d = self.du("lien", instagram={"type": "image", "legende": "x", "medias": ["00.png"]}, threads={"texte": "x"})
        coupure = requests.ConnectionError("coupure")
        with self.panne(instagram, lambda q, p: q == "lien du post", coupure), \
                self.panne(threads, lambda q, p: q == "lien du post", coupure):
            self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.assertEqual(set(yaml.safe_load((d / "publie.yml").read_text())), {"instagram", "threads"})

    def test_parti_malgre_l_erreur(self):
        d = self.du("doute", instagram={"type": "image", "legende": "x", "medias": ["00.png"]}, threads={"texte": "x"})
        for module, cle in ((instagram, "status_code"), (threads, "status")):
            vrai = module._appel
            etat = {"v": "FINISHED"}

            def appel(methode, chemin, quoi, vrai=vrai, cle=cle, etat=etat, **params):
                if quoi == "publication":
                    etat["v"] = "PUBLISHED"
                    raise requests.ReadTimeout("pas de réponse")
                if quoi == "état du média":
                    return {cle: etat["v"]}
                return vrai(methode, chemin, quoi, **params)
            p = mock.patch.object(module, "_appel", appel)
            p.start()
            self.addCleanup(p.stop)
        publier.cmd_publier(self.args())
        self.assertEqual(set(yaml.safe_load((d / "publie.yml").read_text())), {"instagram", "threads"})

    def test_linkedin_sans_reponse_signale_sans_relancer(self):
        d = self.du("li", linkedin={"texte": "x"})

        def post(url, **kw):
            if url.endswith("/rest/posts"):
                raise requests.ReadTimeout("pas de réponse")
            return self.api("POST", url, **kw)
        with mock.patch("requests.post", post):
            self.assertEqual(publier.cmd_publier(self.args()), 1)
        self.assertIn("À VÉRIFIER", publier.RAPPORT.read_text())
        self.assertIn("linkedin", yaml.safe_load((d / "publie.yml").read_text()))

    def test_reponse_du_fil_en_echec_ne_republie_pas_le_premier(self):
        d = self.du("fil", threads={"texte": "Premier", "suite": ["Deux", "Trois"]})
        with self.panne(threads, lambda q, p: p.get("text") == "Deux", threads.ErreurThreads("refus")):
            self.assertEqual(publier.cmd_publier(self.args()), 1)
        self.assertIn("réponse 1 sur 2", yaml.safe_load((d / "publie.yml").read_text())["threads"]["probleme"])

    # ---- le passage de secours

    def test_secours_signale_un_retard_et_publie(self):
        d = self.post("tard", datetime.now(posts.FUSEAU) - timedelta(hours=3), linkedin={"texte": "x"})
        with mock.patch.dict(os.environ, SECOURS="1"):
            self.assertEqual(publier.cmd_publier(self.args()), 1)
            self.assertIn("EN RETARD", publier.RAPPORT.read_text())
            self.assertTrue((d / "publie.yml").exists())
            self.assertEqual(publier.cmd_publier(self.args()), 0, "parti : plus d'alerte")

    def test_pas_d_alerte_a_l_heure_ni_hors_secours(self):
        self.du("pile", linkedin={"texte": "x"})
        with mock.patch.dict(os.environ, SECOURS="1"):
            self.assertEqual(publier.cmd_publier(self.args()), 0)
        self.post("tard", datetime.now(posts.FUSEAU) - timedelta(hours=3), linkedin={"texte": "x"})
        self.assertEqual(publier.cmd_publier(self.args()), 0)

    # ---- échéances

    def test_echeances(self):
        demain = datetime.now(posts.FUSEAU) + timedelta(days=1)
        self.du("parti", linkedin={"texte": "x"})
        publier.cmd_publier(self.args())
        self.post("a", demain, threads={"texte": "x"})
        d = self.post("b", demain, linkedin={"texte": "x"}, threads={"texte": "x"})
        (d / "publie.yml").write_text("linkedin: {id: x, url: u}")  # reste Threads
        self.assertEqual(publier.cmd_echeances(None), 0)
        self.assertEqual(set(self.api.echeances), {"a", "b"})
        self.assertEqual(datetime.fromisoformat(self.api.echeances["a"]), demain.replace(second=0, microsecond=0))

    def test_echeances_supabase_muet(self):
        self.api.supabase = 500
        self.assertEqual(publier.cmd_echeances(None), 1)
        self.assertIn("non transmises", publier.RAPPORT.read_text())

    def test_verification(self):
        futur = datetime.now(posts.FUSEAU) + timedelta(days=1)
        self.post("mauvais", futur, pilier="actu",
                  linkedin={"texte": "x" * 3001, "medias": ["c.pdf"]},
                  instagram={"type": "carrousel", "legende": " ".join(["#a"] * 31), "medias": ["00.png", "absent.png"]})
        erreurs = posts.verifier(posts.charger(self.tmp / "mauvais"))
        self.assertTrue(any("sources" in e for e in erreurs))
        self.assertTrue(any("absent.png" in e for e in erreurs))

        self.post("mauvais2", futur, pilier="actu", sources=["https://exemple.org"],
                  linkedin={"texte": "x" * 3001, "medias": ["c.pdf"]},
                  instagram={"type": "carrousel", "legende": " ".join(["#a"] * 31), "medias": ["00.png"]})
        erreurs = posts.verifier(posts.charger(self.tmp / "mauvais2"))
        textes = " ".join(erreurs)
        for attendu in ("3000", "titre_document", "30 au maximum", "2 à 10"):
            self.assertIn(attendu, textes)

    def test_threads_texte_et_mini_fil(self):
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=1)
        d = self.post("t1", passe, threads={"texte": "Premier", "suite": ["Deux", "Trois"]})
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        creations = [kw["data"] for m, u, kw in self.api.appels if u.endswith("/threads") and m == "POST"]
        self.assertEqual([c["media_type"] for c in creations], ["TEXT", "TEXT", "TEXT"])
        self.assertNotIn("reply_to_id", creations[0])
        publies = [u for m, u, kw in self.api.appels if u.endswith("/threads_publish")]
        self.assertEqual(len(publies), 3)
        # chaque réponse s'accroche au post publié juste avant
        self.assertTrue(creations[1]["reply_to_id"].startswith("tp"))
        self.assertNotEqual(creations[1]["reply_to_id"], creations[2]["reply_to_id"])
        self.assertEqual(yaml.safe_load((d / "publie.yml").read_text())["threads"]["url"], "https://threads.net/@simeon/post/x")

    def test_threads_carrousel(self):
        passe = datetime.now(posts.FUSEAU) - timedelta(minutes=1)
        self.post("t2", passe, threads={"texte": "Images", "medias": ["00.png", "01.png"]})
        self.assertEqual(publier.cmd_publier(self.args()), 0)
        creations = [kw["data"] for m, u, kw in self.api.appels if u.endswith("/threads") and m == "POST"]
        self.assertEqual([c["media_type"] for c in creations], ["IMAGE", "IMAGE", "CAROUSEL"])
        self.assertEqual(creations[0]["is_carousel_item"], "true")

    def test_threads_limites(self):
        futur = datetime.now(posts.FUSEAU) + timedelta(days=1)
        self.post("t3", futur, threads={"texte": "x" * 501, "suite": ["", "y" * 501]})
        erreurs = " ".join(posts.verifier(posts.charger(self.tmp / "t3")))
        self.assertIn("501 / 500", erreurs)
        self.assertIn("réponse 1", erreurs)
        self.assertIn("réponse 2", erreurs)

    def test_saviez_vous_et_credits(self):
        futur = datetime.now(posts.FUSEAU) + timedelta(days=1)
        self.post("sv", futur, pilier="saviez-vous", threads={"texte": "x"},
                  credits=[{"fichier": "00.png", "auteur": "NASA"}])
        erreurs = " ".join(posts.verifier(posts.charger(self.tmp / "sv")))
        self.assertIn("citer ses sources", erreurs)
        self.assertIn("manque licence, lien", erreurs)

    def test_texte_linkedin(self):
        self.assertEqual(linkedin.texte_linkedin("a_b @moi #Bénin"), "a\\_b \\@moi {hashtag|\\#|Bénin}")


if __name__ == "__main__":
    unittest.main()
