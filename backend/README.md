# DIGIRE Backend

Digital Reputation Dashboard API for Pos Indonesia

## Overview

FastAPI backend for tracking Google Maps ratings and reviews for Kantor Pos outlets in Bandung, Indonesia.

## Features

- **Outlet Management**: Scan and store Kantor Pos outlets from Google Places API
- **Review Tracking**: Fetch and store Google Maps reviews
- **Daily Statistics**: Compute daily aggregated stats (ratings, review counts, sentiment)
- **Mock Mode**: Built-in demo data for testing without real API calls

## Quick Start

### 1. Setup Environment

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` file:
```env
# For demo mode (uses mock data)
USE_MOCK_DATA=true

# For production (requires Google API key)
USE_MOCK_DATA=false
GOOGLE_API_KEY=your_google_api_key_here
DATABASE_URL=postgresql://user:password@localhost:5432/digire
```

### 3. Run the Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# Or run directly
python -m app.main
```

The API will be available at `http://localhost:8000`

### 4. Initialize Demo Data

Using curl or the Swagger UI (`http://localhost:8000/docs`):

```bash
# Scan for outlets (uses mock data in mock mode)
curl -X POST http://localhost:8000/admin/scan-outlets/bandung

# Fetch reviews and compute stats
curl -X POST http://localhost:8000/admin/refresh-reviews
```

### 5. Run Daily Refresh Job

For scheduled daily updates:

```bash
python -m app.jobs.daily_refresh
```

## API Endpoints

### Outlets
- `GET /outlets` - List all outlets (with optional filters)
- `GET /outlets/{id}` - Get outlet details with reviews
- `GET /outlets/{id}/stats` - Get daily stats time series

### Overview
- `GET /overview/daily?date=YYYY-MM-DD` - Daily aggregated stats
- `GET /overview/trend` - 14-day trend data

### Admin
- `POST /admin/scan-outlets/bandung` - Scan for outlets
- `POST /admin/refresh-reviews` - Refresh all reviews

## Project Structure

```
backend/
├── app/
│   ├── api/              # FastAPI routers
│   │   ├── admin.py      # Admin endpoints
│   │   ├── outlets.py    # Outlet endpoints
│   │   └── overview.py   # Overview endpoints
│   ├── jobs/             # Background jobs
│   │   └── daily_refresh.py
│   ├── services/         # Business logic
│   │   ├── google_places.py   # Google API client (+ mock)
│   │   ├── outlet_service.py  # Outlet operations
│   │   ├── review_service.py  # Review operations
│   │   └── stats_service.py   # Stats computation
│   ├── config.py         # Settings
│   ├── database.py       # SQLAlchemy setup
│   ├── models.py         # ORM models
│   ├── schemas.py        # Pydantic schemas
│   └── main.py           # FastAPI app
├── requirements.txt
└── .env.example
```

## Database Tables

- **outlets**: Kantor Pos outlet information
- **reviews**: Individual Google Maps reviews
- **daily_outlet_stats**: Daily aggregated statistics per outlet

## Mock Mode

When `USE_MOCK_DATA=true`:
- 5 sample Kantor Pos outlets in Bandung
- 20-40 generated reviews per outlet (last 30 days)
- Realistic rating distribution (weighted toward positive)
- SQLite database for easy testing

## License

© Pos Indonesia - Digital Reputation Initiative
