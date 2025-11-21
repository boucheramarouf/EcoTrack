import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import Optional

from app.models.models import Indicator, Zone, Source
from app.core.database import SessionLocal
from app.schemas.indicator import IndicatorCreate

class CSVImporter:
    def __init__(self):
        self.db = SessionLocal()
    
    def __del__(self):
        self.db.close()
    
    def is_database_empty(self) -> bool:
        """Vérifie si la base de données contient déjà des indicateurs"""
        count = self.db.query(func.count(Indicator.id)).scalar()
        return count == 0
    
    def import_dataset_csv(self, file_path: str, source_name: str = "Carbon Monitor") -> int:
        """Importe le fichier dataset.csv (émissions CO2) - Version silencieuse"""
        print(f"📥 Importation de {file_path}...")
        
        source = self._get_or_create_source(
            source_name, 
            "Carbon Monitor - Daily CO2 emissions dataset"
        )
        
        df = pd.read_csv(file_path)
        indicators_created = 0
        errors = 0
        
        for index, row in df.iterrows():
            try:
                timestamp = datetime.fromtimestamp(int(row['timestamp']))
                
                zone = self._get_or_create_zone(row['country'])
                
                # Préparer les données pour la validation
                indicator_data = {
                    "category": "co2_emissions",
                    "sector": row['sector'],
                    "parameter": "co2",
                    "value": float(row['value']),
                    "unit": "MtCO2/day",
                    "timestamp": timestamp,
                    "country": row['country'],
                    "zone_id": zone.id,
                    "source_id": source.id,
                    "additional_data": {
                        "original_timestamp": row['timestamp'],
                        "data_source": "carbon_monitor"
                    }
                }
                
                # Validation avec Pydantic
                validated_data = IndicatorCreate(**indicator_data)
                
                # Créer l'indicateur
                indicator = Indicator(**validated_data.dict())
                self.db.add(indicator)
                indicators_created += 1
                
                # 🔇 SILENCIEUX : Commit seulement tous les 1000 enregistrements
                if indicators_created % 1000 == 0:
                    self.db.commit()
                    
            except Exception as e:
                errors += 1
                continue
        
        # Commit final
        self.db.commit()
        print(f"✅ Import CO2 terminé ! {indicators_created} indicateurs créés, {errors} erreurs.")
        return indicators_created
    
    def import_air_quality_csv(self, file_path: str, source_name: str = "Global Air Quality") -> int:
        """Importe le fichier global_air_quality_data_10000.csv - NOUVELLE STRUCTURE"""
        print(f"📥 Importation de {file_path}...")
        
        source = self._get_or_create_source(
            source_name,
            "Global Air Quality Monitoring Data - Multi-parameter"
        )
        
        df = pd.read_csv(file_path)
        indicators_created = 0
        errors = 0
        
        for index, row in df.iterrows():
            try:
                # 🔄 NOUVELLE STRUCTURE : Convertir la date en timestamp
                date_obj = datetime.strptime(row['Date'], '%Y-%m-%d')
                timestamp = date_obj
                
                zone = self._get_or_create_zone(row['Country'])
                
                # 🔥 IMPORT MULTIPLE : Créer un indicateur pour chaque paramètre de qualité d'air
                parameters = {
                    'pm25': {'value': row['PM2.5'], 'unit': 'µg/m³'},
                    'pm10': {'value': row['PM10'], 'unit': 'µg/m³'},
                    'no2': {'value': row['NO2'], 'unit': 'µg/m³'},
                    'so2': {'value': row['SO2'], 'unit': 'µg/m³'},
                    'co': {'value': row['CO'], 'unit': 'µg/m³'},
                    'o3': {'value': row['O3'], 'unit': 'µg/m³'}
                }
                
                for param_name, param_data in parameters.items():
                    # Vérifier que la valeur n'est pas NaN
                    if pd.notna(param_data['value']):
                        # Préparer les données pour la validation
                        indicator_data = {
                            "category": "air_quality",
                            "sector": "Environmental",
                            "parameter": param_name,
                            "value": float(param_data['value']),
                            "unit": param_data['unit'],
                            "timestamp": timestamp,
                            "country": row['Country'],
                            "region": row['City'],  # Utiliser la ville comme région
                            "zone_id": zone.id,
                            "source_id": source.id,
                            "additional_data": {
                                "city": row['City'],
                                "temperature": row.get('Temperature'),
                                "humidity": row.get('Humidity'),
                                "wind_speed": row.get('Wind Speed'),
                                "original_date": row['Date']
                            }
                        }
                        
                        # Validation avec Pydantic
                        validated_data = IndicatorCreate(**indicator_data)
                        
                        # Créer l'indicateur
                        indicator = Indicator(**validated_data.dict())
                        self.db.add(indicator)
                        indicators_created += 1
                
                # 🔇 SILENCIEUX : Commit seulement tous les 100 enregistrements
                if indicators_created % 100 == 0:
                    self.db.commit()
                    
            except Exception as e:
                errors += 1
                # Affiche seulement les premières erreurs pour debug
                if errors <= 3:
                    print(f"❌ Erreur ligne {index + 2}: {str(e)}")
                continue
        
        # Commit final
        self.db.commit()
        print(f"✅ Import qualité air terminé ! {indicators_created} indicateurs créés, {errors} erreurs.")
        return indicators_created
    
    def _get_or_create_source(self, name: str, description: str = "") -> Source:
        """Crée ou récupère une source"""
        source = self.db.query(Source).filter(Source.name == name).first()
        if not source:
            source = Source(
                name=name,
                description=description,
                data_format="csv",
                update_frequency="daily"
            )
            self.db.add(source)
            self.db.commit()
            self.db.refresh(source)
        return source
    
    def _get_or_create_zone(self, country: str) -> Zone:
        """Crée ou récupère une zone (pays)"""
        zone = self.db.query(Zone).filter(Zone.country == country).first()
        if not zone:
            zone = Zone(
                name=country,
                country=country
            )
            self.db.add(zone)
            self.db.commit()
            self.db.refresh(zone)
        return zone

def import_all_data() -> dict:
    """Fonction principale pour importer toutes les données avec vérifications"""
    importer = CSVImporter()
    
    print("🔍 Vérification de l'état de la base de données...")
    
    # Vérifier si la base contient déjà des données
    if not importer.is_database_empty():
        print("⚠️  La base contient déjà des données. Import annulé pour éviter les doublons.")
        return {
            "status": "skipped",
            "message": "Database already contains data",
            "imported": 0
        }
    
    try:
        print("🚀 Début de l'import des données (mode silencieux)...")
        
        count1 = importer.import_dataset_csv("data/dataset.csv")
        count2 = importer.import_air_quality_csv("data/global_air_quality_data_10000.csv")
        
        total = count1 + count2
        
        print(f"\n🎉 Import terminé avec succès !")
        print(f"📊 {count1} indicateurs CO2 importés")
        print(f"🌫️ {count2} indicateurs qualité air importés")
        print(f"📈 Total: {total} indicateurs")
        
        return {
            "status": "success",
            "message": f"Successfully imported {total} indicators",
            "imported": total,
            "co2_indicators": count1,
            "air_quality_indicators": count2
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de l'import: {str(e)}")
        return {
            "status": "error",
            "message": f"Import failed: {str(e)}",
            "imported": 0
        }

def force_import_data() -> dict:
    """Force l'import même si la base contient des données (pour le développement)"""
    importer = CSVImporter()
    
    try:
        print("🚀 Début de l'import forcé des données (mode silencieux)...")
        
        count1 = importer.import_dataset_csv("data/dataset.csv")
        count2 = importer.import_air_quality_csv("data/global_air_quality_data_10000.csv")
        
        total = count1 + count2
        
        print(f"\n🎉 Import forcé terminé avec succès !")
        print(f"📊 {count1} indicateurs CO2 importés")
        print(f"🌫️ {count2} indicateurs qualité air importés")
        print(f"📈 Total: {total} indicateurs")
        
        return {
            "status": "success",
            "message": f"Successfully imported {total} indicators (forced mode)",
            "imported": total,
            "co2_indicators": count1,
            "air_quality_indicators": count2
        }
        
    except Exception as e:
        print(f"❌ Erreur lors de l'import forcé: {str(e)}")
        return {
            "status": "error",
            "message": f"Forced import failed: {str(e)}",
            "imported": 0
        }

if __name__ == "__main__":
    import_all_data()