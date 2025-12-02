# AIRWISE - Quick Start Guide

## 🚀 Get Up and Running in 5 Minutes

### Prerequisites Check
```bash
# Check Python version (need 3.9+)
python3 --version

# Check Node.js version (need 18+)
node --version

# Check PostgreSQL
psql --version

# Check Redis
redis-cli --version
```

### 1. Database Setup (2 minutes)
```bash
# Start PostgreSQL
brew services start postgresql  # macOS
# OR
sudo service postgresql start   # Linux

# Create database
psql postgres -c "CREATE DATABASE airwise;"
psql airwise -c "CREATE EXTENSION postgis;"

# Start Redis
brew services start redis  # macOS
# OR
sudo service redis-server start  # Linux
```

### 2. Backend Setup (2 minutes)
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your API keys
nano .env

# Run backend
uvicorn app.main:app --reload
```

**Backend running at:** http://localhost:8000
**API Docs at:** http://localhost:8000/docs

### 3. Frontend Setup (1 minute)
```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Create .env
echo "VITE_API_URL=http://localhost:8000/api" > .env

# Run frontend
npm run dev
```

**Frontend running at:** http://localhost:3000

---

## 🔑 Minimal .env Configuration

### Backend `.env` (minimum required):
```env
DATABASE_URL=postgresql://username:password@localhost:5432/airwise
REDIS_URL=redis://localhost:6379/0

# Optional but recommended for full functionality:
OPENAQ_API_KEY=your_key_here
IQAIR_API_KEY=your_key_here
WAQI_API_KEY=your_key_here
GOOGLE_APPLICATION_CREDENTIALS=/path/to/gee-key.json
```

---

## ✅ Quick Test

### Test Backend:
```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy","version":"1.0.0"}`

### Test Frontend:
Open browser: http://localhost:3000

---

## 🐛 Quick Fixes

### Port in Use
```bash
# Kill process on port 8000
lsof -i :8000
kill -9 <PID>

# Kill process on port 3000
lsof -i :3000
kill -9 <PID>
```

### Database Error
```bash
# Recreate database
psql postgres -c "DROP DATABASE airwise;"
psql postgres -c "CREATE DATABASE airwise;"
psql airwise -c "CREATE EXTENSION postgis;"
```

### Module Not Found (Backend)
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### npm Errors (Frontend)
```bash
rm -rf node_modules package-lock.json
npm install
```

---

## 📁 Project Structure Quick View

```
AQI/
├── backend/
│   ├── app/
│   │   ├── api/routes/      ← API endpoints
│   │   ├── models/          ← Database models
│   │   ├── ml/              ← ML models
│   │   ├── services/        ← Business logic
│   │   └── main.py          ← Entry point
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── components/      ← React components
    │   ├── pages/           ← Page components
    │   ├── services/        ← API calls
    │   └── App.jsx          ← Main app
    └── package.json
```

---

## 🎯 Key URLs

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Main website |
| Backend | http://localhost:8000 | API root |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Health Check | http://localhost:8000/health | API status |

---

## 📚 Next Steps

1. ✅ System is running
2. 📖 Read [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed setup
3. 📖 Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for project overview
4. 📖 Read [README.md](README.md) for full documentation
5. 🎨 Start developing!

---

## 🆘 Still Having Issues?

1. Check both terminal outputs for errors
2. Verify PostgreSQL and Redis are running
3. Ensure ports 3000 and 8000 are free
4. Check Python and Node versions
5. Review SETUP_GUIDE.md troubleshooting section

---

**You're all set! Happy coding! 🚀**
