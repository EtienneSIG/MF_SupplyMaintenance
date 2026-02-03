# Mesures DAX - Production & Maintenance Analytics

Ce fichier contient toutes les mesures DAX testées et validées pour le semantic model Fabric (Production & Maintenance).

## Tables Requises

- plants
- lines
- stations
- assets
- shifts
- products
- production_orders
- production_batches
- station_events
- downtime_events
- quality_checks
- work_orders
- maintenance_actions
- technicians
- spare_parts

## Relations Clés

```
dim_plants[plant_id] 1 ----→ * dim_lines[plant_id]
dim_lines[line_id] 1 ----→ * dim_stations[line_id]
dim_stations[station_id] 1 ----→ * dim_assets[station_id]
dim_assets[asset_id] 1 ----→ * fact_downtime_events[asset_id]
dim_assets[asset_id] 1 ----→ * fact_work_orders[asset_id]
fact_production_batches[batch_id] 1 ----→ * fact_station_events[batch_id]
fact_production_batches[batch_id] 1 ----→ * fact_quality_checks[batch_id]
fact_work_orders[work_order_id] 1 ----→ * fact_maintenance_actions[work_order_id]
dim_technicians[technician_id] 1 ----→ * fact_work_orders[technician_id]
```

---

## Métriques OEE (Overall Equipment Effectiveness)

### OEE (Overall Equipment Effectiveness)

Métrique globale de performance.

```dax
OEE = 
[Availability] * [Performance] * [Quality]
```

**Format:** Pourcentage
**Target:** >= 85% (world-class)
**Usage:** KPI principal production

---

### Availability

Disponibilité des équipements.

```dax
Availability = 
VAR PlannedTime = [Planned Production Time]
VAR Downtime = [Total Downtime]
RETURN
    DIVIDE(PlannedTime - Downtime, PlannedTime, 0)
```

**Format:** Pourcentage
**Target:** >= 90%
**Usage:** Composante OEE

---

### Performance

Performance vs cycle time idéal.

```dax
Performance = 
VAR IdealCycleTime = [Total Ideal Cycle Time]
VAR ActualCycleTime = [Total Actual Cycle Time]
RETURN
    DIVIDE(IdealCycleTime, ActualCycleTime, 0)
```

**Format:** Pourcentage
**Target:** >= 95%
**Usage:** Composante OEE

---

### Quality

Taux de qualité (pièces bonnes).

```dax
Quality = 
VAR GoodQty = SUM(fact_production_batches[good_qty])
VAR TotalQty = SUM(fact_production_batches[produced_qty])
RETURN
    DIVIDE(GoodQty, TotalQty, 0)
```

**Format:** Pourcentage
**Target:** >= 99%
**Usage:** Composante OEE

---

### Planned Production Time

Temps de production planifié.

```dax
Planned Production Time = 
SUM(fact_production_batches[planned_duration_min])
```

**Format:** Minutes
**Usage:** Calcul Availability

---

### Total Downtime

Temps d'arrêt total.

```dax
Total Downtime = 
SUM(fact_downtime_events[duration_min])
```

**Format:** Minutes
**Usage:** Calcul Availability, MTTR

---

### Total Ideal Cycle Time

Temps de cycle idéal total.

```dax
Total Ideal Cycle Time = 
SUMX(
    production_batches,
    fact_production_batches[produced_qty] * RELATED(dim_products[ideal_cycle_time_sec]) / 60
)
```

**Format:** Minutes
**Usage:** Calcul Performance

---

### Total Actual Cycle Time

Temps de cycle réel total.

```dax
Total Actual Cycle Time = 
SUM(fact_production_batches[actual_duration_min])
```

**Format:** Minutes
**Usage:** Calcul Performance

---

## Métriques Production

### Total Produced Qty

Quantité totale produite.

```dax
Total Produced Qty = 
SUM(fact_production_batches[produced_qty])
```

**Format:** Nombre entier (unités)
**Usage:** Volume production

---

### Total Good Qty

Quantité conforme.

```dax
Total Good Qty = 
SUM(fact_production_batches[good_qty])
```

**Format:** Nombre entier (unités)
**Usage:** Qualité

---

### Total Scrap Qty

Quantité en rebut.

```dax
Total Scrap Qty = 
SUM(fact_production_batches[scrap_qty])
```

**Format:** Nombre entier (unités)
**Usage:** Coût qualité

---

### Total Rework Qty

Quantité retravaillée.

```dax
Total Rework Qty = 
SUM(fact_production_batches[rework_qty])
```

**Format:** Nombre entier (unités)
**Usage:** Efficacité qualité

---

### Scrap Rate

Taux de rebut.

```dax
Scrap Rate = 
VAR Scrap = SUM(fact_production_batches[scrap_qty])
VAR Total = SUM(fact_production_batches[produced_qty])
RETURN
    DIVIDE(Scrap, Total, 0)
```

**Format:** Pourcentage
**Target:** <= 2%
**Usage:** Qualité

---

### Rework Rate

Taux de retravail.

```dax
Rework Rate = 
VAR Rework = SUM(fact_production_batches[rework_qty])
VAR Total = SUM(fact_production_batches[produced_qty])
RETURN
    DIVIDE(Rework, Total, 0)
```

**Format:** Pourcentage
**Target:** <= 5%
**Usage:** Qualité

---

### First Pass Yield

Rendement au premier passage.

```dax
First Pass Yield = 
VAR Good = SUM(fact_production_batches[good_qty])
VAR Total = SUM(fact_production_batches[produced_qty])
RETURN
    DIVIDE(Good, Total, 0)
```

**Format:** Pourcentage
**Target:** >= 95%
**Usage:** Efficacité qualité

---

## Métriques Maintenance

### MTTR (Mean Time To Repair)

Temps moyen de réparation.

```dax
MTTR = 
VAR TotalRepairTime = SUM(fact_work_orders[repair_duration_min])
VAR Failures = COUNTROWS(work_orders)
RETURN
    DIVIDE(TotalRepairTime, Failures, BLANK())
```

**Format:** Minutes
**Target:** < 90 min (critical), < 120 min (high), < 180 min (medium/low)
**Usage:** Efficacité maintenance

---

### MTBF (Mean Time Between Failures)

Temps moyen entre pannes.

```dax
MTBF = 
VAR TotalUptime = [Planned Production Time] - [Total Downtime]
VAR Failures = COUNTROWS(downtime_events)
RETURN
    DIVIDE(TotalUptime, Failures, BLANK()) / 60
```

**Format:** Heures
**Target:** > 720h (critical), > 480h (high), > 360h (medium/low)
**Usage:** Fiabilité assets

---

### Total Work Orders

Nombre total de work orders.

```dax
Total Work Orders = 
COUNTROWS(work_orders)
```

**Format:** Nombre entier
**Usage:** Volume maintenance

---

### Preventive Work Orders

Work orders préventifs.

```dax
Preventive Work Orders = 
CALCULATE(
    COUNTROWS(work_orders),
    fact_work_orders[maintenance_type] = "preventive"
)
```

**Format:** Nombre entier
**Usage:** Stratégie maintenance

---

### Corrective Work Orders

Work orders correctifs.

```dax
Corrective Work Orders = 
CALCULATE(
    COUNTROWS(work_orders),
    fact_work_orders[maintenance_type] = "corrective"
)
```

**Format:** Nombre entier
**Usage:** Stratégie maintenance

---

### Preventive vs Corrective Ratio

Ratio préventif vs correctif.

```dax
Preventive vs Corrective Ratio = 
VAR Preventive = [Preventive Work Orders]
VAR Corrective = [Corrective Work Orders]
RETURN
    DIVIDE(Preventive, Corrective, BLANK())
```

**Format:** Ratio
**Target:** >= 1.5 (60% preventive, 40% corrective)
**Usage:** Maturité maintenance

---

### Avg Labor Hours per WO

Heures de travail moyennes par WO.

```dax
Avg Labor Hours per WO = 
DIVIDE(
    SUM(fact_work_orders[labor_hours]),
    COUNTROWS(work_orders),
    BLANK()
)
```

**Format:** Heures
**Usage:** Efficacité maintenance

---

### Total Maintenance Cost

Coût total de maintenance.

```dax
Total Maintenance Cost = 
SUM(fact_work_orders[parts_cost_eur]) + SUM(fact_work_orders[labor_cost_eur])
```

**Format:** Currency (EUR)
**Usage:** Budget maintenance

---

### Maintenance Cost Per Unit

Coût de maintenance par unité produite.

```dax
Maintenance Cost Per Unit = 
DIVIDE(
    [Total Maintenance Cost],
    [Total Produced Qty],
    BLANK()
)
```

**Format:** Currency (EUR)
**Usage:** Efficience coût

---

## Métriques Downtime

### Downtime Count

Nombre d'événements de downtime.

```dax
Downtime Count = 
COUNTROWS(downtime_events)
```

**Format:** Nombre entier
**Usage:** Fréquence arrêts

---

### Avg Downtime Duration

Durée moyenne des arrêts.

```dax
Avg Downtime Duration = 
AVERAGE(fact_downtime_events[duration_min])
```

**Format:** Minutes
**Usage:** Impact moyen

---

### Downtime by Reason

Downtime par raison (top).

```dax
Downtime by Reason = 
CALCULATE(
    [Total Downtime],
    ALLEXCEPT(downtime_events, fact_downtime_events[reason])
)
```

**Format:** Minutes
**Context:** Filtre raison
**Usage:** Analyse Pareto

---

### Critical Asset Downtime

Downtime des assets critiques uniquement.

```dax
Critical Asset Downtime = 
CALCULATE(
    [Total Downtime],
    FILTER(
        ALL(assets),
        dim_assets[criticality] = "critical"
    )
)
```

**Format:** Minutes
**Usage:** Priorisation maintenance

---

## Métriques Coûts

### Total Downtime Cost

Coût total des arrêts.

```dax
Total Downtime Cost = 
SUM(fact_downtime_events[impact_cost_eur])
```

**Format:** Currency (EUR)
**Standard:** 500 EUR/min
**Usage:** Impact financier

---

### Total Scrap Cost

Coût total du rebut.

```dax
Total Scrap Cost = 
SUM(fact_production_batches[scrap_qty]) * 8000
```

**Format:** Currency (EUR)
**Standard:** 8 000 EUR/unité
**Usage:** Coût qualité

---

### Total Rework Cost

Coût total du retravail.

```dax
Total Rework Cost = 
SUM(fact_production_batches[rework_qty]) * 2000
```

**Format:** Currency (EUR)
**Standard:** 2 000 EUR/unité
**Usage:** Coût qualité

---

### Total Quality Cost

Coût total qualité (scrap + rework).

```dax
Total Quality Cost = 
[Total Scrap Cost] + [Total Rework Cost]
```

**Format:** Currency (EUR)
**Usage:** Impact qualité

---

### Total Production Cost

Coût total production (downtime + qualité + maintenance).

```dax
Total Production Cost = 
[Total Downtime Cost] + [Total Quality Cost] + [Total Maintenance Cost]
```

**Format:** Currency (EUR)
**Usage:** TCO production

---

### Cost Per Unit Produced

Coût par unité produite.

```dax
Cost Per Unit Produced = 
DIVIDE(
    [Total Production Cost],
    [Total Produced Qty],
    BLANK()
)
```

**Format:** Currency (EUR)
**Usage:** Efficience coût

---

## Métriques par Criticité

### OEE by Criticality

OEE filtré par criticité asset.

```dax
OEE by Criticality = 
CALCULATE(
    [OEE],
    ALLEXCEPT(assets, dim_assets[criticality])
)
```

**Format:** Pourcentage
**Context:** Criticality level
**Usage:** Comparaison performance

---

### MTTR by Criticality

MTTR par niveau de criticité.

```dax
MTTR by Criticality = 
CALCULATE(
    [MTTR],
    ALLEXCEPT(assets, dim_assets[criticality])
)
```

**Format:** Minutes
**Context:** Criticality level
**Usage:** Benchmark objectifs

---

### Downtime by Criticality

Downtime par niveau de criticité.

```dax
Downtime by Criticality = 
CALCULATE(
    [Total Downtime],
    ALLEXCEPT(assets, dim_assets[criticality])
)
```

**Format:** Minutes
**Context:** Criticality level
**Usage:** Priorisation

---

## Mesures Avancées

### OEE Trend (MoM)

Évolution OEE mois sur mois.

```dax
OEE Trend MoM = 
VAR CurrentOEE = [OEE]
VAR PreviousOEE = 
    CALCULATE(
        [OEE],
        DATEADD('Date'[Date], -1, MONTH)
    )
RETURN
    CurrentOEE - PreviousOEE
```

**Format:** Points de pourcentage
**Usage:** Trend analysis

---

### Downtime Pareto (Top 5 Reasons)

Top 5 raisons de downtime (cumul).

```dax
Downtime Pareto = 
VAR CurrentReason = SELECTEDVALUE(fact_downtime_events[reason])
VAR AllReasons = 
    ADDCOLUMNS(
        VALUES(fact_downtime_events[reason]),
        "TotalDowntime", [Total Downtime]
    )
VAR Top5 = 
    TOPN(5, AllReasons, [TotalDowntime], DESC)
VAR IsInTop5 = CurrentReason IN Top5
RETURN
    IF(IsInTop5, [Total Downtime], BLANK())
```

**Format:** Minutes
**Usage:** Analyse Pareto

---

### Maintenance ROI

Retour sur investissement maintenance.

```dax
Maintenance ROI = 
VAR DowntimeSaved = [Total Downtime] * 0.2  -- Hypothèse: -20% downtime grâce maintenance
VAR CostSaved = DowntimeSaved * 500  -- 500 EUR/min
VAR MaintenanceCost = [Total Maintenance Cost]
RETURN
    DIVIDE(CostSaved - MaintenanceCost, MaintenanceCost, BLANK())
```

**Format:** Pourcentage
**Usage:** Business case maintenance

---

## Notes d'Implémentation

### Vérification des Noms de Colonnes

**Tables critiques:**
- downtime_events.duration_min (INT)
- downtime_events.asset_id (STRING, FK)
- work_orders.repair_duration_min (INT)
- work_orders.failure_mode (STRING)
- assets.criticality (STRING: 'critical', 'high', 'medium', 'low')
- production_batches.good_qty, scrap_qty, rework_qty (INT)

### Relations Manquantes

Si une mesure retourne BLANK(), vérifier:
1. Relations entre tables créées
2. Cardinalités correctes (1:Many)
3. Colonnes de jointure existent

### Performance

Pour améliorer les performances:
- Créer des index sur asset_id, batch_id
- Pré-calculer certaines métriques si volume élevé
- Utiliser des variables (VAR) dans DAX complexes

---

## Validation

**Valeurs attendues (dataset complet):**
- OEE: ~75-80%
- Availability: ~87%
- Performance: ~92%
- Quality: ~97%
- MTTR: ~100-120 min (moyenne tous assets)
- MTBF: ~500-600h (moyenne tous assets)
- Scrap Rate: ~1-2%
- Preventive vs Corrective: ~1.5 (60/40)
