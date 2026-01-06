"""
DIGIRE Google Places Service
Handles communication with Google Places API, web scraping, or mock data.

Supports multiple modes:
1. Mock mode (USE_MOCK_DATA=true) - Sample data for testing
2. Scrape mode (USE_SCRAPER=true) - Playwright web scraping (free)
3. API mode - Official Google Places API (requires key)
"""

import random
import uuid
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from app.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


# ============ Mock Data ============

MOCK_BANDUNG_OUTLETS = [
    {
        "place_id": "ChIJ_mock_kantor_pos_bandung_1",
        "name": "Kantor Pos Bandung 40000",
        "address": "Jl. Asia Afrika No.49, Braga, Kec. Sumur Bandung, Kota Bandung, Jawa Barat 40111",
        "city": "Bandung",
        "province": "Jawa Barat",
        "latitude": -6.9211,
        "longitude": 107.6095,
        "branch_code": "40000",
        "rating": 4.2,
        "total_reviews": 156,
        "url": "https://maps.google.com/mock1"
    },
    {
        "place_id": "ChIJ_mock_kantor_pos_bandung_2",
        "name": "Kantor Pos Dago",
        "address": "Jl. Ir. H. Juanda No.73, Lebakgede, Kecamatan Coblong, Kota Bandung, Jawa Barat 40132",
        "city": "Bandung",
        "province": "Jawa Barat",
        "latitude": -6.8849,
        "longitude": 107.6146,
        "branch_code": "40132",
        "rating": 4.0,
        "total_reviews": 89,
        "url": "https://maps.google.com/mock2"
    },
    {
        "place_id": "ChIJ_mock_kantor_pos_bandung_3",
        "name": "Kantor Pos Cimahi",
        "address": "Jl. Jend. H. Amir Machmud No.586, Cigugur Tengah, Kec. Cimahi Tengah, Kota Cimahi, Jawa Barat 40522",
        "city": "Bandung",
        "province": "Jawa Barat",
        "latitude": -6.8722,
        "longitude": 107.5424,
        "branch_code": "40522",
        "rating": 3.8,
        "total_reviews": 67,
        "url": "https://maps.google.com/mock3"
    },
    {
        "place_id": "ChIJ_mock_kantor_pos_bandung_4",
        "name": "Kantor Pos Buah Batu",
        "address": "Jl. Buah Batu No.183, Turangga, Kec. Lengkong, Kota Bandung, Jawa Barat 40263",
        "city": "Bandung",
        "province": "Jawa Barat",
        "latitude": -6.9391,
        "longitude": 107.6322,
        "branch_code": "40263",
        "rating": 4.5,
        "total_reviews": 203,
        "url": "https://maps.google.com/mock4"
    },
    {
        "place_id": "ChIJ_mock_kantor_pos_bandung_5",
        "name": "Kantor Pos Ujung Berung",
        "address": "Jl. A.H. Nasution No.855, Cipadung, Kec. Cibiru, Kota Bandung, Jawa Barat 40614",
        "city": "Bandung",
        "province": "Jawa Barat",
        "latitude": -6.9128,
        "longitude": 107.7151,
        "branch_code": "40614",
        "rating": 3.5,
        "total_reviews": 45,
        "url": "https://maps.google.com/mock5"
    }
]


MOCK_REVIEW_AUTHORS = [
    "Ahmad Rizki", "Dewi Sartika", "Budi Santoso", "Siti Nurhaliza", 
    "Rudi Hartono", "Ani Wijaya", "Dedi Mulyadi", "Rina Marlina",
    "Eko Prasetyo", "Fitri Handayani", "Gunawan Susilo", "Hendra Kusuma"
]

MOCK_POSITIVE_REVIEWS = [
    "Pelayanan sangat baik dan cepat. Staff ramah sekali!",
    "Pengiriman cepat sampai tujuan. Recommended!",
    "Kantor pos yang nyaman dan bersih. Petugas sangat membantu.",
    "Saya puas dengan layanan di sini. Terima kasih Pos Indonesia!",
    "Proses pengiriman mudah dan tidak ribet. Top!",
    "Antrian tertib dan petugas profesional.",
    "Lokasi strategis dan parkir luas. Sangat convenient."
]

MOCK_NEUTRAL_REVIEWS = [
    "Pelayanan standar, tidak ada yang spesial.",
    "Cukup baik, tapi bisa lebih cepat lagi.",
    "Lumayan, antrian agak panjang tapi tertib.",
    "Biasa saja, sesuai ekspektasi."
]

MOCK_NEGATIVE_REVIEWS = [
    "Antrian sangat panjang dan lama sekali.",
    "Petugas kurang ramah, perlu ditingkatkan.",
    "Paket saya tertunda beberapa hari tanpa penjelasan.",
    "Sistem sering offline, harus menunggu lama."
]


def _generate_mock_reviews(outlet_id: str, num_reviews: int = 30) -> List[Dict[str, Any]]:
    """Generate mock reviews for an outlet over the last 30 days."""
    reviews = []
    today = datetime.now()
    
    for i in range(num_reviews):
        # Random date in last 30 days
        days_ago = random.randint(0, 30)
        review_time = today - timedelta(days=days_ago, hours=random.randint(0, 23))
        
        # Weighted rating distribution (more positive than negative)
        rating_weights = [0.05, 0.10, 0.15, 0.35, 0.35]  # 1-5 stars
        rating = random.choices([1, 2, 3, 4, 5], weights=rating_weights)[0]
        
        # Select appropriate review text based on rating
        if rating >= 4:
            text = random.choice(MOCK_POSITIVE_REVIEWS)
        elif rating == 3:
            text = random.choice(MOCK_NEUTRAL_REVIEWS)
        else:
            text = random.choice(MOCK_NEGATIVE_REVIEWS)
        
        reviews.append({
            "review_id_external": f"mock_review_{outlet_id}_{uuid.uuid4().hex[:8]}",
            "author_name": random.choice(MOCK_REVIEW_AUTHORS),
            "rating": rating,
            "text": text,
            "language": "id",
            "review_time": review_time.isoformat()
        })
    
    return reviews


# ============ Google Places Client ============

class GooglePlacesClient:
    """
    Client for getting outlet and review data.
    
    Supports:
    - Mock mode (for testing)
    - Scraper mode (free, uses Playwright)
    - API mode (paid, uses Google Places API)
    """
    
    def __init__(self):
        self.api_key = settings.google_api_key
        self.use_mock = settings.use_mock_data
        self.use_scraper = getattr(settings, 'use_scraper', True)  # Default to scraper
        self.bandung_lat = settings.bandung_lat
        self.bandung_lng = settings.bandung_lng
        self.search_radius = settings.bandung_search_radius
    
    async def search_kantor_pos_bandung(self, query: str = "Kantor Pos Bandung") -> List[Dict[str, Any]]:
        """
        Search for Kantor Pos outlets.
        Returns a list of outlet data dictionaries.
        
        Args:
            query: Search query (e.g., "Kantor Pos Bandung" or "Kantor Pos Surabaya")
        """
        logger.info(f"Searching for: {query}")
        
        if self.use_mock:
            logger.info("Using MOCK mode for outlet search")
            return self._mock_search_outlets()
        
        if self.use_scraper:
            logger.info("Using SCRAPER mode for outlet search")
            return await self._scrape_search_outlets(query)
        
        # Real Google Places API call
        logger.info("Using API mode for outlet search")
        return await self._real_search_outlets(query)
    
    async def get_place_reviews(self, place_id: str, outlet_url: str = None) -> List[Dict[str, Any]]:
        """
        Fetch reviews for a specific place.
        """
        if self.use_mock:
            return self._mock_get_reviews(place_id)
        
        if self.use_scraper and outlet_url:
            return await self._scrape_get_reviews(outlet_url)
        
        return await self._real_get_reviews(place_id)
    
    def _mock_search_outlets(self) -> List[Dict[str, Any]]:
        """Return mock Kantor Pos outlets."""
        return MOCK_BANDUNG_OUTLETS
    
    def _mock_get_reviews(self, place_id: str) -> List[Dict[str, Any]]:
        """Generate mock reviews for a place."""
        seed = hash(place_id) % 10000
        random.seed(seed)
        num_reviews = random.randint(20, 40)
        random.seed()  # Reset seed
        return _generate_mock_reviews(place_id, num_reviews)
    
    async def _scrape_search_outlets(self, query: str = "Kantor Pos Bandung") -> List[Dict[str, Any]]:
        """Use Playwright to scrape Google Maps search results."""
        try:
            from app.services.maps_scraper import GoogleMapsScraper
            
            async with GoogleMapsScraper(headless=True) as scraper:
                outlets = await scraper.search_outlets(query)
                
                # Detect city from query
                city = "Unknown"
                if "bandung" in query.lower():
                    city = "Bandung"
                elif "surabaya" in query.lower():
                    city = "Surabaya"
                elif "jakarta" in query.lower():
                    city = "Jakarta"
                elif "medan" in query.lower():
                    city = "Medan"
                elif "semarang" in query.lower():
                    city = "Semarang"
                elif "yogyakarta" in query.lower() or "jogja" in query.lower():
                    city = "Yogyakarta"
                else:
                    # Try to extract city from query
                    parts = query.split()
                    if len(parts) > 2:
                        city = parts[-1].title()
                
                # Convert to expected format
                result = []
                for outlet in outlets:
                    result.append({
                        "place_id": outlet.place_id,
                        "name": outlet.name,
                        "address": outlet.address,
                        "city": city,
                        "province": "Jawa Barat" if city == "Bandung" else "Indonesia",
                        "latitude": outlet.latitude,
                        "longitude": outlet.longitude,
                        "rating": outlet.rating,
                        "total_reviews": outlet.total_reviews,
                        "url": outlet.url,
                        "category": outlet.category
                    })
                
                logger.info(f"Scraper found {len(result)} outlets for query: {query}")
                return result
                
        except Exception as e:
            logger.error(f"Scraper error: {e}")
            # Fallback to mock on error
            logger.warning("Falling back to mock data due to scraper error")
            return self._mock_search_outlets()
    
    async def _scrape_get_reviews(self, outlet_url: str) -> List[Dict[str, Any]]:
        """Use Playwright to scrape reviews from outlet page."""
        try:
            from app.services.maps_scraper import GoogleMapsScraper
            
            # Use headless=False as Google Maps blocks headless browsers
            async with GoogleMapsScraper(headless=False) as scraper:
                reviews = await scraper.get_outlet_reviews(outlet_url, max_reviews=30)
                
                # Convert to expected format
                result = []
                for review in reviews:
                    result.append({
                        "review_id_external": f"scraped_{hash(review.author_name + review.text) % 10000000}",
                        "author_name": review.author_name,
                        "rating": review.rating,
                        "text": review.text,
                        "language": "id",
                        "review_time": review.review_time  # Keep as datetime object for SQLite
                    })
                
                return result
                
        except Exception as e:
            import traceback
            logger.error(f"Error scraping reviews: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return []
    
    async def _real_search_outlets(self) -> List[Dict[str, Any]]:
        """Real implementation using Google Places API."""
        import httpx
        
        url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        params = {
            "location": f"{self.bandung_lat},{self.bandung_lng}",
            "radius": self.search_radius,
            "keyword": "Kantor Pos",
            "key": self.api_key
        }
        
        outlets = []
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            for result in data.get("results", []):
                outlets.append({
                    "place_id": result.get("place_id"),
                    "name": result.get("name"),
                    "address": result.get("vicinity"),
                    "city": "Bandung",
                    "province": "Jawa Barat",
                    "latitude": result.get("geometry", {}).get("location", {}).get("lat"),
                    "longitude": result.get("geometry", {}).get("location", {}).get("lng"),
                    "rating": result.get("rating"),
                    "total_reviews": result.get("user_ratings_total"),
                })
        
        return outlets
    
    async def _real_get_reviews(self, place_id: str) -> List[Dict[str, Any]]:
        """Real implementation using Google Places API."""
        import httpx
        
        url = "https://maps.googleapis.com/maps/api/place/details/json"
        params = {
            "place_id": place_id,
            "fields": "reviews",
            "key": self.api_key
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            reviews = []
            for review in data.get("result", {}).get("reviews", []):
                reviews.append({
                    "review_id_external": f"{place_id}_{review.get('time', '')}",
                    "author_name": review.get("author_name"),
                    "rating": review.get("rating"),
                    "text": review.get("text"),
                    "language": review.get("language"),
                    "review_time": datetime.fromtimestamp(review.get("time", 0)).isoformat()
                })
            
            return reviews


# Singleton instance
google_places_client = GooglePlacesClient()
