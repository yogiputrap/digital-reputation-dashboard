"""
DIGIRE Daily Refresh Job
Script to fetch reviews and compute daily stats for all outlets.

Usage:
    python -m app.jobs.daily_refresh

Can be scheduled via cron:
    0 6 * * * cd /path/to/backend && python -m app.jobs.daily_refresh
"""

import asyncio
import logging
from datetime import date, timedelta

from app.database import SessionLocal, init_db
from app.services import outlet_service, review_service, stats_service
from app.config import get_settings

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("digire.daily_refresh")

settings = get_settings()


async def daily_refresh_job():
    """
    Main daily refresh job.
    
    1. For each outlet, fetch latest reviews from Google Places
    2. Store new reviews in the database
    3. Compute and upsert daily stats for each outlet
    """
    logger.info("=" * 50)
    logger.info("🚀 DIGIRE Daily Refresh Job Starting...")
    logger.info(f"📍 Mock Mode: {settings.use_mock_data}")
    logger.info(f"📅 Date: {date.today()}")
    logger.info("=" * 50)
    
    # Initialize database
    init_db()
    db = SessionLocal()
    
    try:
        # Get all outlets
        outlets = outlet_service.get_all_outlets(db)
        logger.info(f"📊 Found {len(outlets)} outlets to process")
        
        if len(outlets) == 0:
            logger.warning("⚠️ No outlets found. Run scan first:")
            logger.warning("   POST /admin/scan-outlets/bandung")
            return
        
        total_new_reviews = 0
        
        for i, outlet in enumerate(outlets, 1):
            logger.info(f"\n[{i}/{len(outlets)}] Processing: {outlet.name}")
            
            # Fetch new reviews
            total_fetched, new_count = await review_service.fetch_reviews_for_outlet(db, outlet)
            logger.info(f"  📥 Fetched {total_fetched} reviews, {new_count} new")
            total_new_reviews += new_count
            
            # Compute daily stats for today
            stats = stats_service.compute_daily_stats_for_outlet(db, outlet, date.today())
            logger.info(f"  📈 Stats: rating={stats.avg_rating:.2f}, total={stats.total_reviews}, new={stats.new_reviews}")
            
            # Also compute stats for the last 30 days if this is first run
            if stats.total_reviews > 0 and stats.date == date.today():
                logger.info("  🔄 Backfilling historical stats...")
                for days_ago in range(1, 31):
                    past_date = date.today() - timedelta(days=days_ago)
                    stats_service.compute_daily_stats_for_outlet(db, outlet, past_date)
        
        logger.info("\n" + "=" * 50)
        logger.info("✅ Daily Refresh Job Completed!")
        logger.info(f"📊 Outlets processed: {len(outlets)}")
        logger.info(f"📝 New reviews added: {total_new_reviews}")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"❌ Error during daily refresh: {e}")
        raise
    finally:
        db.close()


def run():
    """Entry point for the daily refresh job."""
    asyncio.run(daily_refresh_job())


if __name__ == "__main__":
    run()
