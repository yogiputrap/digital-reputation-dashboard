"""
DIGIRE SQLAlchemy Models
Database models for outlets, reviews, and daily statistics.
"""

import uuid
from datetime import datetime, date
from sqlalchemy import (
    Column, String, Text, Float, Integer, Boolean, 
    DateTime, Date, ForeignKey, UniqueConstraint
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


def generate_uuid():
    """Generate a new UUID."""
    return str(uuid.uuid4())


class Outlet(Base):
    """Kantor Pos outlet model."""
    __tablename__ = "outlets"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    place_id = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    branch_code = Column(String(50), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=False, index=True)
    province = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    google_maps_url = Column(Text, nullable=True)  # URL for scraping reviews
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    reviews = relationship("Review", back_populates="outlet", cascade="all, delete-orphan")
    daily_stats = relationship("DailyOutletStats", back_populates="outlet", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Outlet(id={self.id}, name={self.name}, city={self.city})>"


class Review(Base):
    """Google Maps review model."""
    __tablename__ = "reviews"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    outlet_id = Column(String(36), ForeignKey("outlets.id"), nullable=False, index=True)
    review_id_external = Column(String(255), unique=True, nullable=True, index=True)
    author_name = Column(String(255), nullable=True)
    rating = Column(Integer, nullable=False)  # 1-5
    text = Column(Text, nullable=True)
    language = Column(String(10), nullable=True)
    review_time = Column(DateTime, nullable=True)  # When review was created on Google
    fetched_at = Column(DateTime, default=datetime.utcnow)  # When we fetched it
    is_new = Column(Boolean, default=True)  # Flag for first-time seen
    
    # Relationships
    outlet = relationship("Outlet", back_populates="reviews")
    
    def __repr__(self):
        return f"<Review(id={self.id}, rating={self.rating}, outlet_id={self.outlet_id})>"


class DailyOutletStats(Base):
    """Daily aggregated statistics for an outlet."""
    __tablename__ = "daily_outlet_stats"
    
    id = Column(String(36), primary_key=True, default=generate_uuid)
    outlet_id = Column(String(36), ForeignKey("outlets.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    total_reviews = Column(Integer, default=0)
    new_reviews = Column(Integer, default=0)
    avg_rating = Column(Float, default=0.0)
    positive_reviews = Column(Integer, default=0)  # rating >= 4
    neutral_reviews = Column(Integer, default=0)   # rating = 3
    negative_reviews = Column(Integer, default=0)  # rating <= 2
    sentiment_score = Column(Float, nullable=True)  # Optional sentiment from text
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Unique constraint for outlet + date
    __table_args__ = (
        UniqueConstraint('outlet_id', 'date', name='uix_outlet_date'),
    )
    
    # Relationships
    outlet = relationship("Outlet", back_populates="daily_stats")
    
    def __repr__(self):
        return f"<DailyOutletStats(outlet_id={self.outlet_id}, date={self.date}, avg_rating={self.avg_rating})>"
