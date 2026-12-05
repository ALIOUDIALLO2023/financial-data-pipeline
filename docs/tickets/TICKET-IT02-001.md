# TICKET-IT02-001 - Charger une série FRED

- **Itération :** IT-02
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** Aucune

## Objectif

Télécharger la série FRED `DGS10` pendant une période limitée et l’exporter dans `data/raw/fred/`.

## Critères d’acceptation

- [x] La clé FRED provient de `.env` ou d’une variable d’environnement.
- [x] Aucun secret n’est écrit dans le code ou le dépôt Git.
- [x] Le DataFrame contient `date` et `value`.
- [x] La date est normalisée en UTC.
- [x] Les valeurs FRED sont numériques.
- [x] Les doublons de dates sont rejetés.
- [x] Une plage de dates invalides produit une erreur explicite.
- [x] Le fichier est ignoré par Git.

## Tests prévus

- Série simulée avec dates valides.
- Séries avec doublons.
- Série contenant une valeur nulle.
- Date invalide.
- Clé FRED absente.
- Test d’appel réseau limité à une période courte.

## Fichiers attendus

- `src/ingest_fred.py`
- `tests/test_ingest_fred.py`
- `data/raw/fred/dgs10.parquet`

## Résultat de validation

Validé le 2026-12-04 : 9 tests ciblés passent, puis 27 tests passent dans toute la suite.

Le téléchargement réel produit 61 lignes DGS10 du 2025-01-02 au 2025-03-31. Le fichier utilise les colonnes `date`, `series_id`, `value` et `source`.
