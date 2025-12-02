from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # API Configuration
    API_TITLE: str = "AIRWISE API"
    API_VERSION: str = "1.0.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Database (SQLite - no installation needed!)
    DATABASE_URL: str = "sqlite:///./airwise.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # API Keys
    GOOGLE_EARTH_ENGINE_PROJECT: str = ""
    GOOGLE_APPLICATION_CREDENTIALS: str = ""
    OPENAQ_API_KEY: str = ""
    IQAIR_API_KEY: str = ""
    WAQI_API_KEY: str = ""

    # ML Models
    MODEL_PATH: str = "./ml_models"
    INCIDENT_CLASSIFIER_PATH: str = "./ml_models/incident_classifier"
    POLLUTION_ANALYZER_PATH: str = "./ml_models/pollution_analyzer"

    # File Upload
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB
    UPLOAD_DIR: str = "./uploads"

    # Carpooling Configuration
    ROUTE_OVERLAP_THRESHOLD: float = 0.70
    TIME_WINDOW_MINUTES: int = 20
    MAX_CARPOOL_DISTANCE_KM: int = 50

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Create upload directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.MODEL_PATH, exist_ok=True)
