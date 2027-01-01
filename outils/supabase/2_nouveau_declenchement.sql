-- Étape 2 : le nouveau déclenchement, à côté de l'ancien (qui reste actif).
-- À lancer une fois la pull request fusionnée et la table remplie (docs/installation.md).
-- Toutes les 5 minutes de 7 h à 21 h 55 au Bénin (6 h-20 h 55 UTC), tous les jours.
-- La vérification se fait dans Supabase : elle ne coûte aucune minute GitHub.
select cron.schedule('publier-a-l-heure', '*/5 6-20 * * *', 'select prive.publier_si_besoin()');
