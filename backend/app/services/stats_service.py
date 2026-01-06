"""
DIGIRE Stats Service
Handles daily statistics computation and retrieval.
"""

from typing import List, Optional
from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.models import Outlet, Review, DailyOutletStats
from app.schemas import (
    DailyStatsResponse, DailyStatsBase, OutletStatsTimeSeriesResponse,
    OverviewDailyResponse, OverviewTrendResponse, DailyTrendItem,
    TopOutletItem, AlertOutletItem
)


def compute_daily_stats_for_outlet(db: Session, outlet: Outlet, target_date: date) -> DailyOutletStats:
    """
    Compute and upsert daily stats for an outlet on a given date.
    """
    # Get all reviews for this outlet up to target_date
    all_reviews = db.query(Review).filter(
        Review.outlet_id == outlet.id,
        Review.review_time <= datetime.combine(target_date, datetime.max.time())
    ).all()
    
    # Get reviews specifically on target_date
    start_of_day = datetime.combine(target_date, datetime.min.time())
    end_of_day = start_of_day + timedelta(days=1)
    
    today_reviews = [
        r for r in all_reviews 
        if r.review_time and start_of_day <= r.review_time < end_of_day
    ]
    
    # Calculate stats
    total_reviews = len(all_reviews)
    new_reviews = len(today_reviews)
    
    if all_reviews:
        avg_rating = sum(r.rating for r in all_reviews) / len(all_reviews)
    else:
        avg_rating = 0.0
    
    positive = sum(1 for r in all_reviews if r.rating >= 4)
    neutral = sum(1 for r in all_reviews if r.rating == 3)
    negative = sum(1 for r in all_reviews if r.rating <= 2)
    
    # Simple sentiment score based on rating distribution
    if total_reviews > 0:
        sentiment_score = (positive - negative) / total_reviews
    else:
        sentiment_score = 0.0
    
    # Upsert stats
    existing = db.query(DailyOutletStats).filter(
        DailyOutletStats.outlet_id == outlet.id,
        DailyOutletStats.date == target_date
    ).first()
    
    if existing:
        existing.total_reviews = total_reviews
        existing.new_reviews = new_reviews
        existing.avg_rating = round(avg_rating, 2)
        existing.positive_reviews = positive
        existing.neutral_reviews = neutral
        existing.negative_reviews = negative
        existing.sentiment_score = round(sentiment_score, 2)
        stats = existing
    else:
        stats = DailyOutletStats(
            outlet_id=outlet.id,
            date=target_date,
            total_reviews=total_reviews,
            new_reviews=new_reviews,
            avg_rating=round(avg_rating, 2),
            positive_reviews=positive,
            neutral_reviews=neutral,
            negative_reviews=negative,
            sentiment_score=round(sentiment_score, 2)
        )
        db.add(stats)
    
    db.commit()
    db.refresh(stats)
    
    return stats


def get_outlet_stats(
    db: Session,
    outlet_id: str,
    from_date: date,
    to_date: date
) -> OutletStatsTimeSeriesResponse:
    """Get daily stats time series for an outlet."""
    outlet = db.query(Outlet).filter(Outlet.id == outlet_id).first()
    
    if not outlet:
        return OutletStatsTimeSeriesResponse(
            outlet_id=outlet_id,
            outlet_name="Unknown",
            from_date=from_date,
            to_date=to_date,
            data=[]
        )
    
    stats = db.query(DailyOutletStats).filter(
        DailyOutletStats.outlet_id == outlet_id,
        DailyOutletStats.date >= from_date,
        DailyOutletStats.date <= to_date
    ).order_by(DailyOutletStats.date).all()
    
    data = [
        DailyStatsBase(
            date=s.date,
            total_reviews=s.total_reviews,
            new_reviews=s.new_reviews,
            avg_rating=s.avg_rating,
            positive_reviews=s.positive_reviews,
            neutral_reviews=s.neutral_reviews,
            negative_reviews=s.negative_reviews,
            sentiment_score=s.sentiment_score
        )
        for s in stats
    ]
    
    return OutletStatsTimeSeriesResponse(
        outlet_id=outlet_id,
        outlet_name=outlet.name,
        from_date=from_date,
        to_date=to_date,
        data=data
    )


def get_overview_daily(db: Session, target_date: date) -> OverviewDailyResponse:
    """Get aggregated overview stats for Bandung on a specific date."""
    # Get all outlets in Bandung
    outlets = db.query(Outlet).filter(Outlet.city.ilike("%Bandung%")).all()
    
    if not outlets:
        return OverviewDailyResponse(
            date=target_date,
            number_of_outlets=0,
            new_reviews_today=0,
            avg_rating_today=0.0,
            top_5_outlets_by_rating=[],
            top_5_outlets_by_negative_reviews=[]
        )
    
    # Get stats for all outlets on the target date
    outlet_stats = []
    for outlet in outlets:
        stats = db.query(DailyOutletStats).filter(
            DailyOutletStats.outlet_id == outlet.id,
            DailyOutletStats.date == target_date
        ).first()
        
        if stats:
            outlet_stats.append((outlet, stats))
    
    # Calculate aggregates
    total_outlets = len(outlets)
    new_reviews_today = sum(s.new_reviews for _, s in outlet_stats)
    
    if outlet_stats:
        # Weighted average by total reviews
        total_weighted = sum(s.avg_rating * s.total_reviews for _, s in outlet_stats if s.total_reviews > 0)
        total_reviews = sum(s.total_reviews for _, s in outlet_stats)
        avg_rating_today = total_weighted / total_reviews if total_reviews > 0 else 0.0
    else:
        avg_rating_today = 0.0
    
    # Top 5 by rating
    sorted_by_rating = sorted(
        outlet_stats,
        key=lambda x: (x[1].avg_rating, x[1].total_reviews),
        reverse=True
    )[:5]
    
    top_5_by_rating = [
        TopOutletItem(
            id=outlet.id,
            name=outlet.name,
            avg_rating=round(stats.avg_rating, 2),
            total_reviews=stats.total_reviews,
            new_reviews=stats.new_reviews
        )
        for outlet, stats in sorted_by_rating
    ]
    
    # Top 5 by negative reviews (for alerts)
    # Calculate new negatives today
    outlet_negatives = []
    for outlet, stats in outlet_stats:
        # Get previous day stats to calculate delta
        prev_date = target_date - timedelta(days=1)
        prev_stats = db.query(DailyOutletStats).filter(
            DailyOutletStats.outlet_id == outlet.id,
            DailyOutletStats.date == prev_date
        ).first()
        
        prev_negative = prev_stats.negative_reviews if prev_stats else 0
        new_negatives = stats.negative_reviews - prev_negative
        
        if new_negatives > 0:
            outlet_negatives.append((outlet, stats, new_negatives))
    
    sorted_by_negatives = sorted(
        outlet_negatives,
        key=lambda x: x[2],
        reverse=True
    )[:5]
    
    top_5_by_negatives = [
        AlertOutletItem(
            id=outlet.id,
            name=outlet.name,
            new_negatives_today=new_negs,
            avg_rating=round(stats.avg_rating, 2)
        )
        for outlet, stats, new_negs in sorted_by_negatives
    ]
    
    return OverviewDailyResponse(
        date=target_date,
        number_of_outlets=total_outlets,
        new_reviews_today=new_reviews_today,
        avg_rating_today=round(avg_rating_today, 2),
        top_5_outlets_by_rating=top_5_by_rating,
        top_5_outlets_by_negative_reviews=top_5_by_negatives
    )


def get_overview_trend(
    db: Session,
    from_date: date,
    to_date: date
) -> OverviewTrendResponse:
    """Get daily trend data for Bandung over a date range."""
    outlets = db.query(Outlet).filter(Outlet.city.ilike("%Bandung%")).all()
    outlet_ids = [o.id for o in outlets]
    
    data = []
    current = from_date
    
    while current <= to_date:
        # Aggregate stats for all outlets on this date
        stats = db.query(DailyOutletStats).filter(
            DailyOutletStats.outlet_id.in_(outlet_ids),
            DailyOutletStats.date == current
        ).all()
        
        new_reviews = sum(s.new_reviews for s in stats)
        
        if stats:
            total_weighted = sum(s.avg_rating * s.total_reviews for s in stats if s.total_reviews > 0)
            total_reviews = sum(s.total_reviews for s in stats)
            avg_rating = total_weighted / total_reviews if total_reviews > 0 else 0.0
        else:
            avg_rating = 0.0
        
        data.append(DailyTrendItem(
            date=current,
            new_reviews=new_reviews,
            avg_rating=round(avg_rating, 2)
        ))
        
        current += timedelta(days=1)
    
    return OverviewTrendResponse(
        from_date=from_date,
        to_date=to_date,
        data=data
    )
