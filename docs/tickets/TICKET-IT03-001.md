# TICKET-IT03-001 - Rendements et volatilité réalisée

- **Itération :** IT-03
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT02-002

## Objectif

Calculer, pour chaque actif, les rendements journaliers simples et logarithmiques ainsi que les volatilités réalisées annualisées sur 20 et 60 séances à partir de `data/processed/macro_market.parquet`.

## Règles de calcul

- Le rendement simple est `close_t / close_(t-1) - 1`.
- Le rendement logarithmique est `ln(close_t / close_(t-1))`.
- La volatilité est l'écart-type glissant des rendements logarithmiques, annualisé par `sqrt(252)`.
- Les fenêtres de volatilité exigent respectivement 20 et 60 rendements valides; les résultats précédents restent `NaN`.
- Les calculs sont cloisonnés par symbole, après tri chronologique ascendant.
- Le rendement de la première observation de chaque symbole reste `NaN`.

## Critères d’acceptation

- [x] Les colonnes `simple_return`, `log_return`, `volatility_20d` et `volatility_60d` sont produites.
- [x] Les rendements correspondent aux formules ci-dessus et sont calculés séparément pour chaque symbole.
- [x] Les volatilités utilisent l'écart-type échantillonnal (`ddof=1`) des rendements logarithmiques et le facteur `sqrt(252)`.
- [x] Aucune fenêtre incomplète ne produit de volatilité.
- [x] Le tri chronologique est effectué avant les calculs, sans mélange entre symboles.
- [x] Aucun rendement ou indicateur au jour `t` ne dépend d'une observation postérieure à `t`.
- [x] Les lignes et les colonnes d'origine sont conservées dans la sortie.

## Tests prévus

- Rendement simple et logarithmique connus sur une petite série déterministe.
- Première observation par symbole sans rendement.
- Deux symboles entrelacés pour vérifier l'isolation des calculs.
- Vérification numérique de la volatilité glissante et de l'annualisation par `sqrt(252)`.
- Fenêtres insuffisantes, prix nul ou négatif et dates non triées.
- Vérification qu'une observation future n'altère pas les résultats antérieurs.

## Fichiers attendus

- `src/compute_indicators.py`
- `tests/test_compute_indicators.py`
- `data/processed/market_indicators.parquet`

## Résultat de validation

Validé le 2026-12-04 : les tests ciblés couvrent les formules de rendements, l'isolation par symbole, le tri chronologique, l'écart-type échantillonnal annualisé et l'absence de fuite future. Les 12 tests ciblés et les 45 tests de la suite complète passent.