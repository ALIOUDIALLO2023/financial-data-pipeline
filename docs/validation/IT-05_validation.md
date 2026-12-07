# Rapport de validation - IT-05

- **Date :** 2026-12-06
- **Validateur :** Mohamed Aliou Diallo
- **Version ou commit :** À compléter
- **Statut final :** Validé techniquement; intégration en attente
- **Issue GitHub :** [#3 - Orchestrer le pipeline financier de bout en bout](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/3)

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Point d'entrée | `src/run_full_pipeline.py` | Deux exécutions réelles réussies |
| Tests d'orchestration | `tests/test_run_full_pipeline.py` | 12 tests ciblés réussis |
| Documentation d'usage | `README.md` | Commande unique et configuration documentées |
| Parquet marché et FRED | `data/raw/`, `data/processed/` | 606 lignes marché, 61 observations FRED |
| Tables DuckDB/dbt | `data/financial_data.duckdb` | 606 faits, 10 actifs |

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
| Commande unique et ordre des étapes | Validé | Deux lancements par `src/run_full_pipeline.py` |
| Réutilisation des modules existants | Validé | Fonctions IT-01 à IT-04 réutilisées |
| Arrêt et code non nul en cas d'erreur | Validé | Tests ciblés sur échecs des étapes et dbt |
| Tests sans réseau et sans secret | Validé | Appels externes simulés dans pytest |
| Exécution bout en bout jusqu'aux marts | Validé | `dbt debug` réussi et `dbt build` 19/19 |
| Deux exécutions sans doublons | Validé | 606 lignes après les deux passes, 0 doublon date-symbole |
| Suite pytest, `dbt debug` et `dbt build` réussis | Validé | 57 tests Python et 19/19 dbt |
| Secrets et artefacts générés exclus de Git | Validé | `git check-ignore` confirmé |

## Données de validation

- Période de démonstration : 2025-01-01 à 2025-03-31
- Nombre de lignes marché : 606
- Nombre de lignes macro-marché : 606
- Nombre de lignes avec indicateurs : 606
- Nombre de lignes de faits dbt : 606
- Nombre d'actifs : 10
- Nombre d'observations FRED : 61
- Nombre de lignes mises en quarantaine : 0
- Nombre de doublons date-symbole : 0
- Nombre d'erreurs : 0

## Anomalies

| ID | Description | Gravité | Action |
|---|---|---|---|
| IT05-003-01 | `dbt` n'était pas résolu lorsque Python était lancé directement depuis le venv. | Moyenne | Corrigé : l'orchestrateur résout dbt depuis l'environnement Python actif ou le PATH. |

## Décision

- [x] Autoriser la fermeture technique
- [ ] Demander une correction
- [ ] Conserver pour l'itération suivante

Le commit et l'intégration de la branche restent à renseigner après la Pull Request IT-05.