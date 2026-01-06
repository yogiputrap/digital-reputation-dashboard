# DIGIRE – Digital Reputation Dashboard

**Digital Reputation monitoring system for Pos Indonesia**

Track Google Maps ratings and reviews for Kantor Pos outlets in Bandung, Indonesia.

![DIGIRE Dashboard](https://via.placeholder.com/800x400?text=DIGIRE+Dashboard)

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn

### 1. Start Backend

```bash
cd backend

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run (mock mode by default)
uvicorn app.main:app --reload --port 8000
```

### 2. Start Frontend

```bash
cd frontend

# Setup
npm install

# Run
npm run dev
```

### 3. Initialize Demo Data

Open `http://localhost:3000` and click the **🔄 Refresh** button to:
- Scan mock Kantor Pos outlets
- Generate sample reviews
- Compute daily statistics

## 📁 Project Structure

```
Digital Reputation/
├── backend/              # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── api/          # REST endpoints
│   │   ├── services/     # Business logic
│   │   ├── jobs/         # Background jobs
│   │   ├── models.py     # Database models
│   │   └── main.py       # FastAPI app
│   └── requirements.txt
│
└── frontend/             # Next.js + Tailwind
    ├── src/
    │   ├── app/          # Pages
    │   ├── components/   # UI components
    │   └── lib/          # API client
    └── package.json
```

## 🎨 Brand Colors

- **Delft Blue** `#22325E` - Professionalism & Integrity
- **Cinnabar** `#ED482C` - Connectivity & Growth

## 📊 Features

### Dashboard Overview
- Total outlets monitored
- New reviews today
- Average rating (Bandung-wide)
- 14-day trend chart
- Top 5 outlets by rating
- Alerts for negative reviews

### Outlet Management
- Search and filter outlets
- Per-outlet statistics
- 30-day rating trends
- Review sentiment breakdown

### Daily Refresh Job
```bash
cd backend
python -m app.jobs.daily_refresh
```

## 🔧 Configuration

### Backend (.env)
```env
USE_MOCK_DATA=true          # Demo mode
GOOGLE_API_KEY=xxx          # For production
DATABASE_URL=postgresql://...
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📖 API Documentation

Swagger UI available at: `http://localhost:8000/docs`

## 📜 License

© Pos Indonesia - Digital Reputation Initiative
