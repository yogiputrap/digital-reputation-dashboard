"""
DIGIRE Review Service
Handles review fetching, storage, and retrieval.
"""

from typing import List, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import Outlet, Review
from app.schemas import ReviewResponse
from app.services.google_places import google_places_client


async def fetch_reviews_for_outlet(db: Session, outlet: Outlet) -> Tuple[int, int]:
    """
    Fetch latest reviews for an outlet from Google Places API.
    Stores only new reviews (not previously seen).
    
    Returns:
        Tuple of (total_fetched, new_reviews_added)
    """
    # Fetch reviews from API
    reviews_data = await google_places_client.get_place_reviews(outlet.place_id)
    
    new_count = 0
    
    for review_data in reviews_data:
        external_id = review_data.get("review_id_external")
        
        # Check if review already exists
        existing = None
        if external_id:
            existing = db.query(Review).filter(
                Review.review_id_external == external_id
            ).first()
        
        if not existing:
            # Parse review time
            review_time = None
            if review_data.get("review_time"):
                try:
                    review_time = datetime.fromisoformat(review_data["review_time"])
                except (ValueError, TypeError):
                    review_time = datetime.utcnow()
            
            # Create new review
            new_review = Review(
                outlet_id=outlet.id,
                review_id_external=external_id,
                author_name=review_data.get("author_name"),
                rating=review_data.get("rating", 3),
                text=review_data.get("text"),
                language=review_data.get("language"),
                review_time=review_time,
                fetched_at=datetime.utcnow(),
                is_new=True
            )
            db.add(new_review)
            new_count += 1
    
    db.commit()
    
    return len(reviews_data), new_count


def get_outlet_reviews(
    db: Session,
    outlet_id: str,
    skip: int = 0,
    limit: int = 50
) -> List[ReviewResponse]:
    """Get reviews for an outlet, ordered by review time (newest first)."""
    reviews = db.query(Review).filter(
        Review.outlet_id == outlet_id
    ).order_by(desc(Review.review_time)).offset(skip).limit(limit).all()
    
    return [
        ReviewResponse(
            id=r.id,
            outlet_id=r.outlet_id,
            review_id_external=r.review_id_external,
            author_name=r.author_name,
            rating=r.rating,
            text=r.text,
            language=r.language,
            review_time=r.review_time,
            fetched_at=r.fetched_at,
            is_new=r.is_new
        )
        for r in reviews
    ]


def mark_reviews_as_seen(db: Session, outlet_id: str) -> int:
    """Mark all reviews for an outlet as not new."""
    count = db.query(Review).filter(
        Review.outlet_id == outlet_id,
        Review.is_new == True
    ).update({"is_new": False})
    db.commit()
    return count


def get_reviews_by_date(
    db: Session,
    outlet_id: str,
    date: datetime.date
) -> List[Review]:
    """Get reviews for an outlet on a specific date."""
    from datetime import datetime, timedelta
    
    start = datetime.combine(date, datetime.min.time())
    end = start + timedelta(days=1)
    
    return db.query(Review).filter(
        Review.outlet_id == outlet_id,
        Review.review_time >= start,
        Review.review_time < end
    ).all()
