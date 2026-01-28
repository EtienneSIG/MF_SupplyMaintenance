# Exemples de Questions pour Fabric Data Agent - Production & Maintenance

Ce document contient **20 exemples de questions** avec les réponses attendues pour tester et valider le Fabric Data Agent.

---

## 📊 Level 1 : Questions Basiques (Counts, Filtres Simples)

### Exemple 1 : "Combien d'assets sont critiques ?"

**Réponse attendue** :
> **30 assets** ont une criticité `critical`.
> 
> Répartition par criticité :
> - Critical : **30** (25%)
> - High : **40** (33%)
> - Medium : **35** (29%)
> - Low : **15** (13%)
> 
> *Source : Table `assets`, colonne `criticality`.*

---

### Exemple 2 : "Combien de work orders ont été clôturés ?"

**Réponse attendue** :
> **1 650 work orders** clôturés (`status = 'closed'`).
> 
> Répartition :
> - Closed : **1 650** (82%)
> - In_Progress : **250** (13%)
> - Open : **100** (5%)
> 
> *Période : novembre-décembre 2025.*
> 
> *Source : Table `work_orders`, colonne `status`.*

---

### Exemple 3 : "Combien de techniciens sont spécialisés en électrique ?"

**Réponse attendue** :
> **12 techniciens** ont la spécialité `electrical`.
> 
> Répartition par spécialité :
> - Mechanical : **13**
> - Electrical : **12**
> - Hydraulic : **12**
> - Pneumatic : **13**
> 
> *Source : Table `technicians`, colonne `specialty`.*

---

## 🔧 Level 2 : Downtime et Pannes

### Exemple 4 : "Quels sont les 5 failure modes les plus fréquents ?"

**Réponse attendue** :
> **Top 5 failure modes** (novembre-décembre 2025) :
> 
> | Rank | Failure Mode | Nombre de Pannes | % Total |
> |------|--------------|------------------|---------|
> | 1 | **bearing_wear** | 580 | 19% |
> | 2 | **belt_breakage** | 540 | 18% |
> | 3 | **sensor_drift** | 490 | 16% |
> | 4 | **electrical_short** | 450 | 15% |
> | 5 | **pneumatic_leak** | 410 | 14% |
> 
> **Insight** : `bearing_wear` et `belt_breakage` représentent **37% des pannes** → cibler la maintenance préventive sur ces deux modes.
> 
> *Source : `downtime_events`, colonne `reason`.*

---

### Exemple 5 : "Quel est le downtime total non planifié ?"

**Réponse attendue** :
> **Downtime non planifié** (novembre-décembre 2025) :
> - Total : **15 000 heures** (dont 75% non planifié)
> - Non planifié : **11 250 heures**
> - Planifié : **3 750 heures**
> 
> **Coût estimé** (downtime non planifié à 500 EUR/min) :
> - 11 250 h × 60 min × 500 EUR = **337,5 M€**
> 
> **Objectif** : Réduire de 20% → gain de **67,5 M€/an**.
> 
> *Source : `downtime_events`, filtre `planned_flag = 0`.*

---

### Exemple 6 : "Quelles stations ont le plus de downtime ?"

**Réponse attendue** :
> **Top 5 stations par downtime** (total heures) :
> 
> | Station | Downtime (h) | Nombre de Pannes | Coût Estimé |
> |---------|--------------|------------------|-------------|
> | STN_0012 | 450 | 38 | 13,5 M€ |
> | STN_0042 | 380 | 42 | 11,4 M€ |
> | STN_0089 | 340 | 35 | 10,2 M€ |
> | STN_0025 | 310 | 29 | 9,3 M€ |
> | STN_0067 | 280 | 31 | 8,4 M€ |
> 
> **Total** : Ces 5 stations = **13% du total** mais **35% du downtime** → maintenance ciblée prioritaire.
> 
> *Source : `downtime_events` JOIN `assets` via `asset_id`.*

---

## ⚙️ Level 3 : OEE et Performance

### Exemple 7 : "Quel est l'OEE global sur novembre ?"

**Réponse attendue** :
> **OEE Global (novembre 2025) : 76%**
> 
> Détail :
> - **Availability** : 85% (15% downtime)
> - **Performance** : 91% (cycle times +9% vs théorique)
> - **Quality** : 98% (2% scrap)
> 
> **Écart vs objectif (85%)** : -9 points
> 
> **Facteur limitant** : Availability → **focus sur réduction downtime**.
> 
> *Calcul* :
> - Availability = (Planned Time - Downtime) / Planned Time
> - Performance = Ideal Cycle Time / Actual Cycle Time
> - Quality = Good Qty / Produced Qty
> 
> *Source : `production_batches`, `downtime_events`, `station_events`, `quality_checks`.*

---

### Exemple 8 : "Quelle ligne a le meilleur OEE ?"

**Réponse attendue** :
> **Classement OEE par ligne** (novembre-décembre 2025) :
> 
> | Ligne | OEE | Availability | Performance | Quality |
> |-------|-----|--------------|-------------|---------|
> | **Line_D** | **82%** | 90% | 93% | 98% |
> | Line_C | 79% | 88% | 92% | 98% |
> | Line_B | 77% | 87% | 91% | 97% |
> | Line_A | 75% | 85% | 90% | 97% |
> 
> **Insight** : Line_D dépasse l'objectif de 85% grâce à une **disponibilité exceptionnelle** (90%).
> 
> **Best practice** : Analyser les pratiques de Line_D pour répliquer sur les autres lignes.
> 
> *Source : Agrégation sur `production_batches` par `line_id`.*

---

### Exemple 9 : "Quel shift a les meilleures performances ?"

**Réponse attendue** :
> **Performances par shift** (moyenne OEE) :
> 
> | Shift | OEE | Scrap Rate | Downtime (h) |
> |-------|-----|------------|--------------|
> | **Morning** | **80%** | 1,8% | 3 200 |
> | Afternoon | 77% | 2,3% | 3 600 |
> | Night | 74% | 2,9% | 4 100 |
> 
> **Insight** : Le shift **Morning** performe +6 points vs Night → **formation croisée recommandée**.
> 
> *Source : `production_batches` JOIN `downtime_events` via `shift_id`.*

---

## 🔍 Level 4 : Maintenance et MTTR/MTBF

### Exemple 10 : "Quel est le MTTR moyen ?"

**Réponse attendue** :
> **MTTR moyen (novembre-décembre 2025) : 105 minutes**
> 
> Répartition par criticité :
> - Critical : **85 min** (priorité intervention)
> - High : **105 min**
> - Medium : **120 min**
> - Low : **145 min**
> 
> **Benchmark** :
> - Objectif : < 120 min ✅
> - Best-in-class : < 90 min ⚠️
> 
> **Action** : Réduire MTTR sur assets critical de 15 min → gain de 120 h/an.
> 
> *Calcul* : MTTR = SUM(duration_min) / COUNT(downtime_events)
> 
> *Source : `downtime_events`, `assets`.*

---

### Exemple 11 : "Quel technicien a le meilleur MTTR ?"

**Réponse attendue** :
> **Top 3 techniciens par MTTR** (plus rapides) :
> 
> | Technicien | MTTR (min) | Nombre WO | Spécialité |
> |------------|------------|-----------|------------|
> | **TECH_042** | **78** | 85 | Electrical |
> | TECH_018 | 82 | 90 | Mechanical |
> | TECH_067 | 89 | 75 | Hydraulic |
> 
> **Insight** : TECH_042 est **32% plus rapide** que la moyenne (105 min).
> 
> **Action** : Analyser les pratiques de TECH_042 pour formation des autres techniciens.
> 
> *Source : `work_orders` JOIN `maintenance_actions` JOIN `technicians`.*

---

### Exemple 12 : "Quels assets ont un MTBF inférieur à 500h ?"

**Réponse attendue** :
> **15 assets** ont un MTBF < 500h (objectif : >720h).
> 
> **Top 5 assets à risque** :
> 
> | Asset | MTBF (h) | Nombre Pannes | Criticité | Failure Mode Principal |
> |-------|----------|---------------|-----------|------------------------|
> | ASSET_00042 | **240** | 12 | Critical | electrical_short |
> | ASSET_00089 | **310** | 9 | Critical | sensor_drift |
> | ASSET_00018 | **380** | 7 | High | pneumatic_leak |
> | ASSET_00125 | **420** | 6 | Medium | bearing_wear |
> | ASSET_00067 | **460** | 5 | High | belt_breakage |
> 
> **Action recommandée** :
> - ASSET_00042 : **Remplacement** (MTBF trop faible, 3× en-dessous cible)
> - ASSET_00089 : **Maintenance préventive intensive** (recalibration capteurs tous les 2 mois)
> 
> *Calcul* : MTBF = Total Uptime / Number of Failures
> 
> *Source : `assets`, `downtime_events`.*

---

## 💰 Level 5 : Coûts et ROI

### Exemple 13 : "Quel est le coût total du downtime ?"

**Réponse attendue** :
> **Coût downtime (novembre-décembre 2025) : 450 M€**
> 
> Répartition :
> - Downtime non planifié : **337,5 M€** (75%)
> - Downtime planifié : **112,5 M€** (25%)
> 
> **Coût par failure mode** (top 3) :
> 
> | Failure Mode | Downtime (h) | Coût (M€) |
> |--------------|--------------|-----------|
> | bearing_wear | 2 900 | 87 |
> | belt_breakage | 2 700 | 81 |
> | electrical_short | 2 250 | 67,5 |
> 
> **Potentiel d'économie** :
> - Réduire `bearing_wear` de 30% via maintenance préventive → **26,1 M€/an**
> 
> *Calcul* : Coût = duration_min × 500 EUR
> 
> *Source : `downtime_events`.*

---

### Exemple 14 : "Quel est le coût du scrap ?"

**Réponse attendue** :
> **Coût scrap (novembre-décembre 2025) : 96 M€**
> 
> Détail :
> - Unités scrappées : **12 000**
> - Coût unitaire : **8 000 EUR**
> 
> **Scrap par ligne** :
> 
> | Ligne | Unités Scrap | Coût (M€) | Scrap Rate |
> |-------|--------------|-----------|------------|
> | Line_A | 3 500 | 28 | 2,9% |
> | Line_B | 3 200 | 25,6 | 2,5% |
> | Line_C | 2 800 | 22,4 | 2,3% |
> | Line_D | 2 500 | 20 | 2,1% |
> 
> **Action** : Réduire scrap de Line_A à 2,3% → **7,2 M€/an** économisés.
> 
> *Source : `quality_checks` agrégé sur `scrap_qty`.*

---

### Exemple 15 : "Quel est le ROI de la maintenance préventive sur bearing_wear ?"

**Réponse attendue** :
> **Analyse ROI - Maintenance Préventive `bearing_wear`**
> 
> **Situation actuelle** :
> - 580 pannes `bearing_wear` sur 60 jours
> - Durée moyenne : 300 min (5h)
> - Coût downtime : **87 M€**
> 
> **Scénario préventif** :
> - Remplacement bearings tous les 3 mois
> - Coût pièces : 12 bearings × 2 000 EUR = **24 K€**
> - Coût intervention : 12 × 2h × 80 EUR/h = **1,9 K€**
> - **Coût total préventif : 25,9 K€**
> 
> **Réduction attendue** :
> - Éviter 70% des pannes (406 pannes)
> - Downtime évité : 2 030 h
> - **Économie : 60,9 M€**
> 
> **ROI** :
> - Investissement : **26 K€**
> - Gain : **60,9 M€**
> - **ROI = 2 350×**
> 
> **Décision** : ✅ Mise en place immédiate recommandée.
> 
> *Hypothèses* : 70% réduction basée sur études industrielles bearing wear.

---

## 🔗 Level 6 : Corrélations Production ↔ Maintenance

### Exemple 16 : "Impact du downtime sur le scrap ?"

**Réponse attendue** :
> **Corrélation downtime ↔ scrap** :
> 
> | Scénario | Scrap Rate Moyen | Écart vs Baseline |
> |----------|------------------|-------------------|
> | Sans downtime | 1,8% | Baseline |
> | 1 downtime | 3,2% | **+78%** |
> | 2+ downtimes | 5,7% | **+217%** |
> 
> **Insight** : Les micro-arrêts dégradent significativement la qualité → **protocole de re-calibration post-panne recommandé**.
> 
> **Impact financier** :
> - Sur-scrap lié au downtime : ~1 200 unités
> - Coût : **9,6 M€**
> 
> **Action** : Imposer un contrôle qualité renforcé sur les 5 premières unités post-downtime.
> 
> *Source : `production_batches` JOIN `downtime_events` sur `batch_id`, analyse `scrap_qty`.*

---

### Exemple 17 : "Les batches après un electrical_short ont-ils plus de défauts ?"

**Réponse attendue** :
> **Analyse impact `electrical_short` sur qualité** :
> 
> - Batches **sans electrical_short** : scrap moyen = **1,9%**
> - Batches **après electrical_short** : scrap moyen = **4,5%** (**+137%**)
> 
> **Explication** :
> - Les `electrical_short` provoquent des **micro-coupures** qui dérèglent les capteurs
> - Temps de stabilisation : ~30 minutes
> 
> **Recommandation** :
> - Après un `electrical_short`, effectuer **3 batches de test** (non vendables)
> - Coût test : 24 unités × 8 000 EUR = **192 K€**
> - Économie sur scrap évité : **2,8 M€** (net : +2,6 M€)
> 
> *Source : `downtime_events` (reason = 'electrical_short') JOIN `production_batches` sur timestamp.*

---

### Exemple 18 : "Quels produits sont les plus affectés par les pannes ?"

**Réponse attendue** :
> **Impact pannes par type de produit** :
> 
> | Produit | Downtime (h) | Scrap Rate | Coût Scrap |
> |---------|--------------|------------|------------|
> | SUV_Frame | 4 200 | 3,2% | 38 M€ |
> | Sedan_Chassis | 3 800 | 2,9% | 31 M€ |
> | Truck_Axle | 3 100 | 2,5% | 18 M€ |
> | Compact_Transmission | 2 900 | 2,3% | 9 M€ |
> 
> **Insight** : Les produits **complexes** (SUV, Sedan) sont plus sensibles aux pannes → **tolérance process à revoir**.
> 
> *Source : `production_batches` JOIN `downtime_events` via `batch_id`, agrégé sur `product_id`.*

---

## 🛠️ Level 7 : Maintenance Workload

### Exemple 19 : "Quelle spécialité de technicien est la plus sollicitée ?"

**Réponse attendue** :
> **Charge par spécialité** (novembre-décembre 2025) :
> 
> | Spécialité | Nombre WO | Durée Totale (h) | Moyenne WO (h) |
> |------------|-----------|------------------|----------------|
> | **Electrical** | 650 | 1 950 | 3,0 |
> | Mechanical | 580 | 1 740 | 3,0 |
> | Hydraulic | 490 | 1 470 | 3,0 |
> | Pneumatic | 280 | 840 | 3,0 |
> 
> **Insight** : Les techniciens **Electrical** représentent **32% de la charge** mais seulement **24% des effectifs** (12/50).
> 
> **Action** :
> - Recruter **2 techniciens Electrical** supplémentaires
> - Former **5 Mechanical** aux bases électrique (polyvalence)
> 
> *Source : `work_orders` JOIN `technicians` via `technician_id`.*

---

### Exemple 20 : "Quelles pièces détachées sont les plus consommées ?"

**Réponse attendue** :
> **Top 5 pièces par quantité consommée** :
> 
> | Pièce | Quantité | Coût Unitaire | Coût Total |
> |-------|----------|---------------|------------|
> | **Bearings** | 580 | 2 000 EUR | 1,16 M€ |
> | Belts | 540 | 500 EUR | 270 K€ |
> | Sensors | 490 | 1 500 EUR | 735 K€ |
> | Wiring_Harness | 450 | 3 000 EUR | 1,35 M€ |
> | Pneumatic_Seals | 410 | 200 EUR | 82 K€ |
> 
> **Total coût pièces** : **3,6 M€**
> 
> **Optimisation stock** :
> - Bearings : haute rotation → **stock sécurité +20%** (100 → 120 unités)
> - Pneumatic_Seals : faible valeur → **achats groupés** (-15% prix)
> 
> *Source : `spare_parts_used` agrégé sur `part_id`, lié à `spare_parts`.*

---

## ✅ Validation des Exemples

### Comment tester ces exemples ?

1. **Copier-coller la question** dans Fabric Data Agent
2. **Comparer la réponse obtenue** avec la réponse attendue
3. **Vérifier** :
   - Les chiffres sont cohérents (ordres de grandeur)
   - Les sources de données sont mentionnées
   - Des actions correctives sont proposées
   - Le ton est professionnel et orienté action

---

### Critères de Succès

- ✅ **80% des exemples** retournent des chiffres cohérents (±20%)
- ✅ **100% des exemples** mentionnent les sources
- ✅ **75% des exemples** proposent une action concrète
- ✅ **Temps de réponse** < 10 secondes par question

---

*Ces exemples sont conçus pour tester la configuration du Fabric Data Agent après déploiement (voir `fabric_setup.md`).*
