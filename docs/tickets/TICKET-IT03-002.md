# TICKET-IT03-002 - Moyennes mobiles et rendement excédentaire

- **Itération :** IT-03
- **Statut :** Validé
- **Priorité :** Haute
- **Dépendances :** TICKET-IT03-001

## Objectif

Calculer les moyennes mobiles simples du cours de clôture, convertir le rendement annuel DGS10 en taux quotidien et produire le rendement excédentaire pour chaque actif.

## Règles de calcul

- `sma_20` et `sma_50` sont les moyennes glissantes du cours `close`, avec une fenêtre complète de 20 ou 50 séances.
- Le taux DGS10 est exprimé en pourcentage annuel. Le taux quotidien utilisé dans cette itération est l'approximation simple `DGS10 / 100 / 252`.
- `excess_return` est égal à `simple_return - risk_free_daily`.
- Le taux DGS10 fusionné en IT-02 est utilisé tel quel à chaque date de marché; il ne doit jamais être remplacé par une observation FRED future.
- Les indicateurs sont calculés après tri chronologique et séparément par symbole.

## Critères d’acceptation

- [x] Les colonnes `sma_20`, `sma_50`, `risk_free_daily` et `excess_return` sont produites.
- [x] Les moyennes mobiles utilisent uniquement le cours de clôture de la date courante et des séances antérieures, avec fenêtres complètes.
- [x] Le taux DGS10 en pourcentage est converti en taux décimal quotidien par division par `100 * 252`.
- [x] Le rendement excédentaire est calculé à partir du rendement simple et du taux sans risque quotidien.
- [x] Une valeur DGS10 manquante ne génère ni taux sans risque ni rendement excédentaire artificiels.
- [x] Aucun indicateur ne dépend d'une donnée postérieure à la date évaluée.
- [x] Les lignes et les colonnes d'origine sont conservées dans la sortie.

## Tests prévus

- Moyennes mobiles exactes sur des séries déterministes, y compris les premières fenêtres incomplètes.
- Conversion du taux DGS10 en pourcentage vers le taux quotidien décimal.
- Calcul exact du rendement excédentaire.
- Propagation contrôlée des valeurs manquantes du taux sans risque.
- Deux symboles entrelacés et vérification de l'absence de fuite temporelle.

## Fichiers attendus

- `src/compute_indicators.py`
- `tests/test_compute_indicators.py`
- `data/processed/market_indicators.parquet`

## Résultat de validation

Validé le 2026-12-04 : les tests confirment les fenêtres complètes des SMA, la conversion `DGS10 / (100 * 252)`, le rendement excédentaire et la propagation des valeurs manquantes. L'exécution sur les données IT-02 exporte 181 lignes pour les trois symboles. Les 45 tests de la suite complète passent.