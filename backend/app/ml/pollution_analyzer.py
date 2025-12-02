from typing import Dict, List, Tuple
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class PollutionSourceAnalyzer:
    """
    Analyzes pollution data to identify primary sources and generate explanations
    Uses ML to classify pollution sources based on multiple factors
    """

    SOURCE_CLASSES = [
        "traffic",
        "industrial",
        "dust",
        "biomass_burning",
        "construction"
    ]

    def __init__(self):
        self.source_classifier = self._build_source_classifier()
        self.contribution_estimator = self._build_contribution_estimator()

    def _build_source_classifier(self):
        """Build classifier for primary pollution source"""
        # Using RandomForest for source classification
        # In production, this would be pre-trained on labeled data
        return RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )

    def _build_contribution_estimator(self):
        """Build regressor for estimating source contributions"""
        return GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )

    def analyze_pollution_sources(
        self,
        pollution_data: Dict,
        traffic_data: Dict = None,
        satellite_data: Dict = None,
        weather_data: Dict = None
    ) -> Dict:
        """
        Analyze pollution data to identify primary sources

        Args:
            pollution_data: Dictionary with pollutant concentrations
            traffic_data: Optional traffic information
            satellite_data: Optional satellite observations
            weather_data: Optional weather conditions

        Returns:
            Analysis results with source attribution
        """
        try:
            # Extract features for analysis
            features = self._extract_features(
                pollution_data,
                traffic_data,
                satellite_data,
                weather_data
            )

            # Estimate source contributions using heuristics
            # (In production, this would use trained ML models)
            contributions = self._estimate_contributions(features)

            # Identify primary source
            primary_source = max(contributions.items(), key=lambda x: x[1])[0]

            # Generate explanation
            explanation = self._generate_explanation(
                pollution_data,
                primary_source,
                contributions
            )

            # Generate recommendations
            recommendations = self._generate_recommendations(
                primary_source,
                contributions,
                pollution_data
            )

            return {
                "primary_source": primary_source,
                "source_contributions": contributions,
                "pollution_level": self._get_pollution_level(pollution_data),
                "explanation": explanation,
                "recommendations": recommendations,
                "confidence_score": self._calculate_confidence(contributions)
            }

        except Exception as e:
            logger.error(f"Error analyzing pollution sources: {str(e)}")
            return self._get_default_analysis()

    def _extract_features(
        self,
        pollution_data: Dict,
        traffic_data: Dict,
        satellite_data: Dict,
        weather_data: Dict
    ) -> Dict:
        """Extract features for ML analysis"""
        features = {}

        # Pollution ratios (useful indicators)
        if pollution_data.get('no2') and pollution_data.get('pm25'):
            features['no2_pm25_ratio'] = pollution_data['no2'] / max(pollution_data['pm25'], 1)

        if pollution_data.get('so2') and pollution_data.get('pm25'):
            features['so2_pm25_ratio'] = pollution_data['so2'] / max(pollution_data['pm25'], 1)

        # Time of day (traffic patterns)
        hour = datetime.utcnow().hour
        features['is_rush_hour'] = 1 if (7 <= hour <= 10 or 17 <= hour <= 20) else 0
        features['hour'] = hour

        # Traffic intensity
        if traffic_data:
            features['congestion_level'] = traffic_data.get('congestion_level', 0)
            features['vehicle_count'] = traffic_data.get('vehicle_count', 0)

        # Satellite indicators
        if satellite_data:
            features['no2_tropospheric'] = satellite_data.get('no2_tropospheric', 0)
            features['aerosol_optical_depth'] = satellite_data.get('aerosol_optical_depth', 0)

        # Weather conditions
        if weather_data:
            features['wind_speed'] = weather_data.get('wind_speed', 0)
            features['humidity'] = weather_data.get('humidity', 0)
            features['temperature'] = weather_data.get('temperature', 0)

        return features

    def _estimate_contributions(self, features: Dict) -> Dict[str, float]:
        """
        Estimate contribution from each source
        Uses heuristic rules (can be replaced with ML model)
        """
        contributions = {source: 0.0 for source in self.SOURCE_CLASSES}

        # Traffic contribution (based on NO2 and rush hour)
        traffic_score = 0.3
        if features.get('is_rush_hour', 0) == 1:
            traffic_score += 0.2
        if features.get('congestion_level', 0) > 0.5:
            traffic_score += 0.2
        if features.get('no2_pm25_ratio', 0) > 0.5:
            traffic_score += 0.1
        contributions['traffic'] = min(traffic_score, 1.0)

        # Industrial contribution (based on SO2 ratio)
        industrial_score = 0.2
        if features.get('so2_pm25_ratio', 0) > 0.3:
            industrial_score += 0.4
        contributions['industrial'] = min(industrial_score, 1.0)

        # Dust contribution (based on PM10/PM2.5 ratio and wind)
        dust_score = 0.2
        if features.get('wind_speed', 0) > 5:
            dust_score += 0.3
        contributions['dust'] = min(dust_score, 1.0)

        # Biomass burning (AOD and PM2.5)
        biomass_score = 0.15
        if features.get('aerosol_optical_depth', 0) > 0.5:
            biomass_score += 0.3
        contributions['biomass_burning'] = min(biomass_score, 1.0)

        # Construction
        contributions['construction'] = 0.15

        # Normalize contributions to sum to 1.0
        total = sum(contributions.values())
        if total > 0:
            contributions = {k: v/total for k, v in contributions.items()}

        return contributions

    def _get_pollution_level(self, pollution_data: Dict) -> str:
        """Determine overall pollution level from AQI or PM2.5"""
        aqi = pollution_data.get('aqi', 0)

        if aqi:
            if aqi <= 50:
                return "good"
            elif aqi <= 100:
                return "moderate"
            elif aqi <= 150:
                return "unhealthy_for_sensitive"
            elif aqi <= 200:
                return "unhealthy"
            elif aqi <= 300:
                return "very_unhealthy"
            else:
                return "hazardous"

        # Fallback to PM2.5
        pm25 = pollution_data.get('pm25', 0)
        if pm25 <= 12:
            return "good"
        elif pm25 <= 35:
            return "moderate"
        elif pm25 <= 55:
            return "unhealthy_for_sensitive"
        elif pm25 <= 150:
            return "unhealthy"
        elif pm25 <= 250:
            return "very_unhealthy"
        else:
            return "hazardous"

    def _generate_explanation(
        self,
        pollution_data: Dict,
        primary_source: str,
        contributions: Dict[str, float]
    ) -> str:
        """Generate human-readable explanation of pollution"""
        level = self._get_pollution_level(pollution_data)
        aqi = pollution_data.get('aqi', 'N/A')

        level_descriptions = {
            "good": "The air quality is good",
            "moderate": "Air quality is acceptable",
            "unhealthy_for_sensitive": "Air quality is unhealthy for sensitive groups",
            "unhealthy": "Air quality is unhealthy",
            "very_unhealthy": "Air quality is very unhealthy",
            "hazardous": "Air quality is hazardous"
        }

        source_descriptions = {
            "traffic": "vehicular emissions",
            "industrial": "industrial activities",
            "dust": "dust and particulate matter",
            "biomass_burning": "biomass burning or agricultural fires",
            "construction": "construction activities"
        }

        primary_desc = source_descriptions.get(primary_source, "mixed sources")
        primary_pct = int(contributions.get(primary_source, 0) * 100)

        explanation = f"{level_descriptions.get(level, 'Air quality data is available')} today (AQI: {aqi}). "
        explanation += f"The primary source of pollution is {primary_desc}, contributing approximately {primary_pct}% "
        explanation += f"of the current pollution levels. "

        # Mention secondary sources
        sorted_sources = sorted(contributions.items(), key=lambda x: x[1], reverse=True)[1:3]
        if sorted_sources:
            secondary = [f"{source_descriptions[s]} ({int(c*100)}%)" for s, c in sorted_sources if c > 0.15]
            if secondary:
                explanation += f"Other significant contributors include {', '.join(secondary)}."

        return explanation

    def _generate_recommendations(
        self,
        primary_source: str,
        contributions: Dict[str, float],
        pollution_data: Dict
    ) -> List[str]:
        """Generate actionable recommendations based on pollution sources"""
        recommendations = []
        level = self._get_pollution_level(pollution_data)

        # General recommendations based on pollution level
        if level in ["unhealthy", "very_unhealthy", "hazardous"]:
            recommendations.extend([
                "Avoid outdoor activities, especially for children and elderly",
                "Keep windows and doors closed",
                "Use air purifiers indoors if available"
            ])

        # Source-specific recommendations
        if contributions.get('traffic', 0) > 0.3:
            recommendations.extend([
                "Use public transportation or carpool to reduce vehicular emissions",
                "Avoid congested routes during peak hours",
                "Consider working from home if possible"
            ])

        if contributions.get('dust', 0) > 0.3:
            recommendations.extend([
                "Wear N95 masks when outdoors",
                "Avoid areas with ongoing construction"
            ])

        if contributions.get('industrial', 0) > 0.3:
            recommendations.extend([
                "Report excessive industrial emissions to local authorities",
                "Stay away from industrial zones"
            ])

        if contributions.get('biomass_burning', 0) > 0.3:
            recommendations.extend([
                "Report open burning incidents to authorities",
                "Avoid areas with visible smoke"
            ])

        return recommendations[:5]  # Return top 5 recommendations

    def _calculate_confidence(self, contributions: Dict[str, float]) -> float:
        """Calculate confidence score based on source contribution distribution"""
        # Higher confidence when one source dominates
        max_contribution = max(contributions.values())
        # Normalize to 0-1 range
        confidence = 0.5 + (max_contribution * 0.5)
        return round(confidence, 2)

    def _get_default_analysis(self) -> Dict:
        """Return default analysis when error occurs"""
        return {
            "primary_source": "traffic",
            "source_contributions": {source: 0.2 for source in self.SOURCE_CLASSES},
            "pollution_level": "moderate",
            "explanation": "Unable to perform detailed analysis at this time.",
            "recommendations": ["Monitor air quality updates", "Limit outdoor activities if sensitive"],
            "confidence_score": 0.3
        }

    def detect_anomaly(self, time_series_data: List[Dict]) -> Dict:
        """
        Detect anomalies in pollution time series

        Args:
            time_series_data: List of pollution measurements with timestamps

        Returns:
            Anomaly detection results
        """
        try:
            if len(time_series_data) < 7:
                return {"anomaly_detected": False, "reason": "Insufficient data"}

            # Extract values
            values = [d.get('aqi', 0) for d in time_series_data]
            values = np.array(values)

            # Calculate statistics
            mean = np.mean(values)
            std = np.std(values)

            # Detect if latest value is anomalous (>2 standard deviations)
            latest = values[-1]
            z_score = (latest - mean) / (std + 1e-6)

            is_anomaly = abs(z_score) > 2

            return {
                "anomaly_detected": is_anomaly,
                "current_value": float(latest),
                "mean_value": float(mean),
                "std_deviation": float(std),
                "z_score": float(z_score),
                "anomaly_type": "spike" if z_score > 2 else "drop" if z_score < -2 else "normal"
            }

        except Exception as e:
            logger.error(f"Error detecting anomaly: {str(e)}")
            return {"anomaly_detected": False, "error": str(e)}


# Global instance
_analyzer_instance = None


def get_pollution_analyzer() -> PollutionSourceAnalyzer:
    """Get or create pollution analyzer instance (singleton)"""
    global _analyzer_instance

    if _analyzer_instance is None:
        _analyzer_instance = PollutionSourceAnalyzer()

    return _analyzer_instance
