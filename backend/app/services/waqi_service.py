import httpx
from typing import Dict, Optional, List
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class WAQIService:
    """Service for fetching air quality data from World Air Quality Index (WAQI) API"""

    BASE_URL = "https://api.waqi.info"

    def __init__(self):
        self.api_key = settings.WAQI_API_KEY

    async def get_city_feed(self, city: str) -> Optional[Dict]:
        """
        Get air quality feed for a city

        Args:
            city: City name

        Returns:
            Air quality data dictionary
        """
        try:
            url = f"{self.BASE_URL}/feed/{city}/"
            params = {"token": self.api_key}

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "ok":
                    return data.get("data")
                return None

        except httpx.HTTPError as e:
            logger.error(f"WAQI API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching WAQI data: {str(e)}")
            return None

    async def get_geolocation_feed(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[Dict]:
        """
        Get air quality feed for a geographic location

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Air quality data dictionary
        """
        try:
            url = f"{self.BASE_URL}/feed/geo:{latitude};{longitude}/"
            params = {"token": self.api_key}

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "ok":
                    return data.get("data")
                return None

        except httpx.HTTPError as e:
            logger.error(f"WAQI API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching WAQI geolocation data: {str(e)}")
            return None

    async def search_stations(
        self,
        keyword: str
    ) -> List[Dict]:
        """
        Search for monitoring stations

        Args:
            keyword: Search keyword (city name, location, etc.)

        Returns:
            List of station dictionaries
        """
        try:
            url = f"{self.BASE_URL}/search/"
            params = {
                "token": self.api_key,
                "keyword": keyword
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "ok":
                    return data.get("data", [])
                return []

        except httpx.HTTPError as e:
            logger.error(f"WAQI API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error searching WAQI stations: {str(e)}")
            return []

    async def get_map_bounds_data(
        self,
        lat_min: float,
        lng_min: float,
        lat_max: float,
        lng_max: float
    ) -> List[Dict]:
        """
        Get all stations in a bounding box

        Args:
            lat_min: Minimum latitude
            lng_min: Minimum longitude
            lat_max: Maximum latitude
            lng_max: Maximum longitude

        Returns:
            List of station data dictionaries
        """
        try:
            url = f"{self.BASE_URL}/map/bounds/"
            params = {
                "token": self.api_key,
                "latlng": f"{lat_min},{lng_min},{lat_max},{lng_max}"
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "ok":
                    return data.get("data", [])
                return []

        except httpx.HTTPError as e:
            logger.error(f"WAQI API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error fetching WAQI map data: {str(e)}")
            return []

    def parse_feed_data(self, data: Dict) -> Dict:
        """
        Parse WAQI feed data into standardized format

        Args:
            data: Raw WAQI feed data

        Returns:
            Standardized air quality dictionary
        """
        try:
            city_data = data.get("city", {})
            iaqi = data.get("iaqi", {})
            geo = city_data.get("geo", [])

            # Extract individual pollutants
            pollutants = {}
            for pollutant in ["pm25", "pm10", "no2", "so2", "co", "o3"]:
                if pollutant in iaqi:
                    pollutants[pollutant] = iaqi[pollutant].get("v")

            return {
                "latitude": geo[0] if len(geo) > 0 else None,
                "longitude": geo[1] if len(geo) > 1 else None,
                "aqi": data.get("aqi"),
                "city": city_data.get("name"),
                "dominant_pollutant": data.get("dominentpol"),
                "timestamp": data.get("time", {}).get("iso"),
                **pollutants,
                "source": "waqi"
            }
        except Exception as e:
            logger.error(f"Error parsing WAQI data: {str(e)}")
            return {}

    def get_aqi_category(self, aqi: int) -> str:
        """
        Get AQI category from AQI value

        Args:
            aqi: AQI value

        Returns:
            AQI category string
        """
        if aqi <= 50:
            return "Good"
        elif aqi <= 100:
            return "Moderate"
        elif aqi <= 150:
            return "Unhealthy for Sensitive Groups"
        elif aqi <= 200:
            return "Unhealthy"
        elif aqi <= 300:
            return "Very Unhealthy"
        else:
            return "Hazardous"
