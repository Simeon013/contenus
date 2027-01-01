-- Première installation : le jeton GitHub et les extensions du déclenchement (docs/installation.md,
-- « Heure de publication »). Déjà fait sur le projet actuel : ne pas relancer.
-- À coller dans Supabase › SQL Editor, après avoir remplacé COLLE_TON_JETON_ICI, puis lancer
-- outils/supabase/1_echeances.sql et 2_nouveau_declenchement.sql.

create extension if not exists pg_cron;
create extension if not exists pg_net;

-- Le jeton GitHub (droit « Actions » sur contenus seulement) va dans le coffre chiffré.
select vault.create_secret('COLLE_TON_JETON_ICI', 'github_publier');

-- Schéma privé : ses fonctions ne sont pas exposées par l'API publique de Supabase.
create schema if not exists prive;
revoke all on schema prive from public, anon, authenticated;
