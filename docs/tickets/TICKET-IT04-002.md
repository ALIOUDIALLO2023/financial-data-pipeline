# TICKET-IT04-002 - Construire les modèles staging et intermediate

- **Itération :** IT-04
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT04-001

## Objectif

Créer les modèles dbt de staging et intermédiaire à partir de la source Parquet IT-03, en conservant le grain date-symbole et en documentant explicitement les types et colonnes retenus.

## Modèles attendus

- `stg_market_indicators` : vue, sélection explicite des colonnes et normalisation des types.
- `int_market_indicators` : table analytique au grain unique date-symbole, sans recalculer les indicateurs IT-03.

## Critères d'acceptation

- [x] Les modèles sont placés dans les répertoires `staging/` et `intermediate/` prévus par le projet dbt.
- [x] Le staging lit la source avec `source()` et expose uniquement des colonnes explicitement sélectionnées.
- [x] Les types de date, prix, volumes, rendements, volatilités et taux sont contrôlés.
- [x] Le modèle intermédiaire conserve le grain `(date, symbol)` et ne crée ni doublon ni perte de ligne.
- [x] Les 181 lignes et les trois symboles sont conservés à chaque couche.
- [x] Les colonnes et modèles sont documentés dans les fichiers YAML dbt.
- [x] Les tests de schéma ciblés des modèles passent.

## Tests prévus

- `dbt compile` puis `dbt run --select staging intermediate`.
- Assertions dbt `not_null` sur `date`, `symbol` et `close`.
- Assertions dbt `unique` sur la clé composée date-symbole, via un test générique ou singulier.
- Comparaison des nombres de lignes et des symboles entre source, staging et intermediate.

## Fichiers attendus

- `dbt_project/models/staging/stg_market_indicators.sql`
- `dbt_project/models/intermediate/int_market_indicators.sql`
- Fichiers YAML de documentation et tests associés.

## Résultat de validation

Validé le 2026-12-05 : les modèles staging et intermediate se construisent dans `dbt build`; la couche intermédiaire conserve 181 lignes, trois symboles et une clé date-symbole unique.