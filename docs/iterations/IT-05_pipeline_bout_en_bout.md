# IT-05 - Orchestration du pipeline financier de bout en bout

- **Statut :** Validé
- **Durée cible :** 3 à 5 jours
- **Date de début :** 2026-12-06
- **Date de fin :** 2026-12-06
- **Branche :** `feature/IT-05-pipeline`
- **Issue GitHub :** [#3 - Orchestrer le pipeline financier de bout en bout](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/issues/3)

## Objectif métier

Permettre de régénérer les données et les tables analytiques du projet avec une commande unique, reproductible et compréhensible. L'orchestration coordonne les étapes existantes sans recopier leur logique métier.

## Périmètre

- Charger les actifs et paramètres depuis la configuration existante.
- Télécharger les données marché et les exporter en Parquet brut.
- Valider les données marché, exporter les données traitées et mettre les rejets en quarantaine.
- Télécharger et exporter la série FRED `DGS10`.
- Fusionner les données économiques et de marché sans utiliser d'observation future.
- Calculer et exporter les indicateurs financiers IT-03.
- Exécuter `dbt debug` puis `dbt build` sur le projet DuckDB/dbt.
- Arrêter le processus à la première erreur avec un contexte exploitable et un code de sortie non nul.
- Tester l'orchestration sans accès réseau ni clé API.

## Ordre du pipeline

1. Charger la configuration des actifs et des dates.
2. Ingérer les prix de marché.
3. Valider, exporter les prix traités et mettre les lignes invalides en quarantaine.
4. Ingérer et exporter `DGS10`.
5. Fusionner les observations macroéconomiques et de marché.
6. Calculer et exporter les indicateurs.
7. Vérifier la connexion DuckDB puis construire les modèles dbt et lancer leurs tests.

## Livrables attendus

- `src/run_full_pipeline.py` : point d'entrée de l'orchestration.
- `tests/test_run_full_pipeline.py` : tests de séquence, d'échec, de répétition et d'isolation réseau.
- Mise à jour du `README.md` avec les prérequis, variables et commandes.
- `docs/decisions/ADR-IT05-001.md`.
- `docs/validation/IT-05_validation.md`.
- Fichiers Parquet, base DuckDB et artefacts dbt générés localement, ignorés par Git.

## Hors périmètre

- Planification récurrente ou gestion de dépendances avancée (Airflow, Prefect, Dagster).
- Déploiement cloud, stockage partagé ou exécution multi-environnements.
- Nouvelles sources ou nouveaux indicateurs.
- Modifications de l'architecture dbt livrée en IT-04.

## Risques

- Appels externes non déterministes ou indisponibles.
- Clé FRED absente ou dates incorrectes.
- Une étape échoue mais les étapes suivantes s'exécutent quand même.
- Un nouvel export laisse des fichiers partiels ou des lignes dupliquées.
- dbt est lancé depuis un répertoire de travail qui casse les chemins relatifs.
- Les tests automatisés déclenchent un vrai appel réseau ou exigent un secret.

## Critères d'acceptation

- [x] Une commande documentée exécute toutes les étapes dans l'ordre défini.
- [x] L'orchestrateur réutilise les modules IT-01 à IT-04 sans dupliquer leur logique.
- [x] Un échec arrête immédiatement le pipeline et produit un message utile avec un code non nul.
- [x] Les appels yfinance et FRED peuvent être simulés aux frontières de l'orchestration.
- [x] Les tests automatisés n'utilisent ni réseau externe ni clé API.
- [x] Une exécution réussie produit les sorties attendues jusqu'aux marts DuckDB/dbt.
- [x] Une exécution répétée ne crée pas de doublons et remplace les sorties de manière cohérente.
- [x] `dbt debug`, `dbt build` et toute la suite pytest réussissent.
- [x] Le README décrit la configuration locale, les secrets et la commande unique.
- [x] Les données et artefacts générés restent ignorés par Git.

## Tickets

1. TICKET-IT05-001 - Créer le point d'entrée et orchestrer les étapes existantes.
2. TICKET-IT05-002 - Tester la séquence, les erreurs, les répétitions et l'absence de réseau.
3. TICKET-IT05-003 - Documenter, exécuter et valider le pipeline complet.

## Intégration Git

- Pull Request : [#7 - Orchestrer le pipeline financier de bout en bout](https://github.com/ALIOUDIALLO2023/financial-data-pipeline/pull/7)
- Commit intégré dans `main` : `4ae619d`