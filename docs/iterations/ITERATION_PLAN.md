# Plan des itérations - Pipeline de données financières

| ID | Objectif | Livrable principal | Critère de sortie | Statut |
|---|---|---|---|---|
| IT-01 | Ingérer un échantillon limité | Parquet brut horodaté | 3 actifs valides | Validé |
| IT-02 | Intégrer les données économiques | Série FRED fusionnée aux marchés | Aucun usage futur | Validé |
| IT-03 | Calculer les indicateurs | Rendements et volatilités roulantes | Résultats contrôlés | Validé |
| IT-04 | Charger dans DuckDB/dbt | Modèles staging, intermédiaire et marts | Tests dbt verts | Validé |
| IT-05 | Automatiser le pipeline | Pipeline bout en bout | Une commande produit tous les livrables | Validé |
| IT-06 | Mettre en CI | GitHub Actions | Tests exécutés sur les pull requests et les changements de `main` | Validé |
| IT-07 | Fiabiliser l'exploitation | Qualité, journaux et sauvegardes | Contrôles testés et exploitation configurée | En cours |

Les résultats et limites d'IT-06 sont consignés dans le [rapport de validation](../validation/IT-06_validation.md).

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
