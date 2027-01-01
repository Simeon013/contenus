-- Retour en arrière, à tout moment : l'ancien déclenchement repart, le nouveau s'arrête.
-- La table et les fonctions restent en place, sans effet sur la publication.
select cron.alter_job(jobid, active := true) from cron.job
 where command like '%prive.declencher_publication()%';

select cron.unschedule(jobid) from cron.job where jobname = 'publier-a-l-heure';

select jobname, schedule, active from cron.job order by active desc, jobname;
