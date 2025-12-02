// AQI utility functions

export const getAQICategory = (aqi) => {
  if (aqi <= 50) return 'Good';
  if (aqi <= 100) return 'Moderate';
  if (aqi <= 150) return 'Unhealthy for Sensitive Groups';
  if (aqi <= 200) return 'Unhealthy';
  if (aqi <= 300) return 'Very Unhealthy';
  return 'Hazardous';
};

export const getAQIColor = (aqi) => {
  if (aqi <= 50) return '#00e400';
  if (aqi <= 100) return '#ffff00';
  if (aqi <= 150) return '#ff7e00';
  if (aqi <= 200) return '#ff0000';
  if (aqi <= 300) return '#8f3f97';
  return '#7e0023';
};

export const getAQIColorClass = (aqi) => {
  if (aqi <= 50) return 'aqi-good';
  if (aqi <= 100) return 'aqi-moderate';
  if (aqi <= 150) return 'aqi-sensitive';
  if (aqi <= 200) return 'aqi-unhealthy';
  if (aqi <= 300) return 'aqi-very-unhealthy';
  return 'aqi-hazardous';
};

export const getAQIDescription = (aqi) => {
  if (aqi <= 50) {
    return 'Air quality is satisfactory, and air pollution poses little or no risk.';
  }
  if (aqi <= 100) {
    return 'Air quality is acceptable. However, there may be a risk for some people, particularly those who are unusually sensitive to air pollution.';
  }
  if (aqi <= 150) {
    return 'Members of sensitive groups may experience health effects. The general public is less likely to be affected.';
  }
  if (aqi <= 200) {
    return 'Some members of the general public may experience health effects; members of sensitive groups may experience more serious health effects.';
  }
  if (aqi <= 300) {
    return 'Health alert: The risk of health effects is increased for everyone.';
  }
  return 'Health warning of emergency conditions: everyone is more likely to be affected.';
};

export const getAQIRecommendations = (aqi) => {
  if (aqi <= 50) {
    return ['Enjoy outdoor activities'];
  }
  if (aqi <= 100) {
    return [
      'Sensitive individuals should limit prolonged outdoor exertion',
      'Enjoy outdoor activities'
    ];
  }
  if (aqi <= 150) {
    return [
      'Sensitive groups should reduce prolonged outdoor exertion',
      'Everyone else can enjoy normal outdoor activities'
    ];
  }
  if (aqi <= 200) {
    return [
      'Sensitive groups should avoid prolonged outdoor exertion',
      'Everyone else should limit prolonged outdoor exertion'
    ];
  }
  if (aqi <= 300) {
    return [
      'Sensitive groups should avoid all outdoor exertion',
      'Everyone else should limit outdoor exertion'
    ];
  }
  return [
    'Everyone should avoid all outdoor exertion',
    'Stay indoors with windows closed',
    'Use air purifiers if available'
  ];
};

export const getSeverityColor = (severity) => {
  const colors = {
    low: '#10b981',
    moderate: '#f59e0b',
    high: '#ef4444',
    critical: '#7e0023'
  };
  return colors[severity] || '#6b7280';
};

export const getIncidentTypeLabel = (type) => {
  const labels = {
    garbage_burning: 'Garbage Burning',
    road_dust: 'Road Dust',
    vehicle_emissions: 'Vehicle Emissions',
    industrial_smoke: 'Industrial Smoke',
    firecracker_smoke: 'Firecracker Smoke',
    construction_dust: 'Construction Dust',
    other: 'Other'
  };
  return labels[type] || type;
};

export const getIncidentTypeIcon = (type) => {
  const icons = {
    garbage_burning: '🔥',
    road_dust: '💨',
    vehicle_emissions: '🚗',
    industrial_smoke: '🏭',
    firecracker_smoke: '🎆',
    construction_dust: '🏗️',
    other: '⚠️'
  };
  return icons[type] || '⚠️';
};

export const formatNumber = (num) => {
  if (num >= 1000000) {
    return `${(num / 1000000).toFixed(1)}M`;
  }
  if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}K`;
  }
  return num.toFixed(0);
};

export const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};

export const formatDateTime = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
};
