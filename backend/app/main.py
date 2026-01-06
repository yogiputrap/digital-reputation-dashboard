"""
DIGIRE - Digital Reputation Dashboard
FastAPI Main Application Entry Point

Author: Pos Indonesia Digital Team
Version: 1.0.0
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.database import init_db
from app.api import outlets, overview, admin

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    # Startup
    print("🚀 DIGIRE Backend Starting...")
    print(f"📍 Mock Mode: {settings.use_mock_data}")
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("👋 DIGIRE Backend Shutting down...")


# Create FastAPI application
app = FastAPI(
    title="DIGIRE - Digital Reputation API",
    description="""
    ## Digital Reputation Dashboard API
    
    Backend API for Pos Indonesia's Digital Reputation monitoring system.
    Tracks Google Maps ratings and reviews for Kantor Pos outlets.
    
    ### Features
    - **Outlets**: List and view Kantor Pos outlet information
    - **Overview**: Aggregated dashboard statistics
    - **Admin**: Outlet scanning and review refresh operations
    
    ### Mock Mode
    When `USE_MOCK_DATA=true`, the API uses sample data for demonstration.
    """,
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(outlets.router)
app.include_router(overview.router)
app.include_router(admin.router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API info."""
    return {
        "name": "DIGIRE - Digital Reputation API",
        "version": "1.0.0",
        "status": "running",
        "mock_mode": settings.use_mock_data,
        "docs": "/docs",
        "endpoints": {
            "outlets": "/outlets",
            "overview": "/overview/daily",
            "admin_scan": "/admin/scan-outlets/bandung",
            "admin_refresh": "/admin/refresh-reviews"
        }
    }


@app.get("/health", tags=["root"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "mock_mode": settings.use_mock_data}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
