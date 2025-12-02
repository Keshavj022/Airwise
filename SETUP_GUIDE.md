# AIRWISE Setup Guide

This guide will walk you through setting up the AIRWISE project from scratch.

## 📋 Prerequisites Checklist

Before you begin, ensure you have the following installed:

- [ ] Python 3.9 or higher
- [ ] Node.js 18 or higher
- [ ] PostgreSQL 14 or higher
- [ ] Redis 6 or higher
- [ ] Git

## 🔐 Required API Keys

You'll need to obtain API keys from the following services:

1. **Google Earth Engine**
   - Sign up at: https://earthengine.google.com/
   - Create a service account in Google Cloud Console
   - Download the JSON key file

2. **OpenAQ API**
   - Sign up at: https://openaq.org/
   - Get your API key from the dashboard

3. **IQAir API**
   - Sign up at: https://www.iqair.com/air-pollution-data-api
   - Get your API key

4. **WAQI API**
   - Sign up at: https://aqicn.org/data-platform/token/
   - Get your API token

## 🚀 Step-by-Step Setup

### Step 1: Clone the Repository

```bash
cd /Users/keshav/Code/Projects/AQI
# Repository is already in place
```

### Step 2: Set Up PostgreSQL Database

1. **Install PostgreSQL with PostGIS:**

```bash
# On macOS
brew install postgresql postgis

# On Ubuntu
sudo apt-get install postgresql postgresql-contrib postgis

# On Windows
# Download from: https://www.postgresql.org/download/windows/
```

2. **Start PostgreSQL:**

```bash
# On macOS
brew services start postgresql

# On Ubuntu
sudo service postgresql start
```

3. **Create Database:**

```bash
psql postgres

# In psql:
CREATE DATABASE airwise;
\c airwise
CREATE EXTENSION postgis;
\q
```

4. **Create User (Optional):**

```sql
CREATE USER airwise_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE airwise TO airwise_user;
```

### Step 3: Set Up Redis

```bash
# On macOS
brew install redis
brew services start redis

# On Ubuntu
sudo apt-get install redis-server
sudo service redis-server start

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

### Step 4: Backend Setup

1. **Navigate to backend directory:**

```bash
cd /Users/keshav/Code/Projects/AQI/backend
```

2. **Create and activate virtual environment:**

```bash
python3 -m venv venv

# On macOS/Linux
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

3. **Install Python dependencies:**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

4. **Create `.env` file:**

```bash
cp .env.example .env
```

5. **Edit `.env` with your configuration:**

```bash
nano .env  # or use your preferred editor
```

Update the following variables:

```env
# Database
DATABASE_URL=postgresql://airwise_user:your_secure_password@localhost:5432/airwise

# Redis
REDIS_URL=redis://localhost:6379/0

# Google Earth Engine
GOOGLE_EARTH_ENGINE_PROJECT=your-gee-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/service-account-key.json

# API Keys
OPENAQ_API_KEY=your_openaq_key_here
IQAIR_API_KEY=your_iqair_key_here
WAQI_API_KEY=your_waqi_key_here

# Server
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
ENVIRONMENT=development

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
```

6. **Create uploads directory:**

```bash
mkdir -p uploads
mkdir -p ml_models/incident_classifier
mkdir -p ml_models/pollution_analyzer
```

7. **Run database migrations (create tables):**

```bash
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"
```

8. **Start the backend server:**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

9. **Test the API:**

Open your browser and go to:
- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Step 5: Frontend Setup

1. **Open a new terminal and navigate to frontend:**

```bash
cd /Users/keshav/Code/Projects/AQI/frontend
```

2. **Install Node.js dependencies:**

```bash
npm install
```

3. **Create `.env` file:**

```bash
echo "VITE_API_URL=http://localhost:8000/api" > .env
```

4. **Start the development server:**

```bash
npm run dev
```

You should see:
```
VITE v5.0.8  ready in xxx ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

5. **Open the application:**

Open your browser and go to: http://localhost:3000

## ✅ Verification Steps

### Backend Verification

1. **Check Health Endpoint:**
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

2. **Test Pollution API:**
```bash
curl "http://localhost:8000/api/pollution/current?latitude=28.6139&longitude=77.2090&radius_km=10"
```

3. **Check Database Connection:**
```bash
psql -U airwise_user -d airwise -c "SELECT COUNT(*) FROM pg_tables WHERE schemaname = 'public';"
```

Should show multiple tables created.

### Frontend Verification

1. Visit http://localhost:3000
2. You should see the AIRWISE homepage
3. Try navigating to different pages using the navbar
4. Check browser console for any errors (F12)

## 🔧 Troubleshooting

### Issue: Port Already in Use

**Backend (Port 8000):**
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>
```

**Frontend (Port 3000):**
```bash
# Find process using port 3000
lsof -i :3000

# Kill the process
kill -9 <PID>
```

### Issue: Database Connection Failed

1. Check PostgreSQL is running:
```bash
brew services list | grep postgresql
# or
sudo service postgresql status
```

2. Verify connection string in `.env`
3. Test connection manually:
```bash
psql -U airwise_user -d airwise
```

### Issue: Redis Connection Failed

```bash
# Check Redis is running
redis-cli ping

# Start Redis if not running
brew services start redis
# or
sudo service redis-server start
```

### Issue: Module Import Errors (Backend)

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: npm Install Errors (Frontend)

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Issue: GEE Authentication Failed

1. Verify service account key path in `.env`
2. Ensure the key file exists and is readable
3. Check GEE project ID is correct
4. Verify Earth Engine API is enabled in Google Cloud Console

### Issue: API Keys Not Working

1. Verify keys are correctly copied (no extra spaces)
2. Check if keys have required permissions
3. Test keys individually:

```bash
# Test WAQI
curl "https://api.waqi.info/feed/beijing/?token=YOUR_TOKEN"

# Test IQAir
curl "https://api.airvisual.com/v2/city?city=Los Angeles&state=California&country=USA&key=YOUR_KEY"
```

## 📦 Optional: Development Tools

### Install VS Code Extensions

Recommended extensions:
- Python (Microsoft)
- ESLint
- Prettier
- Tailwind CSS IntelliSense
- REST Client (for API testing)

### Database GUI Tools

- **pgAdmin**: https://www.pgadmin.org/
- **DBeaver**: https://dbeaver.io/
- **TablePlus**: https://tableplus.com/

### API Testing Tools

- **Postman**: https://www.postman.com/
- **Insomnia**: https://insomnia.rest/
- Use built-in Swagger UI at: http://localhost:8000/docs

## 🎯 Next Steps

Once everything is set up:

1. **Test Core Features:**
   - View pollution dashboard
   - Report a test incident
   - Create a carpool request
   - View analytics

2. **Explore API Documentation:**
   - Visit http://localhost:8000/docs
   - Try out different endpoints
   - Understand request/response formats

3. **Check Logs:**
   - Backend logs appear in terminal
   - Frontend logs in browser console
   - Look for any warnings or errors

4. **Start Development:**
   - Add new features
   - Customize UI components
   - Train ML models with real data

## 🆘 Getting Help

If you encounter issues:

1. Check logs in both terminals (backend and frontend)
2. Verify all services are running (PostgreSQL, Redis)
3. Ensure API keys are valid
4. Review error messages carefully
5. Check the README.md for additional information

## 🎉 Success!

If you've made it here, congratulations! Your AIRWISE system is now up and running.

You can now:
- Monitor air quality data
- Report pollution incidents
- Create and match carpools
- View analytics and insights
- Access authority dashboard

Happy coding! 🚀
