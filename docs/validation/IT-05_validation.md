# Rapport de validation - IT-05

- **Date :** À compléter
- **Validateur :** Mohamed Aliou Diallo
- **Version ou commit :** À compléter
- **Statut final :** En attente
- **Issue GitHub :** [#3 - Orchestrer le pipeline financier de bout en bout](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/3)

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Point d'entrée | `src/run_full_pipeline.py` | À vérifier |
| Tests d'orchestration | `tests/test_run_full_pipeline.py` | À vérifier |
| Documentation d'usage | `README.md` | À vérifier |
| Parquet marché et FRED | `data/raw/`, `data/processed/` | À vérifier |
| Tables DuckDB/dbt | `data/financial_data.duckdb` | À vérifier |

## Exécution prévue

Depuis la racine du dépôt, après configuration de `.env` :

```powershell
python src/run_full_pipeline.py
python -m pytest -q
dbt build --project-dir dbt_project --profiles-dir dbt_project
```

## Critères d'acceptation

| Critère | Résultat | Preuve |
|---|---|---|
| Commande unique et ordre des étapes | À vérifier | À compléter |
| Réutilisation des modules existants | À vérifier | À compléter |
| Arrêt et code non nul en cas d'erreur | À vérifier | À compléter |
| Tests sans réseau et sans secret | À vérifier | À compléter |
| Exécution bout en bout jusqu'aux marts | À vérifier | À compléter |
| Deux exécutions sans doublons | À vérifier | À compléter |
| Suite pytest, `dbt debug` et `dbt build` réussis | À vérifier | À compléter |
| Secrets et artefacts générés exclus de Git | À vérifier | À compléter |

## Données de validation

- Nombre de lignes marché : À vérifier
- Nombre de lignes macro-marché : À vérifier
- Nombre de lignes avec indicateurs : À vérifier
- Nombre de lignes de faits dbt : À vérifier
- Nombre d'actifs : À vérifier
- Nombre d'erreurs : À vérifier

## Anomalies

| ID | Description | Gravité | Action |
|---|---|---|---|
| | | | |

## Décision

- [ ] Autoriser la fermeture technique
- [ ] Demander une correction
- [ ] Conserver pour l'itération suivante