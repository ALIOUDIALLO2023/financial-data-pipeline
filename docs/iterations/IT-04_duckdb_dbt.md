# IT-04 - Stockage analytique DuckDB et modèles dbt

- **Statut :** Validé
- **Durée cible :** 3 à 5 jours
- **Date de début :** 2026-12-04
- **Date de fin :** 2026-12-05
- **Branche :** `feature/IT-04-duckdb-dbt`

## Objectif métier

Mettre à disposition une couche analytique reproductible dans DuckDB, construite avec dbt à partir de la table Parquet validée par IT-03. Les modèles doivent exposer une table de faits quotidienne par actif et une dimension d'actifs, avec des contrôles de qualité exécutés à chaque construction.

## Périmètre

- Déclarer `data/processed/market_indicators.parquet` comme source dbt DuckDB sans recopier manuellement les données.
- Construire un modèle staging en vue, avec schéma explicite et types contrôlés.
- Construire un modèle intermédiaire au grain date-symbole.
- Construire les marts `dim_asset` et `fct_daily_market_indicators`.
- Ajouter les tests dbt de clés, valeurs obligatoires, relations et cardinalité attendue.
- Configurer les chemins du profil et de la base sans chemins absolus propres à une machine.
- Valider la construction complète avec `dbt build`.

## Données d'entrée

- `data/processed/market_indicators.parquet` : 181 lignes, 21 colonnes, trois symboles (`XIU.TO`, `RY.TO`, `SPY`).
- Le fichier est produit par IT-03 et ignoré par Git.

## Modèles cibles

- `stg_market_indicators` : vue de staging, typée et à colonnes explicites.
- `int_market_indicators` : table intermédiaire au grain unique date-symbole.
- `dim_asset` : dimension avec une ligne par symbole et ses attributs stables.
- `fct_daily_market_indicators` : table de faits avec une ligne par symbole et date.

## Livrables attendus

- Source Parquet documentée sous `dbt_project/models/sources.yml`.
- Modèles SQL sous `dbt_project/models/staging/`, `intermediate/` et `marts/`.
- Tests et documentation dbt associés aux modèles.
- `docs/decisions/ADR-IT04-001.md`.
- Rapport de validation IT-04.
- Base DuckDB locale générée sous `data/` et ignorée par Git.

## Hors périmètre

- Orchestration de bout en bout et automatisation planifiée (IT-05).
- GitHub Actions et CI (IT-06).
- Connexion Power BI ou tableaux de bord.
- Ajout de nouvelles sources de données.

## Risques

- Résolution incorrecte du chemin relatif vers le fichier Parquet.
- Incompatibilité entre les versions dbt-core et dbt-duckdb.
- Changement involontaire du grain ou perte de lignes dans une couche.
- Types temporels ou valeurs nulles mal interprétés à la lecture Parquet.
- Ajout accidentel de la base DuckDB générée au dépôt.

## Critères d'acceptation

- [x] `dbt debug` valide le projet et la connexion DuckDB depuis les commandes documentées.
- [x] La source Parquet est lisible sans chemin absolu spécifique à la machine.
- [x] Les couches staging, intermediate et marts se construisent avec `dbt build`.
- [x] La table de faits conserve les 181 lignes et le grain unique date-symbole.
- [x] `dim_asset` contient les trois symboles attendus, sans doublons.
- [x] Les tests `not_null`, `unique`, `relationships` et les tests métier ciblés passent.
- [x] Les noms, types et descriptions des colonnes sont documentés dans dbt.
- [x] La base DuckDB générée et les artefacts dbt restent ignorés par Git.

## Ordre de réalisation

1. TICKET-IT04-001 - Source Parquet et configuration DuckDB.
2. TICKET-IT04-002 - Modèles staging et intermediate.
3. TICKET-IT04-003 - Marts et tests dbt.