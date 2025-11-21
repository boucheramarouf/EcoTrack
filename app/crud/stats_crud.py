from sqlalchemy.orm import Session
from sqlalchemy import func, extract, Date, cast
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import math

from app.models.models import Indicator, Zone
from app.schemas.stats import TimeSeriesData, TrendAnalysis

class StatsCRUD:
    def __init__(self, db: Session):
        self.db = db

    def get_air_quality_averages(
        self, 
        from_date: datetime, 
        to_date: datetime,
        zone_id: Optional[int] = None,
        parameter: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Calcule les moyennes de qualité de l'air par jour"""
        query = self.db.query(
            func.date(Indicator.timestamp).label('date'),
            func.avg(Indicator.value).label('average_value'),
            Indicator.parameter,
            Indicator.unit
        ).filter(
            Indicator.category == 'air_quality',
            Indicator.timestamp >= from_date,
            Indicator.timestamp <= to_date
        )
        
        if zone_id:
            query = query.filter(Indicator.zone_id == zone_id)
        
        if parameter:
            query = query.filter(Indicator.parameter == parameter)
        
        results = query.group_by(
            func.date(Indicator.timestamp),
            Indicator.parameter,
            Indicator.unit
        ).order_by('date').all()
        
        return [
            {
                "date": result.date.isoformat(),
                "average_value": round(result.average_value, 2),
                "parameter": result.parameter,
                "unit": result.unit
            }
            for result in results
        ]

    def get_co2_trend(
        self,
        zone_id: Optional[int] = None,
        period: str = 'monthly'
    ) -> TimeSeriesData:
        """Analyse les tendances CO2 par période"""
     
        end_date = datetime.now()
        if period == 'monthly':
            start_date = end_date - timedelta(days=365)
            date_format = '%Y-%m'
            group_by = (extract('year', Indicator.timestamp), extract('month', Indicator.timestamp))
        elif period == 'weekly':
            start_date = end_date - timedelta(days=84)  
            date_format = 'Week %W %Y'
            group_by = (extract('year', Indicator.timestamp), extract('week', Indicator.timestamp))
        else:  
            start_date = end_date - timedelta(days=30)
            date_format = '%Y-%m-%d'
            group_by = (func.date(Indicator.timestamp),)
        
        query = self.db.query(
            *group_by,
            func.avg(Indicator.value).label('avg_value'),
            Indicator.unit
        ).filter(
            Indicator.category == 'co2_emissions',
            Indicator.timestamp >= start_date,
            Indicator.timestamp <= end_date
        )
        
        if zone_id:
            query = query.filter(Indicator.zone_id == zone_id)
        
        results = query.group_by(*group_by, Indicator.unit).order_by(*group_by).all()
        
        
        labels = []
        series = []
        unit = results[0].unit if results else 'MtCO2/day'
        
        for result in results:
            if period == 'monthly':
                labels.append(f"{int(result[0])}-{int(result[1]):02d}")
            elif period == 'weekly':
                labels.append(f"Week {int(result[1])} {int(result[0])}")
            else:  
                labels.append(result[0].strftime('%Y-%m-%d'))
            
            series.append(round(result.avg_value, 2))
        
        return TimeSeriesData(labels=labels, series=series, unit=unit)

    def get_trend_analysis(
        self,
        category: str,
        parameter: Optional[str] = None,
        zone_id: Optional[int] = None
    ) -> TrendAnalysis:
        """Analyse la tendance (comparaison période actuelle vs précédente)"""
      
        end_date = datetime.now()
        current_start = end_date - timedelta(days=30)
        
      
        previous_start = current_start - timedelta(days=30)
        previous_end = current_start
        
      
        current_query = self.db.query(func.avg(Indicator.value)).filter(
            Indicator.category == category,
            Indicator.timestamp >= current_start,
            Indicator.timestamp <= end_date
        )
        
        if zone_id:
            current_query = current_query.filter(Indicator.zone_id == zone_id)
        if parameter:
            current_query = current_query.filter(Indicator.parameter == parameter)
        
        current_avg = current_query.scalar() or 0
        
       
        previous_query = self.db.query(func.avg(Indicator.value)).filter(
            Indicator.category == category,
            Indicator.timestamp >= previous_start,
            Indicator.timestamp <= previous_end
        )
        
        if zone_id:
            previous_query = previous_query.filter(Indicator.zone_id == zone_id)
        if parameter:
            previous_query = previous_query.filter(Indicator.parameter == parameter)
        
        previous_avg = previous_query.scalar() or 0
        
       
        if previous_avg > 0:
            change_percentage = ((current_avg - previous_avg) / previous_avg) * 100
        else:
            change_percentage = 0
        
    
        if abs(change_percentage) < 5:
            trend = "stable"
        elif change_percentage > 0:
            trend = "up"
        else:
            trend = "down"
        
        unit_query = self.db.query(Indicator.unit).filter(
            Indicator.category == category
        ).first()
        unit = unit_query.unit if unit_query else 'unit'
        
        return TrendAnalysis(
            current_value=round(current_avg, 2),
            previous_value=round(previous_avg, 2),
            change_percentage=round(change_percentage, 1),
            trend=trend,
            unit=unit
        )

    def get_zone_name(self, zone_id: int) -> str:
        """Récupère le nom d'une zone"""
        zone = self.db.query(Zone).filter(Zone.id == zone_id).first()
        return zone.name if zone else "Unknown Zone"