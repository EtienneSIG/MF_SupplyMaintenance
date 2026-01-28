# Questions de Démo - Fabric Data Agent (Production + Maintenance)

## 🎯 Objectif

Cette liste contient **15 questions "wow effect"** à poser au **Fabric Data Agent** pendant la démo.
Focus sur métriques industrielles : **OEE, MTTR, MTBF, coûts, qualité, maintenance préventive**.

---

## ✅ Questions Niveau 1 : OEE et Production

### 1. Quel est l'OEE global sur la période ?

**Attendu** :
- OEE = 78%
- Availability = 87%
- Performance = 92%
- Quality = 97%

**Tables** : `production_batches`, `station_events`, `quality_checks`, `downtime_events`

**Pourquoi c'est "wow"** : Calcul automatique de l'OEE (formule complexe) en 1 question.

---

### 2. Quelle ligne a le meilleur OEE ?

**Attendu** :
- Line_A (Mulhouse) : OEE = 81%
- Line_B (Mulhouse) : OEE = 78%
- Line_C (Rennes) : OEE = 75%
- Line_D (Rennes) : OEE = 73%

**Tables** : `lines`, `production_batches`, `downtime_events`

**Pourquoi c'est "wow"** : Comparaison multi-lignes, drill-down automatique.

---

### 3. Combien d'unités ont été produites en novembre ?

**Attendu** :
- Total produced : ~140 000 unités
- Good units : ~135 000
- Scrap : ~3 000 (2.1%)
- Rework : ~2 000 (1.4%)

**Tables** : `production_batches`

**Pourquoi c'est "wow"** : Chiffres de production clés en 1 réponse.

---

## 📉 Questions Niveau 2 : Downtime et Fiabilité

### 4. Combien de temps total de downtime non planifié ?

**Attendu** :
- Total downtime non planifié : ~90 000 minutes (1 500 heures)
- Coût estimé : **45 M€** (500 EUR/minute)

**Tables** : `downtime_events`

**Pourquoi c'est "wow"** : Calcul financier automatique basé sur config.

---

### 5. Quels sont les 5 assets causant le plus de downtime ?

**Attendu** :
- ASSET_00042 (Welding_Machine_1) : 840 min, 7 pannes
- ASSET_00018 (Paint_Booth_2) : 660 min, 5 pannes
- ...

**Tables** : `assets`, `downtime_events`

**Visualisation** : Bar chart

**Pourquoi c'est "wow"** : Identification rapide des goulots.

---

### 6. Quelle est la principale raison d'arrêt ?

**Attendu** :
- mechanical_failure : 750 events (25%)
- tool_wear : 450 events (15%)
- electrical_failure : 450 events (15%)

**Tables** : `downtime_events`

**Visualisation** : Donut chart

**Pourquoi c'est "wow"** : Pareto des causes d'arrêt.

---

## 🔧 Questions Niveau 3 : Maintenance et MTTR

### 7. Quel est le MTTR moyen par failure mode ?

**Attendu** :
- bearing_wear : 180 min
- belt_breakage : 75 min
- electrical_short : 105 min
- sensor_drift : 45 min

**Tables** : `work_orders`

**Visualisation** : Bar chart

**Pourquoi c'est "wow"** : Comparaison temps de réparation par type.

---

### 8. Combien de work orders ouverts en priorité "emergency" ?

**Attendu** :
- Emergency WO : 200 (10% du total)
- Taux de clôture : 85%
- MTTR emergency : 65 min (plus rapide que normal)

**Tables** : `work_orders`

**Pourquoi c'est "wow"** : Focus sur criticité, performance maintenance.

---

### 9. Quels techniciens ont le meilleur taux de résolution ?

**Attendu** :
- Top 3 Experts : 92% first-time-fix
- Top 3 L3 : 78%
- L1/L2 moyenne : 55%

**Tables** : `technicians`, `work_orders`, `maintenance_actions`

**Pourquoi c'est "wow"** : Performance individuelle, formation ciblée.

---

## 🔗 Questions Niveau 4 : Corrélations Cross-Domain

### 10. Y a-t-il une corrélation entre downtime et scrap ?

**Attendu** :
- Batches sans downtime : scrap = 1.8%
- Batches avec downtime : scrap = 3.5%
- **Impact** : +95% de scrap après un arrêt

**Tables** : `production_batches`, `downtime_events`

**Visualisation** : Scatter plot

**Pourquoi c'est "wow"** : Preuve chiffrée de l'impact qualité.

---

### 11. Quels assets ont >3 pannes récurrentes (même failure mode) ?

**Attendu** :
- ASSET_00042 : 7× electrical_short
- ASSET_00089 : 5× sensor_drift
- ASSET_00018 : 4× pneumatic_leak

**Tables** : `assets`, `work_orders`

**Pourquoi c'est "wow"** : Pattern detection pour maintenance préventive.

---

### 12. Quel est le coût total de scrap sur novembre ?

**Attendu** :
- Scrap qty : 3 000 unités
- Coût unitaire : 8 000 EUR
- **Total** : 24 M€

**Tables** : `production_batches`

**Pourquoi c'est "wow"** : Impact financier qualité.

---

## 📊 Questions Niveau 5 : Insights Avancés

### 13. Quels sont les 3 failure modes les plus coûteux ?

**Attendu** :
- bearing_wear : 15 M€ (MTTR long × fréquence)
- electrical_short : 12 M€
- motor_overload : 9 M€

**Tables** : `work_orders`, `downtime_events`

**Calcul** : `SUM(downtime_min × 500 EUR)`

**Pourquoi c'est "wow"** : Priorité maintenance basée sur coût réel.

---

### 14. Quel est le MTBF des assets critiques ?

**Attendu** :
- Assets critical : MTBF moyen = 180 heures
- Assets high : MTBF = 350 heures
- Assets medium : MTBF = 720 heures

**Formule** : MTBF = Uptime total / Nombre de pannes

**Tables** : `assets`, `downtime_events`

**Pourquoi c'est "wow"** : Métrique de fiabilité industrielle.

---

### 15. Combien de pièces ont été utilisées en novembre et quel coût ?

**Attendu** :
- Total parts : 12 000 pièces
- Coût total : 1,8 M€
- Top 3 pièces :
  - bearing_6205 : 2 500× (250 K€)
  - wire_harness : 1 200× (180 K€)
  - belt_v_std : 900× (90 K€)

**Tables** : `maintenance_actions`, `spare_parts`

**Pourquoi c'est "wow"** : Gestion stock + budget maintenance.

---

## 📋 Guide d'Utilisation

### Ordre Recommandé

**Phase 1 : Production (3 min)**
- Questions 1, 2, 3 → OEE et volumes

**Phase 2 : Downtime (5 min)**
- Questions 4, 5, 6 → Analyse des arrêts

**Phase 3 : Maintenance (5 min)**
- Questions 7, 8, 9 → MTTR et efficacité

**Phase 4 : Insights (5 min)**
- Questions 10, 11, 12, 13, 14, 15 → ROI et prédictif

---

## ✅ Résumé : Capacités Démontrées

| Question | Capacité Démontrée |
|----------|-------------------|
| 1-3 | Calculs OEE complexes, métriques production |
| 4-6 | Analyse downtime, Pareto causes |
| 7-9 | MTTR, performance techniciens |
| 10-12 | Corrélations production/maintenance |
| 13-15 | Coûts, MTBF, optimisation stock |

**Toutes les questions ensemble** → Démo complète Fabric pour industrie 4.0.
