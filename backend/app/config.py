"""
DIGIRE Configuration Module
Loads environment variables and provides application settings.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/digire"
    
    # Google Places API
    google_api_key: str = ""
    
    # City Configuration
    bandung_city_name: str = "Bandung"
    bandung_lat: float = -6.9175
    bandung_lng: float = 107.6191
    bandung_search_radius: int = 15000  # meters
    
    # Mock mode
    use_mock_data: bool = True
    
    # Scraper mode (use Playwright instead of Google API)
    use_scraper: bool = True
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
