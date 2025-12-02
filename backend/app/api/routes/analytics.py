from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models.models import (
    PollutionIncident,
    CarpoolMatch,
    CO2Savings,
    PollutionTimeSeries,
    PollutionAnalysis
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/dashboard/stats")
async def get_dashboard_stats(
    city: Optional[str] = None,
    state: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get overall dashboard statistics
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        # Total incidents
        incident_query = db.query(func.count(PollutionIncident.id))
        if city:
            incident_query = incident_query.filter(PollutionIncident.city == city)
        if state:
            incident_query = incident_query.filter(PollutionIncident.state == state)
        total_incidents = incident_query.filter(
            PollutionIncident.reported_at >= start_date
        ).scalar()

        # Total carpool matches
        total_carpool_matches = db.query(func.count(CarpoolMatch.id)).filter(
            CarpoolMatch.created_at >= start_date
        ).scalar()

        # Total CO2 saved
        total_co2_saved = db.query(func.sum(CO2Savings.co2_saved_kg)).filter(
            CO2Savings.date >= start_date
        ).scalar() or 0.0

        # Active carpool requests
        from app.models.models import CarpoolRequest, CarpoolStatus
        active_requests = db.query(func.count(CarpoolRequest.id)).filter(
            CarpoolRequest.status == CarpoolStatus.ACTIVE,
            CarpoolRequest.departure_time >= datetime.utcnow()
        ).scalar()

        # Average AQI (if available)
        avg_aqi_query = db.query(func.avg(PollutionTimeSeries.aqi))
        if city:
            avg_aqi_query = avg_aqi_query.filter(PollutionTimeSeries.city == city)
        if state:
            avg_aqi_query = avg_aqi_query.filter(PollutionTimeSeries.state == state)
        avg_aqi = avg_aqi_query.filter(
            PollutionTimeSeries.timestamp >= start_date
        ).scalar()

        # Pollution trend (simplified)
        if avg_aqi:
            # Compare with previous period
            prev_start = start_date - timedelta(days=days)
            prev_avg_aqi = avg_aqi_query.filter(
                PollutionTimeSeries.timestamp >= prev_start,
                PollutionTimeSeries.timestamp < start_date
            ).scalar()

            if prev_avg_aqi:
                if avg_aqi < prev_avg_aqi * 0.95:
                    trend = "improving"
                elif avg_aqi > prev_avg_aqi * 1.05:
                    trend = "worsening"
                else:
                    trend = "stable"
            else:
                trend = "stable"
        else:
            trend = "unknown"

        return {
            "success": True,
            "data": {
                "total_incidents": total_incidents,
                "total_carpool_matches": total_carpool_matches,
                "total_co2_saved_kg": round(total_co2_saved, 2),
                "active_carpool_requests": active_requests,
                "avg_aqi": round(avg_aqi, 2) if avg_aqi else None,
                "pollution_trend": trend,
                "period_days": days
            }
        }

    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/incidents/breakdown")
async def get_incident_breakdown(
    city: Optional[str] = None,
    state: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get breakdown of incidents by type and severity
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        # By type
        type_query = db.query(
            PollutionIncident.incident_type,
            func.count(PollutionIncident.id).label('count')
        )
        if city:
            type_query = type_query.filter(PollutionIncident.city == city)
        if state:
            type_query = type_query.filter(PollutionIncident.state == state)

        type_breakdown = type_query.filter(
            PollutionIncident.reported_at >= start_date
        ).group_by(PollutionIncident.incident_type).all()

        # By severity
        severity_query = db.query(
            PollutionIncident.severity,
            func.count(PollutionIncident.id).label('count')
        )
        if city:
            severity_query = severity_query.filter(PollutionIncident.city == city)
        if state:
            severity_query = severity_query.filter(PollutionIncident.state == state)

        severity_breakdown = severity_query.filter(
            PollutionIncident.reported_at >= start_date
        ).group_by(PollutionIncident.severity).all()

        return {
            "success": True,
            "data": {
                "by_type": {item.incident_type.value: item.count for item in type_breakdown},
                "by_severity": {item.severity.value: item.count for item in severity_breakdown}
            }
        }

    except Exception as e:
        logger.error(f"Error fetching incident breakdown: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pollution/trends")
async def get_pollution_trends(
    city: Optional[str] = None,
    state: Optional[str] = None,
    days: int = Query(30, ge=1, le=365),
    metric: str = Query("aqi", regex="^(aqi|pm25|pm10|no2|so2)$"),
    db: Session = Depends(get_db)
):
    """
    Get pollution trends over time for a specific metric
    """
    try:
        from sqlalchemy import cast, Date

        start_date = datetime.utcnow() - timedelta(days=days)

        # Query daily averages
        query = db.query(
            cast(PollutionTimeSeries.timestamp, Date).label('date'),
            func.avg(getattr(PollutionTimeSeries, metric)).label('value')
        )

        if city:
            query = query.filter(PollutionTimeSeries.city == city)
        if state:
            query = query.filter(PollutionTimeSeries.state == state)

        trends = query.filter(
            PollutionTimeSeries.timestamp >= start_date
        ).group_by('date').order_by('date').all()

        return {
            "success": True,
            "data": {
                "metric": metric,
                "trends": [
                    {
                        "date": item.date.isoformat(),
                        "value": round(item.value, 2) if item.value else None
                    }
                    for item in trends
                ]
            }
        }

    except Exception as e:
        logger.error(f"Error fetching pollution trends: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/carpool/impact")
async def get_carpool_impact(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get environmental impact of carpooling
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        # Total matches
        total_matches = db.query(func.count(CarpoolMatch.id)).filter(
            CarpoolMatch.created_at >= start_date,
            CarpoolMatch.is_accepted == True
        ).scalar()

        # Completed trips
        completed_trips = db.query(func.count(CarpoolMatch.id)).filter(
            CarpoolMatch.completed_at >= start_date
        ).scalar()

        # Total CO2 saved
        total_co2 = db.query(func.sum(CarpoolMatch.estimated_co2_saved_kg)).filter(
            CarpoolMatch.completed_at >= start_date
        ).scalar() or 0.0

        # Total fuel saved
        total_fuel = db.query(func.sum(CarpoolMatch.estimated_fuel_saved_liters)).filter(
            CarpoolMatch.completed_at >= start_date
        ).scalar() or 0.0

        # Distance shared
        total_distance = db.query(func.sum(CarpoolMatch.distance_shared_km)).filter(
            CarpoolMatch.completed_at >= start_date
        ).scalar() or 0.0

        # Equivalent metrics
        trees_equivalent = total_co2 / 21  # Approx. kg CO2 absorbed by tree/year
        cars_off_road = completed_trips  # Each trip = one less car

        return {
            "success": True,
            "data": {
                "total_matches": total_matches,
                "completed_trips": completed_trips,
                "total_co2_saved_kg": round(total_co2, 2),
                "total_fuel_saved_liters": round(total_fuel, 2),
                "total_distance_shared_km": round(total_distance, 2),
                "trees_equivalent": round(trees_equivalent, 1),
                "cars_off_road": cars_off_road,
                "period_days": days
            }
        }

    except Exception as e:
        logger.error(f"Error fetching carpool impact: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pollution/sources")
async def get_pollution_sources(
    city: Optional[str] = None,
    state: Optional[str] = None,
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """
    Get pollution source distribution from analyses
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)

        query = db.query(
            PollutionAnalysis.primary_source,
            func.count(PollutionAnalysis.id).label('count'),
            func.avg(PollutionAnalysis.confidence_score).label('avg_confidence')
        )

        if city:
            query = query.filter(PollutionAnalysis.city == city)
        if state:
            query = query.filter(PollutionAnalysis.state == state)

        sources = query.filter(
            PollutionAnalysis.analysis_date >= start_date
        ).group_by(PollutionAnalysis.primary_source).all()

        return {
            "success": True,
            "data": {
                "sources": [
                    {
                        "source": item.primary_source,
                        "count": item.count,
                        "avg_confidence": round(item.avg_confidence, 2)
                    }
                    for item in sources
                ]
            }
        }

    except Exception as e:
        logger.error(f"Error fetching pollution sources: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/heatmap/data")
async def get_heatmap_data(
    city: Optional[str] = None,
    state: Optional[str] = None,
    metric: str = Query("aqi", regex="^(aqi|pm25|incidents)$"),
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db)
):
    """
    Get heatmap data for visualization
    """
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        data_points = []

        if metric == "incidents":
            # Incident heatmap
            query = db.query(PollutionIncident)
            if city:
                query = query.filter(PollutionIncident.city == city)
            if state:
                query = query.filter(PollutionIncident.state == state)

            incidents = query.filter(
                PollutionIncident.reported_at >= start_date
            ).limit(1000).all()

            for incident in incidents:
                data_points.append({
                    "latitude": incident.latitude,
                    "longitude": incident.longitude,
                    "value": 1,  # Count
                    "type": "incident"
                })

        else:
            # Pollution heatmap
            query = db.query(PollutionTimeSeries)
            if city:
                query = query.filter(PollutionTimeSeries.city == city)
            if state:
                query = query.filter(PollutionTimeSeries.state == state)

            measurements = query.filter(
                PollutionTimeSeries.timestamp >= start_date
            ).limit(1000).all()

            for measurement in measurements:
                point = to_shape(measurement.location)
                value = getattr(measurement, metric, None)

                if value is not None:
                    data_points.append({
                        "latitude": point.y,
                        "longitude": point.x,
                        "value": value,
                        "type": metric
                    })

        return {
            "success": True,
            "metric": metric,
            "count": len(data_points),
            "data": data_points
        }

    except Exception as e:
        logger.error(f"Error fetching heatmap data: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
