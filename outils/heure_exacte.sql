-- Lance le workflow « Publier » à l'heure exacte (voir docs/installation.md, « Heure exacte »).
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

-- Heures en UTC : 7 h 16 et 11 h 16 UTC = 8 h 16 et 12 h 16 au Bénin, du lundi au vendredi.
select cron.schedule('publier-8h16', '16 7 * * 1-5', 'select prive.declencher_publication()');
select cron.schedule('publier-12h16', '16 11 * * 1-5', 'select prive.declencher_publication()');

-- Test immédiat : lance le workflow une fois (rien ne part si aucun post n'est à l'heure).
select prive.declencher_publication();
