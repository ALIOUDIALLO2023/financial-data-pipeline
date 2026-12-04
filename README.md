# Pilier 1 - Pipeline de données financières

## Objectif

Automatiser l’ingestion, la validation, la transformation et la publication de données financières canadiennes et internationales.

## Sources prévues

- Yahoo Finance avec `yfinance` : prix, dividendes et métadonnées.
- Federal Reserve Economic Data avec `fredapi` : taux et séries macroéconomiques.

## Architecture

```text
API/source -> data/raw -> validation -> Parquet -> DuckDB -> dbt -> data mart -> BI/Quant
```

## Structure

- `config/` : actifs suivis et paramètres.
- `src/` : extraction, validation, transformation et orchestration.
- `data/raw/` : données sources immuables.
- `data/processed/` : données transformées prêtes pour l’analyse.
- `data/quarantine/` : données rejetées par les validations.
- `dbt_project/` : modèles SQL, tests et profils dbt.
- `tests/` : tests Python automatisés.
- `notebooks/` : exploration interactive.
- `reports/` : rapports de qualité et documentation.
- `docs/` : plan des itérations, tickets, décisions et preuves de validation.
- `.github/workflows/` : validation automatique de chaque modification.

## Suivi professionnel des itérations

Le plan des itérations et les modèles de suivi se trouvent dans [docs/README.md](docs/README.md).

Pour chaque itération :

1. Mettre à jour son fichier dans `docs/iterations/`.
2. Créer un ticket documenté dans `docs/tickets/`.
3. Ouvrir une décision ADR si un arbitrage technique est requis.
4. Compléter `docs/validation/` uniquement avec des preuves vérifiables.
5. Fermer l’itération après les tests verts et la revue des critères d’acceptation.

## Règles de données

- Une ligne unique par date et symbole.
- Prix strictement positifs.
- Aucun OHLC incohérent.
- Aucun volume négatif.
- Aucun symbole ou devise manquant.
- Aucune date future.
- Données invalides isolées en quarantaine.

## Commandes

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/run_pipeline.py
python -m pytest -q
```

## Résultat attendu

Une table quotidienne validée contenant les prix, dividendes, rendements, volatilités, indicateurs et données macroéconomiques nécessaires aux projets BI et quantitatives suivants.
