from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models.schemas import (
    CarpoolRequestCreate,
    CarpoolRequestResponse,
    CarpoolMatchResponse,
    SuccessResponse
)
from app.models.models import CarpoolRequest, CarpoolMatch, CarpoolStatus
from app.services.carpool_service import CarpoolMatchingService
# Removed geoalchemy2 - using SQLite
# Removed geoalchemy2
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/request", response_model=SuccessResponse)
async def create_carpool_request(
    request_data: CarpoolRequestCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new carpool request
    """
    try:
        # Create geometry objects
        pickup_point = WKTElement(
            f'POINT({request_data.pickup_longitude} {request_data.pickup_latitude})',
            srid=4326
        )
        dropoff_point = WKTElement(
            f'POINT({request_data.dropoff_longitude} {request_data.dropoff_latitude})',
            srid=4326
        )

        # Create route linestring
        route_line = WKTElement(
            f'LINESTRING({request_data.pickup_longitude} {request_data.pickup_latitude}, '
            f'{request_data.dropoff_longitude} {request_data.dropoff_latitude})',
            srid=4326
        )

        # Create carpool request
        carpool_request = CarpoolRequest(
            user_id=None,  # TODO: Add authentication
            pickup_latitude=request_data.pickup_latitude,
            pickup_longitude=request_data.pickup_longitude,
            dropoff_latitude=request_data.dropoff_latitude,
            dropoff_longitude=request_data.dropoff_longitude,
            pickup_address=request_data.pickup_address,
            dropoff_address=request_data.dropoff_address,
            departure_time=request_data.departure_time,
            flexible_time_minutes=request_data.flexible_time_minutes,
            available_seats=request_data.available_seats,
            preferences=request_data.preferences.dict() if request_data.preferences else None,
            estimated_cost=request_data.estimated_cost,
            status=CarpoolStatus.ACTIVE
        )

        db.add(carpool_request)
        db.commit()
        db.refresh(carpool_request)

        return SuccessResponse(
            message="Carpool request created successfully",
            data={"request_id": carpool_request.id}
        )

    except Exception as e:
        logger.error(f"Error creating carpool request: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/request/{request_id}", response_model=CarpoolRequestResponse)
async def get_carpool_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    """Get details of a carpool request"""
    request = db.query(CarpoolRequest).filter(
        CarpoolRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Carpool request not found")

    # Using lat/lon directly from request

    return CarpoolRequestResponse(
        id=request.id,
        pickup_latitude=request.pickup_latitude,
        pickup_longitude=request.pickup_longitude,
        dropoff_latitude=request.dropoff_latitude,
        dropoff_longitude=request.dropoff_longitude,
        pickup_address=request.pickup_address,
        dropoff_address=request.dropoff_address,
        departure_time=request.departure_time,
        available_seats=request.available_seats,
        status=request.status.value,
        created_at=request.created_at,
        preferences=request.preferences
    )


@router.get("/matches/{request_id}", response_model=List[CarpoolMatchResponse])
async def find_carpool_matches(
    request_id: int,
    max_results: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Find matching carpool requests
    """
    try:
        # Verify request exists
        request = db.query(CarpoolRequest).filter(
            CarpoolRequest.id == request_id
        ).first()

        if not request:
            raise HTTPException(status_code=404, detail="Carpool request not found")

        # Find matches
        matching_service = CarpoolMatchingService(db)
        matches = matching_service.find_matches(request_id, max_results)

        # Format response
        result = []
        for match in matches:
            matched_request = match['request']
            score = match['score']

            # Using lat/lon directly

            matched_req_response = CarpoolRequestResponse(
                id=matched_request.id,
                pickup_latitude=request.pickup_latitude,
                pickup_longitude=request.pickup_longitude,
                dropoff_latitude=request.dropoff_latitude,
                dropoff_longitude=request.dropoff_longitude,
                pickup_address=matched_request.pickup_address,
                dropoff_address=matched_request.dropoff_address,
                departure_time=matched_request.departure_time,
                available_seats=matched_request.available_seats,
                status=matched_request.status.value,
                created_at=matched_request.created_at,
                preferences=matched_request.preferences
            )

            result.append(CarpoolMatchResponse(
                id=0,  # Not yet created
                request_id=request_id,
                matched_request_id=matched_request.id,
                route_overlap_percentage=score['route_overlap_percentage'],
                time_difference_minutes=score['time_difference_minutes'],
                overall_match_score=score['overall_score'],
                estimated_co2_saved_kg=score['estimated_co2_saved_kg'],
                estimated_fuel_saved_liters=score['estimated_fuel_saved_liters'],
                created_at=datetime.utcnow(),
                matched_request=matched_req_response
            ))

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error finding matches: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/match/accept")
async def accept_carpool_match(
    request_id: int,
    matched_request_id: int,
    db: Session = Depends(get_db)
):
    """
    Accept a carpool match
    """
    try:
        matching_service = CarpoolMatchingService(db)

        # Recalculate match score
        request1 = db.query(CarpoolRequest).filter(
            CarpoolRequest.id == request_id
        ).first()
        request2 = db.query(CarpoolRequest).filter(
            CarpoolRequest.id == matched_request_id
        ).first()

        if not request1 or not request2:
            raise HTTPException(status_code=404, detail="Request not found")

        match_score = matching_service._calculate_match_score(request1, request2)

        # Create match record
        match = matching_service.create_match(
            request_id,
            matched_request_id,
            match_score
        )

        if not match:
            raise HTTPException(status_code=500, detail="Failed to create match")

        # Update request status
        request1.status = CarpoolStatus.MATCHED
        request2.status = CarpoolStatus.MATCHED
        match.is_accepted = True
        match.accepted_at = datetime.utcnow()

        db.commit()

        return SuccessResponse(
            message="Carpool match accepted successfully",
            data={
                "match_id": match.id,
                "co2_saved_kg": match.estimated_co2_saved_kg
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error accepting match: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/match/{match_id}/complete")
async def complete_carpool(
    match_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark a carpool as completed and record CO2 savings
    """
    try:
        match = db.query(CarpoolMatch).filter(
            CarpoolMatch.id == match_id
        ).first()

        if not match:
            raise HTTPException(status_code=404, detail="Match not found")

        # Update match status
        match.completed_at = datetime.utcnow()

        # Update request statuses
        request1 = db.query(CarpoolRequest).filter(
            CarpoolRequest.id == match.request_id
        ).first()
        if request1:
            request1.status = CarpoolStatus.COMPLETED

        # Record CO2 savings
        matching_service = CarpoolMatchingService(db)
        savings = matching_service.record_co2_savings(match_id)

        db.commit()

        return SuccessResponse(
            message="Carpool completed successfully",
            data={
                "match_id": match_id,
                "co2_saved_kg": match.estimated_co2_saved_kg,
                "fuel_saved_liters": match.estimated_fuel_saved_liters
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing carpool: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/active/list")
async def list_active_requests(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """List all active carpool requests"""
    try:
        requests = db.query(CarpoolRequest).filter(
            CarpoolRequest.status == CarpoolStatus.ACTIVE,
            CarpoolRequest.departure_time >= datetime.utcnow()
        ).order_by(
            CarpoolRequest.departure_time.asc()
        ).limit(limit).all()

        result = []
        for req in requests:
            pickup = to_shape(req.pickup_location)
            dropoff = to_shape(req.dropoff_location)

            result.append({
                "id": req.id,
                "pickup": {
                    "latitude": request.pickup_latitude,
                    "longitude": request.pickup_longitude,
                    "address": req.pickup_address
                },
                "dropoff": {
                    "latitude": request.dropoff_latitude,
                    "longitude": request.dropoff_longitude,
                    "address": req.dropoff_address
                },
                "departure_time": req.departure_time.isoformat(),
                "available_seats": req.available_seats,
                "preferences": req.preferences
            })

        return {
            "success": True,
            "count": len(result),
            "data": result
        }

    except Exception as e:
        logger.error(f"Error listing active requests: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/request/{request_id}")
async def cancel_carpool_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    """Cancel a carpool request"""
    try:
        request = db.query(CarpoolRequest).filter(
            CarpoolRequest.id == request_id
        ).first()

        if not request:
            raise HTTPException(status_code=404, detail="Request not found")

        request.status = CarpoolStatus.CANCELLED
        db.commit()

        return SuccessResponse(
            message="Carpool request cancelled",
            data={"request_id": request_id}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling request: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
