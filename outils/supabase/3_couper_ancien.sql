-- Étape 3 : met en pause l'ancien déclenchement (toutes les 10 minutes dans les créneaux).
-- Seulement après avoir vu des posts partir par le nouveau (docs/installation.md).
-- Les anciennes tâches sont gardées, inactives : retour_arriere.sql les réveille.
do $$
begin
  if not exists (select 1 from cron.job where jobname = 'publier-a-l-heure' and active) then
    raise exception 'Le nouveau déclenchement n''est pas actif : lancer d''abord 2_nouveau_declenchement.sql';
  end if;
end $$;

select cron.alter_job(jobid, active := false) from cron.job
 where command like '%prive.declencher_publication()%';

select jobname, schedule, active from cron.job order by active desc, jobname;
