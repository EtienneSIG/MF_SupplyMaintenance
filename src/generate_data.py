"""
Générateur de données synthétiques pour démo Microsoft Fabric
Production Automobile + Maintenance + Rapports d'Intervention

Usage:
    python generate_data.py
"""

import os
import sys
import yaml
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from faker import Faker
from typing import Dict, List, Tuple, Optional

# Configuration globale
CONFIG_FILE = Path(__file__).parent / "config.yaml"


class AutoProductionDataGenerator:
    """Générateur de données synthétiques pour la démo Fabric production automobile."""
    
    def __init__(self, config_path: Path):
        """Initialise le générateur avec la configuration."""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Initialiser Faker avec seed pour reproductibilité
        seed = self.config['seed']
        Faker.seed(seed)
        random.seed(seed)
        np.random.seed(seed)
        
        self.fake = Faker('fr_FR')
        
        # Dates
        self.start_date = datetime.fromisoformat(self.config['date_range']['start'])
        self.end_date = datetime.fromisoformat(self.config['date_range']['end'])
        
        # Chemins de sortie
        self.base_path = Path(__file__).parent.parent
        self.production_path = self.base_path / self.config['paths']['production']
        self.maintenance_path = self.base_path / self.config['paths']['maintenance']
        self.reports_path = self.base_path / self.config['paths']['reports']
        
        # Créer les dossiers si nécessaire
        self.production_path.mkdir(parents=True, exist_ok=True)
        self.maintenance_path.mkdir(parents=True, exist_ok=True)
        self.reports_path.mkdir(parents=True, exist_ok=True)
        
        print(f"✓ Configuration chargée (seed={seed})")
    
    def random_date(self, start: datetime, end: datetime) -> datetime:
        """Génère une date aléatoire entre start et end."""
        delta = end - start
        random_days = random.randint(0, delta.days)
        random_seconds = random.randint(0, 86400)
        return start + timedelta(days=random_days, seconds=random_seconds)
    
    # ============ MASTER DATA ============
    
    def generate_plants(self) -> pd.DataFrame:
        """Génère la table plants (usines)."""
        print("\n🏭 Génération des usines...")
        n = self.config['volumes']['plants']
        
        plants = []
        plant_names = ["Mulhouse", "Rennes", "Valencia", "Stuttgart"]
        for i in range(n):
            plant = {
                'plant_id': f'PLANT_{i+1:02d}',
                'plant_name': plant_names[i % len(plant_names)],
                'country': 'France' if i < 2 else ('Spain' if i == 2 else 'Germany'),
                'timezone': 'Europe/Paris',
                'max_capacity_units_per_day': random.randint(400, 600)
            }
            plants.append(plant)
        
        df = pd.DataFrame(plants)
        print(f"  ✓ {len(df)} usines générées")
        return df
    
    def generate_lines(self, plants_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table lines (lignes de production)."""
        print("\n🔧 Génération des lignes de production...")
        n = self.config['volumes']['lines']
        
        lines = []
        lines_per_plant = n // len(plants_df)
        line_id = 1
        
        for plant in plants_df.itertuples():
            for i in range(lines_per_plant):
                line = {
                    'line_id': f'LINE_{line_id:03d}',
                    'plant_id': plant.plant_id,
                    'line_name': f"Line_{chr(65+i)}",  # Line_A, Line_B...
                    'product_type': random.choice(['Sedan', 'SUV', 'Hatchback']),
                    'commissioned_date': self.random_date(
                        self.start_date - timedelta(days=365*5),
                        self.start_date
                    ).strftime(self.config['output']['date_format'])
                }
                lines.append(line)
                line_id += 1
        
        df = pd.DataFrame(lines)
        print(f"  ✓ {len(df)} lignes de production générées")
        return df
    
    def generate_stations(self, lines_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table stations (postes de travail)."""
        print("\n⚙️ Génération des stations...")
        n = self.config['volumes']['stations']
        
        stations = []
        stations_per_line = n // len(lines_df)
        station_id = 1
        
        station_types = [
            'Stamping', 'Welding', 'Paint_Prep', 'Paint_Booth', 'Paint_Oven',
            'Assembly_Chassis', 'Assembly_Interior', 'Assembly_Electrical',
            'Quality_Inspection', 'Final_Test'
        ]
        
        for line in lines_df.itertuples():
            for i in range(stations_per_line):
                station_type = station_types[i % len(station_types)]
                station = {
                    'station_id': f'STN_{station_id:04d}',
                    'line_id': line.line_id,
                    'station_name': f"{station_type}_{i+1:02d}",
                    'station_type': station_type,
                    'sequence_order': i + 1,
                    'target_cycle_time_sec': self.config['business_params']['production']['target_cycle_time_sec']
                }
                stations.append(station)
                station_id += 1
        
        df = pd.DataFrame(stations)
        print(f"  ✓ {len(df)} stations générées")
        return df
    
    def generate_assets(self, stations_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table assets (équipements/machines)."""
        print("\n🤖 Génération des assets...")
        n = self.config['volumes']['assets']
        
        assets = []
        assets_per_station = max(1, n // len(stations_df))
        asset_id = 1
        
        criticality_dist = self.config['business_params']['assets']['criticality_distribution']
        criticalities = ['critical', 'high', 'medium', 'low']
        criticality_weights = [criticality_dist[c] for c in criticalities]
        
        vendors = ['Siemens', 'ABB', 'Kuka', 'Fanuc', 'Bosch', 'Schneider']
        
        for station in stations_df.itertuples():
            for i in range(assets_per_station):
                criticality = random.choices(criticalities, weights=criticality_weights)[0]
                
                asset = {
                    'asset_id': f'ASSET_{asset_id:05d}',
                    'station_id': station.station_id,
                    'asset_name': f"{station.station_type}_Machine_{i+1}",
                    'asset_type': station.station_type,
                    'vendor': random.choice(vendors),
                    'model': f"{random.choice(['X', 'Y', 'Z'])}{random.randint(100, 999)}",
                    'criticality': criticality,
                    'install_date': self.random_date(
                        self.start_date - timedelta(days=365*3),
                        self.start_date
                    ).strftime(self.config['output']['date_format']),
                    'warranty_expiry': self.random_date(
                        self.start_date,
                        self.start_date + timedelta(days=365*2)
                    ).strftime(self.config['output']['date_format'])
                }
                assets.append(asset)
                asset_id += 1
        
        df = pd.DataFrame(assets)
        print(f"  ✓ {len(df)} assets générés")
        return df
    
    def generate_shifts(self) -> pd.DataFrame:
        """Génère la table shifts (planning des équipes)."""
        print("\n👥 Génération des shifts...")
        
        shifts = []
        shift_id = 1
        
        # 3 shifts par jour
        shift_times = [
            ('06:00', '14:00', 'Morning'),
            ('14:00', '22:00', 'Afternoon'),
            ('22:00', '06:00', 'Night')
        ]
        
        current_date = self.start_date
        while current_date <= self.end_date:
            for start_time, end_time, shift_name in shift_times:
                shift = {
                    'shift_id': f'SHIFT_{shift_id:06d}',
                    'shift_date': current_date.strftime('%Y-%m-%d'),
                    'shift_name': shift_name,
                    'start_time': start_time,
                    'end_time': end_time,
                    'planned_crew_size': random.randint(40, 60)
                }
                shifts.append(shift)
                shift_id += 1
            
            current_date += timedelta(days=1)
        
        df = pd.DataFrame(shifts)
        print(f"  ✓ {len(df)} shifts générés")
        return df
    
    def generate_products(self) -> pd.DataFrame:
        """Génère la table products (modèles de voitures)."""
        print("\n🚗 Génération des produits...")
        n = self.config['volumes']['products']
        
        products = []
        models = ['Compact', 'Sedan', 'SUV', 'Sport', 'Electric']
        trims = ['Base', 'Comfort', 'Premium', 'Luxury']
        
        for i in range(n):
            product = {
                'product_id': f'PROD_{i+1:03d}',
                'model_name': f"{random.choice(models)}_{self.fake.word().capitalize()}",
                'trim_level': random.choice(trims),
                'base_price_eur': random.randint(18000, 75000),
                'complexity_score': random.randint(1, 10),  # 10 = plus complexe
                'avg_production_time_min': random.randint(240, 480)
            }
            products.append(product)
        
        df = pd.DataFrame(products)
        print(f"  ✓ {len(df)} produits générés")
        return df
    
    # ============ PRODUCTION DATA ============
    
    def generate_production_orders(self, plants_df: pd.DataFrame, lines_df: pd.DataFrame, 
                                   products_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table production_orders (ordres de fabrication)."""
        print("\n📋 Génération des ordres de production...")
        n = self.config['volumes']['production_orders']
        
        orders = []
        for i in range(n):
            line = lines_df.sample(n=1).iloc[0]
            product = products_df.sample(n=1).iloc[0]
            
            planned_start = self.random_date(self.start_date, self.end_date - timedelta(days=2))
            planned_qty = random.randint(50, 200)
            
            # Convertir numpy.int64 en int pour timedelta
            hours_needed = int(product.avg_production_time_min // 60 * planned_qty // 50)
            
            order = {
                'order_id': f'ORD_{i+1:06d}',
                'plant_id': line.plant_id,  # Dérivé de line_id
                'line_id': line.line_id,
                'product_id': product.product_id,
                'planned_qty': planned_qty,
                'planned_start': planned_start.strftime(self.config['output']['date_format']),
                'planned_end': (planned_start + timedelta(hours=hours_needed)).strftime(self.config['output']['date_format']),
                'status': random.choice(['completed', 'in_progress', 'planned']),
                'priority': random.choice(['normal', 'high', 'urgent'])
            }
            orders.append(order)
        
        df = pd.DataFrame(orders)
        print(f"  ✓ {len(df)} ordres de production générés")
        return df
    
    def generate_production_batches(self, orders_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table production_batches (lots de production)."""
        print("\n📦 Génération des lots de production...")
        n = self.config['volumes']['production_batches']
        
        batches = []
        batch_id = 1
        
        # Générer plusieurs batches par ordre
        for order in orders_df.itertuples():
            num_batches = max(1, int(order.planned_qty / 30))  # ~30 unités par batch
            
            for i in range(min(num_batches, n // len(orders_df) + 1)):
                start_actual = datetime.strptime(order.planned_start, self.config['output']['date_format'])
                start_actual += timedelta(minutes=random.randint(0, 120))
                
                duration_min = random.randint(30, 90)
                end_actual = start_actual + timedelta(minutes=duration_min)
                
                produced_qty = random.randint(25, 35)
                
                # Calculer scrap et rework
                scrap_qty = int(produced_qty * random.uniform(0, self.config['business_params']['production']['scrap_rate_baseline'] * 2))
                rework_qty = int(produced_qty * random.uniform(0, self.config['business_params']['production']['rework_rate_baseline'] * 2))
                
                batch = {
                    'batch_id': f'BATCH_{batch_id:06d}',
                    'order_id': order.order_id,
                    'batch_sequence': i + 1,
                    'start_actual': start_actual.strftime(self.config['output']['date_format']),
                    'end_actual': end_actual.strftime(self.config['output']['date_format']),
                    'produced_qty': produced_qty,
                    'scrap_qty': scrap_qty,
                    'rework_qty': rework_qty,
                    'good_qty': produced_qty - scrap_qty - rework_qty
                }
                batches.append(batch)
                batch_id += 1
                
                if batch_id > n:
                    break
            
            if batch_id > n:
                break
        
        df = pd.DataFrame(batches[:n])
        print(f"  ✓ {len(df)} lots de production générés")
        return df
    
    def generate_station_events(self, batches_df: pd.DataFrame, stations_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table station_events (événements par station)."""
        print("\n⏱️ Génération des événements station...")
        n = self.config['volumes']['station_events']
        
        events = []
        event_id = 1
        
        events_per_batch = n // len(batches_df)
        
        target_cycle = self.config['business_params']['production']['target_cycle_time_sec']
        cycle_std = self.config['business_params']['production']['cycle_time_std_dev']
        
        for batch in batches_df.sample(n=min(len(batches_df), n // events_per_batch)).itertuples():
            # Sélectionner des stations aléatoires
            batch_stations = stations_df.sample(n=min(events_per_batch, len(stations_df)))
            
            for station in batch_stations.itertuples():
                timestamp = datetime.strptime(batch.start_actual, self.config['output']['date_format'])
                timestamp += timedelta(seconds=random.randint(0, 3600))
                
                cycle_time = max(10, int(np.random.normal(target_cycle, cycle_std)))
                ok_flag = 1 if random.random() > 0.05 else 0  # 95% OK
                
                event = {
                    'event_id': f'EVT_{event_id:08d}',
                    'batch_id': batch.batch_id,
                    'station_id': station.station_id,
                    'timestamp': timestamp.strftime(self.config['output']['date_format']),
                    'cycle_time_sec': cycle_time,
                    'ok_flag': ok_flag,
                    'defect_code': '' if ok_flag else random.choice(list(self.config['business_params']['quality']['defect_codes'].keys()))
                }
                events.append(event)
                event_id += 1
                
                if event_id > n:
                    break
            
            if event_id > n:
                break
        
        df = pd.DataFrame(events[:n])
        print(f"  ✓ {len(df)} événements station générés")
        return df
    
    def generate_quality_checks(self, batches_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table quality_checks (contrôles qualité)."""
        print("\n✅ Génération des contrôles qualité...")
        n = self.config['volumes']['quality_checks']
        
        checks = []
        check_id = 1
        
        check_types = ['visual_inspection', 'dimensional_check', 'leak_test', 'electrical_test', 'final_audit']
        defect_codes = list(self.config['business_params']['quality']['defect_codes'].keys())
        severities = ['critical', 'major', 'minor', 'cosmetic']
        severity_weights = [0.05, 0.15, 0.50, 0.30]
        
        checks_per_batch = max(1, n // len(batches_df))
        
        for batch in batches_df.sample(n=min(len(batches_df), n // checks_per_batch)).itertuples():
            for i in range(checks_per_batch):
                result = 'pass' if random.random() > 0.15 else 'fail'
                
                check = {
                    'check_id': f'QC_{check_id:06d}',
                    'batch_id': batch.batch_id,
                    'check_type': random.choice(check_types),
                    'result': result,
                    'defect_code': '' if result == 'pass' else random.choice(defect_codes),
                    'severity': '' if result == 'pass' else random.choices(severities, weights=severity_weights)[0],
                    'inspector_id': f'INSP_{random.randint(1, 20):03d}',
                    'timestamp': batch.start_actual
                }
                checks.append(check)
                check_id += 1
                
                if check_id > n:
                    break
            
            if check_id > n:
                break
        
        df = pd.DataFrame(checks[:n])
        print(f"  ✓ {len(df)} contrôles qualité générés")
        return df
    
    def generate_downtime_events(self, assets_df: pd.DataFrame, batches_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table downtime_events (arrêts)."""
        print("\n🛑 Génération des événements d'arrêt...")
        n = self.config['volumes']['downtime_events']
        
        downtime_events = []
        downtime_id = 1
        
        reason_codes = list(self.config['business_params']['downtime']['reason_codes'].keys())
        reason_weights = list(self.config['business_params']['downtime']['reason_codes'].values())
        
        avg_durations = self.config['business_params']['downtime']['avg_duration_min']
        
        for i in range(n):
            asset = assets_df.sample(n=1).iloc[0]
            batch = batches_df.sample(n=1).iloc[0]
            
            reason = random.choices(reason_codes, weights=reason_weights)[0]
            
            start = datetime.strptime(batch.start_actual, self.config['output']['date_format'])
            start += timedelta(minutes=random.randint(0, 60))
            
            duration_min = max(5, int(np.random.normal(avg_durations[reason], avg_durations[reason] * 0.3)))
            end = start + timedelta(minutes=duration_min)
            
            planned_flag = 1 if random.random() < self.config['business_params']['downtime']['planned_probability'] else 0
            
            downtime = {
                'downtime_id': f'DT_{downtime_id:06d}',
                'asset_id': asset.asset_id,
                'batch_id': batch.batch_id,
                'start_time': start.strftime(self.config['output']['date_format']),
                'end_time': end.strftime(self.config['output']['date_format']),
                'duration_min': duration_min,
                'reason_code': reason,
                'planned_flag': planned_flag,
                'impact_qty': random.randint(1, 10) if not planned_flag else 0
            }
            downtime_events.append(downtime)
            downtime_id += 1
        
        df = pd.DataFrame(downtime_events)
        print(f"  ✓ {len(df)} événements d'arrêt générés")
        return df
    
    # ============ MAINTENANCE DATA ============
    
    def generate_technicians(self) -> pd.DataFrame:
        """Génère la table technicians (techniciens maintenance)."""
        print("\n🔧 Génération des techniciens...")
        n = self.config['volumes']['technicians']
        
        technicians = []
        skill_levels = ['L1', 'L2', 'L3', 'Expert']
        teams = ['Team_A', 'Team_B', 'Team_C']
        
        for i in range(n):
            tech = {
                'tech_id': f'TECH_{i+1:03d}',
                'skill_level': random.choice(skill_levels),
                'team': random.choice(teams),
                'shift_pattern': random.choice(['Morning', 'Afternoon', 'Night', 'Rotating']),
                'hire_date': self.random_date(
                    self.start_date - timedelta(days=365*5),
                    self.start_date
                ).strftime(self.config['output']['date_format'])
            }
            technicians.append(tech)
        
        df = pd.DataFrame(technicians)
        print(f"  ✓ {len(df)} techniciens générés")
        return df
    
    def generate_spare_parts(self) -> pd.DataFrame:
        """Génère la table spare_parts (pièces détachées)."""
        print("\n📦 Génération des pièces détachées...")
        n = self.config['volumes']['spare_parts']
        
        # Utiliser le mapping de la config
        all_parts = []
        for failure_mode, parts_list in self.config['spare_parts_mapping'].items():
            all_parts.extend(parts_list)
        
        # Enlever les doublons
        unique_parts = list(set(all_parts))
        
        parts = []
        categories = ['Bearing', 'Belt', 'Motor', 'Pneumatic', 'Hydraulic', 'Electrical', 'Sensor', 'Lubrication', 'Other']
        
        for i in range(min(n, len(unique_parts))):
            part_name = unique_parts[i] if i < len(unique_parts) else f"part_{i+1}"
            
            part = {
                'part_id': f'PART_{i+1:04d}',
                'part_name': part_name,
                'category': random.choice(categories),
                'unit_cost_eur': round(random.uniform(10, 2000), 2),
                'lead_time_days': random.randint(1, 30),
                'stock_qty': random.randint(0, 100),
                'reorder_point': random.randint(5, 20)
            }
            parts.append(part)
        
        # Compléter si nécessaire
        for i in range(len(parts), n):
            part = {
                'part_id': f'PART_{i+1:04d}',
                'part_name': f"generic_part_{i+1}",
                'category': random.choice(categories),
                'unit_cost_eur': round(random.uniform(10, 2000), 2),
                'lead_time_days': random.randint(1, 30),
                'stock_qty': random.randint(0, 100),
                'reorder_point': random.randint(5, 20)
            }
            parts.append(part)
        
        df = pd.DataFrame(parts)
        print(f"  ✓ {len(df)} pièces détachées générées")
        return df
    
    def generate_work_orders(self, assets_df: pd.DataFrame, plants_df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict]]:
        """Génère la table work_orders (ordres de travail) et métadonnées pour rapports."""
        print("\n📝 Génération des work orders...")
        n = self.config['volumes']['work_orders']
        
        work_orders = []
        report_metadata = []
        
        failure_modes = list(self.config['business_params']['maintenance']['failure_modes'].keys())
        failure_weights = list(self.config['business_params']['maintenance']['failure_modes'].values())
        
        priorities = ['emergency', 'urgent', 'normal', 'low']
        priority_dist = self.config['business_params']['maintenance']['priority_distribution']
        priority_weights = [priority_dist[p] for p in priorities]
        
        statuses = ['open', 'in_progress', 'closed', 'cancelled']
        status_weights = [0.05, 0.10, 0.80, 0.05]
        
        for i in range(n):
            asset = assets_df.sample(n=1).iloc[0]
            
            opened_at = self.random_date(self.start_date, self.end_date)
            
            failure_mode = random.choices(failure_modes, weights=failure_weights)[0]
            priority = random.choices(priorities, weights=priority_weights)[0]
            status = random.choices(statuses, weights=status_weights)[0]
            
            # Durée de résolution selon priorité
            if priority == 'emergency':
                resolution_hours = random.randint(1, 4)
            elif priority == 'urgent':
                resolution_hours = random.randint(4, 24)
            elif priority == 'normal':
                resolution_hours = random.randint(24, 72)
            else:
                resolution_hours = random.randint(72, 168)
            
            closed_at = opened_at + timedelta(hours=resolution_hours) if status == 'closed' else None
            
            wo = {
                'wo_id': f'WO_{i+1:06d}',
                'asset_id': asset.asset_id,
                'plant_id': plants_df.sample(n=1).iloc[0].plant_id,
                'failure_mode': failure_mode,
                'priority': priority,
                'status': status,
                'opened_at': opened_at.strftime(self.config['output']['date_format']),
                'closed_at': closed_at.strftime(self.config['output']['date_format']) if closed_at else '',
                'downtime_min': resolution_hours * 60 if priority in ['emergency', 'urgent'] else random.randint(30, 300)
            }
            work_orders.append(wo)
            
            # Métadonnées pour rapports
            report_metadata.append({
                'wo_id': wo['wo_id'],
                'asset_id': asset.asset_id,
                'asset_name': asset.asset_name,
                'opened_at': opened_at,
                'failure_mode': failure_mode,
                'priority': priority,
                'status': status,
                'downtime_min': wo['downtime_min']
            })
        
        df = pd.DataFrame(work_orders)
        print(f"  ✓ {len(df)} work orders générés")
        return df, report_metadata
    
    def generate_maintenance_actions(self, work_orders_df: pd.DataFrame, spare_parts_df: pd.DataFrame) -> pd.DataFrame:
        """Génère la table maintenance_actions (actions de maintenance)."""
        print("\n⚙️ Génération des actions de maintenance...")
        n = self.config['volumes']['maintenance_actions']
        
        actions = []
        action_id = 1
        
        action_types = list(self.config['business_params']['maintenance']['action_types'].keys())
        action_weights = list(self.config['business_params']['maintenance']['action_types'].values())
        
        avg_durations = self.config['business_params']['maintenance']['avg_action_duration']
        
        actions_per_wo = max(1, n // len(work_orders_df))
        
        for wo in work_orders_df.sample(n=min(len(work_orders_df), n // actions_per_wo)).itertuples():
            for i in range(random.randint(1, actions_per_wo)):
                action_type = random.choices(action_types, weights=action_weights)[0]
                
                part = spare_parts_df.sample(n=1).iloc[0] if action_type == 'replace_part' else None
                
                duration_min = max(5, int(np.random.normal(avg_durations[action_type], avg_durations[action_type] * 0.2)))
                
                action = {
                    'action_id': f'ACT_{action_id:06d}',
                    'wo_id': wo.wo_id,
                    'action_type': action_type,
                    'part_id': part.part_id if part is not None else '',
                    'quantity': random.randint(1, 3) if part is not None else 0,
                    'duration_min': duration_min,
                    'notes_short': f"{action_type.replace('_', ' ').title()} performed"
                }
                actions.append(action)
                action_id += 1
                
                if action_id > n:
                    break
            
            if action_id > n:
                break
        
        df = pd.DataFrame(actions[:n])
        print(f"  ✓ {len(df)} actions de maintenance générées")
        return df
    
    # ============ RAPPORTS D'INTERVENTION ============
    
    def generate_maintenance_report_text(self, metadata: Dict) -> str:
        """Génère le contenu textuel d'un rapport d'intervention."""
        lines = []
        
        # En-tête
        lines.append(f"WO_ID: {metadata['wo_id']}")
        lines.append(f"ASSET_ID: {metadata['asset_id']}")
        lines.append(f"ASSET_NAME: {metadata['asset_name']}")
        lines.append(f"DATE: {metadata['opened_at'].strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"FAILURE_MODE: {metadata['failure_mode']}")
        lines.append(f"PRIORITY: {metadata['priority']}")
        lines.append("")
        lines.append("=== RAPPORT D'INTERVENTION ===")
        lines.append("")
        
        # Section 1 : Symptômes
        lines.append("## SYMPTÔMES OBSERVÉS")
        symptoms = self._get_symptom_templates(metadata['failure_mode'])
        lines.append(random.choice(symptoms))
        lines.append("")
        
        # Section 2 : Diagnostic
        lines.append("## DIAGNOSTIC")
        diagnostics = self._get_diagnostic_templates(metadata['failure_mode'])
        lines.append(random.choice(diagnostics))
        lines.append("")
        
        # Section 3 : Actions réalisées
        lines.append("## ACTIONS RÉALISÉES")
        actions = self._get_action_templates(metadata['failure_mode'])
        lines.append(random.choice(actions))
        lines.append("")
        
        # Section 4 : Pièces utilisées
        lines.append("## PIÈCES UTILISÉES")
        parts = self.config['spare_parts_mapping'].get(metadata['failure_mode'], ['aucune pièce'])
        if parts[0] != 'aucune pièce':
            selected_parts = random.sample(parts, k=min(2, len(parts)))
            for part in selected_parts:
                lines.append(f"- {part} (x{random.randint(1, 2)})")
        else:
            lines.append("- Aucune pièce remplacée")
        lines.append("")
        
        # Section 5 : Temps d'arrêt
        lines.append("## TEMPS D'ARRÊT")
        lines.append(f"Durée totale : {metadata['downtime_min']} minutes")
        lines.append(f"Impact production : {'CRITIQUE' if metadata['priority'] in ['emergency', 'urgent'] else 'MODÉRÉ'}")
        lines.append("")
        
        # Section 6 : Remise en service
        lines.append("## REMISE EN SERVICE")
        if metadata['status'] == 'closed':
            lines.append("✅ Équipement remis en service avec succès.")
            lines.append("Tests de validation effectués : OK")
        else:
            lines.append("⚠️ Intervention en cours ou nécessite suivi.")
        lines.append("")
        
        # Section 7 : Recommandations
        lines.append("## RECOMMANDATIONS")
        recommendations = self._get_recommendation_templates(metadata['failure_mode'])
        lines.append(random.choice(recommendations))
        
        # Ajouter faux contact si configuré
        if self.config['business_params']['reports']['include_fake_contact']:
            if random.random() < self.config['business_params']['reports']['contact_probability']:
                lines.append("")
                lines.append(f"Contact technicien: {self.fake.phone_number()}")
        
        return "\n".join(lines)
    
    def _get_symptom_templates(self, failure_mode: str) -> List[str]:
        """Retourne des templates de symptômes selon le mode de panne."""
        templates = {
            'bearing_wear': [
                "Bruit anormal détecté au niveau du roulement principal. Vibration excessive mesurée (>3mm/s).",
                "Échauffement anormal du palier. Température mesurée à 85°C (seuil : 60°C).",
                "Jeu mécanique important constaté lors de l'inspection visuelle."
            ],
            'belt_breakage': [
                "Rupture complète de la courroie de transmission. Arrêt brutal de la machine.",
                "Courroie détendue, glissement constaté. Perte de puissance progressive.",
                "Usure prématurée de la courroie, craquelures visibles."
            ],
            'motor_overload': [
                "Déclenchement du relais thermique. Surcharge moteur détectée (12.5A pour 10A nominal).",
                "Moteur en surchauffe, odeur de brûlé signalée par l'opérateur.",
                "Baisse de vitesse progressive, couple insuffisant."
            ],
            'pneumatic_leak': [
                "Fuite d'air détectée au niveau du raccord principal. Perte de pression (4 bar -> 2 bar).",
                "Sifflement caractéristique d'une fuite pneumatique. Vérin ne monte plus en pression.",
                "Joint défectueux identifié, fuite visible au niveau de l'électrovanne."
            ],
            'hydraulic_failure': [
                "Fuite d'huile hydraulique détectée sous la pompe. Niveau réservoir en baisse.",
                "Pression hydraulique insuffisante (80 bar au lieu de 150 bar). Vérin ne se déploie plus.",
                "Surchauffe du fluide hydraulique. Température à 75°C (seuil : 55°C)."
            ],
            'electrical_short': [
                "Court-circuit détecté, disjoncteur déclenché. Armoire électrique en défaut.",
                "Câblage endommagé au niveau du connecteur M12. Traces de brûlure visibles.",
                "Défaut à la terre signalé par le variateur de fréquence."
            ],
            'sensor_drift': [
                "Capteur de position déréglé. Valeurs incohérentes (offset de +5mm).",
                "Dérive du signal capteur. Mesure instable, variations aléatoires.",
                "Capteur photoélectrique encrassé. Détection aléatoire des pièces."
            ],
            'lubrication_issue': [
                "Manque de graissage constaté. Point de lubrification à sec.",
                "Huile contaminée (présence de particules métalliques). Remplacement nécessaire.",
                "Système de lubrification automatique défaillant. Pompe doseuse en panne."
            ]
        }
        
        return templates.get(failure_mode, ["Symptômes non spécifiés. Investigation en cours."])
    
    def _get_diagnostic_templates(self, failure_mode: str) -> List[str]:
        """Retourne des templates de diagnostic."""
        templates = {
            'bearing_wear': [
                "Usure avancée du roulement confirmée. Cage endommagée, billes piquées.",
                "Fin de vie du roulement atteinte (durée de vie théorique : 20 000h, actuel : 22 000h)."
            ],
            'belt_breakage': [
                "Rupture due à une usure normale après 18 mois de service.",
                "Défaut de tension initial ayant accéléré l'usure."
            ],
            'motor_overload': [
                "Surcharge mécanique liée à un blocage partiel de la transmission.",
                "Condensateur de démarrage défectueux, entraînant une surintensité."
            ],
            'pneumatic_leak': [
                "Joint torique HS (usure normale). Référence : NBR 70 Shore.",
                "Raccord desserré suite aux vibrations. Couple de serrage insuffisant."
            ],
            'hydraulic_failure': [
                "Joint de pompe défaillant. Fuite interne constatée.",
                "Filtre hydraulique colmaté, entraînant une surchauffe."
            ],
            'electrical_short': [
                "Isolation du câble endommagée par frottement mécanique.",
                "Condensateur en court-circuit suite à une surtension."
            ],
            'sensor_drift': [
                "Dérive thermique du capteur. Calibration nécessaire.",
                "Encrassement de la lentille du capteur optique."
            ],
            'lubrication_issue': [
                "Fréquence de regraissage inadaptée. Procédure à réviser.",
                "Qualité de l'huile dégradée (oxydation). Vidange nécessaire."
            ]
        }
        
        return templates.get(failure_mode, ["Cause racine en cours d'identification."])
    
    def _get_action_templates(self, failure_mode: str) -> List[str]:
        """Retourne des templates d'actions."""
        templates = {
            'bearing_wear': [
                "Remplacement du roulement par référence équivalente. Montage à chaud effectué.",
                "Démontage palier, nettoyage, montage nouveau roulement avec graisse haute performance."
            ],
            'belt_breakage': [
                "Remplacement courroie + ajustement tension selon préconisation constructeur.",
                "Installation nouvelle courroie renforcée. Alignement poulies vérifié."
            ],
            'motor_overload': [
                "Remplacement condensateur. Test de fonctionnement OK.",
                "Déblocage transmission + remplacement relais thermique (sensibilité ajustée)."
            ],
            'pneumatic_leak': [
                "Changement joint + resserrage raccord. Test étanchéité OK (0 bar/min).",
                "Remplacement électrovanne complète. Purge circuit effectuée."
            ],
            'hydraulic_failure': [
                "Remplacement joint pompe + vidange complète du circuit.",
                "Changement filtre hydraulique + appoint huile ISO 46."
            ],
            'electrical_short': [
                "Remplacement câble défectueux + vérification isolation (500V, >1MΩ).",
                "Changement condensateur + test diélectrique de l'armoire."
            ],
            'sensor_drift': [
                "Recalibration capteur selon procédure constructeur. Offset corrigé.",
                "Nettoyage lentille + remplacement si usure excessive."
            ],
            'lubrication_issue': [
                "Regraissage manuel + ajustement fréquence automate (toutes les 500h).",
                "Vidange complète + remplissage huile neuve. Filtre changé."
            ]
        }
        
        return templates.get(failure_mode, ["Actions correctives standard appliquées."])
    
    def _get_recommendation_templates(self, failure_mode: str) -> List[str]:
        """Retourne des templates de recommandations."""
        templates = {
            'bearing_wear': [
                "🔧 Mettre en place une surveillance vibratoire (analyse FFT mensuelle).",
                "📅 Planifier remplacement préventif tous les 18 mois."
            ],
            'belt_breakage': [
                "📏 Contrôler tension courroie hebdomadairement (procédure OP-MAINT-042).",
                "🔄 Prévoir stock de courroies de rechange (lead time : 7 jours)."
            ],
            'motor_overload': [
                "⚡ Installer protection thermique dédiée (PT100 sur bobinage).",
                "🔍 Analyser charge réelle vs nominale (étude de puissance à planifier)."
            ],
            'pneumatic_leak': [
                "💨 Test étanchéité trimestriel recommandé (détecteur ultrason).",
                "🛠️ Stock de joints en quantité suffisante (NBR 70 Shore)."
            ],
            'hydraulic_failure': [
                "🧪 Analyse d'huile tous les 6 mois (viscosité, contamination).",
                "🔧 Révision complète pompe à prévoir dans 12 mois."
            ],
            'electrical_short': [
                "🔌 Protéger câblage exposé (gaine annelée ou chemin de câbles).",
                "⚡ Thermographie IR de l'armoire à planifier (détection points chauds)."
            ],
            'sensor_drift': [
                "🎯 Calibration préventive tous les 3 mois.",
                "🧹 Nettoyage optique hebdomadaire (inclure dans ronde de production)."
            ],
            'lubrication_issue': [
                "📋 Réviser plan de graissage (fréquences à adapter selon usage réel).",
                "🔄 Prévoir remplacement pompe doseuse (fin de vie dans 6 mois)."
            ]
        }
        
        return templates.get(failure_mode, ["Aucune action préventive spécifique à ce stade."])
    
    def generate_maintenance_reports(self, report_metadata: List[Dict]) -> None:
        """Génère les fichiers de rapports d'intervention (.txt)."""
        print("\n📄 Génération des rapports d'intervention...")
        
        for i, metadata in enumerate(report_metadata):
            report_text = self.generate_maintenance_report_text(metadata)
            
            # Nom du fichier
            filename = f"{metadata['wo_id']}.txt"
            filepath = self.reports_path / filename
            
            # Écrire le fichier
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_text)
            
            if (i + 1) % 500 == 0:
                print(f"  ✓ {i + 1}/{len(report_metadata)} rapports générés")
        
        print(f"  ✓ {len(report_metadata)} rapports générés")
    
    # ============ SAUVEGARDE ============
    
    def save_csv(self, df: pd.DataFrame, filename: str, path: Path) -> None:
        """Sauvegarde un DataFrame en CSV."""
        filepath = path / filename
        df.to_csv(filepath, index=False, encoding=self.config['output']['encoding'],
                 sep=self.config['output']['csv_separator'])
        print(f"  → {filename} sauvegardé ({len(df)} lignes)")
    
    def generate_all(self) -> None:
        """Génère toutes les données."""
        print("\n" + "="*70)
        print("🚀 GÉNÉRATION DES DONNÉES SYNTHÉTIQUES - PRODUCTION AUTOMOBILE")
        print("="*70)
        
        # ===== MASTER DATA =====
        plants_df = self.generate_plants()
        self.save_csv(plants_df, 'dim_plants.csv', self.production_path)
        
        lines_df = self.generate_lines(plants_df)
        self.save_csv(lines_df, 'dim_lines.csv', self.production_path)
        
        stations_df = self.generate_stations(lines_df)
        self.save_csv(stations_df, 'dim_stations.csv', self.production_path)
        
        assets_df = self.generate_assets(stations_df)
        self.save_csv(assets_df, 'dim_assets.csv', self.production_path)
        
        shifts_df = self.generate_shifts()
        self.save_csv(shifts_df, 'dim_shifts.csv', self.production_path)
        
        products_df = self.generate_products()
        self.save_csv(products_df, 'dim_products.csv', self.production_path)
        
        # ===== PRODUCTION DATA =====
        orders_df = self.generate_production_orders(plants_df, lines_df, products_df)
        self.save_csv(orders_df, 'fact_production_orders.csv', self.production_path)
        
        batches_df = self.generate_production_batches(orders_df)
        self.save_csv(batches_df, 'fact_production_batches.csv', self.production_path)
        
        station_events_df = self.generate_station_events(batches_df, stations_df)
        self.save_csv(station_events_df, 'fact_station_events.csv', self.production_path)
        
        quality_checks_df = self.generate_quality_checks(batches_df)
        self.save_csv(quality_checks_df, 'fact_quality_checks.csv', self.production_path)
        
        downtime_events_df = self.generate_downtime_events(assets_df, batches_df)
        self.save_csv(downtime_events_df, 'fact_downtime_events.csv', self.production_path)
        
        # ===== MAINTENANCE DATA =====
        technicians_df = self.generate_technicians()
        self.save_csv(technicians_df, 'dim_technicians.csv', self.maintenance_path)
        
        spare_parts_df = self.generate_spare_parts()
        self.save_csv(spare_parts_df, 'dim_spare_parts.csv', self.maintenance_path)
        
        work_orders_df, report_metadata = self.generate_work_orders(assets_df, plants_df)
        self.save_csv(work_orders_df, 'fact_work_orders.csv', self.maintenance_path)
        
        maintenance_actions_df = self.generate_maintenance_actions(work_orders_df, spare_parts_df)
        self.save_csv(maintenance_actions_df, 'fact_maintenance_actions.csv', self.maintenance_path)
        
        # ===== RAPPORTS D'INTERVENTION =====
        self.generate_maintenance_reports(report_metadata)
        
        print("\n" + "="*70)
        print("✅ GÉNÉRATION TERMINÉE")
        print("="*70)
        print(f"\n📁 Fichiers générés dans :")
        print(f"  - {self.production_path}")
        print(f"  - {self.maintenance_path}")
        print(f"  - {self.reports_path}")
        print(f"\n📊 Statistiques :")
        print(f"  Production :")
        print(f"    - Usines: {len(plants_df)}")
        print(f"    - Lignes: {len(lines_df)}")
        print(f"    - Stations: {len(stations_df)}")
        print(f"    - Assets: {len(assets_df)}")
        print(f"    - Ordres de production: {len(orders_df)}")
        print(f"    - Lots: {len(batches_df)}")
        print(f"    - Événements station: {len(station_events_df)}")
        print(f"    - Contrôles qualité: {len(quality_checks_df)}")
        print(f"    - Arrêts: {len(downtime_events_df)}")
        print(f"  Maintenance :")
        print(f"    - Techniciens: {len(technicians_df)}")
        print(f"    - Pièces détachées: {len(spare_parts_df)}")
        print(f"    - Work orders: {len(work_orders_df)}")
        print(f"    - Actions de maintenance: {len(maintenance_actions_df)}")
        print(f"    - Rapports d'intervention: {len(report_metadata)}")
        print()


def main():
    """Point d'entrée principal."""
    try:
        generator = AutoProductionDataGenerator(CONFIG_FILE)
        generator.generate_all()
        return 0
    except Exception as e:
        print(f"\n❌ ERREUR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
