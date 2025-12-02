from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# Enums
class IncidentTypeEnum(str, Enum):
    GARBAGE_BURNING = "garbage_burning"
    ROAD_DUST = "road_dust"
    VEHICLE_EMISSIONS = "vehicle_emissions"
    INDUSTRIAL_SMOKE = "industrial_smoke"
    FIRECRACKER_SMOKE = "firecracker_smoke"
    CONSTRUCTION_DUST = "construction_dust"
    OTHER = "other"


class SeverityLevelEnum(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class PollutionSourceEnum(str, Enum):
    TRAFFIC = "traffic"
    INDUSTRIAL = "industrial"
    DUST = "dust"
    BIOMASS_BURNING = "biomass_burning"
    CONSTRUCTION = "construction"
    OTHER = "other"


# Location Schema
class LocationSchema(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


# Pollution Data Schemas
class PollutionDataResponse(BaseModel):
    id: int
    latitude: float
    longitude: float
    timestamp: datetime
    aqi: Optional[float]
    pm25: Optional[float]
    pm10: Optional[float]
    no2: Optional[float]
    so2: Optional[float]
    co: Optional[float]
    o3: Optional[float]
    source: str
    city: Optional[str]
    state: Optional[str]

    class Config:
        from_attributes = True


# Incident Report Schemas
class IncidentReportCreate(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    incident_type: IncidentTypeEnum
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None


class IncidentReportResponse(BaseModel):
    id: int
    latitude: float
    longitude: float
    incident_type: str
    severity: str
    description: Optional[str]
    image_url: Optional[str]
    ai_predicted_type: Optional[str]
    ai_confidence: Optional[float]
    reported_at: datetime
    is_verified: bool
    city: Optional[str]
    state: Optional[str]

    class Config:
        from_attributes = True


# Carpool Schemas
class CarpoolPreferences(BaseModel):
    gender_preference: Optional[str] = None
    music_allowed: Optional[bool] = None
    smoking_allowed: Optional[bool] = None
    pets_allowed: Optional[bool] = None
    ac_required: Optional[bool] = None


class CarpoolRequestCreate(BaseModel):
    pickup_latitude: float = Field(..., ge=-90, le=90)
    pickup_longitude: float = Field(..., ge=-180, le=180)
    dropoff_latitude: float = Field(..., ge=-90, le=90)
    dropoff_longitude: float = Field(..., ge=-180, le=180)
    pickup_address: str
    dropoff_address: str
    departure_time: datetime
    available_seats: int = Field(default=1, ge=1, le=8)
    flexible_time_minutes: int = Field(default=20, ge=0, le=120)
    preferences: Optional[CarpoolPreferences] = None
    estimated_cost: Optional[float] = None


class CarpoolRequestResponse(BaseModel):
    id: int
    pickup_latitude: float
    pickup_longitude: float
    dropoff_latitude: float
    dropoff_longitude: float
    pickup_address: str
    dropoff_address: str
    departure_time: datetime
    available_seats: int
    status: str
    created_at: datetime
    preferences: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True


class CarpoolMatchResponse(BaseModel):
    id: int
    request_id: int
    matched_request_id: int
    route_overlap_percentage: float
    time_difference_minutes: int
    overall_match_score: float
    estimated_co2_saved_kg: Optional[float]
    estimated_fuel_saved_liters: Optional[float]
    created_at: datetime
    matched_request: Optional[CarpoolRequestResponse] = None

    class Config:
        from_attributes = True


# Pollution Analysis Schemas
class PollutionAnalysisResponse(BaseModel):
    id: int
    latitude: float
    longitude: float
    analysis_date: datetime
    primary_source: str
    source_contributions: Dict[str, float]
    pollution_level: str
    explanation: str
    recommendations: List[str]
    confidence_score: float
    city: Optional[str]
    state: Optional[str]

    class Config:
        from_attributes = True


# Dashboard Schemas
class PollutionHotspot(BaseModel):
    latitude: float
    longitude: float
    incident_count: int
    severity_distribution: Dict[str, int]
    dominant_type: str


class DashboardStats(BaseModel):
    total_incidents: int
    total_carpool_matches: int
    total_co2_saved_kg: float
    active_carpool_requests: int
    avg_aqi: Optional[float]
    pollution_trend: str  # improving, worsening, stable


class TimeSeriesData(BaseModel):
    timestamps: List[datetime]
    values: List[float]
    metric: str  # aqi, pm25, no2, etc.


# Satellite Data Schemas
class SatelliteDataResponse(BaseModel):
    id: int
    timestamp: datetime
    no2_tropospheric: Optional[float]
    aerosol_optical_depth: Optional[float]
    carbon_monoxide: Optional[float]
    satellite: str
    anomaly_detected: bool

    class Config:
        from_attributes = True


# API Response Schemas
class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None


# Query Schemas
class PollutionQueryParams(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    radius_km: Optional[float] = 10.0
    city: Optional[str] = None
    state: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    limit: int = Field(default=100, le=1000)


class IncidentQueryParams(BaseModel):
    city: Optional[str] = None
    state: Optional[str] = None
    incident_type: Optional[IncidentTypeEnum] = None
    severity: Optional[SeverityLevelEnum] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_verified: Optional[bool] = None
    limit: int = Field(default=100, le=1000)
