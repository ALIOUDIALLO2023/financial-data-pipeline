# IT-02 - Intégration des données économiques FRED

- **Statut :** En cours
- **Durée cible :** 3 à 5 jours
- **Date de début :** 2026-12-04
- **Date de fin prévue :** À définir
- **Branche :** `feature/IT-02-fred-integration`

## Objectif métier

Ajouter une série économique provenant de FRED au pipeline puis vérifier son intégration temporelle avec les données de marché sans fuite de données.

## Périmètre

- Téléchargement de la série FRED `DGS10`.
- Période initiale : du 2025-01-01 au 2025-03-31.
- Export brut dans `data/raw/fred/`.
- Normalisation des dates et des valeurs.
- Fusion par date avec les données de marché déjà validées.
- Export de la table combinée dans `data/processed/`.
- Tests unitaires, tests temporels et rapport de validation.

## Actifs concernés

- `XIU.TO`
- `RY.TO`
- `SPY`

## Livrables

- `src/ingest_fred.py`
- `src/merge_macro_market.py`
- `tests/test_ingest_fred.py`
- `tests/test_merge_macro_market.py`
- `data/raw/fred/dgs10.parquet`
- `data/processed/macro_market.parquet`
- Rapport de validation IT-02

## Hors périmètre

- DuckDB
- dbt
- Power BI
- Plus de trois nouvelles séries FRED
- Calcul des rendements ou indicateurs avancés

## Risques

- Absence ou invalidité de la clé FRED.
- Indisponibilité temporaire de l’API.
- Valeurs FRED nulles ou dates non commerciales.
- Jour férié sans observation de marché.
- Fusion qui utilise une valeur future.

## Critères d’acceptation

- [ ] Une clé FRED est lue uniquement depuis les variables d’environnement.
- [ ] La série `DGS10` contient une date et une valeur numérique.
- [ ] Les doublons de dates sont rejetés.
- [ ] Les valeurs futures ne sont pas introduites dans la table finale.
- [ ] Une date de marché reçoit uniquement la valeur FRED connue à cette date.
- [ ] La fusion conserve toutes les lignes de marché valides.
- [ ] Les tests unitaires et temporels passent.
- [ ] Les sorties sont ignorées par Git.
