"""
Script de Validation des Noms de Colonnes - Production & Maintenance Demo

Vérifie que tous les noms de colonnes correspondent au schéma attendu
et que les données sont cohérentes pour les DAX queries.

Usage:
    cd src
    python validate_schema.py
"""

import pandas as pd
import sys
from pathlib import Path

class SchemaValidator:
    def __init__(self, data_root='../data/raw'):
        self.data_root = Path(data_root)
        self.errors = []
        self.warnings = []
        
    def validate_all(self):
        """Exécute toutes les validations"""
        print("=" * 80)
        print("VALIDATION DES SCHEMAS - Production & Maintenance Demo")
        print("=" * 80)
        print()
        
        # Validation des tables Production
        self.validate_production_tables()
        
        # Validation des tables Maintenance
        self.validate_maintenance_tables()
        
        # Validation des relations
        self.validate_relationships()
        
        # Afficher le résumé
        self.print_summary()
        
        return len(self.errors) == 0
    
    def validate_production_tables(self):
        """Valide les tables Production"""
        print("--- Validation Production Tables ---")
        
        # assets (CRITIQUE pour OEE)
        assets = self.load_csv('production/dim_assets.csv')
        if assets is not None:
            self.check_columns(assets, 'assets', [
                'asset_id', 'asset_name', 'station_id', 'asset_type',
                'manufacturer', 'model', 'criticality', 'installation_date'
            ])
            
            # Vérifier criticality values (CRITIQUE)
            if 'criticality' in assets.columns:
                expected_criticality = {'critical', 'high', 'medium', 'low'}
                actual_criticality = set(assets['criticality'].unique())
                
                if expected_criticality != actual_criticality:
                    self.errors.append(
                        f"assets.criticality attendus: {expected_criticality}, "
                        f"trouvés: {actual_criticality}"
                    )
                else:
                    print(f"  ✅ assets.criticality correct: {actual_criticality}")
        
        # downtime_events (CRITIQUE pour Availability)
        downtime = self.load_csv('production/fact_downtime_events.csv')
        if downtime is not None:
            self.check_columns(downtime, 'downtime_events', [
                'downtime_id', 'asset_id', 'start_time', 'end_time',
                'duration_min', 'reason', 'impact_cost_eur'
            ])
            
            # Vérifier duration_min > 0
            if 'duration_min' in downtime.columns:
                invalid_durations = downtime['duration_min'] <= 0
                if invalid_durations.any():
                    self.errors.append(
                        f"{invalid_durations.sum()} downtime_events avec duration_min <= 0"
                    )
        
        # production_batches
        batches = self.load_csv('production/fact_production_batches.csv')
        if batches is not None:
            self.check_columns(batches, 'production_batches', [
                'batch_id', 'line_id', 'product_id', 'start_actual',
                'produced_qty', 'good_qty', 'scrap_qty', 'rework_qty'
            ])
        
        # quality_checks
        quality = self.load_csv('production/fact_quality_checks.csv')
        if quality is not None:
            self.check_columns(quality, 'quality_checks', [
                'check_id', 'batch_id', 'check_at', 'check_type',
                'result', 'defect_type'
            ])
        
        print()
    
    def validate_maintenance_tables(self):
        """Valide les tables Maintenance"""
        print("--- Validation Maintenance Tables ---")
        
        # work_orders (CRITIQUE pour MTTR)
        wo = self.load_csv('maintenance/fact_work_orders.csv')
        if wo is not None:
            self.check_columns(wo, 'work_orders', [
                'work_order_id', 'asset_id', 'failure_mode', 'priority',
                'scheduled_start', 'actual_start', 'completion_time',
                'technician_id', 'labor_hours', 'parts_cost_eur'
            ])
            
            # Vérifier failure_mode
            if 'failure_mode' in wo.columns:
                failure_modes = wo['failure_mode'].unique()
                print(f"  ℹ️  Failure modes: {len(failure_modes)} types trouvés")
        
        # maintenance_actions
        actions = self.load_csv('maintenance/fact_maintenance_actions.csv')
        if actions is not None:
            self.check_columns(actions, 'maintenance_actions', [
                'action_id', 'work_order_id', 'action_type', 'description',
                'duration_min', 'cost_eur'
            ])
        
        # technicians
        techs = self.load_csv('maintenance/dim_technicians.csv')
        if techs is not None:
            self.check_columns(techs, 'technicians', [
                'technician_id', 'name', 'specialization', 'hourly_rate_eur'
            ])
        
        print()
    
    def validate_relationships(self):
        """Valide les relations entre tables (foreign keys)"""
        print("--- Validation Relations (Foreign Keys) ---")
        
        # Charger les tables principales
        assets = self.load_csv('production/dim_assets.csv')
        downtime = self.load_csv('production/fact_downtime_events.csv')
        wo = self.load_csv('maintenance/fact_work_orders.csv')
        
        if assets is None or downtime is None or wo is None:
            self.errors.append("Impossible de valider les relations: tables manquantes")
            return
        
        # Vérifier downtime_events.asset_id → assets.asset_id
        invalid_assets_dt = ~downtime['asset_id'].isin(assets['asset_id'])
        if invalid_assets_dt.any():
            self.errors.append(
                f"{invalid_assets_dt.sum()} downtime_events avec asset_id invalide"
            )
        else:
            print(f"  ✅ downtime_events.asset_id → assets.asset_id (100% valide)")
        
        # Vérifier work_orders.asset_id → assets.asset_id
        invalid_assets_wo = ~wo['asset_id'].isin(assets['asset_id'])
        if invalid_assets_wo.any():
            self.errors.append(
                f"{invalid_assets_wo.sum()} work_orders avec asset_id invalide"
            )
        else:
            print(f"  ✅ work_orders.asset_id → assets.asset_id (100% valide)")
        
        print()
    
    def check_columns(self, df, table_name, expected_columns):
        """Vérifie que les colonnes attendues sont présentes"""
        missing = set(expected_columns) - set(df.columns)
        extra = set(df.columns) - set(expected_columns)
        
        if missing:
            self.errors.append(f"{table_name}: colonnes manquantes: {missing}")
        
        if extra:
            self.warnings.append(f"{table_name}: colonnes inattendues: {extra}")
        
        if not missing and not extra:
            print(f"  ✅ {table_name}: {len(expected_columns)} colonnes valides")
    
    def load_csv(self, relative_path):
        """Charge un CSV et gère les erreurs"""
        filepath = self.data_root / relative_path
        
        if not filepath.exists():
            self.errors.append(f"Fichier manquant: {filepath}")
            return None
        
        try:
            return pd.read_csv(filepath, encoding='utf-8')
        except Exception as e:
            self.errors.append(f"Erreur lecture {filepath}: {e}")
            return None
    
    def print_summary(self):
        """Affiche le résumé des validations"""
        print("=" * 80)
        print("RÉSUMÉ DE VALIDATION")
        print("=" * 80)
        
        if self.warnings:
            print(f"\n⚠️  {len(self.warnings)} AVERTISSEMENT(S):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if self.errors:
            print(f"\n❌ {len(self.errors)} ERREUR(S):")
            for error in self.errors:
                print(f"  - {error}")
            print("\n🔧 ACTIONS REQUISES:")
            print("  1. Corriger les erreurs listées ci-dessus")
            print("  2. Régénérer les données avec generate_data.py")
            print("  3. Relancer ce script de validation")
            print("\n❌ VALIDATION ÉCHOUÉE")
        else:
            print("\n✅ VALIDATION RÉUSSIE - Tous les schémas sont corrects !")
            print("\n✅ Les DAX queries devraient fonctionner correctement.")
        
        print("=" * 80)


def main():
    """Point d'entrée principal"""
    validator = SchemaValidator()
    success = validator.validate_all()
    
    # Exit code pour CI/CD
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
