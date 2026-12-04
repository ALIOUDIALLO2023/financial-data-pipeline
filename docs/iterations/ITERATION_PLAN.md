# Plan des itérations - Pipeline de données financières

| ID | Objectif | Livrable principal | Critère de sortie | Statut |
|---|---|---|---|---|
| IT-01 | Ingérer un échantillon limité | Parquet brut horodaté | 3 actifs valides téléchargés | Validé |
| IT-02 | Valider les données de marché | Rapport de qualité et quarantaine | 100 % des règles OHLC passent | Planifié |
| IT-03 | Intégrer les données économiques | Séries FRED jointes aux marchés | Calendrier et fuseau cohérents | Planifié |
| IT-04 | Calculer les indicateurs | Rendements et volatilités roulantes | Résultats contrôlés sur échantillon | Planifié |
| IT-05 | Charger dans DuckDB/dbt | Modèles staging/intermédiaire/mart | Tests dbt verts | Planifié |
| IT-06 | Automatiser le pipeline | Pipeline bout en bout | Une commande produit tous les livrables | Planifié |
| IT-07 | Mettre en CI | GitHub Actions | Tests exécutés à chaque modification | Planifié |

## Principe

Une itération ne peut être fermée que si ses critères d’acceptation sont démontrables par des tests, données, captures ou sorties de commande.

## Étapes recommandées par itération

1. Objectif et périmètre
2. User stories ou tickets
3. Risques et dépendances
4. Implémentation
5. Tests
6. Démonstration
7. Revue
8. Décisions et suites
