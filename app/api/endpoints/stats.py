from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional


from app.core.database import get_db
from app.core.security import get_current_active_user
from app.crud.stats_crud import StatsCRUD
from app.schemas.stats import AveragesResponse, TrendResponse, StatsSummary
from app.models.models import Indicator, User, Zone

router = APIRouter(prefix="/stats", tags=["statistics"])

@router.get("/air/averages", response_model=AveragesResponse)
def get_air_quality_averages(
    from_date: datetime = Query(..., description="Start date (YYYY-MM-DD)"),
    to_date: datetime = Query(..., description="End date (YYYY-MM-DD)"),
    zone: Optional[int] = Query(None, description="Zone ID"),
    parameter: Optional[str] = Query(None, description="Parameter: pm25, pm10, no2, etc."),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get air quality averages for a specific period and zone
    """
    if from_date > to_date:
        raise HTTPException(status_code=400, detail="from_date must be before to_date")
    
    if (to_date - from_date).days > 365:
        raise HTTPException(status_code=400, detail="Date range cannot exceed 1 year")
    
    stats_crud = StatsCRUD(db)
    
    
    averages = stats_crud.get_air_quality_averages(from_date, to_date, zone, parameter)
    
    
    overall_avg = 0
    if averages:
        overall_avg = sum(item['average_value'] for item in averages) / len(averages)
    
    
    zone_name = "All Zones"
    if zone:
        zone_name = stats_crud.get_zone_name(zone)
    
    return AveragesResponse(
        zone=zone_name,
        category="air_quality",
        parameter=parameter,
        from_date=from_date,
        to_date=to_date,
        averages=averages,
        overall_avg=round(overall_avg, 2),
        unit=averages[0]['unit'] if averages else 'µg/m³'
    )

@router.get("/co2/trend", response_model=TrendResponse)
def get_co2_trend(
    zone: Optional[int] = Query(None, description="Zone ID"),
    period: str = Query("monthly", description="Period: daily, weekly, monthly"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get CO2 emissions trend analysis
    """
    if period not in ['daily', 'weekly', 'monthly']:
        raise HTTPException(status_code=400, detail="Period must be: daily, weekly, or monthly")
    
    stats_crud = StatsCRUD(db)
   
    trend_data = stats_crud.get_co2_trend(zone, period)
    
   
    analysis = stats_crud.get_trend_analysis("co2_emissions", zone_id=zone)
    
    #
    zone_name = "All Zones"
    if zone:
        zone_name = stats_crud.get_zone_name(zone)
    
    return TrendResponse(
        zone=zone_name,
        category="co2_emissions",
        parameter=None,
        period=period,
        trend_data=trend_data,
        analysis=analysis
    )

@router.get("/summary")
def get_stats_summary(
    category: str = Query(..., description="Category: co2_emissions, air_quality, energy"),
    zone: Optional[int] = Query(None, description="Zone ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get summary statistics for a specific category
    """
    stats_crud = StatsCRUD(db)
    
    
    query = db.query(
        func.count(Indicator.id).label('count'),
        func.avg(Indicator.value).label('avg'),
        func.min(Indicator.value).label('min'),
        func.max(Indicator.value).label('max'),
        func.max(Indicator.timestamp).label('last_update')
    ).filter(Indicator.category == category)
    
    if zone:
        query = query.filter(Indicator.zone_id == zone)
    
    result = query.first()
    
    if not result or result.count == 0:
        raise HTTPException(status_code=404, detail="No data found for the specified criteria")
    
    return StatsSummary(
        total_measurements=result.count,
        avg_value=round(result.avg or 0, 2),
        min_value=round(result.min or 0, 2),
        max_value=round(result.max or 0, 2),
        last_update=result.last_update or datetime.now()
    )

@router.get("/air/parameters")
def get_air_quality_parameters(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get available air quality parameters
    """
    parameters = db.query(Indicator.parameter).filter(
        Indicator.category == 'air_quality'
    ).distinct().all()
    
    return {
        "parameters": [param[0] for param in parameters if param[0] is not None]
    }

@router.get("/zones")
def get_available_zones(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get list of available zones for filtering
    """
    zones = db.query(Zone.id, Zone.name, Zone.country).all()
    
    return {
        "zones": [
            {
                "id": zone.id,
                "name": zone.name,
                "country": zone.country
            }
            for zone in zones
        ]
    } 