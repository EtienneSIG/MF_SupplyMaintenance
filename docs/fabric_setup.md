# Guide de Déploiement Microsoft Fabric - Production & Maintenance

Ce guide décrit **étape par étape** comment déployer la démo "Production Automobile + Maintenance" dans Microsoft Fabric.

**Durée estimée** : 45-60 minutes

---

## 📋 Prérequis

### Accès Fabric

- [x] Workspace Microsoft Fabric (capacité F64 minimum recommandée)
- [x] Licence Power BI Premium ou Fabric
- [x] Rôle **Admin** ou **Member** sur le workspace
- [x] Feature **Data Agent (preview)** activée (Tenant Settings)

### Données Générées

- [x] Exécuter `src/generate_data.py` pour créer :
  - 11 fichiers CSV dans `data/raw/production/`
  - 5 fichiers CSV dans `data/raw/maintenance/`
  - 2 000 fichiers .txt dans `data/raw/maintenance/reports_txt/`

---

## 🏗️ Architecture de Déploiement

```mermaid
graph TB
    A[Local Files] -->|Upload| B[OneLake - Lakehouse Files]
    B -->|Load to Delta| C[Lakehouse Tables]
    B2[Reports .txt] -->|AI Transformation| C2[Table: maintenance_reports]
    C --> D[Semantic Model]
    C2 --> D
    D --> E[Fabric Data Agent]
    D --> F[Power BI Report]
```

---

## 📁 Étape 1 : Créer le Lakehouse

### 1.1 Créer le Lakehouse

1. Ouvrir votre **Workspace Fabric**
2. Cliquer **+ New** → **More options** → **Lakehouse**
3. Nom : `AutoProduction_Lakehouse`
4. Cliquer **Create**

⏱️ **Temps d'attente** : ~30 secondes

---

### 1.2 Structure du Lakehouse

Le Lakehouse contient 2 sections :

- **Files** : Stockage brut (CSV, TXT) avec shortcuts possibles
- **Tables** : Tables Delta queryables par SQL/DAX

---

## 📤 Étape 2 : Upload des Fichiers

### 2.1 Upload des CSV (Production)

1. Dans le Lakehouse, aller à **Files**
2. Créer un dossier `production/`
3. Uploader les 11 fichiers CSV :
   - `plants.csv`
   - `lines.csv`
   - `stations.csv`
   - `assets.csv`
   - `shifts.csv`
   - `products.csv`
   - `production_orders.csv`
   - `production_batches.csv`
   - `station_events.csv`
   - `quality_checks.csv`
   - `downtime_events.csv`

**Méthode** :
- Glisser-déposer depuis l'explorateur Windows
- Ou cliquer **Upload** → **Upload files**

---

### 2.2 Upload des CSV (Maintenance)

1. Créer un dossier `maintenance/`
2. Uploader les 5 fichiers CSV :
   - `technicians.csv`
   - `spare_parts.csv`
   - `work_orders.csv`
   - `maintenance_actions.csv`
   - `spare_parts_used.csv`

---

### 2.3 Upload des Rapports Texte

1. Créer un dossier `maintenance/reports_txt/`
2. Uploader les **2 000 fichiers .txt** (rapports d'intervention)

**Astuce** : Sélectionner tous les fichiers d'un coup (Ctrl+A) puis glisser-déposer.

⏱️ **Temps d'upload** : ~5-10 minutes (selon connexion)

---

## 🔗 Étape 3 : AI Shortcut Transformation (Rapports .txt)

### 3.1 Activer AI Transformations

**Objectif** : Transformer les 2 000 rapports texte (.txt) en **table structurée** queryable.

1. Dans le Lakehouse, aller à **Files** → `maintenance/reports_txt/`
2. Sélectionner le dossier `reports_txt/`
3. Clic droit → **AI Transformation** (ou **Create Shortcut with AI**)
4. Choisir **Text to Table**

---

### 3.2 Configurer le Schéma de Transformation

Fabric AI détecte automatiquement la structure. Valider/ajuster le schéma :

| Colonne | Type | Description |
|---------|------|-------------|
| `filename` | string | Nom du fichier (ex: `report_WO_001234.txt`) |
| `work_order_id` | string | ID du work order (ex: `WO_001234`) |
| `asset_id` | string | ID de l'asset concerné |
| `technician_id` | string | ID du technicien |
| `failure_mode` | string | Mode de panne détecté |
| `symptoms` | string | Description des symptômes |
| `diagnostic` | string | Diagnostic technique |
| `actions_taken` | string | Actions effectuées |
| `recommendations` | string | Recommandations |
| `phone_number` | string | PII détectée (fictive) |
| `full_text` | string | Texte complet du rapport |

**Options avancées** :
- [x] Detect PII (Personal Identifiable Information)
- [x] Language : French
- [x] Extract entities : work_order_id, asset_id, technician_id

---

### 3.3 Nommer la Table

- Nom : `maintenance_reports`
- Location : Lakehouse **Tables**

Cliquer **Apply Transformation**.

⏱️ **Temps de traitement** : ~10-15 minutes (AI analyse les 2 000 fichiers)

**Note** : Vous pouvez continuer les étapes suivantes pendant le traitement.

---

## 📊 Étape 4 : Charger les CSV en Tables Delta

### 4.1 Méthode Automatique (Load to Tables)

Pour chaque fichier CSV :

1. Dans **Files** → `production/`, sélectionner `plants.csv`
2. Clic droit → **Load to Tables**
3. Nom de table : `plants` (enlever le `.csv`)
4. Cliquer **Load**

Répéter pour **tous les CSV** (16 fichiers au total).

---

### 4.2 Vérification des Types

Après chargement, vérifier les types de colonnes :

**Dates à caster** (si détectées comme STRING) :

- `production_batches` : `start_time`, `end_time`
- `station_events` : `event_timestamp`
- `quality_checks` : `check_timestamp`
- `downtime_events` : `start_time`, `end_time`
- `work_orders` : `created_at`, `closed_at`
- `maintenance_actions` : `action_timestamp`

**Méthode** :
1. Ouvrir la table (ex: `production_batches`)
2. Cliquer **...** (menu) → **Transform data**
3. Utiliser PySpark ou SQL :

```python
from pyspark.sql.functions import to_timestamp

df = spark.table("production_batches")
df = df.withColumn("start_time", to_timestamp("start_time", "yyyy-MM-dd HH:mm:ss"))
df = df.withColumn("end_time", to_timestamp("end_time", "yyyy-MM-dd HH:mm:ss"))

df.write.format("delta").mode("overwrite").saveAsTable("production_batches")
```

---

### 4.3 Vérifier les Volumes

Requête SQL pour vérifier les comptes :

```sql
SELECT 
    'plants' AS table_name, COUNT(*) AS row_count FROM plants
UNION ALL
SELECT 'lines', COUNT(*) FROM lines
UNION ALL
SELECT 'stations', COUNT(*) FROM stations
UNION ALL
SELECT 'assets', COUNT(*) FROM assets
UNION ALL
SELECT 'shifts', COUNT(*) FROM shifts
UNION ALL
SELECT 'products', COUNT(*) FROM products
UNION ALL
SELECT 'production_orders', COUNT(*) FROM production_orders
UNION ALL
SELECT 'production_batches', COUNT(*) FROM production_batches
UNION ALL
SELECT 'station_events', COUNT(*) FROM station_events
UNION ALL
SELECT 'quality_checks', COUNT(*) FROM quality_checks
UNION ALL
SELECT 'downtime_events', COUNT(*) FROM downtime_events
UNION ALL
SELECT 'technicians', COUNT(*) FROM technicians
UNION ALL
SELECT 'spare_parts', COUNT(*) FROM spare_parts
UNION ALL
SELECT 'work_orders', COUNT(*) FROM work_orders
UNION ALL
SELECT 'maintenance_actions', COUNT(*) FROM maintenance_actions
UNION ALL
SELECT 'spare_parts_used', COUNT(*) FROM spare_parts_used
UNION ALL
SELECT 'maintenance_reports', COUNT(*) FROM maintenance_reports
ORDER BY row_count DESC;
```

**Résultat attendu** :

| Table | Row Count |
|-------|-----------|
| station_events | 400 000 |
| quality_checks | 160 000 |
| production_batches | 4 000 |
| downtime_events | 3 000 |
| maintenance_actions | 3 000 |
| work_orders | 2 000 |
| maintenance_reports | 2 000 |
| spare_parts_used | 1 500 |
| production_orders | 500 |
| assets | 120 |
| technicians | 50 |
| spare_parts | 40 |
| products | 20 |
| shifts | 6 |
| lines | 4 |
| plants | 2 |

✅ **Si les counts correspondent**, les données sont bien chargées.

---

## 🔗 Étape 5 : Créer le Semantic Model

### 5.1 Créer le Semantic Model

1. Dans le Lakehouse, cliquer **New Semantic Model** (en haut à droite)
2. Nom : `AutoProduction_SemanticModel`
3. Sélectionner **toutes les 17 tables** :
   - 11 tables production
   - 5 tables maintenance
   - 1 table `maintenance_reports` (AI transformation)
4. Cliquer **Confirm**

⏱️ **Temps de création** : ~2 minutes

---

### 5.2 Définir les Relations

Ouvrir le Semantic Model et créer les relations suivantes :

**Production ↔ Assets**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `assets` | `station_id` | `stations` | `station_id` | Many-to-One |
| `stations` | `line_id` | `lines` | `line_id` | Many-to-One |
| `lines` | `plant_id` | `plants` | `plant_id` | Many-to-One |

**Production Orders → Batches**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `production_batches` | `order_id` | `production_orders` | `order_id` | Many-to-One |
| `production_batches` | `product_id` | `products` | `product_id` | Many-to-One |
| `production_batches` | `shift_id` | `shifts` | `shift_id` | Many-to-One |

**Events → Batches**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `station_events` | `batch_id` | `production_batches` | `batch_id` | Many-to-One |
| `station_events` | `asset_id` | `assets` | `asset_id` | Many-to-One |

**Quality → Batches**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `quality_checks` | `batch_id` | `production_batches` | `batch_id` | Many-to-One |

**Downtime → Assets**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `downtime_events` | `asset_id` | `assets` | `asset_id` | Many-to-One |

**Maintenance → Assets**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `work_orders` | `asset_id` | `assets` | `asset_id` | Many-to-One |
| `work_orders` | `technician_id` | `technicians` | `technician_id` | Many-to-One |

**Maintenance Actions**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `maintenance_actions` | `work_order_id` | `work_orders` | `work_order_id` | Many-to-One |
| `spare_parts_used` | `work_order_id` | `work_orders` | `work_order_id` | Many-to-One |
| `spare_parts_used` | `part_id` | `spare_parts` | `part_id` | Many-to-One |

**Reports AI → Work Orders**

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `maintenance_reports` | `work_order_id` | `work_orders` | `work_order_id` | Many-to-One |

**Astuce** : Activer **Auto-detect relationships** pour gagner du temps.

---

### 5.3 Créer les Mesures DAX

#### OEE (Overall Equipment Effectiveness)

```dax
OEE = [Availability] * [Performance] * [Quality]
```

#### Availability

```dax
Availability = 
VAR TotalPlannedTime = 
    SUMX(
        production_batches,
        DATEDIFF(production_batches[start_time], production_batches[end_time], MINUTE)
    )
VAR TotalDowntime = SUM(downtime_events[duration_min])
RETURN
DIVIDE(TotalPlannedTime - TotalDowntime, TotalPlannedTime, 0)
```

#### Performance

```dax
Performance = 
VAR IdealCycleTime = 
    SUMX(
        station_events,
        RELATED(products[ideal_cycle_time_sec]) * station_events[units_processed]
    )
VAR ActualCycleTime = 
    SUMX(
        station_events,
        station_events[cycle_time_sec] * station_events[units_processed]
    )
RETURN
DIVIDE(IdealCycleTime, ActualCycleTime, 0)
```

#### Quality

```dax
Quality = 
VAR GoodQty = SUM(production_batches[produced_qty]) - SUM(quality_checks[scrap_qty])
VAR TotalQty = SUM(production_batches[produced_qty])
RETURN
DIVIDE(GoodQty, TotalQty, 0)
```

#### MTTR (Mean Time To Repair)

```dax
MTTR = AVERAGE(downtime_events[duration_min])
```

#### MTBF (Mean Time Between Failures)

```dax
MTBF = 
VAR TotalUptime = 
    SUMX(
        production_batches,
        DATEDIFF(production_batches[start_time], production_batches[end_time], HOUR)
    ) - SUM(downtime_events[duration_min]) / 60
VAR TotalFailures = COUNTROWS(downtime_events)
RETURN
DIVIDE(TotalUptime, TotalFailures, 0)
```

#### Downtime Cost

```dax
Downtime_Cost = SUM(downtime_events[duration_min]) * 500
```

#### Scrap Cost

```dax
Scrap_Cost = SUM(quality_checks[scrap_qty]) * 8000
```

---

### 5.4 Créer une Table Calendrier (Date Dimension)

**DAX** :

```dax
Calendar = 
ADDCOLUMNS(
    CALENDAR(DATE(2025, 11, 1), DATE(2025, 12, 31)),
    "Year", YEAR([Date]),
    "Month", FORMAT([Date], "MMMM"),
    "Week", WEEKNUM([Date]),
    "Day", DAY([Date]),
    "DayOfWeek", FORMAT([Date], "dddd")
)
```

**Créer les relations** :

| Table Gauche | Colonne | Table Droite | Colonne | Cardinalité |
|--------------|---------|--------------|---------|-------------|
| `production_batches` | `start_time` (date part) | `Calendar` | `Date` | Many-to-One |
| `downtime_events` | `start_time` (date part) | `Calendar` | `Date` | Many-to-One |

---

## 🤖 Étape 6 : Configurer le Fabric Data Agent

### 6.1 Activer Data Agent (Preview)

1. Aller dans **Tenant Settings** (Admin Portal)
2. Chercher **Data Agent (preview)**
3. Activer pour le workspace

⚠️ **Si pas disponible** : Vérifier les feature flags ou contacter Microsoft Support.

---

### 6.2 Créer le Data Agent

1. Dans le Workspace, cliquer **+ New** → **Data Agent (preview)**
2. Nom : `AutoProduction_DataAgent`
3. Source : Sélectionner `AutoProduction_SemanticModel`
4. Cliquer **Create**

---

### 6.3 Configurer les Instructions

1. Ouvrir le Data Agent
2. Aller à **Settings** → **Instructions**
3. **Copier-coller** le contenu de [`docs/data_agent_instructions.md`](data_agent_instructions.md)
4. Sauvegarder

**Contenu** : Persona, règles métier, métriques prioritaires, style de réponse.

---

### 6.4 Tester le Data Agent

**Questions de test** (voir [`docs/questions_demo.md`](questions_demo.md)) :

1. "Quel est l'OEE global ?"
2. "Quels assets posent le plus de problèmes ?"
3. "Quel est le MTTR moyen ?"
4. "Impact du downtime sur le scrap ?"
5. "Recommandations maintenance préventive ?"

**Critères de succès** :
- ✅ Réponse en <10 secondes
- ✅ Chiffres cohérents (vérifier avec SQL)
- ✅ Sources de données mentionnées
- ✅ Actions correctives proposées

---

## 📊 Étape 7 : Créer le Dashboard Power BI

### 7.1 Créer un Rapport

1. Dans le Workspace, cliquer **+ New** → **Report**
2. Source : `AutoProduction_SemanticModel`
3. Nom : `AutoProduction_Dashboard`

---

### 7.2 Pages Recommandées

**Page 1 : Executive Summary**

| Visual | Mesure | Type |
|--------|--------|------|
| OEE Gauge | `[OEE]` | Gauge (objectif 85%) |
| MTTR Gauge | `[MTTR]` | Gauge (objectif 120 min) |
| Downtime Cost | `[Downtime_Cost]` | Card |
| Scrap Cost | `[Scrap_Cost]` | Card |
| OEE par Ligne | `[OEE]` by `lines[line_id]` | Bar Chart |

**Page 2 : Downtime Analysis**

| Visual | Mesure | Type |
|--------|--------|------|
| Downtime par Failure Mode | `SUM(downtime_events[duration_min])` by `reason` | Bar Chart |
| Top 10 Assets | `SUM(downtime_events[duration_min])` by `assets[asset_id]` | Table |
| Downtime Timeline | `SUM(downtime_events[duration_min])` by `Calendar[Date]` | Line Chart |
| Planned vs Unplanned | `SUM(downtime_events[duration_min])` by `planned_flag` | Pie Chart |

**Page 3 : Maintenance Performance**

| Visual | Mesure | Type |
|--------|--------|------|
| MTTR par Technicien | `[MTTR]` by `technicians[technician_id]` | Bar Chart |
| Work Orders Status | `COUNT(work_orders[work_order_id])` by `status` | Donut Chart |
| Parts Consumption | `SUM(spare_parts_used[quantity])` by `spare_parts[part_name]` | Bar Chart |
| Maintenance Cost | `SUM(spare_parts_used[quantity] * RELATED(spare_parts[unit_cost]))` | Card |

**Page 4 : Quality Insights**

| Visual | Mesure | Type |
|--------|--------|------|
| Scrap Rate Trend | `[Quality]` by `Calendar[Date]` | Line Chart |
| Scrap by Product | `SUM(quality_checks[scrap_qty])` by `products[product_name]` | Bar Chart |
| Correlation Downtime ↔ Scrap | Scatter plot (`downtime_events[duration_min]`, `quality_checks[scrap_qty]`) | Scatter |

---

## ✅ Étape 8 : Validation Finale

### 8.1 Checklist Déploiement

- [ ] 17 tables chargées dans Lakehouse
- [ ] Transformation AI appliquée sur `reports_txt/` → `maintenance_reports`
- [ ] Semantic Model créé avec toutes les relations
- [ ] Mesures DAX créées (OEE, MTTR, MTBF, coûts)
- [ ] Data Agent configuré avec instructions
- [ ] Dashboard Power BI publié

---

### 8.2 Tests Fonctionnels

**Test 1 : Requête SQL**

```sql
SELECT 
    assets.asset_id,
    COUNT(DISTINCT downtime_events.downtime_id) AS nb_pannes,
    AVG(downtime_events.duration_min) AS mttr
FROM assets
LEFT JOIN downtime_events ON assets.asset_id = downtime_events.asset_id
WHERE downtime_events.planned_flag = 0
GROUP BY assets.asset_id
ORDER BY nb_pannes DESC
LIMIT 10;
```

**Test 2 : Data Agent**

Poser la question : "Quel est le MTTR moyen des assets critiques ?"

**Résultat attendu** : ~85 minutes (voir [`docs/data_agent_examples.md`](data_agent_examples.md) Exemple 10)

**Test 3 : Dashboard**

Vérifier que :
- OEE global affiche ~78%
- Top 1 asset problématique = ASSET_00042
- Downtime cost = ~450 M€

---

## 🚨 Troubleshooting

### Problème 1 : Dates en STRING au lieu de TIMESTAMP

**Symptôme** : Impossible de filtrer par date, erreurs dans DAX.

**Solution** :
```python
from pyspark.sql.functions import to_timestamp
df = spark.table("production_batches")
df = df.withColumn("start_time", to_timestamp("start_time", "yyyy-MM-dd HH:mm:ss"))
df.write.format("delta").mode("overwrite").saveAsTable("production_batches")
```

---

### Problème 2 : Relations cassées dans Semantic Model

**Symptôme** : Mesures DAX retournent BLANK().

**Solution** :
1. Vérifier que toutes les FK existent dans les tables parent
2. Réactiver **Auto-detect relationships**
3. Supprimer et recréer les relations manuellement

---

### Problème 3 : AI Transformation échoue

**Symptôme** : "Transformation failed" sur `reports_txt/`.

**Solution** :
- Vérifier que les fichiers sont en UTF-8 (pas UTF-16 ou ANSI)
- Réduire le volume de test (ex: 200 fichiers au lieu de 2 000)
- Vérifier les quotas AI Transformations du tenant

---

### Problème 4 : Data Agent retourne des erreurs

**Symptôme** : "Unable to process query".

**Solution** :
1. Vérifier que le Semantic Model est publié
2. Rafraîchir le dataset (bouton **Refresh**)
3. Simplifier la question (ex: "Quel est l'OEE ?" au lieu de "Quel est l'OEE de Line_A sur novembre ?")

---

## 📚 Ressources

### Documentation Officielle

- [Microsoft Fabric Documentation](https://learn.microsoft.com/en-us/fabric/)
- [Lakehouse Tutorial](https://learn.microsoft.com/en-us/fabric/data-engineering/tutorial-lakehouse-introduction)
- [Semantic Model Best Practices](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema)
- [DAX Reference](https://dax.guide/)

### Fichiers de Référence

- [`docs/schema.md`](schema.md) : Schéma complet des 17 tables
- [`docs/data_agent_instructions.md`](data_agent_instructions.md) : System prompt Data Agent
- [`docs/data_agent_examples.md`](data_agent_examples.md) : 20 exemples de questions
- [`docs/questions_demo.md`](questions_demo.md) : 15 questions de test

---

## 🎯 Prochaines Étapes

Après déploiement réussi, vous pouvez :

1. **Étendre les données** : Modifier `src/config.yaml` pour ajouter des catégories de produits, failure modes, etc.
2. **Ajouter des alertes** : Configurer Power BI Alerts sur OEE <75%, MTTR >150 min
3. **Créer des flux temps réel** : Utiliser EventHub + Streaming pour simuler des événements en temps réel
4. **Intégrer Azure ML** : Prédire les pannes avec un modèle de maintenance prédictive
5. **Déployer en CI/CD** : Automatiser le déploiement avec Azure DevOps ou GitHub Actions

---

**Bravo ! Votre démo Production & Maintenance est déployée dans Microsoft Fabric.** 🎉

*Pour toute question, consulter `README.md` ou `AGENTS.md`.*
