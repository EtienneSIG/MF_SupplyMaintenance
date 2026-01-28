# AGENTS.md - Conventions de Développement

## 📋 Contexte du Projet

Ce repository contient une **démo Microsoft Fabric** pour la production automobile et la maintenance :
- OneLake + Shortcuts
- AI Shortcut Transformations (rapports texte → table queryable)
- Fabric Data Agent (questions en langage naturel)
- Métriques industrielles : OEE, MTTR, MTBF, coûts

**Langue principale** : Français (code en anglais, docs en français)

---

## 🏗️ Structure du Repo

```
Scenario 2- Maintenance supply/
├── data/
│   └── raw/
│       ├── production/          # CSV production (plants, lines, stations, etc.)
│       └── maintenance/         # CSV maintenance + rapports .txt
├── src/
│   ├── generate_data.py         # Script principal de génération
│   ├── config.yaml              # Configuration (volumes, distributions)
│   └── lib/                     # Helpers (si nécessaire)
├── docs/
│   ├── schema.md                # Dictionnaire de données (16 tables)
│   ├── demo_story.md            # Scénario "La Panne Récurrente"
│   ├── questions_demo.md        # 15 questions Data Agent
│   ├── fabric_setup.md          # Guide déploiement Fabric
│   ├── data_agent_instructions.md
│   └── data_agent_examples.md
├── requirements.txt
├── README.md
└── AGENTS.md                    # Ce fichier
```

---

## 🎯 Conventions de Code

### Noms de Variables et Colonnes

- **Colonnes de tables** : `snake_case` (ex: `asset_id`, `downtime_min`)
- **Variables Python** : `snake_case` (ex: `assets_df`, `report_metadata`)
- **Constantes** : `UPPER_SNAKE_CASE` (ex: `CONFIG_FILE`, `SEED`)
- **Noms de classes** : `PascalCase` (ex: `AutoProductionDataGenerator`)

### Identifiants Métier

Format standardisé :
- Plants : `PLANT_XX` (2 chiffres)
- Lines : `LINE_XXX` (3 chiffres)
- Stations : `STN_XXXX` (4 chiffres)
- Assets : `ASSET_XXXXX` (5 chiffres)
- Batches : `BATCH_XXXXXX` (6 chiffres)
- Work Orders : `WO_XXXXXX` (6 chiffres)
- Events : `EVT_XXXXXXXX` (8 chiffres)

### Dates et Formats

- **Dates** : ISO 8601 (`YYYY-MM-DD HH:MM:SS`)
- **Encoding** : UTF-8 (tous les fichiers)
- **CSV separator** : virgule (`,`)
- **Decimal separator** : point (`.`)

---

## 🔧 Commandes Fréquentes

### Génération de Données

```bash
# Générer toutes les données avec config par défaut
cd src
python generate_data.py

# Modifier les volumes : éditer src/config.yaml puis relancer
```

### Vérifications

```powershell
# Vérifier le nombre de lignes générées
(Get-Content data\raw\production\assets.csv | Measure-Object -Line).Lines
(Get-Content data\raw\maintenance\work_orders.csv | Measure-Object -Line).Lines
(Get-ChildItem data\raw\maintenance\reports_txt\*.txt | Measure-Object).Count

# Vérifier l'encodage UTF-8
Get-Content data\raw\production\plants.csv -Encoding UTF8 | Select-Object -First 5
```

---

## 📝 Guidelines de Modification

### Ajouter une Nouvelle Colonne à une Table

1. Modifier la fonction `generate_XXX()` dans `generate_data.py`
2. Mettre à jour `docs/schema.md` (description de la colonne)
3. Régénérer les données
4. Mettre à jour le Semantic Model dans Fabric (si déployé)

**Exemple** : Ajouter `asset_serial_number` dans `assets`

```python
# Dans generate_assets()
asset = {
    'asset_id': f'ASSET_{asset_id:05d}',
    # ... autres colonnes
    'serial_number': f"SN{random.randint(100000, 999999)}",  # Nouvelle colonne
    'install_date': ...
}
```

### Ajouter un Nouveau Failure Mode

1. Éditer `src/config.yaml` → `business_params.maintenance.failure_modes`
2. Ajouter le failure mode avec son poids (%)
3. Optionnel : ajouter mapping pièces dans `spare_parts_mapping`
4. Optionnel : ajouter templates de rapport dans `generate_data.py` → `_get_symptom_templates()`
5. Relancer `generate_data.py`

### Modifier les Templates de Rapports

Les templates sont dans les méthodes `_get_XXX_templates()` de `generate_data.py`.

**Structure** :
- `_get_symptom_templates()` : Symptômes observés
- `_get_diagnostic_templates()` : Diagnostic / cause racine
- `_get_action_templates()` : Actions réalisées
- `_get_recommendation_templates()` : Recommandations préventives

Ajouter un nouveau template pour un failure mode spécifique.

---

## 🧪 Tests et Validation

### Vérifier la Cohérence Référentielle

```python
# Après génération, lancer ces checks

import pandas as pd

assets_df = pd.read_csv('data/raw/production/assets.csv')
downtime_df = pd.read_csv('data/raw/production/downtime_events.csv')
work_orders_df = pd.read_csv('data/raw/maintenance/work_orders.csv')

# Tous les asset_id dans downtime existent dans assets ?
assert downtime_df['asset_id'].isin(assets_df['asset_id']).all()

# Tous les asset_id dans work_orders existent dans assets ?
assert work_orders_df['asset_id'].isin(assets_df['asset_id']).all()

print("✅ Cohérence référentielle OK")
```

### Vérifier les Distributions

```python
# Distribution des criticités
print(assets_df['criticality'].value_counts(normalize=True))
# Attendu : critical ~15%, high ~25%, medium ~40%, low ~20%

# Distribution des failure modes
print(work_orders_df['failure_mode'].value_counts(normalize=True))
# Attendu : bearing_wear ~20%, belt_breakage ~15%, etc.

# OEE calculé manuellement
total_produced = batches_df['produced_qty'].sum()
total_good = batches_df['good_qty'].sum()
quality_rate = total_good / total_produced
print(f"Quality rate: {quality_rate:.2%}")  # Attendu ~97%
```

---

## 🚨 Erreurs Fréquentes et Solutions

### Erreur : `UnicodeDecodeError` lors de la lecture des CSV

**Cause** : Encodage incorrect (BOM ou non UTF-8)

**Solution** :
```python
# Forcer UTF-8 sans BOM
df.to_csv(filepath, index=False, encoding='utf-8')
```

### Erreur : Les dates sont en STRING dans Fabric

**Cause** : Inférence de schéma incorrecte

**Solution** : Caster manuellement
```python
from pyspark.sql.functions import to_timestamp
df = df.withColumn("start_actual", to_timestamp("start_actual", "yyyy-MM-dd HH:mm:ss"))
```

### Erreur : Rapports .txt mal formatés

**Cause** : Problème dans `generate_maintenance_report_text()`

**Solution** : Vérifier que :
- Les templates retournent bien des listes de strings
- Le `\n".join(lines)` fonctionne
- L'encodage UTF-8 est préservé dans l'écriture

### Erreur : OEE incohérent

**Cause** : Formule DAX incorrecte ou données manquantes

**Solution** :
- Vérifier les relations Semantic Model
- Recalculer manuellement : OEE = Availability × Performance × Quality
- Vérifier que `downtime_events`, `station_events`, `quality_checks` sont bien liés

---

## 📚 Documentation à Maintenir

### Après Modification de `generate_data.py`

1. Mettre à jour `docs/schema.md` si colonnes changées
2. Mettre à jour `README.md` si volumes changés
3. Mettre à jour `docs/data_agent_examples.md` si nouvelles métriques

### Après Modification de `config.yaml`

1. Documenter les nouveaux paramètres dans `README.md`
2. Mettre à jour les valeurs par défaut dans `docs/fabric_setup.md`

---

## 🎨 Suggestions d'Extension

### Idées pour Améliorer la Démo

1. **Ajouter prédictif** : Score de risque de panne (ML sur patterns historiques)
2. **Streaming temps réel** : Simuler events en temps réel via Event Hub
3. **Computer Vision** : Détecter défauts qualité sur images (Azure AI Vision)
4. **Optimisation maintenance** : Algorithme de scheduling optimal des WO
5. **Intégration ERP** : Lien coûts réels pièces, main d'œuvre, budget

### Nouvelles Tables Possibles

```python
# Table : maintenance_schedule (préventif)
{
    'schedule_id': 'SCH_XXXXXX',
    'asset_id': 'ASSET_XXXXX',
    'maintenance_type': 'lubrication | inspection | calibration',
    'frequency_days': 30,
    'last_performed': datetime,
    'next_due': datetime
}

# Table : production_costs (coûts de production)
{
    'batch_id': 'BATCH_XXXXXX',
    'material_cost_eur': float,
    'labor_cost_eur': float,
    'overhead_cost_eur': float,
    'total_cost_eur': float
}
```

---

## 🔐 Sécurité et Conformité

### Données Fictives

**Toutes les données dans ce repo sont FICTIVES** :
- Noms d'assets : générés automatiquement
- Contacts dans rapports : générés par Faker (téléphones fictifs)
- Pas de vraies données d'entreprise

**Redaction dans les rapports** :
- Les faux contacts sont marqués pour démo PII detection
- Pas de vraie PII à redacter (tout est synthétique)

### Confidentialité

**Ce dataset ne contient AUCUNE donnée réelle**, donc :
- ✅ Pas de RGPD/GDPR (données synthétiques)
- ✅ Utilisable librement pour formation/démo
- ✅ Pas de secrets industriels

**⚠️ ATTENTION** : Ne jamais utiliser de vraies données de production dans ce repo.

---

## 🤖 Utilisation de Copilot / Agents IA

### Questions Fréquentes à Poser

**Génération de code** :
- "Ajoute une colonne `warranty_months` (INTEGER) dans la table assets"
- "Crée une fonction pour calculer le MTBF par criticality level"
- "Ajoute un template de rapport pour failure mode 'software_error'"

**Modification de config** :
- "Change les volumes pour avoir 5 000 downtime events"
- "Ajoute un nouveau failure mode 'cooling_system_failure' avec 8% de répartition"

**Debugging** :
- "Pourquoi l'OEE calculé est négatif ?"
- "Comment corriger les erreurs de cohérence référentielle entre batches et downtimes ?"

**Documentation** :
- "Génère un exemple de requête SQL pour calculer le MTBF par asset"
- "Ajoute un diagramme des relations downtime → work_orders → maintenance_actions"

### Prompts Efficaces

✅ **Bon prompt** :
> "Dans generate_data.py, ajoute une colonne 'energy_consumption_kwh' (FLOAT) dans production_batches. Générer valeur entre 50 et 150 kWh par batch. Mettre à jour schema.md."

❌ **Prompt vague** :
> "Ajoute une colonne énergie"

### Contexte à Fournir

Lorsque vous posez une question à un agent IA, mentionner :
- Le fichier concerné (`generate_data.py`, `config.yaml`, etc.)
- Le type de modification (ajout, suppression, refactoring)
- Les contraintes (format, distribution, cohérence, formules métier)

---

## ✅ Checklist avant Commit

Avant de commit des modifications :

- [ ] Code formaté (PEP8 pour Python)
- [ ] `generate_data.py` s'exécute sans erreur
- [ ] Données générées testées (volumes corrects, cohérence FK)
- [ ] `docs/schema.md` mis à jour si schéma changé
- [ ] `README.md` mis à jour si volumes/features changés
- [ ] Pas de données réelles ajoutées (tout est synthétique)
- [ ] Encodage UTF-8 vérifié sur tous les fichiers
- [ ] Config YAML valide (pas d'erreur de syntaxe)
- [ ] Rapports .txt générés correctement (encoding, format)

---

## 📞 Support

Pour questions techniques sur le code :
- Ouvrir une issue GitHub
- Utiliser Copilot Chat avec contexte du fichier

Pour questions sur Microsoft Fabric :
- Consulter [`docs/fabric_setup.md`](docs/fabric_setup.md)
- Voir la [documentation officielle](https://learn.microsoft.com/en-us/fabric/)

Pour questions sur OEE / métriques industrielles :
- Voir [OEE.com](https://www.oee.com/)
- Consulter [`docs/schema.md`](docs/schema.md) section "Formules Métier"

---

## 🎓 Formules Métier Clés

### OEE (Overall Equipment Effectiveness)

```
OEE = Availability × Performance × Quality

Availability = (Planned Time - Downtime) / Planned Time
Performance = (Ideal Cycle Time × Total Count) / Run Time
Quality = Good Count / Total Count

Objectif World Class : OEE ≥ 85%
```

### MTTR (Mean Time To Repair)

```
MTTR = Total Repair Time / Number of Repairs

Cible : < 2 heures pour assets critiques
```

### MTBF (Mean Time Between Failures)

```
MTBF = Total Uptime / Number of Failures

Cible : > 720 heures (30 jours)
```

### Coûts

```
Downtime Cost = Duration (min) × Cost per Minute (500 EUR)
Scrap Cost = Scrap Qty × Unit Cost (8 000 EUR)
Rework Cost = Rework Qty × Rework Unit Cost (2 000 EUR)
Maintenance Cost = Labor Hours × Rate (60 EUR/h) + Parts Cost
```

---

**Happy coding! 🏭🔧**

*Ces instructions sont optimisées pour agents IA et développeurs industriels.*
