# TICKET-IT06-001 - Documenter le workflow CI

- **Itération :** IT-06
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** IT-05

## Objectif

Documenter les déclencheurs et les contrôles du workflow GitHub Actions déjà intégré au dépôt.

## Critères d'acceptation

- [x] Les pull requests, les changements de `main` et le calendrier sont identifiés.
- [x] Les étapes pytest, données synthétiques, `dbt debug` et `dbt build` sont décrites.
- [x] Les limites relatives aux branches isolées et aux données réelles sont documentées.

## Tests

- Examiner `.github/workflows/pipeline.yml` et comparer les déclencheurs et étapes à la fiche IT-06.

## Fichiers concernés

- `.github/workflows/pipeline.yml`
- `docs/iterations/IT-06_integration_continue.md`
- `docs/iterations/ITERATION_PLAN.md`

## Résultat de validation

Validé le 2026-12-07 par inspection du workflow existant et de la fiche IT-06. Le workflow a été intégré dans `main` au commit `687d541`.