import asyncio
import logging
from app.services.google_places import google_places_client

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:%(name)s:%(message)s'
)

async def test_review_scraping():
    url = "https://www.google.com/maps/place/Kantor+Pos+Gresik/@-7.1642148,112.642314,17z/data=!3m1!4b1!4m6!3m5!1s0x2dd80069b55567f9:0xd211c0b639e02277!8m2!3d-7.1642148!4d112.642314!16s%2Fg%2F1hm2z5xgh?entry=ttu"
    
    print("=" * 60)
    print(f"Testing review scraping for URL:")
    print(url)
    print("=" * 60)
    
    reviews = await google_places_client.get_place_reviews("test_place_id", url)
    
    print(f"\n{'=' * 60}")
    print(f"✅ Result: {len(reviews)} reviews scraped")
    print(f"{'=' * 60}")
    
    if reviews:
        for i, review in enumerate(reviews[:5], 1):
            print(f"{i}. {review.get('author_name', 'Unknown')}: {review.get('rating')}*")
            print(f"   {review.get('text', 'No text')[:100]}...")
    else:
        print("No reviews found!")

if __name__ == "__main__":
    asyncio.run(test_review_scraping())
