"""
DIGIRE Outlet Service
Handles outlet discovery, storage, and retrieval.
"""

from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.models import Outlet, Review, DailyOutletStats
from app.schemas import OutletResponse, ScanResultResponse
from app.services.google_places import google_places_client


async def scan_bandung_outlets(db: Session) -> ScanResultResponse:
    """
    Scan for Kantor Pos outlets in Bandung and store/update them.
    Returns summary of the scan operation.
    """
    # Fetch outlets from Google Places (or mock)
    outlets_data = await google_places_client.search_kantor_pos_bandung()
    
    new_count = 0
    updated_count = 0
    
    for outlet_data in outlets_data:
        existing = db.query(Outlet).filter(
            Outlet.place_id == outlet_data["place_id"]
        ).first()
        
        if existing:
            # Update existing outlet
            existing.name = outlet_data.get("name", existing.name)
            existing.address = outlet_data.get("address", existing.address)
            existing.latitude = outlet_data.get("latitude", existing.latitude)
            existing.longitude = outlet_data.get("longitude", existing.longitude)
            existing.updated_at = datetime.utcnow()
            updated_count += 1
        else:
            # Create new outlet
            new_outlet = Outlet(
                place_id=outlet_data["place_id"],
                name=outlet_data.get("name", "Unknown"),
                branch_code=outlet_data.get("branch_code"),
                address=outlet_data.get("address"),
                city=outlet_data.get("city", "Bandung"),
                province=outlet_data.get("province", "Jawa Barat"),
                latitude=outlet_data.get("latitude"),
                longitude=outlet_data.get("longitude")
            )
            db.add(new_outlet)
            new_count += 1
    
    db.commit()
    
    total = db.query(Outlet).count()
    
    return ScanResultResponse(
        success=True,
        message=f"Scan completed. {new_count} new outlets added, {updated_count} updated.",
        new_outlets=new_count,
        updated_outlets=updated_count,
        total_outlets=total
    )


def get_outlets(
    db: Session,
    city: Optional[str] = None,
    search: Optional[str] = None,
    min_rating: Optional[float] = None,
    skip: int = 0,
    limit: int = 100
) -> List[OutletResponse]:
    """
    Get list of outlets with optional filters.
    Includes computed stats (avg_rating, total_reviews, last_review_time).
    """
    query = db.query(Outlet)
    
    # Apply filters
    if city:
        query = query.filter(Outlet.city.ilike(f"%{city}%"))
    
    if search:
        query = query.filter(
            (Outlet.name.ilike(f"%{search}%")) | 
            (Outlet.address.ilike(f"%{search}%"))
        )
    
    outlets = query.offset(skip).limit(limit).all()
    
    # Compute stats for each outlet
    result = []
    for outlet in outlets:
        # Get latest stats
        latest_stats = db.query(DailyOutletStats).filter(
            DailyOutletStats.outlet_id == outlet.id
        ).order_by(desc(DailyOutletStats.date)).first()
        
        # Get last review time
        last_review = db.query(Review).filter(
            Review.outlet_id == outlet.id
        ).order_by(desc(Review.review_time)).first()
        
        avg_rating = latest_stats.avg_rating if latest_stats else None
        total_reviews = latest_stats.total_reviews if latest_stats else 0
        last_review_time = last_review.review_time if last_review else None
        
        # Apply min_rating filter if set
        if min_rating and (avg_rating is None or avg_rating < min_rating):
            continue
        
        result.append(OutletResponse(
            id=outlet.id,
            place_id=outlet.place_id,
            name=outlet.name,
            branch_code=outlet.branch_code,
            address=outlet.address,
            city=outlet.city,
            province=outlet.province,
            latitude=outlet.latitude,
            longitude=outlet.longitude,
            avg_rating=avg_rating,
            total_reviews=total_reviews,
            last_review_time=last_review_time,
            created_at=outlet.created_at,
            updated_at=outlet.updated_at
        ))
    
    return result


def get_outlet_by_id(db: Session, outlet_id: str) -> Optional[Outlet]:
    """Get a single outlet by ID."""
    return db.query(Outlet).filter(Outlet.id == outlet_id).first()


def get_all_outlets(db: Session) -> List[Outlet]:
    """Get all outlets (for batch processing)."""
    return db.query(Outlet).all()


def get_outlet_count(db: Session, city: Optional[str] = None) -> int:
    """Get total count of outlets."""
    query = db.query(Outlet)
    if city:
        query = query.filter(Outlet.city.ilike(f"%{city}%"))
    return query.count()
