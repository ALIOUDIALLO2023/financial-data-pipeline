# TICKET-IT01-002 - Télécharger les données brutes

- **Itération :** IT-01
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT01-001

## Objectif

Télécharger les données quotidiennes des actifs sélectionnés sur une période limitée.

## Critères d’acceptation

- [x] Chaque symbole produit une table avec Date, Open, High, Low, Close, Volume.
- [x] Les métadonnées symbole, devise et source sont ajoutées.
- [x] Les données brutes sont conservées dans `data/raw/`.
- [x] Une erreur réseau ne produit pas de fichier partiellement valide.

## Tests prévus

- Test de sortie pour DataFrame valide
- Test de symbole inaccessible
- Test de plage de dates

## Fichiers attendus

- `src/ingest_market_data.py`
- `tests/test_ingest_market_data.py`

## Résultat de validation

Validé le 2026-12-04 : 12 tests ciblés passent et l’extraction réelle fournit 181 lignes sur 3 actifs.
