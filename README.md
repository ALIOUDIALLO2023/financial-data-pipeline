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

## Architecture

```text
Yahoo Finance + FRED
        |
        v
Ingestion et métadonnées
        |
        v
Validation des schémas et règles financières
        |
        v
Parquet brut et Parquet traité
        |
        v
Fusion temporelle rétrograde
        |
        v
Table macro-market prête pour DuckDB/dbt
```

## Structure

- `config/` : actifs suivis et paramètres.
- `src/` : ingestion, validation, fusion et orchestration.
- `data/raw/` : données sources générées localement.
- `data/processed/` : données traitées générées localement.
- `data/quarantine/` : données rejetées.
- `dbt_project/` : modèles SQL préparés pour DuckDB.
- `tests/` : tests unitaires et temporels.
- `docs/` : itérations, tickets, décisions et preuves de validation.
- `.github/workflows/` : validation automatisée prévue.

## Installation

```powershell
cd "D:\Data + IA + Finance\01_Pipeline_Donnees_Financieres"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Créer un fichier `.env` à partir de `.env.example` et renseigner une clé FRED personnelle :

```text
FRED_API_KEY=your_fred_api_key_here
DATA_START_DATE=2020-01-01
DATA_END_DATE=
```

## Exécution

```powershell
python src/run_validation.py
python src/run_fred_ingestion.py
python src/run_macro_market_merge.py
python -m pytest -q
```

## Tests actuels

À la fin des itérations IT-01 et IT-02 :

- 33 tests réussis.
- Tests des colonnes OHLC.
- Tests des doublons et valeurs invalides.
- Tests FRED avec valeurs manquantes.
- Tests de fusion temporelle rétrograde.
- Tests de préservation des lignes marché.

## Sécurité et reproductibilité

- `.env` est ignoré par Git.
- Les données brutes et traitées sont ignorées par Git.
- Les secrets ne doivent jamais être ajoutés au dépôt.
- Les données doivent être regénérées localement après le clonage.

## Limites actuelles

- Période historique limitée aux données de validation initiales.
- Trois actifs testés pour la démonstration.
- Une seule série macroéconomique FRED dans IT-02.
- DuckDB, dbt, Power BI et l’automatisation CI restent à intégrer.

## Suivi du projet

- Plan des itérations : [docs/iterations/ITERATION_PLAN.md](docs/iterations/ITERATION_PLAN.md)
- Documentation : [docs/README.md](docs/README.md)
