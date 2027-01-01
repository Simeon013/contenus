-- Étape 1 : la table des heures de publication et ses fonctions.
-- Sans effet sur la publication : rien n'est lancé, l'ancien déclenchement continue seul.
-- À coller dans Supabase › SQL Editor. Peut être relancé sans risque.
-- Ordre des étapes et retour en arrière : docs/installation.md, « Heure de publication ».

-- L'heure de chaque post validé (dans main) qui a encore un réseau à publier.
-- Remplie par outils/publier.py echeances, jamais à la main.
create table if not exists app.echeances (
  dossier text primary key,
  quand timestamptz not null,
  lance_le timestamptz,               -- dernier lancement de « Publier » pour ce post
  lancements int not null default 0,
  requete bigint                      -- sa réponse : net._http_response.id
);
alter table app.echeances enable row level security;

-- L'état de main que la table reflète (date de son dernier commit).
create table if not exists app.echeances_etat (
  id int primary key default 1 check (id = 1),
  version bigint not null,
  maj timestamptz not null default now()
);
alter table app.echeances_etat enable row level security;

-- Ce que publie.yml note (id, url, date), pour pouvoir le rétablir si son push échoue.
alter table app.publications add column if not exists infos jsonb;

-- Remplace la liste entière : un post modifié, déplacé, annulé ou publié est à jour d'un coup.
-- Deux workflows peuvent finir dans le désordre : une liste plus ancienne que la dernière est ignorée.
create or replace function public.synchroniser_echeances(p_liste jsonb, p_version bigint)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v bigint := least(p_version, extract(epoch from now())::bigint);  -- une horloge en avance ne bloque pas la suite
begin
  perform pg_advisory_xact_lock(hashtext('app.echeances'));
  if exists (select 1 from app.echeances_etat where version > v) then return false; end if;
  insert into app.echeances_etat (id, version) values (1, v)
    on conflict (id) do update set version = excluded.version, maj = now();
  delete from app.echeances where dossier not in (select e->>'dossier' from jsonb_array_elements(p_liste) e);
  insert into app.echeances as t (dossier, quand)
    select e->>'dossier', (e->>'quand')::timestamptz from jsonb_array_elements(p_liste) e
    on conflict (dossier) do update
      set quand = excluded.quand, lance_le = null, lancements = 0, requete = null
      where t.quand <> excluded.quand;  -- une nouvelle heure se déclenche de nouveau ; la même garde son suivi
  return true;
end $$;

-- Un réseau vient de partir : noté tout de suite, avant même publie.yml dans main.
create or replace function public.noter_envoi(p_dossier text, p_reseau text, p_infos jsonb)
returns void language sql security definer set search_path = '' as $$
  insert into app.publications (dossier, reseau, url, infos) values (p_dossier, p_reseau, p_infos->>'url', p_infos)
  on conflict (dossier, reseau) do update set url = excluded.url, infos = excluded.infos, publie_le = now();
$$;

-- Tout ce qui est parti, { dossier: { réseau: infos } } : relu avant chaque publication.
create or replace function public.envois_connus()
returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_object_agg(dossier, reseaux), '{}'::jsonb) from (
    select dossier, jsonb_object_agg(reseau, coalesce(infos, jsonb_build_object('url', url,
             'date', to_char(publie_le at time zone 'Africa/Porto-Novo', 'YYYY-MM-DD HH24:MI')))) as reseaux
      from app.publications group by dossier) t;
$$;

-- Lance « Publier » seulement si un post est arrivé à son heure. Un lancement suffit pour
-- tous les posts dus. Pas parti : on relance après 30 minutes, trois fois, puis toutes les
-- 3 heures, pour qu'un post bloqué ne mange pas les minutes GitHub. Si GitHub a refusé la
-- demande (rien n'a tourné), on recommence dès le passage suivant, sans la compter. Après
-- 24 h, publier.py refuse le post (date à changer) : on arrête, le secours le signale.
create or replace function prive.publier_si_besoin()
returns bigint language plpgsql security definer set search_path = '' as $$
declare dus text[]; r bigint;
begin
  with etat as (
    select d.dossier, exists (select 1 from net._http_response h
             where h.id = d.requete and coalesce(h.status_code, 0) not between 200 and 299) as refuse
      from app.echeances d),
  lances as (
    update app.echeances e set lance_le = now(), requete = null,
           lancements = e.lancements + case when etat.refuse then 0 else 1 end
      from etat
     where etat.dossier = e.dossier and e.quand <= now() and e.quand > now() - interval '24 hours'
       and (e.lance_le is null or etat.refuse
            or e.lance_le < now() - case when e.lancements <= 3 then interval '29 minutes' else interval '179 minutes' end)
    returning e.dossier)
  select array_agg(dossier) into dus from lances;
  if dus is null then return null; end if;

  r := net.http_post(
    url := 'https://api.github.com/repos/Simeon013/contenus/actions/workflows/publier.yml/dispatches',
    headers := jsonb_build_object(
      'Authorization', 'Bearer ' || (select decrypted_secret from vault.decrypted_secrets where name = 'github_publier'),
      'Accept', 'application/vnd.github+json', 'Content-Type', 'application/json', 'User-Agent', 'contenus-supabase-cron'),
    body := '{"ref": "main", "inputs": {"essai": "false"}}'::jsonb);
  update app.echeances set requete = r where dossier = any(dus);
  return r;
end $$;

revoke all on function public.synchroniser_echeances(jsonb, bigint) from public, anon, authenticated;
revoke all on function public.noter_envoi(text, text, jsonb) from public, anon, authenticated;
revoke all on function public.envois_connus() from public, anon, authenticated;
revoke all on function prive.publier_si_besoin() from public, anon, authenticated;
grant execute on function public.synchroniser_echeances(jsonb, bigint) to service_role;
grant execute on function public.noter_envoi(text, text, jsonb) to service_role;
grant execute on function public.envois_connus() to service_role;

notify pgrst, 'reload schema';  -- l'API voit les nouvelles fonctions tout de suite
