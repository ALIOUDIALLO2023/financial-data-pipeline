# Rapport de validation - IT-01

- **Date :** 2026-12-04
- **Validateur :** Mohamed Aliou Diallo
- **Version / commit :** À compléter
- **Statut final :** Validé

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Configuration des actifs | `config/assets.yml` | Chargé avec succès |
| Script d’ingestion | `src/` | Validé avec 181 lignes |
| Données Parquet brutes | `data/raw/daily_market_raw.parquet` | Validé |
| Données traitées | `data/processed/daily_market_processed.parquet` | 181 lignes validées |
| Quarantaine | `data/quarantine/` | 0 ligne rejetée |
| Tests | `tests/` | 18 tests réussis |

## Exécution réalisée

```powershell
python src/run_validation.py
python -m pytest -q
```

## Critères d’acceptation

| Critère | Résultat | Preuve |
|---|---|---|
| Chargeur des actifs | Validé | 5 tests passent |
| Période suffisante | Validé | Extraction limitée du 2025-01-02 au 2025-03-28 |
| Ligne unique date-symbole | Validé | 181 lignes et aucun doublon détecté |
| Colonnes normalisées | Validé | OHLC, volume, date et métadonnées présents |
| Données brutes conservées | Validé | Fichier ignoré par Git dans `data/raw/` |
| Tests verts | Validé | Suite complète : 18 tests réussis |

## Données de validation

- Période testée : 2025-01-02 à 2025-03-28
- Nombre d’actifs : 3
- Nombre de lignes : 181
- Nombre d’erreurs : 0
- Résultat des tests : 18 tests réussis

## Limites

- Période limitée à trois mois pour la validation initiale.
- Trois actifs seulement : XIU.TO, RY.TO et SPY.
- Les données économiques FRED ne sont pas encore intégrées.
- DuckDB et dbt ne sont pas encore appliqués aux données.

## Décision

- [x] Autoriser la fermeture
- [ ] Demander une correction
- [ ] Conserver pour l’itération suivante
