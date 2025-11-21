from pydantic import BaseModel, validator, Field, model_validator
from datetime import datetime
from typing import Optional, Dict, Any

class IndicatorBase(BaseModel):
    category: str = Field(..., description="Category: co2_emissions, air_quality, energy, etc.")
    sector: str = Field(..., description="Sector: Power, Industry, Transport, etc.")
    parameter: Optional[str] = Field(None, description="Parameter: pm25, co2, etc.")
    value: float = Field(..., description="Numeric value")
    unit: str = Field(..., description="Unit: MtCO2/day, µg/m³, etc.")
    timestamp: datetime = Field(..., description="Measurement timestamp")
    country: str = Field(..., description="Country name")
    region: Optional[str] = Field(None, description="Region/state")
    additional_data: Optional[Dict[str, Any]] = Field(default_factory=dict)

class IndicatorCreate(IndicatorBase):
    zone_id: int = Field(..., description="Zone ID")
    source_id: int = Field(..., description="Source ID")
    created_by: Optional[int] = Field(None, description="User ID who created the record")

    @validator('category')
    def validate_category(cls, v):
        valid_categories = ['co2_emissions', 'air_quality', 'energy', 'water', 'waste', 'other']
        if v not in valid_categories:
            raise ValueError(f'Category must be one of: {", ".join(valid_categories)}')
        return v

    @validator('value')
    def validate_value(cls, v):
        if v < 0:
            raise ValueError('Value cannot be negative')
        return v

    @validator('parameter')
    def validate_parameter(cls, v, values):
        """Validation des paramètres selon la catégorie"""
        if v is None:
            return v
            
        category = values.get('category', '')
        
      
        valid_parameters = {
            'co2_emissions': ['co2', 'carbon'],
            'air_quality': ['pm25', 'pm10', 'no2', 'so2', 'co', 'o3', 'temperature', 'humidity', 'wind_speed'],
            'energy': ['electricity', 'gas', 'oil', 'renewable'],
            'water': ['consumption', 'quality', 'ph'],
            'waste': ['plastic', 'paper', 'organic', 'recyclable']
        }
        
        if category in valid_parameters and v not in valid_parameters[category]:
        
            pass
    
        return v

    
    @model_validator(mode='after')
    def validate_unit_with_category(self):
        valid_units = {
            'co2_emissions': ['MtCO2/day', 'tCO2/day', 'kgCO2/day', 'MtCO2/day'],
            'air_quality': ['µg/m³', 'ppm', 'ppb', 'µg/m³'],
            'energy': ['kWh', 'MWh', 'GWh'],
            'water': ['m³', 'L', 'gal'],
            'waste': ['kg', 't', 'tons']
        }
        
        category = getattr(self, 'category', '')
        unit = getattr(self, 'unit', '')
        
        if category in valid_units and unit not in valid_units[category]:
            
            if category == 'air_quality' and unit == 'µg/m³':
                return self
            raise ValueError(f'Unit "{unit}" is not valid for category "{category}". Valid units: {", ".join(valid_units[category])}')
        
        return self

class IndicatorResponse(IndicatorBase):
    id: int
    zone_id: int
    source_id: int
    created_by: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True