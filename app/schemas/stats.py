from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Dict, Any

class TimeSeriesData(BaseModel):
    labels: List[str]  
    series: List[float]  
    unit: str

class TrendAnalysis(BaseModel):
    current_value: float
    previous_value: float
    change_percentage: float
    trend: str 
    unit: str

class AveragesResponse(BaseModel):
    zone: str
    category: str
    parameter: Optional[str]
    from_date: datetime
    to_date: datetime
    averages: List[Dict[str, Any]]
    overall_avg: float
    unit: str

class TrendResponse(BaseModel):
    zone: str
    category: str
    parameter: Optional[str]
    period: str
    trend_data: TimeSeriesData
    analysis: TrendAnalysis

class StatsSummary(BaseModel):
    total_measurements: int
    avg_value: float
    min_value: float
    max_value: float
    last_update: datetime