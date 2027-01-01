"""Le déclenchement à l'heure, de bout en bout : le vrai SQL de outils/supabase/ dans un PostgreSQL
jetable, le vrai outils/publier.py, et GitHub et les réseaux simulés. Rien ne sort de la machine.

    TEST_PG="host=/tmp/pg user=postgres dbname=postgres" python -m unittest discover tests

Sans TEST_PG (comme dans le workflow « Vérifier »), ces tests sont sautés. La base donnée est
effacée : ne jamais mettre celle de Supabase.
"""

import json
import os
import subprocess
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_publication as tp  # noqa: E402
from test_publication import posts, publier  # noqa: E402

PG = os.environ.get("TEST_PG")
SQL = Path(__file__).resolve().parent.parent / "outils" / "supabase"

# Ce que Supabase fournit : pg_cron, pg_net, le coffre, et l'existant du projet.
DECOR = """
drop schema if exists app, prive, net, vault, cron, public cascade;
create schema public; create schema app; create schema prive; create schema net; create schema vault; create schema cron;
do $$ begin create role anon; create role authenticated; create role service_role; exception when duplicate_object then null; end $$;
create table app.publications (dossier text, reseau text, url text, publie_le timestamptz default now(), primary key (dossier, reseau));
create function public.noter_publication(p_dossier text, p_reseau text, p_url text) returns void language sql as
  $$ insert into app.publications (dossier, reseau, url) values (p_dossier, p_reseau, p_url) $$;
create view vault.decrypted_secrets as select 'github_publier' as name, 'faux' as decrypted_secret;
create table net.appels (id bigserial primary key, url text, body jsonb);
create table net._http_response (id bigint, status_code int, timed_out boolean, error_msg text);
create function net.http_post(url text, headers jsonb, body jsonb) returns bigint language sql as
  $$ insert into net.appels (url, body) values (url, body) returning id $$;
create table cron.job (jobid bigserial primary key, jobname text unique, schedule text, command text, active boolean default true);
create function cron.schedule(n text, s text, c text) returns bigint language sql as $$
  insert into cron.job (jobname, schedule, command) values (n, s, c)
  on conflict (jobname) do update set schedule = excluded.schedule, command = excluded.command returning jobid $$;
create function cron.unschedule(i bigint) returns boolean language sql as $$ delete from cron.job where jobid = i returning true $$;
create function cron.alter_job(job_id bigint, active boolean) returns void language sql as
  $$ update cron.job set active = alter_job.active where jobid = job_id $$;
select cron.schedule('publier-matin', '*/10 6-8 * * 1-5', 'select prive.declencher_publication()');
select cron.schedule('publier-soir', '*/10 17 * * 1-5', 'select prive.declencher_publication()');
"""


def sql(texte):
    r = subprocess.run(["psql", PG, "-qAtX", "-v", "ON_ERROR_STOP=1"], input=texte, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


@unittest.skipUnless(PG, "demande un PostgreSQL jetable (TEST_PG)")
class TestDeclenchement(tp.Base):
    def setUp(self):
        super().setUp()
        sql(DECOR)
        sql((SQL / "1_echeances.sql").read_text())
        sql((SQL / "1_echeances.sql").read_text())  # peut être relancé
        self.api.rpc = self.rpc
        self.version = 1000
        p = mock.patch.object(publier, "version_du_depot", lambda: self.version)
        p.start()
        self.addCleanup(p.stop)

    def rpc(self, fonction, p):
        args = ", ".join(f"{k} => $q${v if isinstance(v, (str, int)) else json.dumps(v)}$q$" for k, v in p.items())
        sortie = sql(f"select to_jsonb(public.{fonction}({args}))")
        return tp.Reponse(json.loads(sortie) if sortie else None)

    # -- les acteurs
    def cron(self):
        """Un passage de pg_cron. Vrai s'il a lancé « Publier »."""
        r = sql("select prive.publier_si_besoin()")
        if r:
            sql(f"insert into net._http_response values ({r}, 204, false, null)")
        return bool(r)

    def workflow(self, essai=False):
        """Le workflow « Publier » : publier, puis transmettre les échéances."""
        code = publier.cmd_publier(self.args(essai))
        if not essai:
            self.version += 1
            publier.cmd_echeances(None)
        return code

    def attendre(self, minutes):
        sql(f"update app.echeances set lance_le = lance_le - interval '{minutes} minutes'")

    def prevoir(self, nom, minutes, **donnees):
        d = self.post(nom, datetime.now(posts.FUSEAU) + timedelta(minutes=minutes), **(donnees or {"linkedin": {"texte": nom}}))
        publier.cmd_echeances(None)
        return d

    def partis(self):
        return len(self.envois_a("/rest/posts"))

    # -- les cas
    def test_aucun_post_du(self):
        self.prevoir("demain", 60)
        self.assertFalse(self.cron())
        self.assertEqual(sql("select count(*) from net.appels"), "0")

    def test_post_du(self):
        self.prevoir("du", -1)
        self.assertTrue(self.cron())
        self.assertEqual(json.loads(sql("select body from net.appels")), {"ref": "main", "inputs": {"essai": "false"}})
        self.assertIn("/Simeon013/contenus/actions/workflows/publier.yml/dispatches", sql("select url from net.appels"))
        self.assertFalse(self.cron(), "pas de second lancement pendant que le premier tourne")
        self.assertEqual(self.workflow(), 0)
        self.attendre(60)
        self.assertFalse(self.cron(), "publié : plus rien à lancer")
        self.assertEqual(self.partis(), 1)

    def test_deux_posts_a_la_meme_heure(self):
        self.prevoir("un", -1)
        self.prevoir("deux", -1)
        self.assertTrue(self.cron())
        self.assertFalse(self.cron())
        self.workflow()
        self.assertEqual(self.partis(), 2)
        self.assertEqual(sql("select count(*) from net.appels"), "1", "un seul lancement pour les deux")
        self.assertEqual(sql("select count(*) from app.echeances"), "0")

    def test_echec_puis_relance(self):
        self.prevoir("echec", -1, linkedin={"texte": "x"}, threads={"texte": "x"})
        self.assertTrue(self.cron())
        with mock.patch.object(tp.threads, "publier", side_effect=tp.threads.ErreurThreads("panne")):
            self.assertEqual(self.workflow(), 1)
        self.attendre(20)
        self.assertFalse(self.cron(), "trop tôt")
        self.attendre(10)
        self.assertTrue(self.cron(), "relancé après 30 minutes")
        self.assertEqual(self.workflow(), 0)
        self.assertEqual(self.partis(), 1, "LinkedIn, déjà parti, ne repart pas")
        self.assertEqual(sql("select count(*) from app.echeances"), "0")

    def test_github_refuse_le_lancement(self):
        self.prevoir("refus", -1)
        self.assertTrue(self.cron())
        sql("update net._http_response set status_code = 503")
        self.assertTrue(self.cron(), "relancé au passage suivant, sans attendre 30 minutes")
        self.assertFalse(self.cron())

        self.assertEqual(sql("select lancements from app.echeances"), "1", "un refus ne compte pas")

    def test_relances_espacees(self):
        self.prevoir("bloque", -1)
        self.assertTrue(self.cron())
        for _ in range(3):
            self.attendre(30)
            self.assertTrue(self.cron())
        self.attendre(170)
        self.assertFalse(self.cron(), "après trois relances, une toutes les 3 heures")
        self.attendre(10)
        self.assertTrue(self.cron())

    def test_workflow_jamais_arrive(self):
        self.prevoir("perdu", -1)
        self.assertTrue(self.cron())
        self.attendre(30)
        self.assertTrue(self.cron())

    def changer(self, d, minutes):
        donnees = tp.yaml.safe_load((d / "post.yml").read_text())
        donnees["date"] = (datetime.now(posts.FUSEAU) + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M")
        (d / "post.yml").write_text(tp.yaml.safe_dump(donnees))
        publier.cmd_echeances(None)

    def test_heure_modifiee(self):
        d = self.prevoir("bouge", -1)
        self.changer(d, 60)
        self.assertFalse(self.cron(), "repoussé : ne part plus à l'ancienne heure")
        self.changer(d, -1)
        self.assertTrue(self.cron(), "avancé : part à la nouvelle heure")
        self.changer(d, 60)
        self.changer(d, -2)
        self.assertTrue(self.cron(), "une nouvelle heure se déclenche même après un lancement")
        self.workflow()
        self.assertEqual(self.partis(), 1)

    def test_texte_modifie_garde_le_suivi(self):
        self.prevoir("texte", -1)
        self.assertTrue(self.cron())
        publier.cmd_echeances(None)
        self.assertFalse(self.cron())

    def test_post_annule(self):
        d = self.prevoir("annule", -1)
        tp.shutil.rmtree(d)
        publier.cmd_echeances(None)
        self.assertFalse(self.cron())

    def test_liste_en_retard_ignoree(self):
        self.prevoir("nouveau", 60)
        self.version -= 10  # un workflow parti d'un état plus ancien de main finit après
        with mock.patch.object(posts, "tous", lambda: []):
            self.assertEqual(publier.cmd_echeances(None), 0)
        self.assertEqual(sql("select dossier from app.echeances"), "nouveau")

    def test_horloge_en_avance_ne_bloque_pas(self):
        self.version = 99999999999
        self.prevoir("a", 60)
        sql("update app.echeances_etat set version = version - 1")
        self.version = int(datetime.now().timestamp())
        self.prevoir("b", 60)
        self.assertEqual(sql("select count(*) from app.echeances"), "2")

    def test_push_de_la_trace_perdu(self):
        d = self.prevoir("trace", -1)
        self.cron()
        publier.cmd_publier(self.args())
        (d / "publie.yml").unlink()  # push refusé, et les échéances n'ont pas été transmises
        self.attendre(30)
        self.assertTrue(self.cron())
        self.assertEqual(self.workflow(), 0)
        self.assertEqual(self.partis(), 1)
        self.assertTrue((d / "publie.yml").exists())

    def test_ancien_et_nouveau_ensemble(self):
        self.prevoir("double", -1)
        self.assertTrue(self.cron())
        self.workflow()  # lancé par le nouveau
        self.workflow()  # lancé par l'ancien, mis en file derrière
        self.assertEqual(self.partis(), 1)

    def test_apres_24_h(self):
        self.prevoir("vieux", -25 * 60)
        self.assertFalse(self.cron())
        self.assertEqual(self.workflow(), 1, "le passage de secours le signale")
        self.assertEqual(self.partis(), 0)

    def test_essai_n_ecrit_rien(self):
        d = self.prevoir("essai", -1)
        self.cron()
        self.assertEqual(self.workflow(essai=True), 0)
        self.assertEqual(self.partis(), 0)
        self.assertFalse((d / "publie.yml").exists())
        self.assertEqual(sql("select count(*) from app.echeances"), "1")
        self.assertEqual(sql("select count(*) from app.publications"), "0")

    def test_etapes_et_retour(self):
        etat = lambda: sql("select string_agg(jobname, ' ' order by jobname) from cron.job where active")  # noqa: E731
        with self.assertRaisesRegex(RuntimeError, "pas actif"):
            sql((SQL / "3_couper_ancien.sql").read_text())
        self.assertEqual(etat(), "publier-matin publier-soir")
        sql((SQL / "2_nouveau_declenchement.sql").read_text())
        self.assertEqual(etat(), "publier-a-l-heure publier-matin publier-soir")
        sql((SQL / "3_couper_ancien.sql").read_text())
        self.assertEqual(etat(), "publier-a-l-heure")
        sql((SQL / "retour_arriere.sql").read_text())
        self.assertEqual(etat(), "publier-matin publier-soir")

    def test_droits(self):
        for f in ("public.synchroniser_echeances(jsonb,bigint)", "public.noter_envoi(text,text,jsonb)", "public.envois_connus()"):
            self.assertEqual(sql(f"select has_function_privilege('anon', '{f}', 'execute'), has_function_privilege('service_role', '{f}', 'execute')"), "f|t")


if __name__ == "__main__":
    unittest.main()
