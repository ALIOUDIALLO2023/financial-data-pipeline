# TICKET-IT01-001 - Lire les actifs depuis la configuration

- **Itération :** IT-01
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** Aucune

## Objectif

Lire les trois actifs initialement configurés et fournir une liste structurée au script d’ingestion.

## Critères d’acceptation

- [x] `config/assets.yml` est lu sans erreur.
- [x] Chaque actif contient `symbol`, `name` et `currency`.
- [x] Les actifs manquants sont signalés clairement.
- [x] Aucun actif vide n’est transmis à yfinance.

## Résultat de validation

Validé le 2026-12-04 : `5 passed` dans `tests/test_load_assets.py`.

## Tests prévus

- Test avec configuration complète
- Test avec configuration vide
- Test avec champ obligatoire absent

## Fichiers attendus

- `src/load_assets.py`
- `tests/test_load_assets.py`
