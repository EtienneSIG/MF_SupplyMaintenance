# Production Automobile + Maintenance - Démo Microsoft Fabric

[![Microsoft Fabric](https://img.shields.io/badge/Microsoft-Fabric-blue?logo=microsoft)](https://fabric.microsoft.com/)
[![Python](https://img.shields.io/badge/Python-3.9+-green?logo=python)](https://www.python.org/)

> Démo complète de **Microsoft Fabric** pour l'industrie automobile : production, maintenance, OEE, MTTR, avec OneLake Shortcuts, AI Transformations sur rapports texte, et Fabric Data Agent.

---

## 🎯 Objectif de la Démo

Cette démo illustre comment **Microsoft Fabric** permet de :

1. **Unifier production + maintenance** dans OneLake (pas de silos)
2. **Transformer rapports d'intervention** (.txt) en tables queryables avec AI
3. **Calculer l'OEE** (Overall Equipment Effectiveness) en temps réel
4. **Identifier assets critiques** via MTTR, MTBF, patterns de pannes récurrentes
5. **Interroger en langage naturel** avec le Fabric Data Agent

**Cas d'usage** : Améliorer la disponibilité des lignes, réduire coûts qualité, optimiser maintenance préventive.

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Sources Données"
        A[Production CSV<br/>plants, lines, stations, assets<br/>orders, batches, events, quality]
        B[Maintenance CSV<br/>work orders, actions, parts]
        C[Rapports TXT<br/>2000 comptes rendus intervention]
    end
    
    subgraph "OneLake"
        D[Shortcuts<br/>Pas de duplication]
    end
    
    subgraph "Fabric Lakehouse"
        E[Tables Delta<br/>16 tables production+maintenance]
        F[AI Transformation<br/>reports_transformed]
    end
    
    subgraph "Semantic Model"
        G[Relations<br/>Mesures DAX OEE/MTTR]
    end
    
    subgraph "Consommation"
        H[Fabric Data Agent<br/>Questions en français]
        I[Power BI<br/>Dashboards OEE]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    C --> F
    E --> G
    F --> G
    G --> H
    G --> I
    
    style D fill:#0078D4,color:#fff
    style F fill:#FF6B35,color:#fff
    style H fill:#107C10,color:#fff
```

---

## 📊 Données Générées

### Production (11 tables CSV)

| Fichier | Volume | Description |
|---------|--------|-------------|
| `plants.csv` | 2 | Usines |
| `lines.csv` | 4 | Lignes de production |
| `stations.csv` | 40 | Postes de travail |
| `assets.csv` | 120 | Équipements/machines |
| `shifts.csv` | ~540 | Planning shifts (60j × 3/jour) |
| `products.csv` | 15 | Modèles de voitures |
| `production_orders.csv` | 1 500 | Ordres de fabrication |
| `production_batches.csv` | 4 000 | Lots de production |
| `station_events.csv` | 400 000 | Événements cycle times |
| `quality_checks.csv` | 25 000 | Contrôles qualité |
| `downtime_events.csv` | 3 000 | Arrêts (planifiés/non planifiés) |

### Maintenance (5 tables CSV + TXT)

| Fichier | Volume | Description |
|---------|--------|-------------|
| `technicians.csv` | 30 | Techniciens maintenance |
| `spare_parts.csv` | 200 | Pièces détachées |
| `work_orders.csv` | 2 000 | Ordres de travail (WO) |
| `maintenance_actions.csv` | 5 000 | Actions de maintenance |
| `reports_txt/*.txt` | 2 000 | Comptes rendus intervention |

**Période** : 60 jours (2025-11-01 → 2025-12-31)  
**Seed** : 42 (reproductibilité)

### Relations Clés

```
plants → lines → stations → assets → downtime_events
                                  → work_orders → maintenance_actions
                                  → reports_txt

production_orders → production_batches → station_events
                                      → quality_checks
                                      → downtime_events
```

---

## 🚀 Quick Start

### 1. Générer les Données

```bash
# Cloner le repo
cd "Scenario 2- Maintenance supply"

# Installer les dépendances
pip install -r requirements.txt

# Générer toutes les données
cd src
python generate_data.py
```

**Résultat** : Fichiers créés dans `data/raw/production` et `data/raw/maintenance`.

### 2. Déployer dans Microsoft Fabric

Suivre [`docs/fabric_setup.md`](docs/fabric_setup.md) :

1. Créer un Lakehouse
2. Uploader les CSV et TXT vers OneLake
3. Appliquer AI Transformations sur rapports `.txt`
4. Charger CSV en tables Delta
5. Créer Semantic Model (relations + mesures DAX OEE)
6. Configurer Fabric Data Agent

**Durée** : 30-45 minutes

### 3. Tester le Data Agent

Questions clés :
```
Quel est l'OEE global ?
Quels assets causent le plus de downtime ?
Quel est le MTTR moyen par failure mode ?
Y a-t-il une corrélation entre downtime et scrap ?
```

Voir [`docs/questions_demo.md`](docs/questions_demo.md) pour 15 questions.

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [`docs/dax_measures.md`](docs/dax_measures.md) | **NOUVEAU** - 40+ mesures DAX validées et testées |
| [`src/validate_schema.py`](src/validate_schema.py) | **NOUVEAU** - Script de validation des schémas et colonnes |
| [`docs/schema.md`](docs/schema.md) | Dictionnaire de données (16 tables, PK/FK, formules OEE) |
| [`docs/demo_story.md`](docs/demo_story.md) | Scénario narratif ("La Panne Récurrente") |
| [`docs/questions_demo.md`](docs/questions_demo.md) | 15 questions Data Agent (OEE, MTTR, coûts) |
| [`docs/fabric_setup.md`](docs/fabric_setup.md) | Guide déploiement step-by-step Fabric |
| [`docs/data_agent_instructions.md`](docs/data_agent_instructions.md) | System prompt Data Agent (persona production) |
| [`docs/data_agent_examples.md`](docs/data_agent_examples.md) | 20 exemples Q&A détaillés |

---

## 🔧 Configuration

Tous les paramètres dans [`src/config.yaml`](src/config.yaml) :

```yaml
volumes:
  plants: 2
  lines: 4
  assets: 120
  production_orders: 1500
  production_batches: 4000
  downtime_events: 3000
  work_orders: 2000

business_params:
  production:
    target_cycle_time_sec: 45
    scrap_rate_baseline: 0.02
  downtime:
    reason_codes:
      mechanical_failure: 25%
      electrical_failure: 15%
      ...
  maintenance:
    priority_distribution:
      emergency: 10%
      urgent: 25%
      ...
```

Ajuster et relancer `generate_data.py`.

---

## 💡 Use Cases Démontrés

### 1. Calcul OEE

**Question** : "Quel est l'OEE de la ligne A ?"

**Réponse** : OEE = Availability (87%) × Performance (92%) × Quality (97%) = **78%**

**Formule DAX** :
```dax
OEE = [Availability] * [Performance] * [Quality]
```

### 2. Identification Assets Critiques

**Question** : "Quels assets ont >5 pannes récurrentes ?"

**Insight** : 3 assets identifiés → maintenance préventive ciblée.

### 3. Corrélation Panne ↔ Qualité

**Question** : "Impact downtime sur scrap ?"

**Résultat** : Batches avec downtime = +95% scrap.

**Action** : Protocole de re-calibration post-panne.

### 4. Optimisation MTTR

**Question** : "Quel failure mode a le MTTR le plus long ?"

**Résultat** : bearing_wear (180 min) → former plus de techniciens.

### 5. ROI Maintenance Préventive

**Calcul** :
- Downtime non planifié : 90 000 min × 500 EUR/min = **45 M€**
- Réduction ciblée de 40% = **18 M€ économisés/an**

---

## 🛠️ Technologies Utilisées

- **Microsoft Fabric** : Lakehouse, OneLake, Shortcuts, AI Transformations, Data Agent
- **Delta Lake** : Tables ACID, time travel
- **Python** : Génération données (Faker, Pandas, NumPy)
- **Power BI** : Semantic Model, DAX, dashboards

---

## ⚠️ Avertissements

### Données Fictives

**Toutes les données sont 100% synthétiques** :
- Noms d'assets générés automatiquement
- Contacts dans rapports fictifs
- Pas de vraies données d'entreprise

### Preview Features

Fonctionnalités en preview (janvier 2026) :
- AI Shortcut Transformations
- Fabric Data Agent

---

## 🔍 Troubleshooting

### Problème : Rapports .txt non transformés

**Solution** : Activer preview AI Transformations dans tenant settings.

### Problème : OEE incorrect

**Solution** : Vérifier formules DAX et relations Semantic Model (voir `schema.md`).

### Problème : Data Agent répond mal

**Solution** : Simplifier question, utiliser termes exacts des colonnes.

---

## 📖 Pour Aller Plus Loin

### Étendre la Démo

1. **Ajouter prédictif** : ML pour prédire pannes (Azure ML + Fabric)
2. **Streaming temps réel** : Event Hub + Real-Time Intelligence
3. **Computer Vision** : Détection défauts qualité (Azure AI Vision)

### Adapter à d'Autres Secteurs

- **Aéronautique** : MRO (Maintenance, Repair, Overhaul)
- **Pharma** : Compliance batch records + ALCOA
- **Agroalimentaire** : Traçabilité + qualité sanitaire

---

## 📄 Licence

MIT License - Utilisation libre pour démos, formations, POCs.

---

## 🎓 Ressources

- [Microsoft Fabric Docs](https://learn.microsoft.com/en-us/fabric/)
- [OneLake Shortcuts](https://learn.microsoft.com/en-us/fabric/onelake/onelake-shortcuts)
- [AI Transformations](https://learn.microsoft.com/en-us/fabric/data-engineering/ai-transformations)
- [Fabric Data Agent](https://learn.microsoft.com/en-us/fabric/data-science/data-agent)
- [OEE Best Practices](https://www.oee.com/)

---

## ✅ Checklist Déploiement

- [ ] Données générées (16 tables + 2000 rapports)
- [ ] Lakehouse créé
- [ ] CSV uploadés vers OneLake
- [ ] AI Transformations appliquées sur rapports .txt
- [ ] 16 tables Delta créées
- [ ] Semantic Model configuré (relations + mesures DAX OEE)
- [ ] Data Agent configuré avec instructions
- [ ] ≥13/15 questions de test fonctionnent
- [ ] Dashboard Power BI créé
- [ ] Scénario "Panne Récurrente" préparé

**Bonne démo ! 🚀**

---

## 🏆 Résultats Attendus

✅ Démo complète **Fabric pour l'industrie**  
✅ Données cohérentes **production + maintenance** (60 jours)  
✅ Rapports texte **analysés par IA** (failure modes, pièces, recommandations)  
✅ **OEE calculé** automatiquement (Availability × Performance × Quality)  
✅ **Data Agent** répond questions métier en français  
✅ **Dashboard OEE/MTTR** Power BI  
✅ **Story narrative** "Panne Récurrente" pour engager l'audience  

**Durée préparation** : 1-2 heures  
**Durée présentation** : 20-30 minutes  
**Wow factor** : 🔥🔥🔥

