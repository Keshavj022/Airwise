import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Pollution API
export const pollutionAPI = {
  getCurrentPollution: (latitude, longitude, radius = 10) =>
    api.get('/pollution/current', { params: { latitude, longitude, radius_km: radius } }),

  analyzePollution: (latitude, longitude) =>
    api.post('/pollution/analyze', null, { params: { latitude, longitude } }),

  getAnalysis: (analysisId) =>
    api.get(`/pollution/analysis/${analysisId}`),

  getHistory: (latitude, longitude, radius = 10, days = 7) =>
    api.get('/pollution/history', { params: { latitude, longitude, radius_km: radius, days } }),

  getCityPollution: (cityName) =>
    api.get(`/pollution/city/${cityName}`),
};

// Incidents API
export const incidentsAPI = {
  reportIncident: (formData) =>
    api.post('/incidents/report', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),

  listIncidents: (params = {}) =>
    api.get('/incidents/list', { params }),

  getIncident: (incidentId) =>
    api.get(`/incidents/${incidentId}`),

  getNearbyIncidents: (latitude, longitude, radius = 10) =>
    api.get('/incidents/nearby/list', { params: { latitude, longitude, radius_km: radius } }),

  verifyIncident: (incidentId) =>
    api.post(`/incidents/${incidentId}/verify`),

  resolveIncident: (incidentId) =>
    api.post(`/incidents/${incidentId}/resolve`),

  identifyHotspots: (params = {}) =>
    api.get('/incidents/hotspots/identify', { params }),
};

// Carpool API
export const carpoolAPI = {
  createRequest: (requestData) =>
    api.post('/carpool/request', requestData),

  getRequest: (requestId) =>
    api.get(`/carpool/request/${requestId}`),

  findMatches: (requestId, maxResults = 10) =>
    api.get(`/carpool/matches/${requestId}`, { params: { max_results: maxResults } }),

  acceptMatch: (requestId, matchedRequestId) =>
    api.post('/carpool/match/accept', null, { params: { request_id: requestId, matched_request_id: matchedRequestId } }),

  completeCarpool: (matchId) =>
    api.post(`/carpool/match/${matchId}/complete`),

  listActiveRequests: (limit = 50) =>
    api.get('/carpool/active/list', { params: { limit } }),

  cancelRequest: (requestId) =>
    api.delete(`/carpool/request/${requestId}`),
};

// Analytics API
export const analyticsAPI = {
  getDashboardStats: (params = {}) =>
    api.get('/analytics/dashboard/stats', { params }),

  getIncidentBreakdown: (params = {}) =>
    api.get('/analytics/incidents/breakdown', { params }),

  getPollutionTrends: (params = {}) =>
    api.get('/analytics/pollution/trends', { params }),

  getCarpoolImpact: (days = 30) =>
    api.get('/analytics/carpool/impact', { params: { days } }),

  getPollutionSources: (params = {}) =>
    api.get('/analytics/pollution/sources', { params }),

  getHeatmapData: (params = {}) =>
    api.get('/analytics/heatmap/data', { params }),
};

// Satellite API
export const satelliteAPI = {
  getNo2Data: (latitude, longitude, radius = 10, daysBack = 7) =>
    api.get('/satellite/no2', { params: { latitude, longitude, radius_km: radius, days_back: daysBack } }),

  getAerosolData: (latitude, longitude, radius = 10, daysBack = 7) =>
    api.get('/satellite/aerosol', { params: { latitude, longitude, radius_km: radius, days_back: daysBack } }),

  getAodData: (latitude, longitude, radius = 10, daysBack = 30) =>
    api.get('/satellite/aod', { params: { latitude, longitude, radius_km: radius, days_back: daysBack } }),

  detectFireHotspots: (minLat, minLon, maxLat, maxLon, daysBack = 7) =>
    api.get('/satellite/fire-hotspots', { params: { min_lat: minLat, min_lon: minLon, max_lat: maxLat, max_lon: maxLon, days_back: daysBack } }),

  getLandCoverChange: (latitude, longitude, radius = 5, year1 = 2020, year2 = 2023) =>
    api.get('/satellite/land-cover-change', { params: { latitude, longitude, radius_km: radius, year1, year2 } }),

  listObservations: (limit = 100) =>
    api.get('/satellite/observations/list', { params: { limit } }),
};

export default api;
