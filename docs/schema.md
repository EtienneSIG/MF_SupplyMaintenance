- **Master Data** : structures (usines, lignes, stations, assets, shifts, produits)
│   PLANTS    │──────▶│    LINES    │──────▶│  STATIONS   │──────▶│   ASSETS    │
                       │ PRODUCTION  │                            │ WORK_ORDERS  │
        │  STATION   │ │  QUALITY   │ │  DOWNTIME  │             │ SPARE_PARTS  │
### 1. `plants`
### 2. `lines`
| `plant_id` | VARCHAR(20) | Usine parente | **FK** → `plants.plant_id` |
- `plant_id` → `plants.plant_id` (N:1)
### 3. `stations`
Postes de travail / stations le long d'une ligne.
| `line_id` | VARCHAR(20) | Ligne parente | **FK** → `lines.line_id` |
- `line_id` → `lines.line_id` (N:1)
### 4. `assets`
Équipements / machines affectés aux stations.
| `station_id` | VARCHAR(20) | Station parente | **FK** → `stations.station_id` |
- `station_id` → `stations.station_id` (N:1)
### 5. `shifts`
Planning des shifts (équipes de production).
**Cardinalité** : ~540 lignes (60 jours × 3 shifts/jour × 3)
**Shifts standards** :
### 6. `products`
### 7. `production_orders`
| `plant_id` | VARCHAR(20) | Usine | **FK** → `plants.plant_id` |
| `line_id` | VARCHAR(20) | Ligne de production | **FK** → `lines.line_id` |
| `product_id` | VARCHAR(20) | Produit à fabriquer | **FK** → `products.product_id` |
- `plant_id` → `plants.plant_id` (N:1)
- `line_id` → `lines.line_id` (N:1)
- `product_id` → `products.product_id` (N:1)
### 8. `production_batches`
| `order_id` | VARCHAR(20) | Ordre parent | **FK** → `production_orders.order_id` |
- `order_id` → `production_orders.order_id` (N:1)
### 9. `station_events`
| `batch_id` | VARCHAR(20) | Lot concerné | **FK** → `production_batches.batch_id` |
| `station_id` | VARCHAR(20) | Station | **FK** → `stations.station_id` |
- `batch_id` → `production_batches.batch_id` (N:1)
- `station_id` → `stations.station_id` (N:1)
### 10. `quality_checks`
| `batch_id` | VARCHAR(20) | Lot inspecté | **FK** → `production_batches.batch_id` |
- `batch_id` → `production_batches.batch_id` (N:1)
### 11. `downtime_events`
| `asset_id` | VARCHAR(20) | Asset en panne | **FK** → `assets.asset_id` |
| `batch_id` | VARCHAR(20) | Lot impacté | **FK** → `production_batches.batch_id` |
- `asset_id` → `assets.asset_id` (N:1)
- `batch_id` → `production_batches.batch_id` (N:1)
### 12. `technicians`
### 13. `spare_parts`
### 14. `work_orders`
| `asset_id` | VARCHAR(20) | Asset concerné | **FK** → `assets.asset_id` |
| `plant_id` | VARCHAR(20) | Usine | **FK** → `plants.plant_id` |
- `asset_id` → `assets.asset_id` (N:1)
- `plant_id` → `plants.plant_id` (N:1)
### 15. `maintenance_actions`
| `wo_id` | VARCHAR(20) | WO parent | **FK** → `work_orders.wo_id` |
| `part_id` | VARCHAR(20) | Pièce utilisée | **FK** → `spare_parts.part_id`, peut être vide |
- `wo_id` → `work_orders.wo_id` (N:1)
- `part_id` → `spare_parts.part_id` (N:1, optionnel)
- Nom du fichier correspond à `work_orders.wo_id`
### Lien Production ↔ Assets ↔ Downtime
**Question métier** : Quels assets causent le plus d'arrêts et d'impact sur la production ?
FROM assets a
JOIN downtime_events dt ON a.asset_id = dt.asset_id
### Lien Assets ↔ Work Orders ↔ Rapports
       COUNT(wo.wo_id) as nb_work_orders,
FROM assets a
JOIN work_orders wo ON a.asset_id = wo.asset_id
ORDER BY nb_work_orders DESC
FROM production_batches b
LEFT JOIN quality_checks qc ON b.batch_id = qc.batch_id
LEFT JOIN downtime_events dt ON b.batch_id = dt.batch_id
    SUMX(production_batches, 
    SUMX(downtime_events, 
        downtime_events[duration_min])
    SUMX(station_events, stations[target_cycle_time_sec])
    SUMX(station_events, station_events[cycle_time_sec])
Total Produced = SUMX(production_batches, batches[produced_qty])
Total Good = SUMX(production_batches, batches[good_qty])
    AVERAGE(work_orders[downtime_min])
        COUNTROWS(FILTER(downtime_events, downtime_events[planned_flag] = 0))
        FILTER(downtime_events, downtime_events[planned_flag] = 0),
        downtime_events[duration_min] * 500  // 500 EUR/min
    SUMX(production_batches, batches[scrap_qty] * 8000)  // 8000 EUR/unité
- Tous les `asset_id` dans `downtime_events` et `work_orders` existent dans `assets`
- Tous les `batch_id` dans `station_events`, `quality_checks`, `downtime_events` existent dans `production_batches`
- Les `part_id` dans `maintenance_actions` existent dans `spare_parts` (ou sont vides)
