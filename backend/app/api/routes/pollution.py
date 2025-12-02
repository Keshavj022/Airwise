from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.schemas import (
    PollutionDataResponse,
    PollutionAnalysisResponse,
    PollutionQueryParams,
    SuccessResponse
)
from app.models.models import PollutionTimeSeries, PollutionAnalysis
from app.services.openaq_service import OpenAQService
from app.services.iqair_service import IQAirService
from app.services.waqi_service import WAQIService
from app.ml.pollution_analyzer import get_pollution_analyzer
from app.utils.geo_utils import is_within_radius, get_bounding_box
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/current", response_model=List[PollutionDataResponse])
async def get_current_pollution(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10.0, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get current pollution data near a location
    Fetches from multiple sources: OpenAQ, IQAir, WAQI
    """
    try:
        results = []

        # Fetch from OpenAQ
        openaq = OpenAQService()
        openaq_data = await openaq.get_latest_measurements(latitude, longitude, radius_km)

        for measurement in openaq_data[:10]:  # Limit results
            parsed = openaq.parse_measurement(measurement)
            if parsed.get('latitude') and parsed.get('longitude'):
                results.append(PollutionDataResponse(
                    id=0,
                    latitude=parsed['latitude'],
                    longitude=parsed['longitude'],
                    timestamp=datetime.fromisoformat(parsed['timestamp'].replace('Z', '+00:00')),
                    aqi=None,
                    pm25=parsed['value'] if parsed['parameter'] == 'pm25' else None,
                    pm10=parsed['value'] if parsed['parameter'] == 'pm10' else None,
                    no2=parsed['value'] if parsed['parameter'] == 'no2' else None,
                    so2=parsed['value'] if parsed['parameter'] == 'so2' else None,
                    co=parsed['value'] if parsed['parameter'] == 'co' else None,
                    o3=parsed['value'] if parsed['parameter'] == 'o3' else None,
                    source=parsed['source'],
                    city=parsed.get('city'),
                    state=None,
                ))

        # Fetch from IQAir
        iqair = IQAirService()
        iqair_data = await iqair.get_nearest_city_data(latitude, longitude)

        if iqair_data:
            parsed = iqair.parse_data(iqair_data)
            if parsed.get('latitude') and parsed.get('longitude'):
                results.append(PollutionDataResponse(
                    id=0,
                    latitude=parsed['latitude'],
                    longitude=parsed['longitude'],
                    timestamp=datetime.fromisoformat(parsed['timestamp'].replace('Z', '+00:00')),
                    aqi=parsed.get('aqi'),
                    pm25=None,
                    pm10=None,
                    no2=None,
                    so2=None,
                    co=None,
                    o3=None,
                    source=parsed['source'],
                    city=parsed.get('city'),
                    state=parsed.get('state'),
                ))

        # Fetch from WAQI
        waqi = WAQIService()
        waqi_data = await waqi.get_geolocation_feed(latitude, longitude)

        if waqi_data:
            parsed = waqi.parse_feed_data(waqi_data)
            if parsed.get('latitude') and parsed.get('longitude'):
                results.append(PollutionDataResponse(
                    id=0,
                    latitude=parsed['latitude'],
                    longitude=parsed['longitude'],
                    timestamp=datetime.fromisoformat(parsed['timestamp'].replace('Z', '+00:00')),
                    aqi=parsed.get('aqi'),
                    pm25=parsed.get('pm25'),
                    pm10=parsed.get('pm10'),
                    no2=parsed.get('no2'),
                    so2=parsed.get('so2'),
                    co=parsed.get('co'),
                    o3=parsed.get('o3'),
                    source=parsed['source'],
                    city=parsed.get('city'),
                    state=None,
                ))

        return results

    except Exception as e:
        logger.error(f"Error fetching current pollution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=SuccessResponse)
async def analyze_pollution(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
    """
    Analyze pollution sources and generate explanation
    """
    try:
        # Get current pollution data
        waqi = WAQIService()
        pollution_data = await waqi.get_geolocation_feed(latitude, longitude)

        if not pollution_data:
            raise HTTPException(status_code=404, detail="No pollution data found for location")

        parsed_data = waqi.parse_feed_data(pollution_data)

        # Get pollution analyzer
        analyzer = get_pollution_analyzer()

        # Analyze sources
        analysis_result = analyzer.analyze_pollution_sources(
            pollution_data=parsed_data,
            traffic_data=None,  # TODO: Integrate traffic data
            satellite_data=None,  # TODO: Integrate satellite data
            weather_data=None
        )

        # Store analysis in database
        analysis = PollutionAnalysis(
            latitude=latitude,
            longitude=longitude,
            analysis_date=datetime.utcnow(),
            primary_source=analysis_result['primary_source'],
            source_contributions=analysis_result['source_contributions'],
            pollution_level=analysis_result['pollution_level'],
            explanation=analysis_result['explanation'],
            recommendations=analysis_result['recommendations'],
            confidence_score=analysis_result['confidence_score'],
            city=parsed_data.get('city'),
            state=None
        )

        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        return SuccessResponse(
            message="Pollution analysis completed",
            data=analysis_result
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing pollution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/{analysis_id}", response_model=PollutionAnalysisResponse)
async def get_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific pollution analysis by ID"""
    analysis = db.query(PollutionAnalysis).filter(
        PollutionAnalysis.id == analysis_id
    ).first()

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return PollutionAnalysisResponse(
        id=analysis.id,
        latitude=analysis.latitude,
        longitude=analysis.longitude,
        analysis_date=analysis.analysis_date,
        primary_source=analysis.primary_source,
        source_contributions=analysis.source_contributions,
        pollution_level=analysis.pollution_level,
        explanation=analysis.explanation,
        recommendations=analysis.recommendations,
        confidence_score=analysis.confidence_score,
        city=analysis.city,
        state=analysis.state
    )


@router.get("/history")
async def get_pollution_history(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10.0, ge=1, le=100),
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """
    Get historical pollution data for a location
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        # Query historical data from database using bounding box
        min_lat, min_lon, max_lat, max_lon = get_bounding_box(latitude, longitude, radius_km)

        records = db.query(PollutionTimeSeries).filter(
            PollutionTimeSeries.latitude >= min_lat,
            PollutionTimeSeries.latitude <= max_lat,
            PollutionTimeSeries.longitude >= min_lon,
            PollutionTimeSeries.longitude <= max_lon,
            PollutionTimeSeries.timestamp >= start_date
        ).order_by(PollutionTimeSeries.timestamp.desc()).limit(1000).all()

        # Filter by exact distance and format response
        history = []
        for record in records:
            if is_within_radius(record.latitude, record.longitude, latitude, longitude, radius_km):
                history.append({
                    "latitude": record.latitude,
                    "longitude": record.longitude,
                    "timestamp": record.timestamp.isoformat(),
                    "aqi": record.aqi,
                    "pm25": record.pm25,
                    "pm10": record.pm10,
                    "no2": record.no2,
                    "so2": record.so2,
                    "co": record.co,
                    "o3": record.o3,
                    "source": record.source
                })

        return {
            "success": True,
            "count": len(history),
            "data": history
        }

    except Exception as e:
        logger.error(f"Error fetching pollution history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/city/{city_name}")
async def get_city_pollution(
    city_name: str,
    db: Session = Depends(get_db)
):
    """Get current pollution data for a city"""
    try:
        # Try multiple sources
        results = {}

        # OpenAQ
        openaq = OpenAQService()
        openaq_data = await openaq.get_measurements_by_city(city_name)
        if openaq_data:
            results['openaq'] = [openaq.parse_measurement(m) for m in openaq_data[:5]]

        # WAQI
        waqi = WAQIService()
        waqi_data = await waqi.get_city_feed(city_name)
        if waqi_data:
            results['waqi'] = waqi.parse_feed_data(waqi_data)

        if not results:
            raise HTTPException(status_code=404, detail=f"No data found for city: {city_name}")

        return {
            "success": True,
            "city": city_name,
            "data": results
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching city pollution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
