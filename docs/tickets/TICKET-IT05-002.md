# TICKET-IT05-002 - Tester l'orchestration sans appels externes

- **Itération :** IT-05
- **Statut :** Validé localement; intégration en attente
- **Priorité :** Haute
- **Dépendances :** TICKET-IT05-001
- **Issue GitHub :** [#5 - Tester l'orchestration sans réseau](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/5)

## Objectif

Vérifier le déroulement complet de l'orchestration de façon déterministe, y compris les erreurs et une seconde exécution, sans interroger Yahoo Finance ou FRED.

## Critères d'acceptation

- [x] Les tests injectent des données synthétiques ou simulées aux frontières réseau.
- [x] Aucune clé FRED réelle n'est nécessaire pour exécuter les tests.
- [x] Aucun test d'orchestration n'effectue d'appel réseau.
- [x] L'ordre d'exécution de toutes les étapes est vérifié.
- [x] Une erreur à chaque étape pertinente arrête la séquence et conserve un contexte utile.
- [x] Deux exécutions avec les mêmes entrées produisent des sorties cohérentes sans doublon date-symbole.
- [x] Les chemins temporaires sont utilisés lorsque les tests écrivent des fichiers.
- [x] La suite Python complète passe.

## Tests prévus

- Pipeline réussi avec marché et FRED simulés.
- Échec d'ingestion marché, d'ingestion FRED, de fusion et de dbt.
- Absence de poursuite après la première erreur.
- Deux exécutions successives et vérification des clés date-symbole.
- Vérification qu'aucune donnée générée de test n'est suivie par Git.

## Fichiers attendus

- `tests/test_run_full_pipeline.py`
- Helpers de test existants réutilisés si approprié.

## Résultat de validation

Validé localement le 2026-12-06 : 12 tests ciblés IT-05 et 57 tests dans la suite complète passent. Les appels marché, FRED, dbt et les écritures sont simulés ou isolés dans `tmp_path`; deux exécutions produisent le même Parquet sans doublon date-symbole.