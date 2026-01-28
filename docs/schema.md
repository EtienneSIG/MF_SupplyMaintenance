# Schéma de données - Production Automobile + Maintenance

## Vue d'ensemble

Ce schéma décrit toutes les tables de données pour la démo Microsoft Fabric production automobile et maintenance.
Les données sont organisées en trois domaines principaux :
- **Master Data** : structures (usines, lignes, stations, assets, shifts, produits)
- **Production** : ordres, lots, événements, qualité, downtime
- **Maintenance** : techniciens, work orders, actions, pièces, rapports

---

## Diagramme relationnel

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   PLANTS    │──────▶│    LINES    │──────▶│  STATIONS   │──────▶│   ASSETS    │
└─────────────┘       └─────────────┘       └─────────────┘       └─────────────┘
                              │                                            │
                              │                                            │
                              ▼                                            ▼
                       ┌─────────────┐                            ┌──────────────┐
                       │ PRODUCTION  │                            │ WORK_ORDERS  │
                       │   ORDERS    │                            └──────────────┘
                       └─────────────┘                                    │
                              │                                           │
                              ▼                                           ▼
                       ┌─────────────┐                            ┌──────────────┐
                       │ PRODUCTION  │                            │ MAINTENANCE  │
                       │  BATCHES    │                            │   ACTIONS    │
                       └─────────────┘                            └──────────────┘
                              │                                           │
                ┌─────────────┼─────────────┐                            │
                │             │             │                             │
                ▼             ▼             ▼                             ▼
        ┌────────────┐ ┌────────────┐ ┌────────────┐             ┌──────────────┐
        │  STATION   │ │  QUALITY   │ │  DOWNTIME  │             │ SPARE_PARTS  │
        │   EVENTS   │ │   CHECKS   │ │   EVENTS   │             └──────────────┘
        └────────────┘ └────────────┘ └────────────┘
                                             │
                                             │
                                             ▼
                                      ┌──────────────┐
                                      │   REPORTS    │
                                      │    (.txt)    │
                                      └──────────────┘
```

---

## Tables Master Data

### 1. `plants`

Table des usines de production.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `plant_id` | VARCHAR(20) | Identifiant unique de l'usine | **PK**, format `PLANT_XX` |
| `plant_name` | VARCHAR(100) | Nom de l'usine | NOT NULL |
| `country` | VARCHAR(50) | Pays | |
| `timezone` | VARCHAR(50) | Fuseau horaire | Défaut 'Europe/Paris' |
| `max_capacity_units_per_day` | INTEGER | Capacité max (unités/jour) | > 0 |

**Cardinalité** : 2 lignes

**Index recommandés** :
- `plant_id` (PK)

---

### 2. `lines`

Lignes de production au sein des usines.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `line_id` | VARCHAR(20) | Identifiant unique de la ligne | **PK**, format `LINE_XXX` |
| `plant_id` | VARCHAR(20) | Usine parente | **FK** → `plants.plant_id` |
| `line_name` | VARCHAR(100) | Nom de la ligne | Ex: Line_A, Line_B |
| `product_type` | VARCHAR(50) | Type de produit principal | Sedan, SUV, Hatchback |
| `commissioned_date` | DATETIME | Date de mise en service | ISO 8601 |

**Cardinalité** : 4 lignes (2 par usine)

**Relations** :
- `plant_id` → `plants.plant_id` (N:1)

**Index recommandés** :
- `line_id` (PK)
- `plant_id` (FK)

---

### 3. `stations`

Postes de travail / stations le long d'une ligne.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `station_id` | VARCHAR(20) | Identifiant unique de la station | **PK**, format `STN_XXXX` |
| `line_id` | VARCHAR(20) | Ligne parente | **FK** → `lines.line_id` |
| `station_name` | VARCHAR(100) | Nom de la station | Ex: Welding_01 |
| `station_type` | VARCHAR(50) | Type de station | Stamping, Welding, Paint, Assembly, etc. |
| `sequence_order` | INTEGER | Ordre dans la ligne | 1, 2, 3... |
| `target_cycle_time_sec` | INTEGER | Temps de cycle cible (secondes) | Défaut 45 sec |

**Cardinalité** : 40 lignes

**Relations** :
- `line_id` → `lines.line_id` (N:1)

**Index recommandés** :
- `station_id` (PK)
- `line_id` (FK)
- `station_type`

---

### 4. `assets`

Équipements / machines affectés aux stations.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `asset_id` | VARCHAR(20) | Identifiant unique de l'asset | **PK**, format `ASSET_XXXXX` |
| `station_id` | VARCHAR(20) | Station parente | **FK** → `stations.station_id` |
| `asset_name` | VARCHAR(200) | Nom de l'équipement | |
| `asset_type` | VARCHAR(50) | Type d'équipement | Welding, Paint, Assembly, etc. |
| `vendor` | VARCHAR(100) | Fournisseur | Siemens, ABB, Kuka, Fanuc, etc. |
| `model` | VARCHAR(50) | Modèle | Ex: X123, Z456 |
| `criticality` | VARCHAR(20) | Criticité | critical, high, medium, low |
| `install_date` | DATETIME | Date d'installation | ISO 8601 |
| `warranty_expiry` | DATETIME | Fin de garantie | ISO 8601 |

**Cardinalité** : 120 lignes

**Relations** :
- `station_id` → `stations.station_id` (N:1)

**Distribution criticité** :
- critical: 15%
- high: 25%
- medium: 40%
- low: 20%

**Index recommandés** :
- `asset_id` (PK)
- `station_id` (FK)
- `criticality`

---

### 5. `shifts`

Planning des shifts (équipes de production).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `shift_id` | VARCHAR(20) | Identifiant unique du shift | **PK**, format `SHIFT_XXXXXX` |
| `shift_date` | DATE | Date du shift | Format YYYY-MM-DD |
| `shift_name` | VARCHAR(20) | Nom du shift | Morning, Afternoon, Night |
| `start_time` | TIME | Heure de début | HH:MM |
| `end_time` | TIME | Heure de fin | HH:MM |
| `planned_crew_size` | INTEGER | Effectif prévu | 40-60 personnes |

**Cardinalité** : ~540 lignes (60 jours × 3 shifts/jour × 3)

**Shifts standards** :
- Morning: 06:00-14:00
- Afternoon: 14:00-22:00
- Night: 22:00-06:00

**Index recommandés** :
- `shift_id` (PK)
- `shift_date`

---

### 6. `products`

Modèles de voitures produites.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `product_id` | VARCHAR(20) | Identifiant unique du produit | **PK**, format `PROD_XXX` |
| `model_name` | VARCHAR(100) | Nom du modèle | Ex: SUV_Thunder |
| `trim_level` | VARCHAR(50) | Niveau de finition | Base, Comfort, Premium, Luxury |
| `base_price_eur` | INTEGER | Prix de base (EUR) | 18 000 - 75 000 |
| `complexity_score` | INTEGER | Score de complexité (1-10) | 10 = très complexe |
| `avg_production_time_min` | INTEGER | Temps de production moyen (min) | 240-480 min |

**Cardinalité** : 15 lignes

**Index recommandés** :
- `product_id` (PK)
- `model_name`

---

## Tables Production

### 7. `production_orders`

Ordres de fabrication (OF).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `order_id` | VARCHAR(20) | Identifiant unique de l'ordre | **PK**, format `ORD_XXXXXX` |
| `plant_id` | VARCHAR(20) | Usine | **FK** → `plants.plant_id` |
| `line_id` | VARCHAR(20) | Ligne de production | **FK** → `lines.line_id` |
| `product_id` | VARCHAR(20) | Produit à fabriquer | **FK** → `products.product_id` |
| `planned_qty` | INTEGER | Quantité planifiée | 50-200 unités |
| `planned_start` | DATETIME | Début planifié | ISO 8601 |
| `planned_end` | DATETIME | Fin planifiée | ISO 8601 |
| `status` | VARCHAR(20) | Statut | completed, in_progress, planned |
| `priority` | VARCHAR(20) | Priorité | normal, high, urgent |

**Cardinalité** : 1 500 lignes

**Relations** :
- `plant_id` → `plants.plant_id` (N:1)
- `line_id` → `lines.line_id` (N:1)
- `product_id` → `products.product_id` (N:1)

**Index recommandés** :
- `order_id` (PK)
- `plant_id`, `line_id`, `product_id` (FK)
- `planned_start`

---

### 8. `production_batches`

Lots de production (subdivision des ordres).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `batch_id` | VARCHAR(20) | Identifiant unique du lot | **PK**, format `BATCH_XXXXXX` |
| `order_id` | VARCHAR(20) | Ordre parent | **FK** → `production_orders.order_id` |
| `batch_sequence` | INTEGER | Numéro de séquence | 1, 2, 3... |
| `start_actual` | DATETIME | Début réel | ISO 8601 |
| `end_actual` | DATETIME | Fin réelle | ISO 8601 |
| `produced_qty` | INTEGER | Quantité produite | 25-35 unités |
| `scrap_qty` | INTEGER | Quantité rebutée | |
| `rework_qty` | INTEGER | Quantité en reprise | |
| `good_qty` | INTEGER | Quantité bonne | `produced_qty - scrap_qty - rework_qty` |

**Cardinalité** : 4 000 lignes

**Relations** :
- `order_id` → `production_orders.order_id` (N:1)

**Index recommandés** :
- `batch_id` (PK)
- `order_id` (FK)
- `start_actual`

---

### 9. `station_events`

Événements enregistrés par station (cycle times).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `event_id` | VARCHAR(20) | Identifiant unique de l'événement | **PK**, format `EVT_XXXXXXXX` |
| `batch_id` | VARCHAR(20) | Lot concerné | **FK** → `production_batches.batch_id` |
| `station_id` | VARCHAR(20) | Station | **FK** → `stations.station_id` |
| `timestamp` | DATETIME | Horodatage | ISO 8601 |
| `cycle_time_sec` | INTEGER | Temps de cycle (secondes) | Moyenne ~45s, std 8s |
| `ok_flag` | INTEGER | OK ou NOK | 0 = NOK, 1 = OK |
| `defect_code` | VARCHAR(50) | Code de défaut si NOK | Peut être vide |

**Cardinalité** : 400 000 lignes (~100 events par batch)

**Relations** :
- `batch_id` → `production_batches.batch_id` (N:1)
- `station_id` → `stations.station_id` (N:1)

**Index recommandés** :
- `event_id` (PK)
- `batch_id`, `station_id` (FK)
- `timestamp`
- `ok_flag`

---

### 10. `quality_checks`

Contrôles qualité (inspections).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `check_id` | VARCHAR(20) | Identifiant unique du contrôle | **PK**, format `QC_XXXXXX` |
| `batch_id` | VARCHAR(20) | Lot inspecté | **FK** → `production_batches.batch_id` |
| `check_type` | VARCHAR(50) | Type de contrôle | visual_inspection, dimensional_check, leak_test, etc. |
| `result` | VARCHAR(20) | Résultat | pass, fail |
| `defect_code` | VARCHAR(50) | Code de défaut si fail | Peut être vide |
| `severity` | VARCHAR(20) | Sévérité | critical, major, minor, cosmetic |
| `inspector_id` | VARCHAR(20) | Inspecteur | Format `INSP_XXX` |
| `timestamp` | DATETIME | Horodatage | ISO 8601 |

**Cardinalité** : 25 000 lignes

**Relations** :
- `batch_id` → `production_batches.batch_id` (N:1)

**Distribution des codes de défaut** :
- paint_defect: 30%
- dimensional: 20%
- assembly_gap: 15%
- welding_defect: 12%
- electrical_test_fail: 10%
- leak_test_fail: 8%
- other: 5%

**Index recommandés** :
- `check_id` (PK)
- `batch_id` (FK)
- `result`
- `severity`

---

### 11. `downtime_events`

Événements d'arrêt (downtime).

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `downtime_id` | VARCHAR(20) | Identifiant unique de l'arrêt | **PK**, format `DT_XXXXXX` |
| `asset_id` | VARCHAR(20) | Asset en panne | **FK** → `assets.asset_id` |
| `batch_id` | VARCHAR(20) | Lot impacté | **FK** → `production_batches.batch_id` |
| `start_time` | DATETIME | Début de l'arrêt | ISO 8601 |
| `end_time` | DATETIME | Fin de l'arrêt | ISO 8601 |
| `duration_min` | INTEGER | Durée (minutes) | Calculé |
| `reason_code` | VARCHAR(50) | Raison de l'arrêt | mechanical_failure, electrical_failure, etc. |
| `planned_flag` | INTEGER | Arrêt planifié ? | 0 = non planifié, 1 = planifié |
| `impact_qty` | INTEGER | Nombre d'unités perdues | 0 si planifié |

**Cardinalité** : 3 000 lignes

**Relations** :
- `asset_id` → `assets.asset_id` (N:1)
- `batch_id` → `production_batches.batch_id` (N:1)

**Raisons d'arrêt** :
- mechanical_failure: 25% (durée moy: 180 min)
- electrical_failure: 15% (durée moy: 120 min)
- hydraulic_leak: 10% (durée moy: 90 min)
- sensor_fault: 12% (durée moy: 45 min)
- software_error: 8% (durée moy: 30 min)
- tool_wear: 15% (durée moy: 60 min)
- material_jam: 10% (durée moy: 25 min)
- other: 5% (durée moy: 40 min)

**Index recommandés** :
- `downtime_id` (PK)
- `asset_id`, `batch_id` (FK)
- `start_time`
- `reason_code`
- `planned_flag`

---

## Tables Maintenance

### 12. `technicians`

Techniciens de maintenance.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `tech_id` | VARCHAR(20) | Identifiant unique du technicien | **PK**, format `TECH_XXX` |
| `skill_level` | VARCHAR(20) | Niveau de compétence | L1, L2, L3, Expert |
| `team` | VARCHAR(20) | Équipe | Team_A, Team_B, Team_C |
| `shift_pattern` | VARCHAR(20) | Pattern de shift | Morning, Afternoon, Night, Rotating |
| `hire_date` | DATETIME | Date d'embauche | ISO 8601 |

**Cardinalité** : 30 lignes

**Index recommandés** :
- `tech_id` (PK)
- `skill_level`
- `team`

---

### 13. `spare_parts`

Pièces de rechange.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `part_id` | VARCHAR(20) | Identifiant unique de la pièce | **PK**, format `PART_XXXX` |
| `part_name` | VARCHAR(100) | Nom de la pièce | Ex: bearing_6205 |
| `category` | VARCHAR(50) | Catégorie | Bearing, Belt, Motor, Pneumatic, etc. |
| `unit_cost_eur` | DECIMAL(10,2) | Coût unitaire (EUR) | 10-2000 |
| `lead_time_days` | INTEGER | Délai d'approvisionnement (jours) | 1-30 |
| `stock_qty` | INTEGER | Quantité en stock | 0-100 |
| `reorder_point` | INTEGER | Point de re-commande | 5-20 |

**Cardinalité** : 200 lignes

**Index recommandés** :
- `part_id` (PK)
- `category`
- `stock_qty`

---

### 14. `work_orders`

Ordres de travail (WO) de maintenance.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `wo_id` | VARCHAR(20) | Identifiant unique du WO | **PK**, format `WO_XXXXXX` |
| `asset_id` | VARCHAR(20) | Asset concerné | **FK** → `assets.asset_id` |
| `plant_id` | VARCHAR(20) | Usine | **FK** → `plants.plant_id` |
| `failure_mode` | VARCHAR(50) | Mode de panne | bearing_wear, belt_breakage, etc. |
| `priority` | VARCHAR(20) | Priorité | emergency, urgent, normal, low |
| `status` | VARCHAR(20) | Statut | open, in_progress, closed, cancelled |
| `opened_at` | DATETIME | Date d'ouverture | ISO 8601 |
| `closed_at` | DATETIME | Date de clôture | ISO 8601, peut être vide |
| `downtime_min` | INTEGER | Temps d'arrêt (minutes) | |

**Cardinalité** : 2 000 lignes

**Relations** :
- `asset_id` → `assets.asset_id` (N:1)
- `plant_id` → `plants.plant_id` (N:1)

**Modes de panne** :
- bearing_wear: 20%
- belt_breakage: 15%
- motor_overload: 12%
- pneumatic_leak: 10%
- hydraulic_failure: 10%
- electrical_short: 8%
- sensor_drift: 8%
- lubrication_issue: 7%
- other: 10%

**Priorités** :
- emergency: 10%
- urgent: 25%
- normal: 50%
- low: 15%

**Index recommandés** :
- `wo_id` (PK)
- `asset_id`, `plant_id` (FK)
- `failure_mode`
- `priority`
- `status`
- `opened_at`

---

### 15. `maintenance_actions`

Actions de maintenance réalisées dans un WO.

| Colonne | Type | Description | Contraintes |
|---------|------|-------------|-------------|
| `action_id` | VARCHAR(20) | Identifiant unique de l'action | **PK**, format `ACT_XXXXXX` |
| `wo_id` | VARCHAR(20) | WO parent | **FK** → `work_orders.wo_id` |
| `action_type` | VARCHAR(50) | Type d'action | replace_part, repair, adjust, lubricate, clean, calibrate |
| `part_id` | VARCHAR(20) | Pièce utilisée | **FK** → `spare_parts.part_id`, peut être vide |
| `quantity` | INTEGER | Quantité de pièces | 0 si pas de pièce |
| `duration_min` | INTEGER | Durée de l'action (minutes) | |
| `notes_short` | VARCHAR(200) | Notes courtes | |

**Cardinalité** : 5 000 lignes

**Relations** :
- `wo_id` → `work_orders.wo_id` (N:1)
- `part_id` → `spare_parts.part_id` (N:1, optionnel)

**Types d'action** :
- replace_part: 40% (durée moy: 90 min)
- repair: 25% (durée moy: 120 min)
- adjust: 15% (durée moy: 30 min)
- lubricate: 10% (durée moy: 15 min)
- clean: 5% (durée moy: 20 min)
- calibrate: 5% (durée moy: 45 min)

**Index recommandés** :
- `action_id` (PK)
- `wo_id`, `part_id` (FK)
- `action_type`

---

### 16. `reports` (fichiers .txt)

Rapports d'intervention (comptes rendus texte).

**Format** : Un fichier `.txt` par work order, nommé `{wo_id}.txt`

**Structure du fichier** :
```
WO_ID: WO_000123
ASSET_ID: ASSET_00042
ASSET_NAME: Welding_Machine_1
DATE: 2025-12-15 08:30:00
FAILURE_MODE: electrical_short
PRIORITY: urgent

=== RAPPORT D'INTERVENTION ===

## SYMPTÔMES OBSERVÉS
Court-circuit détecté, disjoncteur déclenché. Armoire électrique en défaut.

## DIAGNOSTIC
Isolation du câble endommagée par frottement mécanique.

## ACTIONS RÉALISÉES
Remplacement câble défectueux + vérification isolation (500V, >1MΩ).

## PIÈCES UTILISÉES
- wire_harness (x1)
- relay_24v (x2)

## TEMPS D'ARRÊT
Durée totale : 120 minutes
Impact production : CRITIQUE

## REMISE EN SERVICE
✅ Équipement remis en service avec succès.
Tests de validation effectués : OK

## RECOMMANDATIONS
🔌 Protéger câblage exposé (gaine annelée ou chemin de câbles).

Contact technicien: 01 23 45 67 89
```

**Cardinalité** : 2 000 fichiers .txt

**Contenu** :
- 7 sections (symptômes, diagnostic, actions, pièces, temps d'arrêt, remise en service, recommandations)
- Français technique/terrain
- Peut contenir de faux contacts (téléphone fictif) pour démo PII detection

**Relation logique** :
- Nom du fichier correspond à `work_orders.wo_id`
- Métadonnées en en-tête permettent le parsing

---

## Clés de Jointure Importantes

### Lien Production ↔ Assets ↔ Downtime

**Question métier** : Quels assets causent le plus d'arrêts et d'impact sur la production ?

```sql
SELECT a.asset_id, a.asset_name, a.criticality,
       COUNT(dt.downtime_id) as nb_downtimes,
       SUM(dt.duration_min) as total_downtime_min,
       SUM(dt.impact_qty) as total_lost_units
FROM assets a
JOIN downtime_events dt ON a.asset_id = dt.asset_id
WHERE dt.planned_flag = 0
GROUP BY a.asset_id, a.asset_name, a.criticality
ORDER BY total_downtime_min DESC
```

### Lien Assets ↔ Work Orders ↔ Rapports

**Question métier** : Analyser les interventions récurrentes sur un asset critique

```sql
SELECT a.asset_id, a.asset_name,
       COUNT(wo.wo_id) as nb_work_orders,
       wo.failure_mode,
       AVG(wo.downtime_min) as avg_mttr
FROM assets a
JOIN work_orders wo ON a.asset_id = wo.asset_id
WHERE a.criticality = 'critical'
GROUP BY a.asset_id, a.asset_name, wo.failure_mode
ORDER BY nb_work_orders DESC
```

### Lien Batches ↔ Quality ↔ Downtime

**Question métier** : Corrélation entre downtime et défauts qualité

```sql
SELECT b.batch_id,
       COUNT(DISTINCT qc.check_id) FILTER (WHERE qc.result = 'fail') as nb_defects,
       COUNT(DISTINCT dt.downtime_id) as nb_downtimes,
       b.scrap_qty, b.rework_qty
FROM production_batches b
LEFT JOIN quality_checks qc ON b.batch_id = qc.batch_id
LEFT JOIN downtime_events dt ON b.batch_id = dt.batch_id
GROUP BY b.batch_id, b.scrap_qty, b.rework_qty
HAVING COUNT(DISTINCT dt.downtime_id) > 0
```

---

## Mesures DAX Recommandées (OEE et KPIs Maintenance)

```dax
// ===== OEE (Overall Equipment Effectiveness) =====

// Disponibilité (Availability)
Planned Production Time = 
    SUMX(production_batches, 
        DATEDIFF(batches[start_actual], batches[end_actual], MINUTE))

Total Downtime = 
    SUMX(downtime_events, 
        downtime_events[duration_min])

Availability = 
    DIVIDE(
        [Planned Production Time] - [Total Downtime],
        [Planned Production Time]
    )

// Performance
Ideal Cycle Time = 
    SUMX(station_events, stations[target_cycle_time_sec])

Actual Cycle Time = 
    SUMX(station_events, station_events[cycle_time_sec])

Performance = 
    DIVIDE([Ideal Cycle Time], [Actual Cycle Time])

// Qualité (Quality)
Total Produced = SUMX(production_batches, batches[produced_qty])
Total Good = SUMX(production_batches, batches[good_qty])

Quality = DIVIDE([Total Good], [Total Produced])

// OEE Global
OEE = [Availability] * [Performance] * [Quality]

// ===== Maintenance KPIs =====

// MTTR (Mean Time To Repair)
MTTR = 
    AVERAGE(work_orders[downtime_min])

// MTBF (Mean Time Between Failures)
MTBF = 
    DIVIDE(
        [Planned Production Time],
        COUNTROWS(FILTER(downtime_events, downtime_events[planned_flag] = 0))
    )

// Coût total downtime non planifié
Downtime Cost = 
    SUMX(
        FILTER(downtime_events, downtime_events[planned_flag] = 0),
        downtime_events[duration_min] * 500  // 500 EUR/min
    )

// Coût scrap
Scrap Cost = 
    SUMX(production_batches, batches[scrap_qty] * 8000)  // 8000 EUR/unité

// Coût total qualité
Quality Cost = [Scrap Cost] + ([Rework Cost])
```

---

## Notes Techniques

### Encodage et formats
- **Encodage** : UTF-8 (tous les fichiers)
- **Séparateur CSV** : virgule (`,`)
- **Dates** : ISO 8601 (`YYYY-MM-DD HH:MM:SS`)
- **Décimales** : point (`.`)
- **Noms de colonnes** : snake_case

### Cohérence référentielle
- Tous les `asset_id` dans `downtime_events` et `work_orders` existent dans `assets`
- Tous les `batch_id` dans `station_events`, `quality_checks`, `downtime_events` existent dans `production_batches`
- Les `part_id` dans `maintenance_actions` existent dans `spare_parts` (ou sont vides)

### Fenêtre temporelle
- **Période** : 60 jours (2025-11-01 → 2025-12-31)
- **Lien temporel WO/Downtime** : certains downtimes génèrent des WO dans les 24h

### Seed
- **Seed stable** : 42 (reproductibilité garantie)

---

## Formules Métier

### OEE World Class
- **Cible OEE** : ≥ 85%
  - Availability ≥ 90%
  - Performance ≥ 95%
  - Quality ≥ 99%

### Coûts
- Downtime non planifié : **500 EUR/minute**
- Scrap par unité : **8 000 EUR**
- Rework par unité : **2 000 EUR**
- Main d'œuvre technicien : **60 EUR/heure**
