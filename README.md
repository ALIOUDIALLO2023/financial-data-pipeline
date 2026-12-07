# Pipeline de données financières

Projet de fin d’études orienté quantitatif et ingénierie des données financières.

## Objectif

Construire un pipeline reproductible pour :

- Télécharger des données de marché canadiennes et américaines.
- Télécharger une série économique depuis FRED.
- Valider les données financières.
- Fusionner les observations sans fuite temporelle.
- Produire des tables Parquet exploitables par les prochaines étapes BI, dbt et DuckDB.

## Sources

- Yahoo Finance avec `yfinance` : prix OHLC, volumes et métadonnées.
- Federal Reserve Economic Data avec `fredapi` : taux des bons du Trésor américain à 10 ans `DGS10`.

## Résultats IT-01

- Trois actifs testés : XIU.TO, RY.TO et SPY.
- Période initiale : du 2 janvier au 28 mars 2025.
- 181 lignes de marché validées.
- Contrôles OHLC, volumes, symboles, dates et doublons.

## Résultats IT-02

- Série FRED `DGS10` intégrée.
- Période : du 2 janvier au 31 mars 2025.
- 61 observations FRED téléchargées.
- 181 lignes marché conservées après fusion temporelle rétrograde.
- Aucun doublon date-symbole créé.
- Aucune utilisation d’une observation FRED future.

## Résultats IT-03

- Calcul des rendements simples et logarithmiques, volatilités annualisées, moyennes mobiles et rendements excédentaires.
- 181 lignes conservées, avec les indicateurs calculés séparément par actif.
- Tests ciblés contre les mélanges de symboles et le look-ahead bias.

## Résultats IT-04

- Source Parquet exposée à dbt et lue par DuckDB.
- Modèles `stg_market_indicators`, `int_market_indicators`, `dim_asset` et `fct_daily_market_indicators`.
- 15 tests dbt réussis; aucune clé date-symbole en double.

## Résultats IT-05

- Une commande orchestre l’ingestion marché et FRED, la validation, la fusion, les indicateurs et `dbt build`.
- Démonstration du 2025-01-01 au 2025-03-31 sur 10 actifs : 606 lignes marché, 61 observations FRED et 606 lignes dans les marts.
- Deux exécutions successives produisent 606 lignes et 10 actifs, sans rejet ni doublon date-symbole.

## Architecture

```text
Yahoo Finance + FRED
        |
        v
src/run_full_pipeline.py
        |
        v
Ingestion marché et FRED
        |
        v
Validation, fusion temporelle et indicateurs
        |
        v
Parquet traité
        |
        v
DuckDB + dbt
        |
        v
Staging -> Intermediate -> Marts
```

## Structure

- `config/` : actifs suivis et paramètres.
- `src/` : ingestion, validation, fusion, calculs et orchestration.
- `data/raw/` : données sources générées localement.
- `data/processed/` : données traitées générées localement.
- `data/quarantine/` : données rejetées.
- `dbt_project/` : sources, modèles SQL et tests dbt pour DuckDB.
- `tests/` : tests unitaires et temporels.
- `docs/` : itérations, tickets, décisions et preuves de validation.
- `.github/workflows/` : validation automatisée GitHub Actions.

## Installation

```powershell
cd "C:\Sauvegarde_D\Data + IA + Finance\01_Pipeline_Donnees_Financieres"
py -3.12 -m venv ..\.venv
..\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Adapter le chemin du dépôt si nécessaire. Si le lanceur `py` ne détecte pas Python 3.12, utiliser le chemin de son exécutable à la place, par exemple `& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv ..\.venv`.

Créer un fichier `.env` à partir de `.env.example` et renseigner une clé FRED personnelle :

```text
FRED_API_KEY=your_fred_api_key_here
DATA_START_DATE=2020-01-01
DATA_END_DATE=
```

## Exécution

Après avoir configuré `.env`, lancer tout le pipeline depuis la racine du dépôt :

```powershell
python src/run_full_pipeline.py
```

Cette commande lit `DATA_START_DATE` et `DATA_END_DATE` depuis l’environnement ou `.env`. Si `DATA_END_DATE` est vide, la date du jour est utilisée. Les contrôles peuvent également être exécutés séparément :

```powershell
python -m pytest -q
dbt debug --project-dir dbt_project --profiles-dir dbt_project
dbt build --project-dir dbt_project --profiles-dir dbt_project
```

## Exploitation et qualité

Pour exécuter le pipeline puis sauvegarder ses résultats après succès :

```powershell
python src/run_operational_pipeline.py
```

Le rapport `reports/market_quality_latest.json` signale les lignes rejetées, doublons, jours ouvrés absents à examiner et variations quotidiennes d'au moins 20 %. Ces avertissements ne constituent pas une validation des calendriers boursiers. Le journal `reports/pipeline.log` indique les étapes et erreurs sans enregistrer le contenu des exceptions.

Pour vérifier les deux sources réelles séparément de la CI :

```powershell
python src/check_sources.py
```

Le résultat est enregistré dans `reports/source_health_latest.json`. La planification Windows, les sauvegardes et les notifications locales sont décrites dans [docs/observabilite_et_sources.md](docs/observabilite_et_sources.md). Aucune tâche planifiée n'est créée automatiquement.

## Tests actuels

À la fin d’IT-05 :

- 57 tests Python réussis.
- 19 étapes dbt réussies lors de `dbt build` (4 modèles et 15 tests).
- Tests des colonnes OHLC.
- Tests des doublons et valeurs invalides.
- Tests FRED avec valeurs manquantes.
- Tests de fusion temporelle rétrograde.
- Tests de préservation des lignes marché.
- Tests d’orchestration, d’arrêt sur erreur et de répétition sans doublons.

## Sécurité et reproductibilité

- `.env` est ignoré par Git.
- Les données brutes et traitées sont ignorées par Git.
- Les secrets ne doivent jamais être ajoutés au dépôt.
- Les données doivent être regénérées localement après le clonage.
- La CI GitHub utilise des données synthétiques pour dbt et n’appelle pas les API externes.
- La CI s'exécute sur les pull requests, les changements de `main` et selon un calendrier.

## Limites actuelles

- La démonstration documentée couvre une période de validation limitée; l’extension de l’historique doit être contrôlée selon les limites des sources.
- Une seule série macroéconomique FRED (`DGS10`) est actuellement intégrée.
- Power BI reste hors périmètre ; la planification Windows doit être configurée explicitement.

## Suivi du projet

- Plan des itérations : [docs/iterations/ITERATION_PLAN.md](docs/iterations/ITERATION_PLAN.md)
- Documentation : [docs/README.md](docs/README.md)
