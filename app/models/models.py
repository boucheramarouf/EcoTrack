from sqlalchemy import Boolean, Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    role = Column(String(50), default="user")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    indicators = relationship("Indicator", back_populates="created_by_user")

class Zone(Base):
    __tablename__ = "zones"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    postal_code = Column(String(20))
    country = Column(String(100), default="France")
    latitude = Column(Float)
    longitude = Column(Float)
    geometry = Column(JSON)  
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    indicators = relationship("Indicator", back_populates="zone")

class Source(Base):
    __tablename__ = "sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    url = Column(String(500))
    api_endpoint = Column(String(500))
    data_format = Column(String(50))
    update_frequency = Column(String(50))
    limitations = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    indicators = relationship("Indicator", back_populates="source")

class Indicator(Base):
    __tablename__ = "indicators"
    
    id = Column(Integer, primary_key=True, index=True)
    
    category = Column(String(100), nullable=False)  # "co2_emissions", "air_quality", "energy"
    sector = Column(String(100), nullable=False)    # "Power", "Industry", "Transport", etc.
    parameter = Column(String(100))                 # "pm25", "co2", etc. (optionnel)
    
    value = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    
   
    country = Column(String(100), nullable=False)   # 🇫🇷 Stocke directement le pays
    region = Column(String(100))                    # Optionnel: région/état
    
    additional_data = Column(JSON)
    
    
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    
    zone = relationship("Zone", back_populates="indicators")
    source = relationship("Source", back_populates="indicators")
    created_by_user = relationship("User", back_populates="indicators")