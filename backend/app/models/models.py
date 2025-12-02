from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

# For SQLite, we store lat/lon as separate Float columns instead of PostGIS geometry


class IncidentType(str, enum.Enum):
    GARBAGE_BURNING = "garbage_burning"
    ROAD_DUST = "road_dust"
    VEHICLE_EMISSIONS = "vehicle_emissions"
    INDUSTRIAL_SMOKE = "industrial_smoke"
    FIRECRACKER_SMOKE = "firecracker_smoke"
    CONSTRUCTION_DUST = "construction_dust"
    OTHER = "other"


class SeverityLevel(str, enum.Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class PollutionSource(str, enum.Enum):
    TRAFFIC = "traffic"
    INDUSTRIAL = "industrial"
    DUST = "dust"
    BIOMASS_BURNING = "biomass_burning"
    CONSTRUCTION = "construction"
    OTHER = "other"


class CarpoolStatus(str, enum.Enum):
    ACTIVE = "active"
    MATCHED = "matched"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# User Profile
class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    carpool_requests = relationship("CarpoolRequest", back_populates="user")
    pollution_incidents = relationship("PollutionIncident", back_populates="reporter")


# Pollution Time Series Data
class PollutionTimeSeries(Base):
    __tablename__ = "pollution_timeseries"

    id = Column(Integer, primary_key=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Pollutant values
    aqi = Column(Float, nullable=True)
    pm25 = Column(Float, nullable=True)
    pm10 = Column(Float, nullable=True)
    no2 = Column(Float, nullable=True)
    so2 = Column(Float, nullable=True)
    co = Column(Float, nullable=True)
    o3 = Column(Float, nullable=True)

    # Metadata
    source = Column(String)  # sensor, satellite, api
    data_provider = Column(String)  # openaq, iqair, waqi, gee
    city = Column(String, index=True)
    state = Column(String, index=True)
    country = Column(String, index=True)

    # Additional fields
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    wind_speed = Column(Float, nullable=True)


# Satellite Observations
class SatelliteObservation(Base):
    __tablename__ = "satellite_observations"

    id = Column(Integer, primary_key=True, index=True)
    # Store center point for SQLite
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Satellite data
    no2_tropospheric = Column(Float, nullable=True)
    aerosol_optical_depth = Column(Float, nullable=True)
    carbon_monoxide = Column(Float, nullable=True)
    formaldehyde = Column(Float, nullable=True)

    # Metadata
    satellite = Column(String)  # Sentinel-5P, MODIS, etc.
    processing_level = Column(String)
    cloud_coverage = Column(Float, nullable=True)

    # Analysis results
    anomaly_detected = Column(Boolean, default=False)
    anomaly_score = Column(Float, nullable=True)


# Pollution Incidents (Citizen Reports)
class PollutionIncident(Base):
    __tablename__ = "pollution_incidents"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)

    # Location
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String, nullable=True)
    city = Column(String, index=True)
    state = Column(String, index=True)

    # Incident details
    incident_type = Column(SQLEnum(IncidentType), nullable=False)
    severity = Column(SQLEnum(SeverityLevel), default=SeverityLevel.MODERATE)
    description = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)

    # AI Classification
    ai_predicted_type = Column(SQLEnum(IncidentType), nullable=True)
    ai_confidence = Column(Float, nullable=True)

    # Timestamps
    reported_at = Column(DateTime, default=datetime.utcnow, index=True)
    verified_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)

    # Status
    is_verified = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)

    # Relationships
    reporter = relationship("UserProfile", back_populates="pollution_incidents")


# Traffic Data
class TrafficData(Base):
    __tablename__ = "traffic_data"

    id = Column(Integer, primary_key=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Traffic metrics
    congestion_level = Column(Float)  # 0-1 scale
    vehicle_count = Column(Integer, nullable=True)
    average_speed = Column(Float, nullable=True)

    # Metadata
    road_name = Column(String, nullable=True)
    city = Column(String, index=True)


# Carpool Requests
class CarpoolRequest(Base):
    __tablename__ = "carpool_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)

    # Route - stored as separate points
    pickup_latitude = Column(Float, nullable=False)
    pickup_longitude = Column(Float, nullable=False)
    dropoff_latitude = Column(Float, nullable=False)
    dropoff_longitude = Column(Float, nullable=False)
    pickup_address = Column(String)
    dropoff_address = Column(String)

    # Time
    departure_time = Column(DateTime, nullable=False)
    flexible_time_minutes = Column(Integer, default=20)

    # Capacity
    available_seats = Column(Integer, default=1)

    # Preferences
    preferences = Column(JSON, nullable=True)  # {gender, music, smoking, etc.}

    # Cost
    estimated_cost = Column(Float, nullable=True)
    cost_per_person = Column(Float, nullable=True)

    # Status
    status = Column(SQLEnum(CarpoolStatus), default=CarpoolStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("UserProfile", back_populates="carpool_requests")
    matches = relationship("CarpoolMatch", back_populates="request", foreign_keys="CarpoolMatch.request_id")


# Carpool Matches
class CarpoolMatch(Base):
    __tablename__ = "carpool_matches"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("carpool_requests.id"), nullable=False)
    matched_request_id = Column(Integer, ForeignKey("carpool_requests.id"), nullable=False)

    # Match scoring
    route_overlap_percentage = Column(Float)
    time_difference_minutes = Column(Integer)
    preference_match_score = Column(Float, default=0.0)
    overall_match_score = Column(Float)

    # Environmental impact
    estimated_co2_saved_kg = Column(Float, nullable=True)
    estimated_fuel_saved_liters = Column(Float, nullable=True)
    distance_shared_km = Column(Float, nullable=True)

    # Status
    is_accepted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    accepted_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    request = relationship("CarpoolRequest", foreign_keys=[request_id], back_populates="matches")


# CO2 Savings Tracking
class CO2Savings(Base):
    __tablename__ = "co2_savings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)
    carpool_match_id = Column(Integer, ForeignKey("carpool_matches.id"), nullable=True)

    # Savings metrics
    co2_saved_kg = Column(Float, nullable=False)
    fuel_saved_liters = Column(Float, nullable=True)
    distance_km = Column(Float)

    # Timestamps
    date = Column(DateTime, default=datetime.utcnow, index=True)

    # Aggregation level
    aggregation_type = Column(String)  # individual, community, city, state


# Pollution Analysis Results
class PollutionAnalysis(Base):
    __tablename__ = "pollution_analysis"

    id = Column(Integer, primary_key=True, index=True)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    analysis_date = Column(DateTime, default=datetime.utcnow, index=True)

    # Source attribution
    primary_source = Column(SQLEnum(PollutionSource))
    source_contributions = Column(JSON)  # {traffic: 0.4, industrial: 0.3, ...}

    # Analysis results
    pollution_level = Column(String)  # good, moderate, unhealthy, etc.
    explanation = Column(Text)  # Human-readable explanation
    recommendations = Column(JSON)  # List of recommendations

    # Metadata
    confidence_score = Column(Float)
    city = Column(String, index=True)
    state = Column(String, index=True)


# Dashboard Logs (for tracking usage)
class DashboardLog(Base):
    __tablename__ = "dashboard_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)
    action = Column(String)  # view_dashboard, download_report, etc.
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    ip_address = Column(String, nullable=True)
