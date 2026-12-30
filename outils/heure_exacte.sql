-- Lance le workflow « Publier » dans les créneaux de publication (docs/installation.md, « Heure de publication »).
-- À coller dans Supabase › SQL Editor, après avoir remplacé COLLE_TON_JETON_ICI.

create extension if not exists pg_cron;
create extension if not exists pg_net;

-- Le jeton GitHub (droit « Actions » sur contenus seulement) va dans le coffre chiffré.
select vault.create_secret('COLLE_TON_JETON_ICI', 'github_publier');

-- Schéma privé : la fonction n'est pas exposée par l'API publique de Supabase.
create schema if not exists prive;
revoke all on schema prive from public, anon, authenticated;

create or replace function prive.declencher_publication()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform net.http_post(
    url := 'https://api.github.com/repos/Simeon013/contenus/actions/workflows/publier.yml/dispatches',
    headers := jsonb_build_object(
      'Authorization', 'Bearer ' || (select decrypted_secret from vault.decrypted_secrets where name = 'github_publier'),
      'Accept', 'application/vnd.github+json',
      'Content-Type', 'application/json',
      'User-Agent', 'contenus-supabase-cron'
    ),
    body := '{"ref": "main", "inputs": {"essai": "false"}}'::jsonb
  );
end;
$$;

-- Toutes les 10 minutes dans les créneaux, du lundi au vendredi. Heures en UTC (Bénin = UTC+1) :
--   6 h-8 h 50 UTC  = 7 h-9 h 50 au Bénin (posts du matin, heure tirée entre 7 h 30 et 9 h 45)
--   11 h-12 h 50 UTC = 12 h-13 h 50 au Bénin (posts Threads, heure tirée entre 12 h et 13 h 45)
select cron.schedule('publier-matin', '*/10 6-8 * * 1-5', 'select prive.declencher_publication()');
select cron.schedule('publier-midi', '*/10 11-12 * * 1-5', 'select prive.declencher_publication()');
--   17 h-17 h 50 UTC = 18 h-18 h 50 au Bénin (vidéos du soir, ajouté le 30 décembre 2026)
select cron.schedule('publier-soir', '*/10 17 * * 1-5', 'select prive.declencher_publication()');
-- Week-end : samedi 10 h-11 h 50 au Bénin (9 h-10 h 50 UTC), dimanche 17 h-18 h 50 (16 h-17 h 50 UTC).
select cron.schedule('publier-samedi', '*/10 9-10 * * 6', 'select prive.declencher_publication()');
select cron.schedule('publier-dimanche', '*/10 16-17 * * 0', 'select prive.declencher_publication()');

-- Test immédiat : lance le workflow une fois (rien ne part si aucun post n'est à l'heure).
select prive.declencher_publication();
