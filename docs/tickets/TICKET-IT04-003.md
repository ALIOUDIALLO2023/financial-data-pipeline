# TICKET-IT04-003 - Construire les marts et les tests dbt

- **Itération :** IT-04
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT04-002

## Objectif

Publier des modèles marts adaptés aux analyses financières quotidiennes et vérifier les relations, la granularité et les règles de qualité avec les tests dbt.

## Modèles attendus

- `dim_asset` : une ligne par symbole avec nom et devise.
- `fct_daily_market_indicators` : une ligne par date et symbole avec prix, volume, indicateurs et valeur DGS10 disponible.

## Critères d'acceptation

- [x] `dim_asset` contient exactement une ligne par symbole et ses attributs descriptifs.
- [x] `fct_daily_market_indicators` conserve les 181 lignes au grain date-symbole.
- [x] La clé date-symbole de la table de faits est unique et non nulle.
- [x] La clé symbole de la table de faits référence `dim_asset` sans orphelin.
- [x] Les champs critiques de prix, rendement et date satisfont les tests `not_null` attendus; les valeurs manquantes d'indicateurs de fenêtre sont documentées et conservées.
- [x] `dbt build --project-dir dbt_project --profiles-dir dbt_project` réussit depuis la racine du dépôt.
- [x] Les relations source → staging → intermediate → marts sont visibles dans le graphe dbt.
- [x] Les tables et fichiers générés ne sont pas ajoutés au dépôt.

## Tests prévus

- Tests dbt `unique`, `not_null`, `relationships` et règles métier ciblées.
- Vérification du nombre de lignes et des trois actifs dans les marts.
- Exécution complète de `dbt build` et de la suite Python pour détecter les régressions.
- Vérification `git status` après génération des artefacts DuckDB/dbt.

## Fichiers attendus

- `dbt_project/models/marts/dim_asset.sql`
- `dbt_project/models/marts/fct_daily_market_indicators.sql`
- Fichiers YAML de documentation et tests associés.
- Rapport de validation IT-04.

## Résultat de validation

Validé le 2026-12-05 : `dbt build` réussit avec 19 éléments sur 19, dont 4 modèles et 15 tests. DuckDB confirme 181 lignes, trois actifs et aucun doublon date-symbole.