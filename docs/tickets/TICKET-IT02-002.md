# TICKET-IT02-002 - Fusionner FRED et les données de marché

- **Itération :** IT-02
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT02-001

## Objectif

Fusionner `DGS10` avec les données de marché validées en conservant toutes les lignes de marché et sans utiliser une information future.

## Règle temporelle

Pour chaque date de marché, utiliser la dernière observation FRED disponible à cette date ou avant celle-ci.

## Critères d’acceptation

- [x] Toutes les lignes de marché sont conservées.
- [x] La fusion utilise la dernière observation connue.
- [x] Une observation FRED ultérieure n’est jamais utilisée.
- [x] Les week-ends et jours fériés sont gérés sans synthèse future.
- [x] Les colonnes sont typées.
- [x] Les lignes fusionnées sont exportées en `macro_market.parquet`.

## Tests prévus

- Observation FRED disponible après une date de marché.
- Observation du vendredi propagée au lundi.
- Données de marché antérieures à toute donnée FRED.
- Symbole avec plusieurs dates.
- Aucun doublon date-symbole après fusion.

## Fichiers attendus

- `src/merge_macro_market.py`
- `tests/test_merge_macro_market.py`
- `data/processed/macro_market.parquet`

## Résultat de validation

Validé le 2026-12-04 : 6 tests ciblés passent, puis 33 tests passent dans toute la suite.

La fusion réelle conserve 181 lignes, ajoute 13 colonnes au schéma, couvre les 181 lignes avec une valeur DGS10 et ne produit aucun doublon date-symbole.
