# Rapport de validation - IT-06

- **Date :** 2026-12-07
- **Statut final :** Validé
- **Commit du workflow :** `687d541`

## Exécutions GitHub Actions

| Événement | Commit | Résultat | Preuve |
|---|---|---|---|
| Push sur `main` | `5b137b1` | Réussi | [Exécution 47742495035](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/actions/runs/47742495035) |
| Pull request | `9796517` | Réussi | [Exécution 47742135784](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/actions/runs/47742135784) |

Dans les deux exécutions, les étapes pytest, génération des données synthétiques, `dbt debug` et `dbt build` ont réussi sous Windows avec Python 3.12.

## Vérification locale après déplacement

- Python 3.12.5 et les lanceurs `pip` et `dbt` fonctionnent depuis le nouvel environnement `.venv` sur `C:`.
- `python -m pip check` ne signale aucune dépendance incohérente.
- La suite pytest réussit avec 57 tests et `dbt debug` confirme la connexion DuckDB.
- Le `dbt build` local n'a pas été relancé dans le cadre de cette vérification ; sa réussite est attestée par les exécutions CI ci-dessus.

## Critères et limites

| Critère | Résultat | Preuve |
|---|---|---|
| Pull requests et changements de `main` | Validé | Déclencheurs du workflow et deux exécutions réussies |
| Tests Python et modèles dbt | Validé | Étapes pytest, `dbt debug` et `dbt build` réussies sur les deux exécutions |
| Données de test déterministes | Validé | Étape de génération synthétique réussie |
| Exécution planifiée | Configurée | Cron du lundi au vendredi à 14 h UTC ; exécution planifiée non vérifiée ici |

Les pushes sur une branche sans pull request ne déclenchent pas ce workflow. Les données synthétiques ne démontrent ni la disponibilité des API externes ni une ingestion réelle. La protection de branche et l'obligation du check n'ont pas été vérifiées dans le cadre de cette validation.

## Décision

IT-06 est validée pour le périmètre défini : contrôles CI sur pull requests et changements de `main`. Les limites ci-dessus restent applicables.