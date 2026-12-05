# Rapport de validation - IT-02

- **Date :** 2026-12-04
- **Validateur :** Mohamed Aliou Diallo
- **Version ou commit :** À compléter
- **Statut final :** Validé

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Série FRED brute | `data/raw/fred/dgs10.parquet` | 61 lignes validées |
| Script FRED | `src/ingest_fred.py` | Validé |
| Fusion | `src/merge_macro_market.py` | 181 lignes conservées |
| Table finale | `data/processed/macro_market.parquet` | 181 lignes, 13 colonnes |
| Tests | `tests/test_ingest_fred.py`, `tests/test_merge_macro_market.py` | 27 tests passent actuellement |

## Exécution prévue

```powershell
python src/ingest_fred.py
python src/merge_macro_market.py
python -m pytest -q
```

## Critères d’acceptation

| Critère | Résultat | Preuve |
|---|---|---|
| Clé FRED sécurisée | Validé | `.env` est ignoré par Git |
| Série DGS10 valide | Validé | 61 lignes du 2025-01-02 au 2025-03-31 |
| Aucun doublon | Validé | Aucun doublon détecté |
| Fusion sans fuite future | Validé | Les tests utilisent une direction rétrograde |
| Toutes les lignes marché conservées | Validé | 181 lignes avant et après fusion |
| Sorties ignorées par Git | Validé | `.env`, FRED brut et `macro_market.parquet` sont ignorés |
| Tests verts | Validé | 27 tests passent |

## Données de validation

- Période testée : 2025-01-02 à 2025-03-31
- Nombre de lignes FRED : 61
- Nombre de lignes marché : 181
- Nombre de lignes finales : 181
- Nombre d’erreurs : 0

## Anomalies

| ID | Description | Gravité | Action |
|---|---|---|---|
| | | | |

## Décision

- [x] Autoriser la fermeture
- [ ] Demander une correction
- [ ] Conserver pour l’itération suivante
