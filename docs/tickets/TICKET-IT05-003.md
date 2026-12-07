# TICKET-IT05-003 - Documenter et valider le pipeline complet

- **Itération :** IT-05
- **Statut :** Validé localement; intégration en attente
- **Priorité :** Haute
- **Dépendances :** TICKET-IT05-001 et TICKET-IT05-002
- **Issue GitHub :** [#6 - Documenter et valider le pipeline complet](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/6)

## Objectif

Documenter l'usage de la commande unique et démontrer une exécution réelle du pipeline jusqu'aux marts DuckDB/dbt.

## Critères d'acceptation

- [x] Le README explique l'environnement requis, le fichier `.env` et les paramètres de dates.
- [x] Le README donne la commande exacte à lancer depuis la racine du dépôt.
- [x] Les sorties produites, les erreurs possibles et les étapes réseau sont expliquées.
- [x] Une exécution réelle réussit avec les accès locaux requis.
- [x] Les nombres de lignes et symboles aux étapes finales sont consignés dans le rapport IT-05.
- [x] `dbt debug`, `dbt build` et pytest passent après l'exécution intégrée.
- [x] Le fichier `.env`, les Parquet, la base DuckDB et les artefacts dbt ne sont pas publiés.

## Tests prévus

- Suivre les commandes documentées dans un environnement local propre.
- Exécuter le pipeline deux fois et comparer les cardinalités des sorties.
- Vérifier les règles `git check-ignore` et l'état final du dépôt.
- Exécuter la suite automatisée sans appels réseau.

## Fichiers attendus

- `README.md`
- `docs/validation/IT-05_validation.md`

## Résultat de validation

Validé localement le 2026-12-06 : deux exécutions réelles du 2025-01-01 au 2025-03-31 produisent chacune 606 lignes marché, 61 observations FRED, 606 lignes d'indicateurs et 10 actifs; aucun rejet ni doublon date-symbole. `dbt debug` réussit, `dbt build` passe 19/19 et pytest passe 57 tests.