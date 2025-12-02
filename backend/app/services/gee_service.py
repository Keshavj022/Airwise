import ee
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from app.config import settings
import logging
import json

logger = logging.getLogger(__name__)


class GEEService:
    """Service for fetching satellite data from Google Earth Engine"""

    def __init__(self):
        self.initialized = False
        self._initialize_gee()

    def _initialize_gee(self):
        """Initialize Google Earth Engine"""
        try:
            # Try to initialize with service account
            if settings.GOOGLE_APPLICATION_CREDENTIALS:
                credentials = ee.ServiceAccountCredentials(
                    email=None,
                    key_file=settings.GOOGLE_APPLICATION_CREDENTIALS
                )
                ee.Initialize(credentials)
            else:
                # Fallback to regular initialization
                ee.Initialize()

            self.initialized = True
            logger.info("Google Earth Engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Google Earth Engine: {str(e)}")
            self.initialized = False

    def get_sentinel5p_no2(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 10.0,
        days_back: int = 7
    ) -> Optional[Dict]:
        """
        Get NO2 data from Sentinel-5P satellite

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Radius in kilometers
            days_back: Number of days to look back

        Returns:
            NO2 data dictionary
        """
        if not self.initialized:
            logger.error("GEE not initialized")
            return None

        try:
            # Define point of interest
            point = ee.Geometry.Point([longitude, latitude])
            region = point.buffer(radius_km * 1000)  # Convert to meters

            # Define date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)

            # Load Sentinel-5P NO2 data
            collection = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2') \
                .select('tropospheric_NO2_column_number_density') \
                .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')) \
                .filterBounds(region)

            # Calculate mean
            mean_image = collection.mean()

            # Get statistics
            stats = mean_image.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=region,
                scale=1000
            ).getInfo()

            # Get time series
            def get_value(image):
                value = image.reduceRegion(
                    reducer=ee.Reducer.mean(),
                    geometry=region,
                    scale=1000
                ).get('tropospheric_NO2_column_number_density')
                return ee.Feature(None, {
                    'date': image.date().format('YYYY-MM-dd'),
                    'value': value
                })

            time_series = collection.map(get_value).getInfo()

            return {
                "parameter": "NO2",
                "mean_value": stats.get('tropospheric_NO2_column_number_density'),
                "unit": "mol/m²",
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "time_series": time_series.get('features', []),
                "source": "sentinel5p"
            }

        except Exception as e:
            logger.error(f"Error fetching Sentinel-5P NO2 data: {str(e)}")
            return None

    def get_sentinel5p_aerosol(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 10.0,
        days_back: int = 7
    ) -> Optional[Dict]:
        """
        Get Aerosol data from Sentinel-5P satellite

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Radius in kilometers
            days_back: Number of days to look back

        Returns:
            Aerosol data dictionary
        """
        if not self.initialized:
            logger.error("GEE not initialized")
            return None

        try:
            point = ee.Geometry.Point([longitude, latitude])
            region = point.buffer(radius_km * 1000)

            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)

            # Load Sentinel-5P Aerosol data
            collection = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_AER_AI') \
                .select('absorbing_aerosol_index') \
                .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')) \
                .filterBounds(region)

            mean_image = collection.mean()

            stats = mean_image.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=region,
                scale=1000
            ).getInfo()

            return {
                "parameter": "Aerosol Index",
                "mean_value": stats.get('absorbing_aerosol_index'),
                "unit": "index",
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "source": "sentinel5p"
            }

        except Exception as e:
            logger.error(f"Error fetching Sentinel-5P Aerosol data: {str(e)}")
            return None

    def get_modis_aod(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 10.0,
        days_back: int = 30
    ) -> Optional[Dict]:
        """
        Get Aerosol Optical Depth from MODIS

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Radius in kilometers
            days_back: Number of days to look back

        Returns:
            AOD data dictionary
        """
        if not self.initialized:
            logger.error("GEE not initialized")
            return None

        try:
            point = ee.Geometry.Point([longitude, latitude])
            region = point.buffer(radius_km * 1000)

            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)

            # Load MODIS AOD data
            collection = ee.ImageCollection('MODIS/006/MCD19A2_GRANULES') \
                .select('Optical_Depth_047') \
                .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')) \
                .filterBounds(region)

            mean_image = collection.mean()

            # Scale factor for MODIS AOD is 0.001
            mean_image = mean_image.multiply(0.001)

            stats = mean_image.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=region,
                scale=1000
            ).getInfo()

            return {
                "parameter": "Aerosol Optical Depth",
                "mean_value": stats.get('Optical_Depth_047'),
                "unit": "dimensionless",
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "source": "modis"
            }

        except Exception as e:
            logger.error(f"Error fetching MODIS AOD data: {str(e)}")
            return None

    def detect_fire_hotspots(
        self,
        bbox: Tuple[float, float, float, float],
        days_back: int = 7
    ) -> Optional[List[Dict]]:
        """
        Detect fire hotspots using MODIS or VIIRS

        Args:
            bbox: Bounding box (min_lon, min_lat, max_lon, max_lat)
            days_back: Number of days to look back

        Returns:
            List of fire hotspot dictionaries
        """
        if not self.initialized:
            logger.error("GEE not initialized")
            return None

        try:
            min_lon, min_lat, max_lon, max_lat = bbox
            region = ee.Geometry.Rectangle([min_lon, min_lat, max_lon, max_lat])

            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)

            # Load MODIS fire data
            collection = ee.ImageCollection('MODIS/006/MOD14A1') \
                .select('FireMask') \
                .filterDate(start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')) \
                .filterBounds(region)

            # Get fire pixels
            fire_image = collection.max()

            # Sample fire locations
            fire_points = fire_image.sample(
                region=region,
                scale=1000,
                numPixels=500
            ).getInfo()

            hotspots = []
            for feature in fire_points.get('features', []):
                props = feature.get('properties', {})
                coords = feature.get('geometry', {}).get('coordinates', [])

                if props.get('FireMask', 0) > 0 and len(coords) == 2:
                    hotspots.append({
                        "longitude": coords[0],
                        "latitude": coords[1],
                        "fire_mask": props.get('FireMask'),
                        "detected": True
                    })

            return hotspots

        except Exception as e:
            logger.error(f"Error detecting fire hotspots: {str(e)}")
            return None

    def get_land_cover_change(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 5.0,
        year1: int = 2020,
        year2: int = 2023
    ) -> Optional[Dict]:
        """
        Detect land cover changes between two years

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Radius in kilometers
            year1: First year
            year2: Second year

        Returns:
            Land cover change data
        """
        if not self.initialized:
            logger.error("GEE not initialized")
            return None

        try:
            point = ee.Geometry.Point([longitude, latitude])
            region = point.buffer(radius_km * 1000)

            # Load MODIS Land Cover data
            lc1 = ee.ImageCollection('MODIS/006/MCD12Q1') \
                .filterDate(f'{year1}-01-01', f'{year1}-12-31') \
                .first() \
                .select('LC_Type1')

            lc2 = ee.ImageCollection('MODIS/006/MCD12Q1') \
                .filterDate(f'{year2}-01-01', f'{year2}-12-31') \
                .first() \
                .select('LC_Type1')

            # Calculate change
            change = lc2.subtract(lc1)

            stats = change.reduceRegion(
                reducer=ee.Reducer.frequencyHistogram(),
                geometry=region,
                scale=500
            ).getInfo()

            return {
                "latitude": latitude,
                "longitude": longitude,
                "year1": year1,
                "year2": year2,
                "changes": stats.get('LC_Type1', {}),
                "source": "modis_landcover"
            }

        except Exception as e:
            logger.error(f"Error detecting land cover change: {str(e)}")
            return None
