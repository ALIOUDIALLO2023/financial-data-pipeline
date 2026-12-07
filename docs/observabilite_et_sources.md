# Qualité, exploitation et sources financières

## Contrôles de qualité

La validation marché rejette les lignes dont les dates ou champs requis sont absents, les prix non positifs ou non finis, les volumes négatifs ou non finis, les OHLC incohérents et les doublons date-symbole. Les lignes rejetées sont placées en quarantaine. L'ingestion échoue si elle détecte déjà des doublons avant cette étape.

Après validation, `reports/market_quality_latest.json` contient les nombres de lignes brutes, valides, rejetées et dupliquées, la période demandée et une date UTC de génération. Il signale les jours ouvrés absents entre la première et la dernière observation de chaque actif et les variations de clôture d'au moins 20 % entre deux observations successives.

Ces signaux sont indicatifs : les jours fériés, suspensions, périodes sans cotation et calendriers propres aux places ne sont pas modélisés. Les bords de la période demandée ne sont pas contrôlés, et un mouvement important n'est pas nécessairement erroné. Une exécution interrompue avant la production du rapport laisse le rapport précédent en place : contrôler sa date et le journal.

## Journaux et alertes

`reports/pipeline.log` conserve les étapes, dates UTC et types d'erreur, avec rotation à 5 Mo et cinq fichiers précédents. Les messages d'exception ne sont pas enregistrés afin de limiter le risque de divulgation de secrets. Les rapports et journaux générés sont ignorés par Git.

En cas d'échec du pipeline opérationnel, de la sauvegarde ou du contrôle des sources, une fenêtre Windows locale est lancée pendant 15 secondes. Elle ne contient pas les détails de l'exception et ne nécessite ni compte mail ni secret. Elle n'est visible que dans une session utilisateur interactive ; elle ne permet pas une alerte à distance et peut être manquée si l'utilisateur est absent. Le lancement de la fenêtre ne garantit pas sa consultation. Hors Windows, aucune fenêtre n'est lancée ; consulter les rapports et journaux.

## Sauvegardes

`python src/run_operational_pipeline.py` exécute le pipeline puis, uniquement après succès, copie les Parquet produits, la base DuckDB, le journal et le rapport qualité dans un dossier horodaté sous `backups/`. Si des lignes sont rejetées pendant cette exécution, leur fichier de quarantaine est inclus. Un manifeste contient les empreintes SHA-256 ; une sauvegarde incomplète n'est pas publiée.

`PIPELINE_BACKUP_DIR` peut définir un autre dossier, de préférence sur un stockage distinct. Aucune suppression automatique n'est effectuée : prévoir une politique de rétention et surveiller l'espace disponible. Le dossier local par défaut ne protège pas contre une perte du disque et ne remplace pas une sauvegarde du code, de la configuration et des secrets. Ne pas lancer deux pipelines simultanément pendant la création d'une sauvegarde. La restauration et la conservation hors machine doivent être vérifiées séparément.

## Vérification des sources

`python src/check_sources.py` interroge le premier actif configuré et FRED DGS10 sur les 14 derniers jours, sans écrire de Parquet ni modifier DuckDB. Une clé FRED est nécessaire. Le code de sortie est non nul si une source échoue ou si le rapport ne peut pas être écrit. `reports/source_health_latest.json` indique l'heure de vérification UTC, le résultat de chaque source, la date de sa dernière observation et l'état de l'alerte éventuelle.

Ce contrôle nécessite Internet et dépend de la disponibilité et des limites des fournisseurs. Il ne garantit pas la qualité ou l'exhaustivité de l'historique complet. Il est séparé de pytest et de la CI, qui ne doivent pas dépendre du réseau ni d'un secret.

## Planification Windows

Depuis la racine du dépôt, après avoir configuré `.env`, tester d'abord les commandes manuellement. Pour installer explicitement une tâche les jours de semaine à 18 h, heure locale :

```powershell
.\src\register_pipeline_task.ps1 -Mode Pipeline -At '18:00'
```

Pour planifier séparément le contrôle des sources :

```powershell
.\src\register_pipeline_task.ps1 -Mode Sources -At '17:30'
```

Le script ne remplace pas une tâche existante et utilise par défaut le Python de `..\.venv`. Le paramètre `-PythonPath` permet de choisir un autre interpréteur. La tâche est limitée à la session interactive de l'utilisateur courant et ignore une nouvelle occurrence si une instance de la même tâche est encore active. Elle ne tient pas compte des jours fériés et ne s'exécute pas si l'utilisateur n'est pas connecté. Son fonctionnement dépend aussi des permissions, de la disponibilité de la machine et de la connexion. Vérifier la configuration et le dernier résultat dans le Planificateur de tâches ; aucune tâche n'est installée automatiquement par le projet.

## Sources et hypothèses financières

- Yahoo Finance, via `yfinance`, fournit les prix OHLC et volumes des actifs configurés. Le téléchargement utilise `auto_adjust=True` ; les ajustements et corrections restent ceux du fournisseur. Les devises sont celles de la configuration et aucune conversion de change n'est effectuée.
- FRED fournit la série DGS10, rendement des obligations du Trésor américain à 10 ans, en pourcentage annualisé. Les valeurs manquantes sont retirées. La fusion utilise la dernière observation dont la date n'est pas postérieure à la date de marché. Elle ne modélise pas l'heure exacte de publication ni les révisions historiques ; elle ne constitue donc pas une garantie de disponibilité point-in-time.
- Par actif, le rendement simple est `close / close_precedent - 1` et le rendement logarithmique est `ln(close / close_precedent)`. La première observation n'a pas de rendement.
- Les volatilités à 20 et 60 jours sont les écarts-types échantillonnaux des rendements logarithmiques, annualisés par `sqrt(252)` ; elles exigent une fenêtre complète. Les moyennes mobiles utilisent 20 et 50 clôtures.
- Le rendement excédentaire soustrait `DGS10 / (100 * 252)` au rendement simple quotidien. Ce taux américain à 10 ans est une approximation, notamment pour les actifs en CAD ; il ne représente pas nécessairement leur taux sans risque réel.
- La date de dernière observation de chaque source figure dans `reports/source_health_latest.json` après vérification ; les dates et l'heure de génération du rapport qualité figurent dans `reports/market_quality_latest.json`. Le paramètre de fin est exclusif pour le téléchargement Yahoo Finance ; la disponibilité et les révisions des données dépendent des fournisseurs.