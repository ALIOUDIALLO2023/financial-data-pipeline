# IT-06 - Intégration continue du pipeline financier

- **Statut :** Validé
- **Date de validation :** 2026-12-07
- **Commit du workflow intégré dans `main` :** `687d541`

## Objectif métier

Détecter automatiquement les régressions Python et dbt avant intégration et sur la branche principale, sans clé FRED ni téléchargement de données de marché.

## Périmètre

- Exécuter le workflow sur les pull requests, les changements de `main` et selon un calendrier du lundi au vendredi à 14 h UTC.
- Installer les dépendances sous Windows avec Python 3.12.
- Exécuter pytest, générer les données synthétiques dbt, puis lancer `dbt debug` et `dbt build`.
- Consigner les résultats et les limites dans le rapport de validation.

## Hors périmètre et limites

- Les pushes sur une branche sans pull request ne déclenchent pas le workflow.
- Le workflow utilise des données synthétiques et ne valide pas les API externes ni le pipeline complet avec des données réelles.
- L'exécution planifiée valide le workflow, mais ne planifie pas l'ingestion réelle du pipeline.
- La configuration ne vérifie pas à elle seule les règles de protection de branche.

## Critères d'acceptation

- [x] Le workflow est configuré pour les pull requests et les changements de `main`.
- [x] Une exécution sur `main` et une exécution sur pull request sont réussies.
- [x] pytest, la génération des données synthétiques, `dbt debug` et `dbt build` réussissent sur `main`.
- [x] Les contrôles et les preuves sont documentés dans le rapport de validation.

## Tickets

1. TICKET-IT06-001 - Documenter le workflow et ses déclencheurs.
2. TICKET-IT06-002 - Vérifier les exécutions et consigner les preuves.

## Validation

Voir `docs/validation/IT-06_validation.md` pour les liens vers les exécutions et les limites de la validation.