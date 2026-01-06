"""
DIGIRE API - Outlets Router
Endpoints for outlet listing and details.
"""

import logging
from typing import Optional
from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    OutletResponse, OutletListResponse, OutletDetailResponse,
    OutletStatsTimeSeriesResponse, ReviewResponse
)
from app.services import outlet_service, review_service, stats_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/outlets", tags=["outlets"])


@router.get("", response_model=OutletListResponse)
async def list_outlets(
    city: Optional[str] = Query(None, description="Filter by city name"),
    search: Optional[str] = Query(None, description="Search by name or address"),
    min_rating: Optional[float] = Query(None, ge=1, le=5, description="Minimum average rating"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get list of outlets with optional filters.
    Returns outlet info with current stats (avg_rating, total_reviews).
    """
    outlets = outlet_service.get_outlets(
        db, 
        city=city, 
        search=search, 
        min_rating=min_rating,
        skip=skip,
        limit=limit
    )
    
    total = outlet_service.get_outlet_count(db, city=city)
    
    return OutletListResponse(outlets=outlets, total=total)


@router.get("/{outlet_id}", response_model=OutletDetailResponse)
async def get_outlet(
    outlet_id: str,
    db: Session = Depends(get_db)
):
    """Get outlet details with latest reviews."""
    outlet = outlet_service.get_outlet_by_id(db, outlet_id)
    
    if not outlet:
        raise HTTPException(status_code=404, detail="Outlet not found")
    
    # Get reviews
    reviews = review_service.get_outlet_reviews(db, outlet_id, limit=20)
    
    # Get latest stats
    from sqlalchemy import desc
    from app.models import DailyOutletStats, Review
    
    latest_stats = db.query(DailyOutletStats).filter(
        DailyOutletStats.outlet_id == outlet_id
    ).order_by(desc(DailyOutletStats.date)).first()
    
    last_review = db.query(Review).filter(
        Review.outlet_id == outlet_id
    ).order_by(desc(Review.review_time)).first()
    
    return OutletDetailResponse(
        id=outlet.id,
        place_id=outlet.place_id,
        name=outlet.name,
        branch_code=outlet.branch_code,
        address=outlet.address,
        city=outlet.city,
        province=outlet.province,
        latitude=outlet.latitude,
        longitude=outlet.longitude,
        avg_rating=latest_stats.avg_rating if latest_stats else None,
        total_reviews=latest_stats.total_reviews if latest_stats else 0,
        last_review_time=last_review.review_time if last_review else None,
        created_at=outlet.created_at,
        updated_at=outlet.updated_at,
        reviews=reviews
    )


@router.get("/{outlet_id}/stats", response_model=OutletStatsTimeSeriesResponse)
async def get_outlet_stats(
    outlet_id: str,
    from_date: Optional[date] = Query(None, description="Start date (default: 30 days ago)"),
    to_date: Optional[date] = Query(None, description="End date (default: today)"),
    db: Session = Depends(get_db)
):
    """
    Get daily stats time series for an outlet.
    Returns daily avg_rating, new_reviews, total_reviews, etc.
    """
    outlet = outlet_service.get_outlet_by_id(db, outlet_id)
    
    if not outlet:
        raise HTTPException(status_code=404, detail="Outlet not found")
    
    # Default date range: last 30 days
    if not to_date:
        to_date = date.today()
    if not from_date:
        from_date = to_date - timedelta(days=30)
    
    return stats_service.get_outlet_stats(db, outlet_id, from_date, to_date)


@router.delete("/{outlet_id}")
async def delete_outlet(
    outlet_id: str,
    db: Session = Depends(get_db)
):
    """Delete an outlet and all its associated reviews and stats."""
    outlet = outlet_service.get_outlet_by_id(db, outlet_id)
    
    if not outlet:
        raise HTTPException(status_code=404, detail="Outlet not found")
    
    try:
        # Delete associated records first
        from app.models import Review, DailyOutletStats
        
        # Delete reviews
        db.query(Review).filter(Review.outlet_id == outlet_id).delete()
        
        # Delete stats
        db.query(DailyOutletStats).filter(DailyOutletStats.outlet_id == outlet_id).delete()
        
        # Delete outlet
        db.delete(outlet)
        db.commit()
        
        return {
            "success": True,
            "message": f"Outlet '{outlet.name}' has been deleted successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to delete outlet: {str(e)}")


@router.post("/{outlet_id}/refresh")
async def refresh_outlet_reviews(
    outlet_id: str,
    db: Session = Depends(get_db)
):
    """Fetch latest reviews for a specific outlet from Google Maps."""
    outlet = outlet_service.get_outlet_by_id(db, outlet_id)
    
    if not outlet:
        raise HTTPException(status_code=404, detail="Outlet not found")
    
    try:
        from app.services.google_places import google_places_client
        from app.models import Review
        
        # Fetch reviews for this outlet
        # Use outlet URL if available for scraping, otherwise use place_id
        outlet_url = getattr(outlet, 'url', None)
        reviews_data = await google_places_client.get_place_reviews(outlet.place_id, outlet_url)
        
        new_reviews_count = 0
        
        if reviews_data:
            for review_data in reviews_data:
                # Check if review already exists
                review_id = review_data.get('review_id_external')
                if not review_id:
                    continue
                    
                existing = db.query(Review).filter(
                    Review.outlet_id == outlet_id,
                    Review.review_id_external == review_id
                ).first()
                
                if not existing:
                    review = Review(
                        outlet_id=outlet_id,
                        review_id_external=review_id,
                        author_name=review_data.get('author_name'),
                        rating=review_data.get('rating', 0),
                        text=review_data.get('text'),
                        language=review_data.get('language', 'id'),
                        review_time=review_data.get('review_time')
                    )
                    db.add(review)
                    new_reviews_count += 1
            
            db.commit()
            
            # Update stats
            stats_service.calculate_and_save_daily_stats(db, outlet_id)
        
        return {
            "success": True,
            "message": f"Reviews refreshed for {outlet.name}",
            "new_reviews": new_reviews_count
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to refresh reviews for outlet {outlet_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to refresh reviews: {str(e)}")

