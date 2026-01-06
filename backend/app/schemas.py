"""
DIGIRE Pydantic Schemas
Request/Response models for API endpoints.
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field


# ============ Outlet Schemas ============

class OutletBase(BaseModel):
    """Base outlet schema."""
    place_id: str
    name: str
    branch_code: Optional[str] = None
    address: Optional[str] = None
    city: str
    province: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class OutletCreate(OutletBase):
    """Schema for creating an outlet."""
    pass


class OutletResponse(OutletBase):
    """Schema for outlet response with computed stats."""
    id: str
    avg_rating: Optional[float] = None
    total_reviews: int = 0
    last_review_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class OutletListResponse(BaseModel):
    """Schema for outlet list response."""
    outlets: List[OutletResponse]
    total: int


class OutletDetailResponse(OutletResponse):
    """Schema for outlet detail with reviews."""
    reviews: List["ReviewResponse"] = []


# ============ Review Schemas ============

class ReviewBase(BaseModel):
    """Base review schema."""
    author_name: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    text: Optional[str] = None
    language: Optional[str] = None
    review_time: Optional[datetime] = None


class ReviewCreate(ReviewBase):
    """Schema for creating a review."""
    outlet_id: str
    review_id_external: Optional[str] = None


class ReviewResponse(ReviewBase):
    """Schema for review response."""
    id: str
    outlet_id: str
    review_id_external: Optional[str] = None
    fetched_at: datetime
    is_new: bool
    
    class Config:
        from_attributes = True


# ============ Daily Stats Schemas ============

class DailyStatsBase(BaseModel):
    """Base daily stats schema."""
    date: date
    total_reviews: int
    new_reviews: int
    avg_rating: float
    positive_reviews: int
    neutral_reviews: int
    negative_reviews: int
    sentiment_score: Optional[float] = None


class DailyStatsResponse(DailyStatsBase):
    """Schema for daily stats response."""
    id: str
    outlet_id: str
    
    class Config:
        from_attributes = True


class OutletStatsTimeSeriesResponse(BaseModel):
    """Schema for outlet stats time series."""
    outlet_id: str
    outlet_name: str
    from_date: date
    to_date: date
    data: List[DailyStatsBase]


# ============ Overview Schemas ============

class TopOutletItem(BaseModel):
    """Schema for top outlet item."""
    id: str
    name: str
    avg_rating: float
    total_reviews: int
    new_reviews: int = 0


class AlertOutletItem(BaseModel):
    """Schema for alert outlet item (negative reviews)."""
    id: str
    name: str
    new_negatives_today: int
    avg_rating: float


class OverviewDailyResponse(BaseModel):
    """Schema for daily overview response."""
    date: date
    number_of_outlets: int
    new_reviews_today: int
    avg_rating_today: float
    top_5_outlets_by_rating: List[TopOutletItem]
    top_5_outlets_by_negative_reviews: List[AlertOutletItem]


class DailyTrendItem(BaseModel):
    """Schema for daily trend item."""
    date: date
    new_reviews: int
    avg_rating: float


class OverviewTrendResponse(BaseModel):
    """Schema for overview trend response."""
    from_date: date
    to_date: date
    data: List[DailyTrendItem]


# ============ Admin Schemas ============

class ScanResultResponse(BaseModel):
    """Schema for outlet scan result."""
    success: bool
    message: str
    new_outlets: int
    updated_outlets: int
    total_outlets: int


class RefreshResultResponse(BaseModel):
    """Schema for review refresh result."""
    success: bool
    message: str
    outlets_processed: int
    new_reviews_added: int
    stats_updated: int


# ============ Discovery Schemas (Scraper) ============

class DiscoveredOutlet(BaseModel):
    """Schema for outlet discovered from Google Maps search."""
    place_id: str
    name: str
    address: Optional[str] = None
    rating: Optional[float] = None
    total_reviews: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    url: Optional[str] = None
    category: Optional[str] = None


class DiscoverySearchResponse(BaseModel):
    """Schema for outlet discovery search results."""
    success: bool
    query: str
    total_found: int
    outlets: List[DiscoveredOutlet]
    message: str


class ClaimOutletRequest(BaseModel):
    """Schema for claiming/adding outlets to monitoring."""
    outlets: List[DiscoveredOutlet]


class ClaimOutletResponse(BaseModel):
    """Schema for claim result."""
    success: bool
    message: str
    claimed_count: int
    outlets: List[OutletResponse]


# Update forward references
OutletDetailResponse.model_rebuild()
