# Rapport de validation - IT-03

- **Date :** 2026-12-04
- **Validateur :** Mohamed Aliou Diallo
- **Version ou commit :** À compléter
- **Statut final :** Validé techniquement

## Livrables vérifiés

| Livrable | Emplacement | Résultat |
|---|---|---|
| Module de calcul | `src/compute_indicators.py` | Validé |
| Orchestration et export | `src/run_indicators_pipeline.py` | Validé |
| Tests unitaires | `tests/test_compute_indicators.py` | 12 tests ciblés passent |
| Table enrichie | `data/processed/market_indicators.parquet` | 181 lignes, 21 colonnes |

## Exécution prévue

```powershell
python -m pytest -q tests/test_compute_indicators.py
python -m pytest -q
python src/run_indicators_pipeline.py
```

## Critères d’acceptation

| Critère | Résultat | Preuve |
|---|---|---|
| Calculs isolés par symbole et tri chronologique | Validé | Test avec deux symboles entrelacés et dates non triées |
| Rendements simples et logarithmiques exacts | Validé | Tests de formules sur série déterministe |
| Volatilités 20/60 séances annualisées par `sqrt(252)` | Validé | Tests de fenêtres complètes, `ddof=1` et annualisation |
| SMA 20/50 avec fenêtres complètes | Validé | Test des premières valeurs disponibles |
| Taux sans risque quotidien et rendement excédentaire | Validé | Conversion DGS10 et calcul exact testés |
| Aucun biais d'anticipation | Validé | Résultats antérieurs inchangés après ajout d'une observation future |
| 181 lignes d'entrée conservées | Validé | 181 lignes avant et après calcul réel |
| Sortie Parquet ignorée par Git | Validé | `git check-ignore` confirme la règle `data/processed/*` |
| Tests ciblés et suite complète réussis | Validé | 12 tests ciblés et 45 tests au total |

## Données de validation

- Fichier source : `data/processed/macro_market.parquet`
- Nombre de lignes source : 181 (attendu)
- Nombre de lignes finales : 181
- Colonnes d'indicateurs : 8 ajoutées (21 colonnes au total)
- Nombre d'erreurs : 0

## Anomalies

| ID | Description | Gravité | Action |
|---|---|---|---|
| | | | |

## Décision

- [x] Autoriser la fermeture technique
- [ ] Demander une correction
- [ ] Conserver pour l'itération suivante

La fusion Git et le numéro de commit restent à renseigner après revue et intégration de la branche.