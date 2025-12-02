"""
Geospatial utility functions for SQLite
Replaces PostGIS functions with SQLite-compatible alternatives
"""
from math import radians, cos, sin, asin, sqrt
from typing import Tuple


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points
    on the earth (specified in decimal degrees)

    Returns:
        Distance in kilometers
    """
    # Convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))

    # Radius of earth in kilometers
    r = 6371

    return c * r


def is_within_radius(
    point_lat: float,
    point_lon: float,
    center_lat: float,
    center_lon: float,
    radius_km: float
) -> bool:
    """
    Check if a point is within a given radius of a center point

    Args:
        point_lat: Latitude of the point to check
        point_lon: Longitude of the point to check
        center_lat: Latitude of the center point
        center_lon: Longitude of the center point
        radius_km: Radius in kilometers

    Returns:
        True if point is within radius, False otherwise
    """
    distance = haversine_distance(point_lat, point_lon, center_lat, center_lon)
    return distance <= radius_km


def create_location_dict(latitude: float, longitude: float) -> dict:
    """
    Create a location dictionary for SQLite models

    Args:
        latitude: Latitude
        longitude: Longitude

    Returns:
        Dictionary with latitude and longitude
    """
    return {
        'latitude': latitude,
        'longitude': longitude
    }


def get_bounding_box(
    center_lat: float,
    center_lon: float,
    radius_km: float
) -> Tuple[float, float, float, float]:
    """
    Get a bounding box around a center point

    Args:
        center_lat: Center latitude
        center_lon: Center longitude
        radius_km: Radius in kilometers

    Returns:
        Tuple of (min_lat, min_lon, max_lat, max_lon)
    """
    # Rough approximation: 1 degree latitude ≈ 111 km
    lat_delta = radius_km / 111.0
    # Longitude delta depends on latitude
    lon_delta = radius_km / (111.0 * cos(radians(center_lat)))

    return (
        center_lat - lat_delta,  # min_lat
        center_lon - lon_delta,  # min_lon
        center_lat + lat_delta,  # max_lat
        center_lon + lon_delta   # max_lon
    )
