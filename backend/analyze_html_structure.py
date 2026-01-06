"""
HTML Structure Analyzer for Google Maps Reviews
This script will dump the actual HTML structure after clicking reviews
to help identify correct selectors.
"""
import asyncio
import logging
from playwright.async_api import async_playwright

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def analyze_reviews_html():
    """Analyze Google Maps review HTML structure."""
    
    url = "https://www.google.com/maps/place/Kantor+Pos+Gresik/@-7.1642148,112.642314,17z/data=!3m1!4b1!4m6!3m5!1s0x2dd80069b55567f9:0xd211c0b639e02277!8m2!3d-7.1642148!4d112.642314!16s%2Fg%2F1hm2z5xgh?entry=ttu"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Non-headless to see what happens
        context = await browser.new_context(
            locale='id-ID',
            viewport={'width': 1280, 'height': 900}
        )
        page = await context.new_page()
        
        logger.info(f"Navigating to: {url}")
        await page.goto(url, wait_until='domcontentloaded', timeout=60000)
        await asyncio.sleep(4)
        
        # Try to click reviews
        logger.info("Looking for reviews tab...")
        reviews_tab = await page.query_selector('button[data-tab-index="1"]')
        if reviews_tab:
            logger.info("Clicking reviews tab...")
            await reviews_tab.click()
        else:
            logger.info("Trying reviews count link...")
            reviews_link = await page.query_selector('.F7nice')
            if reviews_link:
                await reviews_link.click()
        
        await asyncio.sleep(3)
        
        # Scroll to load reviews
        logger.info("Scrolling...")
        reviews_panel = await page.query_selector('[role="main"]')
        if reviews_panel:
            for i in range(3):
                await reviews_panel.evaluate('el => el.scrollTop += 500')
                await asyncio.sleep(0.5)
        
        # Dump HTML of main content area
        logger.info("\n" + "="*80)
        logger.info("DUMPING HTML STRUCTURE")
        logger.info("="*80)
        
        # Get all elements that might be reviews
        potential_containers = [
            ('div[role="article"]', 'role=article'),
            ('.jftiEf', 'class jftiEf'),  
            ('.fontBodyMedium', 'class fontBodyMedium'),
            ('div[jsaction]', 'jsaction divs'),
        ]
        
        for selector, desc in potential_containers:
            elements = await page.query_selector_all(selector)
            logger.info(f"\n{'='*60}")
            logger.info(f"Selector: {desc} - Found {len(elements)} elements")
            logger.info(f"{'='*60}")
            
            if elements and len(elements) > 0:
                # Show first 3 elements
                for i, el in enumerate(elements[:3], 1):
                    html = await el.evaluate('el => el.outerHTML')
                    # Truncate for readability
                    html_preview = html[:500] if len(html) > 500 else html
                    logger.info(f"\nElement {i}:")
                    logger.info(html_preview)
                    logger.info("...")
                    
                    # Also show text content
                    text = await el.inner_text()
                    logger.info(f"Text content: {text[:200]}")
                    logger.info("-" * 40)
        
        # Save full HTML to file for manual inspection
        full_html = await page.content()
        with open('google_maps_reviews_full.html', 'w', encoding='utf-8') as f:
            f.write(full_html)
        logger.info("\n✅ Full HTML saved to: google_maps_reviews_full.html")
        
        # Keep browser open for manual inspection
        logger.info("\nBrowser will stay open for 30 seconds for manual inspection...")
        await asyncio.sleep(30)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(analyze_reviews_html())
