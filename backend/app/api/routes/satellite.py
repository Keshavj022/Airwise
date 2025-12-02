from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
from app.database import get_db
from app.models.schemas import SatelliteDataResponse, SuccessResponse
from app.models.models import SatelliteObservation
from app.services.gee_service import GEEService
# Removed geoalchemy2 - using SQLite
# Removed geoalchemy2
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/no2")
async def get_no2_data(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10.0, ge=1, le=100),
    days_back: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """
    Get NO2 data from Sentinel-5P satellite
    """
    try:
        gee_service = GEEService()

        if not gee_service.initialized:
            raise HTTPException(
                status_code=503,
                detail="Google Earth Engine service not available"
            )

        no2_data = gee_service.get_sentinel5p_no2(
            latitude,
            longitude,
            radius_km,
            days_back
        )

        if not no2_data:
            raise HTTPException(
                status_code=404,
                detail="No satellite data found for location"
            )

        return {
            "success": True,
            "data": no2_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching NO2 data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/aerosol")
async def get_aerosol_data(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10.0, ge=1, le=100),
    days_back: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """
    Get Aerosol Index from Sentinel-5P satellite
    """
    try:
        gee_service = GEEService()

        if not gee_service.initialized:
            raise HTTPException(
                status_code=503,
                detail="Google Earth Engine service not available"
            )

        aerosol_data = gee_service.get_sentinel5p_aerosol(
            latitude,
            longitude,
            radius_km,
            days_back
        )

        if not aerosol_data:
            raise HTTPException(
                status_code=404,
                detail="No satellite data found for location"
            )

        return {
            "success": True,
            "data": aerosol_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching aerosol data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/aod")
async def get_aod_data(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10.0, ge=1, le=100),
    days_back: int = Query(30, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """
    Get Aerosol Optical Depth from MODIS
    """
    try:
        gee_service = GEEService()

        if not gee_service.initialized:
            raise HTTPException(
                status_code=503,
                detail="Google Earth Engine service not available"
            )

        aod_data = gee_service.get_modis_aod(
            latitude,
            longitude,
            radius_km,
            days_back
        )

        if not aod_data:
            raise HTTPException(
                status_code=404,
                detail="No satellite data found for location"
            )

        return {
            "success": True,
            "data": aod_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching AOD data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/fire-hotspots")
async def detect_fire_hotspots(
    min_lat: float = Query(..., ge=-90, le=90),
    min_lon: float = Query(..., ge=-180, le=180),
    max_lat: float = Query(..., ge=-90, le=90),
    max_lon: float = Query(..., ge=-180, le=180),
    days_back: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """
    Detect fire hotspots in a bounding box using MODIS
    """
    try:
        gee_service = GEEService()

        if not gee_service.initialized:
            raise HTTPException(
                status_code=503,
                detail="Google Earth Engine service not available"
            )

        hotspots = gee_service.detect_fire_hotspots(
            (min_lon, min_lat, max_lon, max_lat),
            days_back
        )

        if hotspots is None:
            raise HTTPException(
                status_code=404,
                detail="No fire data found for region"
            )

        return {
            "success": True,
            "count": len(hotspots),
            "hotspots": hotspots
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting fire hotspots: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/land-cover-change")
async def get_land_cover_change(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(5.0, ge=1, le=50),
    year1: int = Query(2020, ge=2000, le=2023),
    year2: int = Query(2023, ge=2000, le=2024),
    db: Session = Depends(get_db)
):
    """
    Detect land cover changes between two years
    """
    try:
        gee_service = GEEService()

        if not gee_service.initialized:
            raise HTTPException(
                status_code=503,
                detail="Google Earth Engine service not available"
            )

        if year1 >= year2:
            raise HTTPException(
                status_code=400,
                detail="year1 must be less than year2"
            )

        change_data = gee_service.get_land_cover_change(
            latitude,
            longitude,
            radius_km,
            year1,
            year2
        )

        if not change_data:
            raise HTTPException(
                status_code=404,
                detail="No land cover data found for location"
            )

        return {
            "success": True,
            "data": change_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting land cover change: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/observations/list", response_model=List[SatelliteDataResponse])
async def list_satellite_observations(
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    List recent satellite observations from database
    """
    try:
        observations = db.query(SatelliteObservation).order_by(
            SatelliteObservation.timestamp.desc()
        ).limit(limit).all()

        result = []
        for obs in observations:
            result.append(SatelliteDataResponse(
                id=obs.id,
                timestamp=obs.timestamp,
                no2_tropospheric=obs.no2_tropospheric,
                aerosol_optical_depth=obs.aerosol_optical_depth,
                carbon_monoxide=obs.carbon_monoxide,
                satellite=obs.satellite,
                anomaly_detected=obs.anomaly_detected
            ))

        return result

    except Exception as e:
        logger.error(f"Error listing satellite observations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/store-observation")
async def store_satellite_observation(
    latitude: float,
    longitude: float,
    satellite: str,
    no2_tropospheric: Optional[float] = None,
    aerosol_optical_depth: Optional[float] = None,
    carbon_monoxide: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Store a satellite observation in the database
    (For internal use or batch processing)
    """
    try:
        # Create polygon (simplified as point for now)
        point = WKTElement(f'POINT({longitude} {latitude})', srid=4326)

        observation = SatelliteObservation(
            location=point,
            timestamp=datetime.utcnow(),
            no2_tropospheric=no2_tropospheric,
            aerosol_optical_depth=aerosol_optical_depth,
            carbon_monoxide=carbon_monoxide,
            satellite=satellite,
            processing_level="L3",
            anomaly_detected=False
        )

        db.add(observation)
        db.commit()
        db.refresh(observation)

        return SuccessResponse(
            message="Satellite observation stored successfully",
            data={"observation_id": observation.id}
        )

    except Exception as e:
        logger.error(f"Error storing satellite observation: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
