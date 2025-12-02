from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.schemas import (
    IncidentReportCreate,
    IncidentReportResponse,
    IncidentQueryParams,
    SuccessResponse
)
from app.models.models import PollutionIncident, IncidentType, SeverityLevel
from app.ml.incident_classifier import get_incident_classifier
# Removed geoalchemy2 - using SQLite
# Removed geoalchemy2
from app.utils.geo_utils import is_within_radius, get_bounding_box
import logging
import os
import uuid
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/report", response_model=SuccessResponse)
async def report_incident(
    latitude: float = Form(...),
    longitude: float = Form(...),
    incident_type: str = Form(...),
    description: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    state: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Report a pollution incident with optional image
    Image is analyzed by AI to classify incident type
    """
    try:
        # Save uploaded image
        image_path = None
        image_url = None
        ai_classification = None

        if image:
            # Validate file size
            contents = await image.read()
            if len(contents) > settings.MAX_UPLOAD_SIZE:
                raise HTTPException(status_code=413, detail="File too large")

            # Generate unique filename
            ext = os.path.splitext(image.filename)[1]
            filename = f"{uuid.uuid4()}{ext}"
            image_path = os.path.join(settings.UPLOAD_DIR, filename)

            # Save file
            with open(image_path, "wb") as f:
                f.write(contents)

            image_url = f"/uploads/{filename}"

            # Classify image using AI
            classifier = get_incident_classifier()
            ai_classification = classifier.classify_image(image_path)

        # Determine severity
        if ai_classification:
            severity = classifier.get_severity_from_class(
                ai_classification['predicted_class']
            )
        else:
            severity = 'moderate'

        # Create incident record
        incident = PollutionIncident(
            latitude=latitude,
            longitude=longitude,
            address=address,
            city=city,
            state=state,
            incident_type=IncidentType(incident_type),
            severity=SeverityLevel(severity),
            description=description,
            image_url=image_url,
            ai_predicted_type=IncidentType(ai_classification['predicted_class']) if ai_classification else None,
            ai_confidence=ai_classification['confidence'] if ai_classification else None,
            reported_at=datetime.utcnow()
        )

        db.add(incident)
        db.commit()
        db.refresh(incident)

        response_data = {
            "incident_id": incident.id,
            "ai_classification": ai_classification,
            "severity": severity
        }

        return SuccessResponse(
            message="Incident reported successfully",
            data=response_data
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error reporting incident: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list", response_model=List[IncidentReportResponse])
async def list_incidents(
    city: Optional[str] = None,
    state: Optional[str] = None,
    incident_type: Optional[str] = None,
    severity: Optional[str] = None,
    is_verified: Optional[bool] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List pollution incidents with optional filters
    """
    try:
        query = db.query(PollutionIncident)

        # Apply filters
        if city:
            query = query.filter(PollutionIncident.city == city)
        if state:
            query = query.filter(PollutionIncident.state == state)
        if incident_type:
            query = query.filter(PollutionIncident.incident_type == incident_type)
        if severity:
            query = query.filter(PollutionIncident.severity == severity)
        if is_verified is not None:
            query = query.filter(PollutionIncident.is_verified == is_verified)

        # Order by most recent first
        query = query.order_by(PollutionIncident.reported_at.desc())

        # Limit results
        incidents = query.limit(limit).all()

        # Format response
        result = []
        for incident in incidents:
            result.append(IncidentReportResponse(
                id=incident.id,
                latitude=incident.latitude,
                longitude=incident.longitude,
                incident_type=incident.incident_type.value,
                severity=incident.severity.value,
                description=incident.description,
                image_url=incident.image_url,
                ai_predicted_type=incident.ai_predicted_type.value if incident.ai_predicted_type else None,
                ai_confidence=incident.ai_confidence,
                reported_at=incident.reported_at,
                is_verified=incident.is_verified,
                city=incident.city,
                state=incident.state
            ))

        return result

    except Exception as e:
        logger.error(f"Error listing incidents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{incident_id}", response_model=IncidentReportResponse)
async def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Get details of a specific incident"""
    incident = db.query(PollutionIncident).filter(
        PollutionIncident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    return IncidentReportResponse(
        id=incident.id,
        latitude=incident.latitude,
        longitude=incident.longitude,
        incident_type=incident.incident_type.value,
        severity=incident.severity.value,
        description=incident.description,
        image_url=incident.image_url,
        ai_predicted_type=incident.ai_predicted_type.value if incident.ai_predicted_type else None,
        ai_confidence=incident.ai_confidence,
        reported_at=incident.reported_at,
        is_verified=incident.is_verified,
        city=incident.city,
        state=incident.state
    )


@router.get("/nearby/list")
async def get_nearby_incidents(
    latitude: float,
    longitude: float,
    radius_km: float = 10.0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get incidents near a location"""
    try:
        # Use bounding box for initial filter
        min_lat, min_lon, max_lat, max_lon = get_bounding_box(latitude, longitude, radius_km)

        incidents = db.query(PollutionIncident).filter(
            PollutionIncident.latitude >= min_lat,
            PollutionIncident.latitude <= max_lat,
            PollutionIncident.longitude >= min_lon,
            PollutionIncident.longitude <= max_lon
        ).order_by(
            PollutionIncident.reported_at.desc()
        ).limit(limit * 2).all()  # Get more than needed, then filter

        # Filter by exact distance
        result = []
        for incident in incidents:
            if is_within_radius(incident.latitude, incident.longitude, latitude, longitude, radius_km):
                result.append({
                    "id": incident.id,
                    "latitude": incident.latitude,
                    "longitude": incident.longitude,
                    "incident_type": incident.incident_type.value,
                    "severity": incident.severity.value,
                    "reported_at": incident.reported_at.isoformat(),
                    "is_verified": incident.is_verified
                })
                if len(result) >= limit:
                    break

        return {
            "success": True,
            "count": len(result),
            "data": result
        }

    except Exception as e:
        logger.error(f"Error fetching nearby incidents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{incident_id}/verify")
async def verify_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Verify an incident (authority use)"""
    incident = db.query(PollutionIncident).filter(
        PollutionIncident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.is_verified = True
    incident.verified_at = datetime.utcnow()

    db.commit()

    return SuccessResponse(
        message="Incident verified successfully",
        data={"incident_id": incident_id}
    )


@router.post("/{incident_id}/resolve")
async def resolve_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    """Mark an incident as resolved"""
    incident = db.query(PollutionIncident).filter(
        PollutionIncident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.is_resolved = True
    incident.resolved_at = datetime.utcnow()

    db.commit()

    return SuccessResponse(
        message="Incident resolved successfully",
        data={"incident_id": incident_id}
    )


@router.get("/hotspots/identify")
async def identify_hotspots(
    city: Optional[str] = None,
    state: Optional[str] = None,
    days: int = 30,
    min_incidents: int = 3,
    db: Session = Depends(get_db)
):
    """
    Identify pollution hotspots based on incident clustering
    """
    try:
        from datetime import timedelta
        from sqlalchemy import func

        start_date = datetime.utcnow() - timedelta(days=days)

        # Query incidents (simplified grouping by rounded lat/lon)
        query = db.query(
            func.round(PollutionIncident.latitude, 3).label('lat_rounded'),
            func.round(PollutionIncident.longitude, 3).label('lon_rounded'),
            func.count(PollutionIncident.id).label('incident_count'),
            PollutionIncident.city,
            PollutionIncident.incident_type
        ).filter(
            PollutionIncident.reported_at >= start_date
        )

        if city:
            query = query.filter(PollutionIncident.city == city)
        if state:
            query = query.filter(PollutionIncident.state == state)

        # Group by rounded location
        incidents = query.group_by(
            'lat_rounded',
            'lon_rounded',
            PollutionIncident.city,
            PollutionIncident.incident_type
        ).having(
            func.count(PollutionIncident.id) >= min_incidents
        ).all()

        # Format hotspots
        hotspots = []
        for inc in incidents:
            hotspots.append({
                "latitude": float(inc.lat_rounded),
                "longitude": float(inc.lon_rounded),
                "incident_count": inc.incident_count,
                "city": inc.city,
                "dominant_type": inc.incident_type.value
            })

        return {
            "success": True,
            "count": len(hotspots),
            "hotspots": hotspots
        }

    except Exception as e:
        logger.error(f"Error identifying hotspots: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
