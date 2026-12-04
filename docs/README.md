# Documentation professionnelle du projet

Ce dossier contient les artefacts de pilotage utilisés pour suivre le projet comme une livraison logicielle et financière structurée.

## Répertoire

- `iterations/` : journal des itérations, objectifs, livrables et validations.
- `tickets/` : tâches, bugs, changements et critères d’acceptation.
- `decisions/` : architecture decision records, risques et arbitrages techniques.
- `validation/` : preuves de tests, rapports et validations de fin d’itération.
- `models/` : modèles vierges pour créer de nouveaux documents.

## Cycle recommandé

1. Définir ou mettre à jour l’itération.
2. Créer les tickets nécessaires.
3. Développer dans une branche dédiée.
4. Exécuter les tests unitaires et d’intégration.
5. Compléter le rapport de validation.
6. Valider les critères d’acceptation.
7. Fermer l’itération et relever les risques résiduels.

## Statuts standard

- `Planifié`
- `En cours`
- `En validation`
- `Validé`
- `Bloqué`
- `Annulé`

## Règles de traçabilité

Chaque ticket doit référencer :

- une itération
- un objectif métier
- des critères d’acceptation
- des tests
- des fichiers modifiés
- le résultat de validation
