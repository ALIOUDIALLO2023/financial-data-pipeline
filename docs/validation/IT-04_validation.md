# Rapport de validation - IT-04

- **Date :** 2026-12-05
- **Validateur :** Mohamed Aliou Diallo
- **Version ou commit :** À compléter
- **Statut final :** Validé techniquement

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Source et configuration DuckDB | `dbt_project/profiles.yml`, `dbt_project/models/sources.yml` | Validé |
| Modèles staging et intermediate | `dbt_project/models/staging/`, `dbt_project/models/intermediate/` | Validé |
| Modèles marts | `dbt_project/models/marts/` | Validé |
| Tests et documentation dbt | `dbt_project/models/` | 15 tests dbt passent |
| Base DuckDB locale | `data/financial_data.duckdb` | 181 lignes, 3 actifs |

## Exécution prévue

Depuis la racine du dépôt :

```powershell
dbt debug --project-dir dbt_project --profiles-dir dbt_project
dbt build --project-dir dbt_project --profiles-dir dbt_project
python -m pytest -q
```

## Critères d'acceptation

| Critère | Résultat | Preuve |
|---|---|---|
| Connexion DuckDB et projet dbt valides | Validé | `dbt debug` réussi |
| Source Parquet accessible sans chemin local absolu | Validé | `external_location` relatif |
| Modèles staging, intermediate et marts construits | Validé | 4 modèles construits |
| Table de faits : 181 lignes, clé date-symbole unique | Validé | 181 lignes, 0 doublon |
| Dimension : trois symboles sans doublon | Validé | 3 lignes, 3 symboles |
| Tests de schéma, relations et règles métier verts | Validé | 15 tests dbt passent |
| Base et artefacts générés ignorés par Git | Validé | `git check-ignore` confirmé |
| Suite Python complète réussie | Validé | 45 tests passent |

## Données de validation

- Source : `data/processed/market_indicators.parquet`
- Nombre de lignes source : 181 (attendu)
- Nombre de lignes de faits : 181
- Nombre de symboles dans la dimension : 3
- Nombre d'échecs dbt : 0

## Anomalies

| ID | Description | Gravité | Action |
|---|---|---|---|
| | | | |

## Décision

- [x] Autoriser la fermeture technique
- [ ] Demander une correction
- [ ] Conserver pour l'itération suivante

La fusion Git et le numéro de commit restent à renseigner après revue et intégration de la branche.