"""
DIGIRE API - Admin Router
Endpoints for administrative operations like scanning, discovery, and refreshing.
"""

from datetime import date, datetime
from typing import List
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Outlet
from app.schemas import (
    ScanResultResponse, RefreshResultResponse, OutletResponse,
    DiscoverySearchResponse, DiscoveredOutlet, ClaimOutletRequest, ClaimOutletResponse
)
from app.services import outlet_service, review_service, stats_service
from app.services.google_places import google_places_client

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/scan-outlets/bandung", response_model=ScanResultResponse)
async def scan_bandung_outlets(db: Session = Depends(get_db)):
    """
    Scan for Kantor Pos outlets in Bandung using Google Places API or scraper.
    Creates or updates outlets in the database.
    
    In mock mode, uses hardcoded sample data.
    In scraper mode, uses Playwright to scrape Google Maps.
    """
    result = await outlet_service.scan_bandung_outlets(db)
    return result


@router.get("/discover/bandung", response_model=DiscoverySearchResponse)
async def discover_bandung_outlets(
    query: str = "Kantor Pos Bandung"
):
    """
    Search for Kantor Pos outlets in Bandung WITHOUT saving them.
    
    Returns a list of discovered outlets that the user can then claim/select
    to add to monitoring.
    
    This endpoint does NOT modify the database - it only returns search results.
    Use POST /admin/claim-outlets to add selected outlets to monitoring.
    """
    try:
        # Search using scraper or mock with the user's query
        outlets_data = await google_places_client.search_kantor_pos_bandung(query=query)
        
        discovered = [
            DiscoveredOutlet(
                place_id=o.get("place_id", ""),
                name=o.get("name", "Unknown"),
                address=o.get("address"),
                rating=o.get("rating"),
                total_reviews=o.get("total_reviews"),
                latitude=o.get("latitude"),
                longitude=o.get("longitude"),
                url=o.get("url"),
                category=o.get("category", "Kantor Pos")
            )
            for o in outlets_data
        ]
        
        return DiscoverySearchResponse(
            success=True,
            query=query,
            total_found=len(discovered),
            outlets=discovered,
            message=f"Found {len(discovered)} outlets matching '{query}'"
        )
        
    except Exception as e:
        return DiscoverySearchResponse(
            success=False,
            query=query,
            total_found=0,
            outlets=[],
            message=f"Search failed: {str(e)}"
        )


@router.post("/claim-outlets", response_model=ClaimOutletResponse)
async def claim_outlets(
    request: ClaimOutletRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Add selected outlets to monitoring.
    
    Takes a list of outlets from the discovery search and adds them to the database.
    Outlets that already exist (by place_id) will be updated instead.
    After claiming, automatically fetches reviews in the background.
    """
    claimed = []
    new_outlet_ids = []
    
    # Import DailyOutletStats locally to avoid circular imports if any
    from app.models import DailyOutletStats
    
    for outlet_data in request.outlets:
        # Check if outlet already exists
        existing = db.query(Outlet).filter(
            Outlet.place_id == outlet_data.place_id
        ).first()
        
        target_outlet = None
        
        if existing:
            # Update existing outlet
            existing.name = outlet_data.name
            existing.address = outlet_data.address
            existing.latitude = outlet_data.latitude
            existing.longitude = outlet_data.longitude
            existing.updated_at = datetime.utcnow()
            # Update URL if provided
            if hasattr(outlet_data, 'url') and outlet_data.url:
                existing.google_maps_url = outlet_data.url
            
            target_outlet = existing
        else:
            # Create new outlet with URL from discovery
            new_outlet = Outlet(
                place_id=outlet_data.place_id,
                name=outlet_data.name,
                address=outlet_data.address,
                city="Bandung",
                province="Jawa Barat",
                latitude=outlet_data.latitude,
                longitude=outlet_data.longitude,
                google_maps_url=getattr(outlet_data, 'url', None)  # Save URL to database
            )
                
            db.add(new_outlet)
            db.flush() # Flush to get ID
            
            target_outlet = new_outlet
            new_outlet_ids.append((new_outlet.id, new_outlet.google_maps_url))
        
        # Create or update initial DailyOutletStats so data appears immediately
        today = date.today()
        daily_stat = db.query(DailyOutletStats).filter(
            DailyOutletStats.outlet_id == target_outlet.id,
            DailyOutletStats.date == today
        ).first()
        
        if not daily_stat:
            daily_stat = DailyOutletStats(
                outlet_id=target_outlet.id,
                date=today,
                total_reviews=outlet_data.total_reviews or 0,
                avg_rating=outlet_data.rating or 0.0,
                new_reviews=0
            )
            db.add(daily_stat)
        
        db.commit()
        db.refresh(target_outlet)
        
        claimed.append(OutletResponse(
            id=target_outlet.id,
            place_id=target_outlet.place_id,
            name=target_outlet.name,
            branch_code=target_outlet.branch_code,
            address=target_outlet.address,
            city=target_outlet.city,
            province=target_outlet.province,
            latitude=target_outlet.latitude,
            longitude=target_outlet.longitude,
            avg_rating=outlet_data.rating,
            total_reviews=outlet_data.total_reviews or 0,
            last_review_time=None,
            created_at=target_outlet.created_at,
            updated_at=target_outlet.updated_at
        ))
    
    # Schedule background task to fetch reviews for new outlets
    if new_outlet_ids:
        background_tasks.add_task(_fetch_reviews_for_new_outlets, new_outlet_ids)
    
    return ClaimOutletResponse(
        success=True,
        message=f"Successfully claimed {len(claimed)} outlets. Reviews will be fetched shortly.",
        claimed_count=len(claimed),
        outlets=claimed
    )


async def _fetch_reviews_for_new_outlets(outlet_ids: List[tuple]):
    """Background task to fetch reviews for newly claimed outlets."""
    import logging
    from app.database import SessionLocal
    from app.models import Review
    
    logger = logging.getLogger(__name__)
    db = SessionLocal()
    
    try:
        for outlet_id, outlet_url in outlet_ids:
            try:
                outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
                if not outlet:
                    continue
                
                logger.info(f"Fetching reviews for {outlet.name}...")
                
                # Fetch reviews using stored Google Maps URL from database
                reviews_data = await google_places_client.get_place_reviews(
                    outlet.place_id,
                    outlet.google_maps_url  # Use URL from database, not parameter
                )
                
                if reviews_data:
                    for review_data in reviews_data:
                        review_id = review_data.get('review_id_external')
                        if not review_id:
                            continue
                        
                        # Check if review already exists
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
                    
                    db.commit()
                    
                    # Update stats
                    stats_service.calculate_and_save_daily_stats(db, outlet_id)
                    logger.info(f"✓ Fetched {len(reviews_data)} reviews for {outlet.name}")
                    
            except Exception as e:
                logger.error(f"Failed to fetch reviews for outlet {outlet_id}: {str(e)}")
                continue
                
    finally:
        db.close()



@router.post("/refresh-reviews", response_model=RefreshResultResponse)
async def refresh_all_reviews(db: Session = Depends(get_db)):
    """
    Fetch latest reviews for all outlets and update daily stats.
    This is the manual trigger for the daily refresh job.
    """
    outlets = outlet_service.get_all_outlets(db)
    
    new_reviews_total = 0
    stats_updated = 0
    
    for outlet in outlets:
        # Fetch new reviews
        _, new_count = await review_service.fetch_reviews_for_outlet(db, outlet)
        new_reviews_total += new_count
        
        # Compute stats for today
        stats_service.compute_daily_stats_for_outlet(db, outlet, date.today())
        stats_updated += 1
    
    return RefreshResultResponse(
        success=True,
        message=f"Refreshed {len(outlets)} outlets. {new_reviews_total} new reviews found.",
        outlets_processed=len(outlets),
        new_reviews_added=new_reviews_total,
        stats_updated=stats_updated
    )


@router.post("/compute-stats/{outlet_id}")
async def compute_outlet_stats(
    outlet_id: str,
    db: Session = Depends(get_db)
):
    """Manually compute stats for a specific outlet."""
    outlet = outlet_service.get_outlet_by_id(db, outlet_id)
    
    if not outlet:
        return {"success": False, "message": "Outlet not found"}
    
    stats = stats_service.compute_daily_stats_for_outlet(db, outlet, date.today())
    
    return {
        "success": True,
        "outlet_id": outlet_id,
        "date": str(stats.date),
        "avg_rating": stats.avg_rating,
        "total_reviews": stats.total_reviews,
        "new_reviews": stats.new_reviews
    }
