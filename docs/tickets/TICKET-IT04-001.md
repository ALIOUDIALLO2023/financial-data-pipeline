# TICKET-IT04-001 - Déclarer la source Parquet et configurer DuckDB

- **Itération :** IT-04
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** IT-03 intégré dans `main`

## Objectif

Configurer dbt-duckdb pour lire `data/processed/market_indicators.parquet` comme source externe et utiliser une base DuckDB locale sans dépendre de chemins absolus propres à une machine.

## Critères d'acceptation

- [x] Le profil dbt sélectionne l'adaptateur DuckDB et une base locale sous `data/`.
- [x] Le chemin du profil et du fichier source est résolu de façon reproductible depuis la racine du dépôt.
- [x] `dbt debug --project-dir dbt_project --profiles-dir dbt_project` réussit.
- [x] La source dbt est documentée avec son grain date-symbole et ses colonnes principales.
- [x] Un modèle ou une commande de vérification peut lire le Parquet sans étape de copie manuelle.
- [x] Les chemins ne contiennent aucun nom d'utilisateur ou répertoire absolu local.
- [x] La base DuckDB, `target/`, `logs/` et `dbt_packages/` sont ignorés par Git.

## Tests prévus

- Exécuter `dbt debug` depuis la racine du dépôt.
- Exécuter `dbt source freshness` seulement si une politique de fraîcheur est définie; sinon vérifier la source par un modèle de staging minimal.
- Vérifier le nombre de lignes lu et les trois symboles attendus.
- Confirmer avec Git que la base générée et les artefacts dbt sont ignorés.

## Fichiers attendus

- `dbt_project/profiles.yml`
- `dbt_project/models/sources.yml`
- `dbt_project/dbt_project.yml`
- `.gitignore` ou `dbt_project/.gitignore` si un ajustement est nécessaire

## Résultat de validation

Validé le 2026-12-05 : `dbt debug` réussit avec dbt 1.12.8 et dbt-duckdb 1.11.1. La source Parquet est lue avec un chemin relatif et la base locale est ignorée par Git.