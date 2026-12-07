# TICKET-IT06-002 - Vérifier et consigner les preuves CI

- **Itération :** IT-06
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT06-001

## Objectif

Vérifier les exécutions GitHub Actions sur `main` et sur une pull request, puis conserver les preuves et les limites de validation.

## Critères d'acceptation

- [x] Une exécution sur `main` et une sur pull request sont réussies.
- [x] Les étapes pytest et dbt sont réussies dans ces deux exécutions.
- [x] Les liens, les commits et les limites sont consignés dans le rapport IT-06.

## Tests

- Consulter les conclusions et étapes des deux exécutions GitHub Actions.
- Vérifier localement les tests Python et la connexion dbt avec l'environnement recréé.

## Fichiers concernés

- `docs/validation/IT-06_validation.md`
- `docs/iterations/IT-06_integration_continue.md`

## Résultat de validation

Validé le 2026-12-07 : les exécutions [main](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/actions/runs/47742495035) et [pull request](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/actions/runs/47742135784) ont réussi. Localement, 57 tests Python et `dbt debug` ont réussi après recréation de `.venv` sur `C:`.