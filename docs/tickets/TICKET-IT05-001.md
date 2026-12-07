# TICKET-IT05-001 - Orchestrer les étapes existantes

- **Itération :** IT-05
- **Statut :** Validé localement; intégration en attente
- **Priorité :** Haute
- **Dépendances :** IT-01 à IT-04 intégrées dans `main`
- **Issue GitHub :** [#4 - Orchestrer les étapes existantes](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/4)

## Objectif

Créer un point d'entrée unique qui coordonne les modules d'ingestion, de validation, de fusion, de calcul des indicateurs et de construction dbt dans l'ordre convenu.

## Étapes à orchestrer

- Charger les actifs avec `src.load_assets`.
- Collecter les données avec `src.ingest_market_data.fetch_assets`.
- Valider et exporter avec `src.export_market_data.export_market_data`.
- Collecter `DGS10` avec `src.ingest_fred.run_fred_ingestion`.
- Fusionner avec `src.merge_macro_market.export_macro_market`.
- Calculer et exporter avec `src.compute_indicators.compute_indicators`.
- Exécuter `dbt debug` et `dbt build` avec le répertoire de travail correct.

## Critères d'acceptation

- [x] Le point d'entrée est `src/run_full_pipeline.py` et peut être lancé depuis la racine du dépôt.
- [x] Les étapes sont appelées dans l'ordre documenté et réutilisent les fonctions existantes.
- [x] Les chemins d'entrée et de sortie viennent des paramètres/configuration partagés, sans chemin absolu local.
- [x] Une étape échouée empêche l'exécution des suivantes.
- [x] Les erreurs identifient l'étape en échec et se terminent avec un code de sortie non nul.
- [x] `dbt debug` et `dbt build` sont exécutés avec `dbt_project` et `profiles` configurés.
- [x] Une exécution réussie retourne ou affiche un résumé concis des lignes produites et des sorties.

## Tests prévus

- Remplacer chaque frontière externe et chaque étape par un mock et vérifier l'ordre des appels.
- Vérifier qu'une exception dans une étape empêche les suivantes.
- Vérifier les paramètres et chemins transmis aux modules existants.
- Vérifier le code de sortie du point d'entrée en cas d'erreur.

## Fichiers attendus

- `src/run_full_pipeline.py`
- `tests/test_run_full_pipeline.py`

## Résultat de validation

Validé localement le 2026-12-06 : 6 tests ciblés et 51 tests dans la suite complète passent. Les tests simulent les frontières réseau et dbt; la démonstration réelle avec les API et les fichiers locaux reste couverte par TICKET-IT05-003.