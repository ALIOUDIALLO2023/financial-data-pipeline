# TICKET-IT05-002 - Tester l'orchestration sans appels externes

- **Itération :** IT-05
- **Statut :** À faire
- **Priorité :** Haute
- **Dépendances :** TICKET-IT05-001
- **Issue GitHub :** [#5 - Tester l'orchestration sans réseau](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/5)

## Objectif

Vérifier le déroulement complet de l'orchestration de façon déterministe, y compris les erreurs et une seconde exécution, sans interroger Yahoo Finance ou FRED.

## Critères d'acceptation

- [ ] Les tests injectent des données synthétiques ou simulées aux frontières réseau.
- [ ] Aucune clé FRED réelle n'est nécessaire pour exécuter les tests.
- [ ] Aucun test d'orchestration n'effectue d'appel réseau.
- [ ] L'ordre d'exécution de toutes les étapes est vérifié.
- [ ] Une erreur à chaque étape pertinente arrête la séquence et conserve un contexte utile.
- [ ] Deux exécutions avec les mêmes entrées produisent des sorties cohérentes sans doublon date-symbole.
- [ ] Les chemins temporaires sont utilisés lorsque les tests écrivent des fichiers.
- [ ] La suite Python complète passe.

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

À compléter après l'implémentation et l'exécution des tests.