# IT-03 - Calcul des indicateurs financiers et quantitatifs

- **Statut :** En cours
- **Durée cible :** 3 à 4 jours
- **Date de début :** 2026-12-04
- **Date de fin prévue :** À définir
- **Branche :** `feature/IT-03-indicators`

## Objectif métier

Enrichir la table macro-marché issue d'IT-02 avec des métriques quantitatives indispensables à la gestion des risques et à l'analyse de portefeuille (rendements simples/log, volatilité réalisée, moyennes mobiles, rendement excédentaire), sans aucun biais d'anticipation (*look-ahead bias*).

## Périmètre

- Calcul des rendements journaliers simples et logarithmiques par actif.
- Calcul de la volatilité réalisée annualisée glissante sur 20 et 60 jours.
- Calcul des moyennes mobiles simples (SMA 20 et SMA 50).
- Calcul du taux sans risque journalier à partir du rendement 10 ans FRED (`DGS10`) et du rendement excédentaire.
- Export de la table enrichie dans `data/processed/market_indicators.parquet`.
- Tests unitaires stricts sur les calculs mathématiques et la préservation temporelle.

## Données en entrée

- `data/processed/macro_market.parquet` (181 lignes, 13 colonnes, 3 actifs : XIU.TO, RY.TO, SPY).

## Livrables attendus

- `src/compute_indicators.py` : logique pure de calcul vectorisé par actif.
- `src/run_indicators_pipeline.py` : script d'orchestration et d'export Parquet.
- `tests/test_compute_indicators.py` : suite de tests automatisés.
- `data/processed/market_indicators.parquet` : fichier de données généré (ignoré par Git).
- Rapport de validation IT-03.

## Hors périmètre

- Intégration DuckDB / modèles dbt (réservé à IT-04).
- Optimisation de portefeuille Markowitz / frontière efficiente (Piliers 2 et 3).
- Tableaux de bord Power BI (Pilier 2).

## Risques

- Biais de look-ahead si le tri chronologique ou le groupement par symbole est défaillant.
- Division par zéro ou valeurs infinies lors de rendements extrêmes.
- Mauvais alignement temporel des fenêtres glissantes au changement d'actif.

## Critères d’acceptation

- [ ] Tous les calculs sont cloisonnés par symbole (aucun mélange entre symboles).
- [ ] Le tri chronologique ascendant est garanti avant tout calcul glissant.
- [ ] La première valeur de rendement pour chaque symbole est explicitement `NaN` ou nulle sans fausser les lignes suivantes.
- [ ] La volatilité annualisée utilise le facteur standard $\sqrt{252}$.
- [ ] Aucune valeur future n'est utilisée pour évaluer le jour $t$.
- [ ] La table finale conserve les 181 lignes d'origine avec les nouvelles colonnes d'indicateurs.
- [ ] Les tests automatisés passent à 100 %.
- [ ] Le fichier `market_indicators.parquet` est ignoré par Git.
