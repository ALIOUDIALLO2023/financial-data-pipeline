# IT-01 - Ingestion locale limitée

- **Statut :** Validé
- **Durée cible :** 2 à 3 jours
- **Objectif :** Télécharger un échantillon financier limité et produire un fichier Parquet brut reproductible.
- **Périmètre :** 3 actifs, 2 ans d’historique, données ajustées, exécution locale.
- **Date de début :** 2026-12-04
- **Date de fin :** 2026-12-04

## Objectif métier

Démontrer que le pipeline peut obtenir des données de marché fiables, les enregistrer sans modification et les rendre disponibles pour les validations suivantes.

## Actifs initiaux

- `XIU.TO` : ETF indice canadien
- `RY.TO` : banque canadienne
- `SPY` : ETF américain

## Livrables

- Script d’ingestion
- Fichier Parquet brut
- Rapport d’exécution
- Tests unitaires sur les colonnes et symboles

## Critères d’acceptation

- [x] Trois symboles sont téléchargés sans erreur fatale.
- [x] Les données couvrent la période limitée demandée.
- [x] Le fichier contient une ligne distincte par date et symbole.
- [x] Les noms de colonnes sont normalisés.
- [x] Les données brutes sont conservées dans `data/raw/`.
- [x] Les tests automatisés passent.
- [x] Une commande permet de relancer l’extraction.

## Hors périmètre

- Validation financière avancée
- Calcul des rendements
- Stockage dbt
- DuckDB
- FRED
- Power BI

## Dépendances

- Python 3.12
- yfinance
- pandas ou Polars
- PyArrow
- pytest
- Configuration locale `.env`

## Plan de travail

1. Lire les actifs depuis `config/assets.yml` — validé par `TICKET-IT01-001`.
2. Télécharger une période courte — validé par `TICKET-IT01-002` pour XIU.TO, RY.TO et SPY.
3. Normaliser les colonnes dans un schéma stable.
4. Ajouter les métadonnées symbole, devise et source.
5. Exporter en Parquet partitionné par symbole.
6. Écrire les tests minimaux.
7. Exécuter puis remplir le rapport de validation.

## Risques

- API Yahoo susceptible de limiter ou bloquer les requêtes.
- Données incomplètes ou ajustements de dividendes.
- Changements de format dans les colonnes yfinance.
- Base historique insuffisante pour certains symboles.

## Validation de sortie

Voir `../validation/IT-01_validation.md`.
