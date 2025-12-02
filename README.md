# AIRWISE - Air Quality & Pollution Monitoring System

AIRWISE is a comprehensive environmental intelligence platform that combines real-time pollution monitoring, citizen reporting, AI-powered analysis, and carpooling coordination to combat air pollution.

## 🌟 Features

### 1. **Pollution Monitoring Dashboard**
- Real-time AQI data from multiple sources (OpenAQ, IQAir, WAQI)
- Interactive pollution heatmaps
- Historical trend analysis
- Source attribution using ML

### 2. **Satellite Data Integration**
- Google Earth Engine integration for NO₂, aerosols, and AOD data
- Fire hotspot detection
- Land cover change analysis
- Anomaly detection

### 3. **Citizen Reporting System**
- Report pollution incidents with images
- AI-powered image classification (ResNet50-based)
- Automatic severity assessment
- Geospatial hotspot mapping

### 4. **Carpooling System**
- Smart route matching algorithm
- Time and preference compatibility scoring
- CO₂ savings calculator
- Environmental impact tracking

### 5. **Analytics & Insights**
- Pollution source breakdown
- Incident type distribution
- Carpool impact metrics
- Authority dashboard for incident management

## 📁 Project Structure

```
AQI/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── models/         # Database models & schemas
│   │   ├── ml/             # ML models
│   │   ├── services/       # Business logic & integrations
│   │   ├── utils/          # Utility functions
│   │   ├── config.py       # Configuration
│   │   ├── database.py     # Database setup
│   │   └── main.py         # FastAPI app
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment variables template
│
├── frontend/               # React Frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── utils/          # Utility functions
│   │   ├── App.jsx         # Main app component
│   │   └── main.jsx        # Entry point
│   ├── package.json        # Node dependencies
│   └── vite.config.js      # Vite configuration
│
└── README.md               # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+ with PostGIS extension
- Redis 6+
- Google Earth Engine API access
- API keys for OpenAQ, IQAir, and WAQI

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up PostgreSQL with PostGIS:**
   ```sql
   CREATE DATABASE airwise;
   \c airwise
   CREATE EXTENSION postgis;
   ```

6. **Run the backend:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The API will be available at `http://localhost:8000`
   API documentation at `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Create environment file:**
   ```bash
   echo "VITE_API_URL=http://localhost:8000/api" > .env
   ```

4. **Run the development server:**
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:3000`

## 🔑 API Keys Setup

### 1. Google Earth Engine
- Create a service account at [Google Cloud Console](https://console.cloud.google.com/)
- Enable Earth Engine API
- Download service account key JSON
- Set `GOOGLE_APPLICATION_CREDENTIALS` path in `.env`

### 2. OpenAQ API
- Sign up at [OpenAQ](https://openaq.org/)
- Get API key
- Set `OPENAQ_API_KEY` in `.env`

### 3. IQAir API
- Sign up at [IQAir](https://www.iqair.com/air-pollution-data-api)
- Get API key
- Set `IQAIR_API_KEY` in `.env`

### 4. WAQI API
- Sign up at [WAQI](https://aqicn.org/data-platform/token/)
- Get API token
- Set `WAQI_API_KEY` in `.env`

## 🗄️ Database Schema

### Key Tables:
- `pollution_timeseries` - Historical pollution data
- `satellite_observations` - Satellite data records
- `pollution_incidents` - Citizen-reported incidents
- `pollution_analysis` - AI analysis results
- `carpool_requests` - Carpool ride requests
- `carpool_matches` - Matched carpool trips
- `co2_savings` - Environmental impact tracking

## 🤖 Machine Learning Models

### 1. Incident Image Classifier
- **Model:** ResNet50 (pre-trained, fine-tuned)
- **Classes:** Garbage burning, road dust, vehicle emissions, industrial smoke, etc.
- **Location:** `backend/app/ml/incident_classifier.py`

### 2. Pollution Source Analyzer
- **Model:** RandomForest + Gradient Boosting
- **Purpose:** Identify primary pollution sources
- **Location:** `backend/app/ml/pollution_analyzer.py`

## 📊 API Endpoints

### Pollution
- `GET /api/pollution/current` - Current pollution data
- `POST /api/pollution/analyze` - Analyze pollution sources
- `GET /api/pollution/history` - Historical data

### Incidents
- `POST /api/incidents/report` - Report incident
- `GET /api/incidents/list` - List incidents
- `GET /api/incidents/hotspots/identify` - Identify hotspots

### Carpool
- `POST /api/carpool/request` - Create carpool request
- `GET /api/carpool/matches/{id}` - Find matches
- `POST /api/carpool/match/accept` - Accept match

### Analytics
- `GET /api/analytics/dashboard/stats` - Dashboard statistics
- `GET /api/analytics/pollution/trends` - Pollution trends
- `GET /api/analytics/carpool/impact` - Carpool impact

### Satellite
- `GET /api/satellite/no2` - NO₂ data from Sentinel-5P
- `GET /api/satellite/aerosol` - Aerosol index
- `GET /api/satellite/fire-hotspots` - Fire detection

## 🎨 Frontend Technologies

- **Framework:** React 18 + Vite
- **Styling:** TailwindCSS
- **Maps:** Leaflet + React-Leaflet
- **Charts:** Chart.js + Recharts
- **HTTP Client:** Axios
- **Routing:** React Router v6

## 🔒 Security Considerations

- All API endpoints validate input data
- Image uploads are size-limited (10MB)
- SQL injection prevention via ORM (SQLAlchemy)
- CORS configured for specific origins
- Environment variables for sensitive data

## 📈 Performance Optimizations

- Redis caching for frequently accessed data
- Database indexing on commonly queried fields
- Pagination for large datasets
- Lazy loading for frontend components
- Image optimization for uploads

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📝 Development Notes

### Adding New Features

1. **Backend:** Create route in `app/api/routes/`
2. **Frontend:** Create page in `src/pages/` and component in `src/components/`
3. **API Integration:** Add service function in `src/services/api.js`

### Training ML Models

The incident classifier uses pre-trained ResNet50. To fine-tune:

1. Prepare labeled dataset
2. Update training script in `backend/app/ml/train_classifier.py`
3. Train and save model weights
4. Update model path in config

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is part of the AIRWISE initiative for environmental monitoring and pollution reduction.

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🙏 Acknowledgments

- OpenAQ, IQAir, and WAQI for air quality data
- Google Earth Engine for satellite data
- OpenStreetMap for mapping data
- Pre-trained models from PyTorch

---

**Built with ❤️ for a cleaner environment**
