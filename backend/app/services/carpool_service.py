from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from haversine import haversine, Unit
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import numpy as np
import logging
from sqlalchemy.orm import Session
from app.models.models import CarpoolRequest, CarpoolMatch, CO2Savings
from app.config import settings

logger = logging.getLogger(__name__)


class CarpoolMatchingService:
    """Service for matching carpool requests and calculating environmental impact"""

    # Average fuel consumption (liters/km) for a typical car
    AVG_FUEL_CONSUMPTION = 0.08
    # CO2 emission per liter of gasoline (kg)
    CO2_PER_LITER = 2.31

    def __init__(self, db: Session):
        self.db = db

    def find_matches(
        self,
        request_id: int,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Find matching carpool requests

        Args:
            request_id: ID of the carpool request
            max_results: Maximum number of matches to return

        Returns:
            List of matched requests with scores
        """
        try:
            # Get the source request
            request = self.db.query(CarpoolRequest).filter(
                CarpoolRequest.id == request_id
            ).first()

            if not request:
                logger.error(f"Request {request_id} not found")
                return []

            # Get potential matches (active requests, not expired)
            potential_matches = self.db.query(CarpoolRequest).filter(
                CarpoolRequest.id != request_id,
                CarpoolRequest.status == "active",
                CarpoolRequest.departure_time >= datetime.utcnow()
            ).all()

            matches = []
            for candidate in potential_matches:
                # Calculate match score
                match_score = self._calculate_match_score(request, candidate)

                if match_score['overall_score'] >= 0.5:  # Minimum threshold
                    matches.append({
                        'request': candidate,
                        'score': match_score
                    })

            # Sort by overall score
            matches.sort(key=lambda x: x['score']['overall_score'], reverse=True)

            return matches[:max_results]

        except Exception as e:
            logger.error(f"Error finding matches: {str(e)}")
            return []

    def _calculate_match_score(
        self,
        request1: CarpoolRequest,
        request2: CarpoolRequest
    ) -> Dict:
        """
        Calculate match score between two carpool requests

        Args:
            request1: First carpool request
            request2: Second carpool request

        Returns:
            Dictionary with match scores
        """
        # 1. Route overlap score
        route_score = self._calculate_route_overlap(request1, request2)

        # 2. Time compatibility score
        time_score = self._calculate_time_compatibility(request1, request2)

        # 3. Preference match score
        pref_score = self._calculate_preference_match(request1, request2)

        # Calculate overall weighted score
        overall_score = (
            route_score['percentage'] * 0.5 +  # Route is most important
            time_score * 0.3 +  # Time is second most important
            pref_score * 0.2   # Preferences are nice to have
        )

        # Calculate environmental impact
        co2_saved = self._calculate_co2_savings(
            request1,
            request2,
            route_score['shared_distance_km']
        )

        return {
            'route_overlap_percentage': route_score['percentage'],
            'shared_distance_km': route_score['shared_distance_km'],
            'time_difference_minutes': route_score.get('time_diff', 0),
            'time_compatibility_score': time_score,
            'preference_match_score': pref_score,
            'overall_score': overall_score,
            'estimated_co2_saved_kg': co2_saved['co2_kg'],
            'estimated_fuel_saved_liters': co2_saved['fuel_liters']
        }

    def _calculate_route_overlap(
        self,
        request1: CarpoolRequest,
        request2: CarpoolRequest
    ) -> Dict:
        """
        Calculate route overlap percentage between two requests

        Args:
            request1: First carpool request
            request2: Second carpool request

        Returns:
            Dictionary with overlap percentage and shared distance
        """
        try:
            # Extract coordinates directly from SQLite fields
            pickup1 = (request1.pickup_latitude, request1.pickup_longitude)
            dropoff1 = (request1.dropoff_latitude, request1.dropoff_longitude)
            pickup2 = (request2.pickup_latitude, request2.pickup_longitude)
            dropoff2 = (request2.dropoff_latitude, request2.dropoff_longitude)

            # Calculate distances
            # Distance between pickups
            pickup_dist = haversine(pickup1, pickup2, unit=Unit.KILOMETERS)

            # Distance between dropoffs
            dropoff_dist = haversine(dropoff1, dropoff2, unit=Unit.KILOMETERS)

            # Total route distances
            route1_dist = haversine(pickup1, dropoff1, unit=Unit.KILOMETERS)
            route2_dist = haversine(pickup2, dropoff2, unit=Unit.KILOMETERS)

            # If pickups and dropoffs are close, routes likely overlap
            if pickup_dist < 2.0 and dropoff_dist < 2.0:
                # Very high overlap
                shared_distance = min(route1_dist, route2_dist)
                overlap_percentage = 0.95
            else:
                # Calculate approximate overlap using simplified geometry
                # Create LineStrings
                line1 = LineString([pickup1, dropoff1])
                line2 = LineString([pickup2, dropoff2])

                # Calculate overlap using nearest points
                # This is a simplified approximation
                shared_distance = self._estimate_shared_distance(
                    pickup1, dropoff1, pickup2, dropoff2
                )

                avg_route_dist = (route1_dist + route2_dist) / 2
                overlap_percentage = min(shared_distance / avg_route_dist, 1.0) if avg_route_dist > 0 else 0

            return {
                'percentage': overlap_percentage,
                'shared_distance_km': shared_distance,
                'pickup_distance_km': pickup_dist,
                'dropoff_distance_km': dropoff_dist
            }

        except Exception as e:
            logger.error(f"Error calculating route overlap: {str(e)}")
            return {
                'percentage': 0.0,
                'shared_distance_km': 0.0
            }

    def _estimate_shared_distance(
        self,
        p1_start: Tuple[float, float],
        p1_end: Tuple[float, float],
        p2_start: Tuple[float, float],
        p2_end: Tuple[float, float]
    ) -> float:
        """
        Estimate shared distance between two routes

        Args:
            p1_start: Start point of route 1 (lat, lon)
            p1_end: End point of route 1 (lat, lon)
            p2_start: Start point of route 2 (lat, lon)
            p2_end: End point of route 2 (lat, lon)

        Returns:
            Estimated shared distance in km
        """
        # Calculate all point-to-point distances
        start_dist = haversine(p1_start, p2_start, unit=Unit.KILOMETERS)
        end_dist = haversine(p1_end, p2_end, unit=Unit.KILOMETERS)

        # Calculate cross distances
        cross_dist1 = haversine(p1_start, p2_end, unit=Unit.KILOMETERS)
        cross_dist2 = haversine(p1_end, p2_start, unit=Unit.KILOMETERS)

        route1_length = haversine(p1_start, p1_end, unit=Unit.KILOMETERS)
        route2_length = haversine(p2_start, p2_end, unit=Unit.KILOMETERS)

        # If routes are in same direction (parallel)
        if start_dist < 5 and end_dist < 5:
            return min(route1_length, route2_length) * 0.9

        # If routes intersect or partially overlap
        if (start_dist < 5 or end_dist < 5) or (cross_dist1 < route1_length or cross_dist2 < route2_length):
            # Estimate overlap as percentage of shorter route
            return min(route1_length, route2_length) * 0.6

        # Routes don't significantly overlap
        return 0.0

    def _calculate_time_compatibility(
        self,
        request1: CarpoolRequest,
        request2: CarpoolRequest
    ) -> float:
        """
        Calculate time compatibility score (0-1)

        Args:
            request1: First carpool request
            request2: Second carpool request

        Returns:
            Time compatibility score
        """
        time_diff = abs(
            (request1.departure_time - request2.departure_time).total_seconds() / 60
        )

        # Maximum acceptable time difference
        max_diff = max(
            request1.flexible_time_minutes,
            request2.flexible_time_minutes,
            settings.TIME_WINDOW_MINUTES
        )

        if time_diff <= max_diff:
            # Score decreases linearly with time difference
            score = 1.0 - (time_diff / max_diff)
            return max(score, 0.0)

        return 0.0

    def _calculate_preference_match(
        self,
        request1: CarpoolRequest,
        request2: CarpoolRequest
    ) -> float:
        """
        Calculate preference match score (0-1)

        Args:
            request1: First carpool request
            request2: Second carpool request

        Returns:
            Preference match score
        """
        if not request1.preferences or not request2.preferences:
            return 0.5  # Neutral score if no preferences

        prefs1 = request1.preferences
        prefs2 = request2.preferences

        matches = 0
        total_prefs = 0

        # Compare boolean preferences
        for key in ['music_allowed', 'smoking_allowed', 'pets_allowed', 'ac_required']:
            if key in prefs1 and key in prefs2:
                total_prefs += 1
                if prefs1[key] == prefs2[key]:
                    matches += 1

        # Gender preference (if specified)
        if 'gender_preference' in prefs1 and 'gender_preference' in prefs2:
            total_prefs += 1
            if prefs1['gender_preference'] == prefs2['gender_preference'] or \
               prefs1['gender_preference'] == 'any' or prefs2['gender_preference'] == 'any':
                matches += 1

        if total_prefs == 0:
            return 0.5

        return matches / total_prefs

    def _calculate_co2_savings(
        self,
        request1: CarpoolRequest,
        request2: CarpoolRequest,
        shared_distance_km: float
    ) -> Dict:
        """
        Calculate CO2 and fuel savings from carpooling

        Args:
            request1: First carpool request
            request2: Second carpool request
            shared_distance_km: Shared distance in kilometers

        Returns:
            Dictionary with CO2 and fuel savings
        """
        # Fuel saved (one car not making the trip)
        fuel_saved = shared_distance_km * self.AVG_FUEL_CONSUMPTION

        # CO2 saved
        co2_saved = fuel_saved * self.CO2_PER_LITER

        return {
            'fuel_liters': round(fuel_saved, 2),
            'co2_kg': round(co2_saved, 2)
        }

    # Removed _extract_coordinates - using direct lat/lon access with SQLite

    def create_match(
        self,
        request_id: int,
        matched_request_id: int,
        match_score: Dict
    ) -> Optional[CarpoolMatch]:
        """
        Create a carpool match record

        Args:
            request_id: ID of first request
            matched_request_id: ID of matched request
            match_score: Match score dictionary

        Returns:
            Created CarpoolMatch object
        """
        try:
            match = CarpoolMatch(
                request_id=request_id,
                matched_request_id=matched_request_id,
                route_overlap_percentage=match_score['route_overlap_percentage'],
                time_difference_minutes=match_score['time_difference_minutes'],
                preference_match_score=match_score['preference_match_score'],
                overall_match_score=match_score['overall_score'],
                estimated_co2_saved_kg=match_score['estimated_co2_saved_kg'],
                estimated_fuel_saved_liters=match_score['estimated_fuel_saved_liters'],
                distance_shared_km=match_score['shared_distance_km']
            )

            self.db.add(match)
            self.db.commit()
            self.db.refresh(match)

            return match

        except Exception as e:
            logger.error(f"Error creating match: {str(e)}")
            self.db.rollback()
            return None

    def record_co2_savings(
        self,
        match_id: int,
        user_id: int = None
    ) -> Optional[CO2Savings]:
        """
        Record CO2 savings when a carpool is completed

        Args:
            match_id: ID of completed carpool match
            user_id: Optional user ID

        Returns:
            Created CO2Savings object
        """
        try:
            match = self.db.query(CarpoolMatch).filter(
                CarpoolMatch.id == match_id
            ).first()

            if not match:
                return None

            savings = CO2Savings(
                user_id=user_id,
                carpool_match_id=match_id,
                co2_saved_kg=match.estimated_co2_saved_kg,
                fuel_saved_liters=match.estimated_fuel_saved_liters,
                distance_km=match.distance_shared_km,
                aggregation_type='individual'
            )

            self.db.add(savings)
            self.db.commit()
            self.db.refresh(savings)

            return savings

        except Exception as e:
            logger.error(f"Error recording CO2 savings: {str(e)}")
            self.db.rollback()
            return None
