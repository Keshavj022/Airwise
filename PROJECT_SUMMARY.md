# AIRWISE Project - Complete Summary

## 🎯 Project Overview

**AIRWISE** is a comprehensive environmental intelligence platform that combines:
- **Real-time pollution monitoring** from satellites and ground sensors
- **AI-powered analysis** for pollution source identification
- **Citizen reporting system** with image classification
- **Smart carpooling** to reduce vehicular emissions
- **Analytics dashboards** for authorities and communities

---

## 📂 Project Structure

```
AQI/
├── backend/                         # Python FastAPI Backend
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── pollution.py     # Pollution monitoring endpoints
│   │   │       ├── incidents.py     # Citizen reporting endpoints
│   │   │       ├── carpool.py       # Carpooling endpoints
│   │   │       ├── analytics.py     # Analytics & insights
│   │   │       └── satellite.py     # Satellite data endpoints
│   │   ├── models/
│   │   │   ├── models.py           # SQLAlchemy database models
│   │   │   └── schemas.py          # Pydantic schemas
│   │   ├── ml/
│   │   │   ├── incident_classifier.py    # Image classification (ResNet50)
│   │   │   └── pollution_analyzer.py     # Pollution source analysis
│   │   ├── services/
│   │   │   ├── openaq_service.py   # OpenAQ integration
│   │   │   ├── iqair_service.py    # IQAir integration
│   │   │   ├── waqi_service.py     # WAQI integration
│   │   │   ├── gee_service.py      # Google Earth Engine
│   │   │   └── carpool_service.py  # Carpool matching logic
│   │   ├── config.py               # Configuration management
│   │   ├── database.py             # Database setup
│   │   └── main.py                 # FastAPI application
│   └── requirements.txt            # Python dependencies
│
├── frontend/                        # React Frontend
│   ├── src/
│   │   ├── components/
│   │   │   └── Navbar.jsx          # Navigation component
│   │   ├── pages/
│   │   │   ├── HomePage.jsx        # Landing page
│   │   │   ├── DashboardPage.jsx   # Pollution dashboard
│   │   │   ├── CitizenReportPage.jsx    # Incident reporting
│   │   │   ├── CarpoolPage.jsx     # Carpooling interface
│   │   │   ├── AnalyticsPage.jsx   # Analytics & insights
│   │   │   ├── AuthorityDashboardPage.jsx    # Authority view
│   │   │   └── AboutPage.jsx       # About page
│   │   ├── services/
│   │   │   └── api.js              # API integration
│   │   ├── utils/
│   │   │   └── aqiUtils.js         # Utility functions
│   │   ├── App.jsx                 # Main app component
│   │   ├── main.jsx                # Entry point
│   │   └── index.css               # Global styles
│   ├── package.json                # Node dependencies
│   ├── vite.config.js              # Vite configuration
│   └── tailwind.config.js          # Tailwind CSS config
│
├── README.md                        # Project documentation
├── SETUP_GUIDE.md                   # Detailed setup instructions
└── PROJECT_SUMMARY.md               # This file
```

---

## 🔧 Technology Stack

### Backend
- **Framework:** FastAPI (Python)
- **Database:** PostgreSQL + PostGIS (geospatial)
- **Cache:** Redis
- **ML/AI:**
  - PyTorch (ResNet50 for image classification)
  - scikit-learn (pollution source analysis)
- **APIs:**
  - Google Earth Engine (satellite data)
  - OpenAQ, IQAir, WAQI (air quality data)

### Frontend
- **Framework:** React 18 + Vite
- **Styling:** TailwindCSS
- **Maps:** Leaflet + React-Leaflet
- **Charts:** Chart.js, Recharts
- **HTTP:** Axios
- **Routing:** React Router v6

---

## 🗄️ Database Schema

### Core Tables

1. **pollution_timeseries**
   - Stores historical pollution data (AQI, PM2.5, NO₂, etc.)
   - PostGIS Point geometry for location
   - Indexed by timestamp and city

2. **satellite_observations**
   - Satellite data from Google Earth Engine
   - NO₂, aerosols, AOD measurements
   - PostGIS Polygon geometry

3. **pollution_incidents**
   - Citizen-reported incidents
   - Image URL and AI classification
   - Severity levels (low, moderate, high, critical)
   - PostGIS Point geometry

4. **pollution_analysis**
   - AI-generated pollution source analysis
   - Source contributions (traffic, industrial, etc.)
   - Human-readable explanations

5. **carpool_requests**
   - User carpool requests
   - Route geometry (PostGIS LineString)
   - Departure time and preferences

6. **carpool_matches**
   - Matched carpool trips
   - Match scores and overlap percentages
   - CO₂ savings calculations

7. **co2_savings**
   - Environmental impact tracking
   - Aggregated savings data

---

## 🤖 Machine Learning Components

### 1. Incident Image Classifier

**Purpose:** Classify pollution incident images into categories

**Architecture:**
- Base Model: ResNet50 (pre-trained on ImageNet)
- Fine-tuned with additional layers
- Output: 7 classes

**Classes:**
1. Garbage Burning
2. Road Dust
3. Vehicle Emissions
4. Industrial Smoke
5. Firecracker Smoke
6. Construction Dust
7. Other

**Implementation:** `backend/app/ml/incident_classifier.py`

**Usage:**
```python
from app.ml.incident_classifier import get_incident_classifier

classifier = get_incident_classifier()
result = classifier.classify_image("path/to/image.jpg")
# Returns: {predicted_class, confidence, top_predictions}
```

### 2. Pollution Source Analyzer

**Purpose:** Identify primary pollution sources from environmental data

**Features:**
- Multi-source attribution (traffic, industrial, dust, biomass)
- Confidence scoring
- Anomaly detection
- Natural language explanations

**Implementation:** `backend/app/ml/pollution_analyzer.py`

**Usage:**
```python
from app.ml.pollution_analyzer import get_pollution_analyzer

analyzer = get_pollution_analyzer()
result = analyzer.analyze_pollution_sources(pollution_data)
# Returns: {primary_source, contributions, explanation, recommendations}
```

---

## 🌐 API Endpoints

### Pollution Monitoring

```
GET  /api/pollution/current
     ?latitude={lat}&longitude={lon}&radius_km={radius}
     → Get current pollution data

POST /api/pollution/analyze
     ?latitude={lat}&longitude={lon}
     → Analyze pollution sources

GET  /api/pollution/history
     ?latitude={lat}&longitude={lon}&days={days}
     → Historical pollution data

GET  /api/pollution/city/{city_name}
     → City-specific pollution data
```

### Incident Reporting

```
POST /api/incidents/report
     FormData: {latitude, longitude, incident_type, image, description}
     → Report new incident

GET  /api/incidents/list
     ?city={city}&severity={severity}&limit={limit}
     → List incidents with filters

GET  /api/incidents/{incident_id}
     → Get incident details

GET  /api/incidents/nearby/list
     ?latitude={lat}&longitude={lon}&radius_km={radius}
     → Get nearby incidents

POST /api/incidents/{incident_id}/verify
     → Verify incident (authority)

GET  /api/incidents/hotspots/identify
     ?city={city}&days={days}&min_incidents={min}
     → Identify pollution hotspots
```

### Carpooling

```
POST /api/carpool/request
     → Create carpool request

GET  /api/carpool/matches/{request_id}
     → Find matching carpool requests

POST /api/carpool/match/accept
     ?request_id={id}&matched_request_id={id}
     → Accept a match

POST /api/carpool/match/{match_id}/complete
     → Complete trip and record savings

GET  /api/carpool/active/list
     → List active carpool requests
```

### Analytics

```
GET  /api/analytics/dashboard/stats
     ?city={city}&days={days}
     → Overall statistics

GET  /api/analytics/incidents/breakdown
     → Incident breakdown by type/severity

GET  /api/analytics/pollution/trends
     ?metric={aqi|pm25|no2}&days={days}
     → Pollution trends over time

GET  /api/analytics/carpool/impact
     ?days={days}
     → Carpool environmental impact

GET  /api/analytics/heatmap/data
     ?metric={aqi|pm25|incidents}&days={days}
     → Heatmap data for visualization
```

### Satellite Data

```
GET  /api/satellite/no2
     ?latitude={lat}&longitude={lon}&days_back={days}
     → NO₂ data from Sentinel-5P

GET  /api/satellite/aerosol
     → Aerosol index data

GET  /api/satellite/aod
     → Aerosol Optical Depth from MODIS

GET  /api/satellite/fire-hotspots
     ?min_lat={lat}&min_lon={lon}&max_lat={lat}&max_lon={lon}
     → Fire hotspot detection

GET  /api/satellite/land-cover-change
     ?latitude={lat}&longitude={lon}&year1={year}&year2={year}
     → Land cover change analysis
```

---

## 🎨 Frontend Pages

### 1. Home Page (`/`)
- Hero section with project overview
- Live statistics (incidents, carpools, CO₂ saved)
- Feature highlights
- Call-to-action buttons

### 2. Dashboard (`/dashboard`)
- Interactive pollution heatmap
- Real-time AQI display
- Pollution trend charts
- Source breakdown

### 3. Citizen Report (`/report`)
- Image upload form
- Location picker (map)
- Incident type selection
- AI classification feedback

### 4. Carpool (`/carpool`)
- Create carpool request
- View active requests
- Find matches
- Route visualization

### 5. Analytics (`/analytics`)
- Time series charts
- Comparative analysis
- Impact metrics
- Downloadable reports

### 6. Authority Dashboard (`/authority`)
- Incident management
- Severity-based filtering
- Verification tools
- District summaries

---

## 🚀 Key Features in Detail

### 1. Real-time Pollution Monitoring

**Data Sources:**
- OpenAQ: Global air quality measurements
- IQAir: City-level AQI data
- WAQI: World Air Quality Index
- Google Earth Engine: Satellite observations

**Features:**
- Multi-source data aggregation
- Location-based queries
- Historical trend analysis
- Anomaly detection

### 2. AI-Powered Incident Classification

**How it works:**
1. User uploads image of pollution incident
2. Image is preprocessed (224x224, normalized)
3. ResNet50 model predicts incident type
4. Confidence score calculated
5. Severity automatically assigned
6. Incident added to hotspot map

**Accuracy:** Model achieves high accuracy when fine-tuned with domain-specific data

### 3. Pollution Source Attribution

**Analysis Process:**
1. Collect pollution data (AQI, PM2.5, NO₂, etc.)
2. Factor in traffic, satellite, weather data
3. Calculate feature ratios (NO₂/PM2.5, etc.)
4. Estimate contribution from each source
5. Generate human-readable explanation
6. Provide actionable recommendations

**Sources Identified:**
- Traffic emissions
- Industrial activities
- Dust (road, construction)
- Biomass burning
- Other

### 4. Smart Carpooling

**Matching Algorithm:**
1. Calculate route overlap using haversine distance
2. Check time compatibility (departure time ± flexibility)
3. Match user preferences (gender, music, smoking, etc.)
4. Calculate overall match score
5. Estimate CO₂ savings (shared distance × emission factor)

**Scoring:**
- Route overlap: 50% weight
- Time compatibility: 30% weight
- Preferences: 20% weight

**Minimum threshold:** 50% overall score

### 5. Environmental Impact Tracking

**Metrics Calculated:**
- CO₂ saved per trip (kg)
- Fuel saved (liters)
- Distance shared (km)
- Equivalent trees planted
- Cars taken off road

**Aggregation Levels:**
- Individual user
- Community
- City
- State

---

## 🔐 Security & Privacy

### Data Protection
- Passwords hashed with bcrypt (when auth is added)
- SQL injection prevention via ORM
- Input validation on all endpoints
- File upload size limits (10MB)
- API rate limiting (planned)

### Privacy Measures
- Geolocation precision control
- Option to anonymize incident reports
- No personal data in incident images
- GDPR-compliant data handling (planned)

---

## 📊 Performance Considerations

### Backend Optimizations
- Redis caching for frequently accessed data
- Database indexes on location, timestamp, city
- Pagination for large result sets
- Connection pooling (10 connections)
- Async API calls to external services

### Frontend Optimizations
- Code splitting with React.lazy
- Image lazy loading
- Debounced search inputs
- Memoized components
- Optimized bundle size with Vite

---

## 🧪 Testing Strategy

### Backend Testing
```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# API tests
pytest tests/api/
```

### Frontend Testing
```bash
# Component tests
npm test

# E2E tests
npm run e2e
```

---

## 📈 Future Enhancements

### Phase 2 Features
1. **User Authentication**
   - JWT-based authentication
   - Role-based access control
   - User profiles and history

2. **Mobile App**
   - React Native app
   - Push notifications for alerts
   - Offline mode

3. **Advanced ML Models**
   - Time series forecasting (LSTM)
   - Better incident classification
   - Pollution source tracking over time

4. **Community Features**
   - Discussion forums
   - Volunteer coordination
   - Challenge campaigns

5. **Integration Enhancements**
   - Traffic API integration
   - Weather API correlation
   - Social media sharing
   - Email alerts

6. **Authority Tools**
   - Action tracking
   - Report generation
   - Resource allocation
   - Performance metrics

---

## 🎓 Learning Resources

### For Backend Development
- FastAPI: https://fastapi.tiangolo.com/
- SQLAlchemy: https://www.sqlalchemy.org/
- PostGIS: https://postgis.net/
- PyTorch: https://pytorch.org/

### For Frontend Development
- React: https://react.dev/
- TailwindCSS: https://tailwindcss.com/
- Leaflet: https://leafletjs.com/
- Chart.js: https://www.chartjs.org/

### For Data Science
- Google Earth Engine: https://earthengine.google.com/
- Air Quality Data: https://openaq.org/
- Geospatial Analysis: https://geopandas.org/

---

## 💡 Tips for Development

1. **Always activate the virtual environment** before running backend
2. **Check logs** when debugging (both backend and frontend terminals)
3. **Use API documentation** at http://localhost:8000/docs
4. **Test APIs with Postman** or the built-in Swagger UI
5. **Monitor database queries** with pgAdmin for optimization
6. **Keep API keys secure** - never commit .env files
7. **Use git branches** for new features
8. **Write tests** as you develop features
9. **Document your code** for maintainability
10. **Ask for code review** before merging major changes

---

## 📞 Support

For issues or questions:
1. Check the SETUP_GUIDE.md for troubleshooting
2. Review API documentation at /docs
3. Check backend logs for errors
4. Verify all services are running
5. Ensure API keys are valid

---

## ✅ Project Status

**Current Status:** ✅ MVP Complete

**Completed:**
- ✅ Backend API (FastAPI)
- ✅ Database schema (PostgreSQL + PostGIS)
- ✅ API integrations (OpenAQ, IQAir, WAQI, GEE)
- ✅ ML models (incident classifier, pollution analyzer)
- ✅ Carpooling engine
- ✅ Frontend structure (React + TailwindCSS)
- ✅ Core components and pages
- ✅ Documentation

**Next Steps:**
1. Implement remaining frontend pages with full functionality
2. Add interactive maps with Leaflet
3. Create chart visualizations with Chart.js
4. Add user authentication
5. Deploy to production
6. Collect real data and fine-tune ML models

---

## 🎉 Conclusion

AIRWISE is a comprehensive platform that addresses multiple aspects of air pollution monitoring and reduction. The combination of real-time data, AI analysis, citizen engagement, and carpooling coordination creates a holistic solution for environmental challenges.

The project demonstrates:
- Full-stack web development
- API integration
- Machine learning implementation
- Geospatial data handling
- Database design
- Modern frontend development

**Built with dedication for a cleaner, healthier environment!** 🌍💚

