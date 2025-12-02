import httpx
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class OpenAQService:
    """Service for fetching air quality data from OpenAQ API"""

    BASE_URL = "https://api.openaq.org/v2"

    def __init__(self):
        self.api_key = settings.OPENAQ_API_KEY
        self.headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }

    async def get_latest_measurements(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 25.0,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get latest air quality measurements near a location

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Search radius in kilometers
            limit: Maximum number of results

        Returns:
            List of measurement dictionaries
        """
        try:
            params = {
                "coordinates": f"{latitude},{longitude}",
                "radius": int(radius_km * 1000),  # Convert to meters
                "limit": limit,
                "order_by": "datetime",
                "sort": "desc"
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/latest",
                    params=params,
                    headers=self.headers
                )
                response.raise_for_status()

                data = response.json()
                return data.get("results", [])

        except httpx.HTTPError as e:
            logger.error(f"OpenAQ API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error fetching OpenAQ data: {str(e)}")
            return []

    async def get_measurements_by_city(
        self,
        city: str,
        country: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get air quality measurements for a specific city

        Args:
            city: City name
            country: Country code (optional)
            limit: Maximum number of results

        Returns:
            List of measurement dictionaries
        """
        try:
            params = {
                "city": city,
                "limit": limit,
                "order_by": "datetime",
                "sort": "desc"
            }

            if country:
                params["country"] = country

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/latest",
                    params=params,
                    headers=self.headers
                )
                response.raise_for_status()

                data = response.json()
                return data.get("results", [])

        except httpx.HTTPError as e:
            logger.error(f"OpenAQ API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error fetching OpenAQ data: {str(e)}")
            return []

    async def get_locations(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 25.0
    ) -> List[Dict]:
        """
        Get monitoring locations near a point

        Args:
            latitude: Location latitude
            longitude: Location longitude
            radius_km: Search radius in kilometers

        Returns:
            List of location dictionaries
        """
        try:
            params = {
                "coordinates": f"{latitude},{longitude}",
                "radius": int(radius_km * 1000)
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/locations",
                    params=params,
                    headers=self.headers
                )
                response.raise_for_status()

                data = response.json()
                return data.get("results", [])

        except httpx.HTTPError as e:
            logger.error(f"OpenAQ API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error fetching OpenAQ locations: {str(e)}")
            return []

    def parse_measurement(self, measurement: Dict) -> Dict:
        """
        Parse OpenAQ measurement into standardized format

        Args:
            measurement: Raw measurement dictionary

        Returns:
            Standardized measurement dictionary
        """
        try:
            coordinates = measurement.get("coordinates", {})

            return {
                "latitude": coordinates.get("latitude"),
                "longitude": coordinates.get("longitude"),
                "parameter": measurement.get("parameter"),
                "value": measurement.get("value"),
                "unit": measurement.get("unit"),
                "timestamp": measurement.get("date", {}).get("utc"),
                "location": measurement.get("location"),
                "city": measurement.get("city"),
                "country": measurement.get("country"),
                "source": "openaq"
            }
        except Exception as e:
            logger.error(f"Error parsing OpenAQ measurement: {str(e)}")
            return {}
