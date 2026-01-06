"""
DIGIRE API - Overview Router
Endpoints for dashboard overview and trends.
"""

from typing import Optional
from datetime import date, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import OverviewDailyResponse, OverviewTrendResponse
from app.services import stats_service

router = APIRouter(prefix="/overview", tags=["overview"])


@router.get("/daily", response_model=OverviewDailyResponse)
async def get_daily_overview(
    target_date: Optional[date] = Query(None, alias="date", description="Date for overview (default: today)"),
    db: Session = Depends(get_db)
):
    """
    Get aggregated stats for Bandung on a specific date.
    
    Returns:
    - Number of outlets monitored
    - New reviews today
    - Average rating (weighted)
    - Top 5 outlets by rating
    - Top 5 outlets by new negative reviews (alerts)
    """
    if not target_date:
        target_date = date.today()
    
    return stats_service.get_overview_daily(db, target_date)


@router.get("/trend", response_model=OverviewTrendResponse)
async def get_overview_trend(
    from_date: Optional[date] = Query(None, description="Start date (default: 14 days ago)"),
    to_date: Optional[date] = Query(None, description="End date (default: today)"),
    db: Session = Depends(get_db)
):
    """
    Get daily trend data for Bandung over a date range.
    
    Returns time series of:
    - New reviews per day
    - Average rating per day
    """
    if not to_date:
        to_date = date.today()
    if not from_date:
        from_date = to_date - timedelta(days=14)
    
    return stats_service.get_overview_trend(db, from_date, to_date)
