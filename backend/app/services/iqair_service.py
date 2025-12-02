import httpx
from typing import Dict, Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class IQAirService:
    """Service for fetching air quality data from IQAir API"""

    BASE_URL = "https://api.airvisual.com/v2"

    def __init__(self):
        self.api_key = settings.IQAIR_API_KEY

    async def get_nearest_city_data(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[Dict]:
        """
        Get air quality data for nearest city

        Args:
            latitude: Location latitude
            longitude: Location longitude

        Returns:
            Air quality data dictionary
        """
        try:
            params = {
                "lat": latitude,
                "lon": longitude,
                "key": self.api_key
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/nearest_city",
                    params=params
                )
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "success":
                    return data.get("data")
                return None

        except httpx.HTTPError as e:
            logger.error(f"IQAir API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching IQAir data: {str(e)}")
            return None

    async def get_city_data(
        self,
        city: str,
        state: str,
        country: str
    ) -> Optional[Dict]:
        """
        Get air quality data for specific city

        Args:
            city: City name
            state: State name
            country: Country name

        Returns:
            Air quality data dictionary
        """
        try:
            params = {
                "city": city,
                "state": state,
                "country": country,
                "key": self.api_key
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/city",
                    params=params
                )
                response.raise_for_status()

                data = response.json()
                if data.get("status") == "success":
                    return data.get("data")
                return None

        except httpx.HTTPError as e:
            logger.error(f"IQAir API error: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching IQAir city data: {str(e)}")
            return None

    def parse_data(self, data: Dict) -> Dict:
        """
        Parse IQAir data into standardized format

        Args:
            data: Raw IQAir data dictionary

        Returns:
            Standardized air quality dictionary
        """
        try:
            current = data.get("current", {})
            pollution = current.get("pollution", {})
            weather = current.get("weather", {})
            location = data.get("location", {})

            return {
                "latitude": location.get("coordinates", [None, None])[1],
                "longitude": location.get("coordinates", [None, None])[0],
                "city": data.get("city"),
                "state": data.get("state"),
                "country": data.get("country"),
                "aqi": pollution.get("aqius"),  # US AQI
                "main_pollutant": pollution.get("mainus"),
                "timestamp": pollution.get("ts"),
                "temperature": weather.get("tp"),
                "humidity": weather.get("hu"),
                "wind_speed": weather.get("ws"),
                "source": "iqair"
            }
        except Exception as e:
            logger.error(f"Error parsing IQAir data: {str(e)}")
            return {}
