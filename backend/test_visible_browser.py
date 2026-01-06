import asyncio
import logging
from app.services.google_places import google_places_client
from app.services.maps_scraper import GoogleMapsScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:%(name)s:%(message)s'
)

async def test_non_headless():
    url = "https://www.google.com/maps/place/Kantor+Pos+Gresik/@-7.1642148,112.642314,17z/data=!3m1!4b1!4m6!3m5!1s0x2dd80069b55567f9:0xd211c0b639e02277!8m2!3d-7.1642148!4d112.642314!16s%2Fg%2F1hm2z5xgh?entry=ttu"
    
    print("="*60)
    print("Testing with headless=FALSE (visible browser)")
    print("="*60)
    
    async with GoogleMapsScraper(headless=False) as scraper:
        reviews = await scraper.get_outlet_reviews(url, max_reviews=10)
        
        print(f"\n✅ Scraped {len(reviews)} reviews")
        
        for i, review in enumerate(reviews[:5], 1):
            print(f"\n{i}. {review.author_name}: {review.rating}*")
            print(f"   {review.text[:100] if review.text else '(no text)'}...")
            print(f"   Posted: {review.relative_time}")

if __name__ == "__main__":
    asyncio.run(test_non_headless())
