# TICKET-IT01-003 - Exporter les données en Parquet

- **Itération :** IT-01
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT01-002

## Objectif

Exporter les données brutes normalisées en un ou plusieurs fichiers Parquet reproductibles.

## Critères d’acceptation

- [x] Le fichier peut être relu avec PyArrow ou Polars.
- [x] Une ligne unique existe pour chaque date et symbole.
- [x] Les types de colonnes sont cohérents.
- [x] Le fichier est placé dans `data/processed/`.
- [x] Le fichier ne contient aucun indice ou colonne anonyme.

## Tests prévus

- Lecture aller-retour Parquet
- Contrôle des types
- Contrôle des doublons date-symbole

## Fichiers attendus

- `src/export_market_data.py`
- `src/run_validation.py`
- `tests/test_export_market_data.py`

## Résultat de validation

Validé le 2026-12-04 : 5 tests ciblés passent, puis les 18 tests du projet passent. Sur les données réelles, 181 lignes sont traitées et 0 ligne est mise en quarantaine.
