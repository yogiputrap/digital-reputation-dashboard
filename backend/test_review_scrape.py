import asyncio
import logging
from app.services.google_places import google_places_client

logging.basicConfig(level=logging.INFO)

async def test_review_scraping():
    url = "https://www.google.com/maps/place/Kantor+Pos+Gresik/data=!4m7!3m6!1s0x2dd80069b55567f9:0xd211c0b639e02277!8m2!3d-7.1642148!4d112.642314!16s%2Fg%2F1hm2z5xgh!19sChIJ-WdVtWkA2C0RdyLgObbAEdI?authuser=0&hl=id&rclk=1"
    
    print(f"Testing review scraping for URL: {url}")
    reviews = await google_places_client.get_place_reviews("test_place_id", url)
    
    print(f"\n✅ Successfully scraped {len(reviews)} reviews!")
    for i, review in enumerate(reviews[:3], 1):
        print(f"{i}. {review.get('author_name')}: {review.get('rating')}*")

if __name__ == "__main__":
    asyncio.run(test_review_scraping())
