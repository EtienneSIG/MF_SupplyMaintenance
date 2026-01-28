# Scénario de Démo - Production Automobile + Maintenance

## 🎯 Objectif de la Démo

Démontrer comment **Microsoft Fabric** permet d'unifier production et maintenance pour :
- **Mesurer l'OEE** (Overall Equipment Effectiveness) en temps réel
- **Identifier les assets critiques** causant le plus de downtime
- **Corréler pannes récurrentes** ↔ défauts qualité ↔ pertes production
- **Optimiser la maintenance préventive** basée sur données historiques
- **Analyser automatiquement** les rapports d'intervention texte via AI

Le tout avec **OneLake** (pas de silos), **AI Transformations** (texte → insights), et **Fabric Data Agent** (questions en langage naturel).

---

## 📖 Contexte Business

### L'Entreprise : "AutoTech Manufacturing"

**AutoTech** est un équipementier automobile avec 2 usines (Mulhouse, Rennes) produisant des véhicules sur 4 lignes :
- **120 équipements** critiques (robots de soudure, cabines de peinture, presses)
- **Production** : ~600 véhicules/jour sur 3 shifts (Morning, Afternoon, Night)
- **Maintenance** : 30 techniciens (niveaux L1 à Expert)
- **Objectif OEE** : ≥ 85% (World Class)

### Problématiques Métier

1. **OEE sous la cible** : Actuellement à 78%, objectif 85%
2. **Downtime non planifié** : 3 000 arrêts en 60 jours, coût estimé 4,5 M€
3. **Récurrence de pannes** : Certains assets tombent en panne toutes les 2 semaines
4. **Dérive qualité** : Scrap à 3% au lieu de 2% (cible)
5. **Rapports maintenance illisibles** : 2 000 rapports .txt non exploités

---

## 🎬 Scénario Narratif : "La Panne Récurrente"

### Acte 1 : La Dérive (Semaine 1)

**Asset concerné** : `ASSET_00042` - Robot de soudure "Welding_Machine_1" (criticité : **critical**)

**Chronologie** :

1. **10 nov 2025, 06:15** : Début du shift Morning, ligne A
2. **10 nov, 08:30** : Premier arrêt non planifié (2h)
   - **Failure mode** : `electrical_short`
   - **Symptômes** : Court-circuit détecté, disjoncteur déclenché
   - **WO_001234** ouvert en **urgence**
   - **Impact** : Batch `BATCH_002145` arrêté, 8 unités perdues

3. **Intervention immédiate** (Technicien Expert, Team_A)
   - **Diagnostic** : Câble endommagé par frottement mécanique
   - **Action** : Remplacement câble + test isolation
   - **Pièces** : wire_harness (x1), relay_24v (x2)
   - **Durée** : 120 minutes
   - **Remise en service** : ✅ OK à 10:30

4. **Rapport d'intervention** : `WO_001234.txt` généré
   - Recommandation : "Protéger câblage exposé (gaine annelée)"

**Résultat** : Production reprend, mais...

---

### Acte 2 : La Récurrence (Semaine 2)

5. **17 nov, 14:45** : **MÊME ASSET** tombe en panne à nouveau !
   - **Failure mode** : `electrical_short` (encore)
   - **WO_001456** ouvert
   - **Symptômes** : Traces de brûlure au même endroit
   - **Impact** : 10 unités perdues, retard de 3h sur production

6. **Analyse** : La recommandation de la semaine 1 **n'a pas été appliquée**
   - Pas de gaine protectrice installée
   - Vibrations ont re-endommagé le câble

7. **Intervention** (même technicien)
   - **Actions** : Remplacement câble + **installation gaine** + fixation renforcée
   - **Durée** : 180 minutes (plus long car modification)
   - **Pièces** : wire_harness (x2), conduit_annele (x5m)

**Insight clé** : Pattern de panne récurrente détecté → **maintenance préventive ciblée nécessaire**

---

### Acte 3 : L'Impact Qualité (Semaine 3)

8. **24 nov** : **Dérive qualité** constatée sur la ligne A
   - **Batch_003012** : 12% de scrap (vs 2% normal)
   - **Défauts** : `welding_defect` en majorité
   - **Cause root** : Micro-arrêts répétés du robot de soudure → paramètres déréglés

9. **Corrélation découverte** (via Data Agent) :
   - Les 5 batches suivant un arrêt sur `ASSET_00042` ont **2,5x plus de défauts**
   - Temps de remise en régime après panne : ~30 minutes
   - Coût qualité associé : 192 000 EUR (scrap)

**Action** : Mise en place d'un protocole de re-calibration post-panne

---

### Acte 4 : La Solution Préventive (Semaine 4)

10. **30 nov** : Analyse Data Agent sur tous les assets critiques
    - **Question** : "Quels assets ont >3 pannes avec même failure mode sur 60j ?"
    - **Réponse** : 5 assets identifiés, dont `ASSET_00042` (7 pannes `electrical_short`)

11. **Décision** : Plan de maintenance préventive ciblé
    - Inspection hebdomadaire du câblage sur assets critiques
    - Remplacement systématique tous les 6 mois
    - Installation gaines protectrices sur 15 autres assets similaires

12. **Résultat projeté** (simulation) :
    - Réduction downtime non planifié : **-40%**
    - Économie estimée : **1,8 M€/an**
    - OEE attendu : **82%** → 85% d'ici 6 mois

---

## 🔍 Questions Métier Illustrées par le Scénario

### 1. OEE Global

**Question** : "Quel est l'OEE de la ligne A sur novembre ?"

**Réponse attendue** :
- **Availability** : 87% (13% de downtime)
- **Performance** : 92% (cycle times légèrement au-dessus de la cible)
- **Quality** : 97% (3% scrap)
- **OEE** : 87% × 92% × 97% = **78%**

**Insight** : Sous l'objectif de 85%, principalement dû à availability.

---

### 2. Top Assets Problématiques

**Question** : "Quels sont les 5 assets causant le plus de downtime non planifié ?"

**Résultat** :
1. `ASSET_00042` - Welding_Machine_1 : 14h de downtime, 7 pannes
2. `ASSET_00018` - Paint_Booth_2 : 11h, 5 pannes
3. `ASSET_00089` - Assembly_Robot_3 : 9h, 6 pannes
4. ...

**Insight** : 3 assets représentent 40% du downtime total → focus maintenance.

---

### 3. MTTR et MTBF

**Question** : "Quel est le MTTR moyen par failure mode ?"

**Résultat** :
- `electrical_short` : MTTR = 105 min
- `bearing_wear` : MTTR = 180 min (le plus long)
- `sensor_drift` : MTTR = 45 min (le plus rapide)

**Action** : Former plus de techniciens sur bearing_wear (goulot).

---

### 4. Corrélation Panne ↔ Scrap

**Question** : "Y a-t-il une corrélation entre downtime et taux de scrap ?"

**Analyse** :
- Batches sans downtime : scrap moyen = 1,8%
- Batches avec 1 downtime : scrap moyen = 3,2%
- Batches avec 2+ downtimes : scrap moyen = 5,7%

**Insight** : Les micro-arrêts dégradent la qualité → protocole de re-calibration nécessaire.

---

### 5. Efficacité Maintenance

**Question** : "Quel est le taux de first-time-fix des interventions ?"

**Réponse** :
- Global : **75%**
- Par skill level :
  - Expert : 92%
  - L3 : 78%
  - L2 : 65%
  - L1 : 48%

**Action** : Former L1/L2, augmenter ratio d'Experts.

---

## 🏗️ Architecture Démontrée

```
┌─────────────────────────────────────────────────────────┐
│                 SOURCES OPÉRATIONNELLES                 │
│  - ERP/MES (CSV exports : production, qualité)          │
│  - GMAO (CSV exports : WO, actions, pièces)             │
│  - Rapports techniciens (.txt)                          │
└─────────────────────────────────────────────────────────┘
                          │
                          │ Upload/Sync quotidien
                          ▼
┌─────────────────────────────────────────────────────────┐
│                      ONELAKE                            │
│  - Shortcuts vers data/raw/production (CSV)             │
│  - Shortcuts vers data/raw/maintenance (CSV + .txt)     │
│  - PAS DE DUPLICATION (single source of truth)          │
└─────────────────────────────────────────────────────────┘
                          │
                          │ Shortcut Transformations AI
                          ▼
┌─────────────────────────────────────────────────────────┐
│            LAKEHOUSE (Delta Lake Tables)                │
│  Production : plants, lines, stations, assets, orders,  │
│               batches, events, quality, downtime        │
│  Maintenance : technicians, work_orders, actions, parts │
│  Rapports : reports_transformed (texte → structured)    │
└─────────────────────────────────────────────────────────┘
                          │
                          │ Semantic Model
                          ▼
┌─────────────────────────────────────────────────────────┐
│               POWER BI / DATA AGENT                     │
│  - Questions en langage naturel                         │
│  - Dashboards OEE, MTTR, MTBF                           │
│  - Alertes automatiques (OEE <80%, pannes récurrentes)  │
└─────────────────────────────────────────────────────────┘
```

---

## 🎤 Points Clés de la Démo (Pitch)

1. **"Un lac pour tout"**
   - Production + Maintenance + Rapports dans OneLake
   - Pas de silos, pas de duplication

2. **"L'IA lit les rapports"**
   - 2 000 rapports .txt analysés automatiquement
   - Extraction modes de panne, pièces, recommandations

3. **"OEE en un clic"**
   - Mesures DAX précalculées (Availability, Performance, Quality)
   - Drill-down par ligne, station, shift

4. **"Pannes récurrentes détectées"**
   - Pattern detection sur historical data
   - Recommandations maintenance préventive ciblée

5. **"ROI mesurable"**
   - Downtime non planifié : 500 EUR/minute
   - Réduction de 40% = 1,8 M€/an économisés

---

## 📊 Résultats Attendus de la Démo

Après avoir montré le scénario complet, l'audience doit comprendre :

✅ **OneLake = source unique de vérité industrielle**  
✅ **Shortcuts = pas de migration lourde** (connecter l'existant)  
✅ **AI Transformations = valeur immédiate** (rapports texte → insights)  
✅ **Data Agent = démocratisation** (opérateurs peuvent poser questions)  
✅ **Delta Lake = historisation** (analyse trends, ML futur)  

**Call to Action** : "Commencez par 1 ligne pilote, prouvez ROI en 3 mois, puis scalez."

---

## 🎯 Métriques de Succès de la Démo

- **Setup time** : < 45 minutes (avec données pré-générées)
- **Data Agent response time** : < 5 secondes
- **Questions qui fonctionnent** : ≥ 13/15
- **Réaction du public** : "On peut appliquer ça sur nos lignes ?"

---

*Fin du scénario. Voir `questions_demo.md` pour les 15 questions spécifiques.*
