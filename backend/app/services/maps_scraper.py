"""
DIGIRE Google Maps Scraper Service
Web scraping alternative to Google Places API using Playwright.

Flow:
1. Search "Kantor Pos Bandung" on Google Maps
2. Extract all search results
3. Return to frontend for user to claim/select outlets
4. For selected outlets, scrape reviews

DISCLAIMER: Web scraping may violate Google's ToS. Use responsibly.
"""

import asyncio
import re
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class ScrapedOutlet:
    """Scraped outlet data from Google Maps."""
    place_id: str
    name: str
    address: str
    rating: Optional[float]
    total_reviews: Optional[int]
    latitude: Optional[float]
    longitude: Optional[float]
    url: str
    category: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ScrapedReview:
    """Scraped review data from Google Maps."""
    author_name: str
    rating: int
    text: str
    relative_time: str  # e.g., "2 minggu lalu"
    review_time: Optional[datetime]
    
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        if self.review_time:
            data['review_time'] = self.review_time.isoformat()
        return data


class GoogleMapsScraper:
    """Playwright-based Google Maps scraper."""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._browser = None
        self._page = None
    
    async def __aenter__(self):
        await self._init_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._close_browser()
    
    async def _init_browser(self):
        """Initialize Playwright browser with anti-detection measures."""
        from playwright.async_api import async_playwright
        
        self._playwright = await async_playwright().start()
        
        # Anti-detection args for headless mode
        args = [
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-geolocation',
            '--disable-blink-features=AutomationControlled',  # Hide automation
            '--disable-dev-shm-usage',
            '--disable-web-security',
        ]
        
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=args
        )
        # Context will be created per-search
        self._context = None
        self._page = None
    
    async def _close_browser(self):
        """Close browser resources."""
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
    
    async def search_outlets(self, query: str = "Kantor Pos Bandung") -> List[ScrapedOutlet]:
        """
        Search Google Maps for outlets matching query.
        Returns list of scraped outlet data for user to select/claim.
        """
        logger.info(f"="*50)
        logger.info(f"Searching Google Maps for: '{query}'")
        
        # Close previous context if exists - ensures completely fresh browser state
        if self._context:
            await self._context.close()
            self._context = None
            self._page = None
        
        # Create a fresh context for this search - NO location bias, NO cookies
        self._context = await self._browser.new_context(
            locale='id-ID',
            viewport={'width': 1280, 'height': 900},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            # Deny geolocation permissions to avoid location bias
            permissions=[],
            # Clear all stored data
            storage_state=None
        )
        self._page = await self._context.new_page()
        
        # Block geolocation requests
        await self._page.route("**/*", lambda route: route.continue_() if "geolocation" not in route.request.url else route.abort())
        
        
        
        # Build the search URL with encoded query
        import urllib.parse
        encoded_query = urllib.parse.quote(query)
        
        # Determine viewport dynamically using Nominatim (OpenStreetMap)
        # This fixes the location bias issue for ANY city without hardcoding
        viewport_param = ""
        try:
            # Extract potential city name (simple heuristic: words after "kantor pos")
            # Or just use the whole query to find a location
            city_query = query.lower().replace("kantor pos", "").replace("kantorpos", "").strip()
            
            if city_query:
                logger.info(f"Resolving location for: {city_query}")
                import httpx
                
                # Use Nominatim API to get coordinates (Free, requires User-Agent)
                async with httpx.AsyncClient() as client:
                    resp = await client.get(
                        f"https://nominatim.openstreetmap.org/search?q={city_query}&format=json&limit=1",
                        headers={"User-Agent": "DigireApp/1.0"}
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        if data:
                            lat = data[0].get('lat')
                            lon = data[0].get('lon')
                            logger.info(f"Resolved {city_query} to {lat}, {lon}")
                            # Use 13z for city level zoom
                            viewport_param = f"/@{lat},{lon},13z"
        except Exception as e:
            logger.warning(f"Could not resolve location: {e}")

        if viewport_param:
            search_url = f"https://www.google.com/maps/search/{encoded_query}{viewport_param}"
        else:
            search_url = f"https://www.google.com/maps/search/{encoded_query}"
            
        logger.info(f"Navigating to: {search_url}")
        
        await self._page.goto(search_url, wait_until='domcontentloaded', timeout=60000)
        
        # Wait for results to load (Google Maps needs more time)
        await asyncio.sleep(6)
        
        # DEBUG: Take a screenshot to see what's happening
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scraper_debug_{timestamp}.png"
            await self._page.screenshot(path=filename)
            logger.info(f"Saved debug screenshot to {filename}")
        except Exception as e:
            logger.warning(f"Could not save debug screenshot: {e}")
            
        # Wait for results panel to be visible
        try:
            await self._page.wait_for_selector('div[role="feed"], .m6QErb', timeout=20000)
            logger.info("Results panel found")
        except:
            logger.warning("Results panel not found, proceeding anyway")
        
        # Verify we're on the right search by checking URL
        current_url = self._page.url
        logger.info(f"Current URL: {current_url}")
        
        # Double-check query is in URL
        if query.split()[0].lower() not in current_url.lower():
            logger.warning(f"Query '{query}' might not be in URL: {current_url}")
        
        # Scroll to load more results
        await self._scroll_results_panel()
        
        # Extract all search results
        outlets = await self._extract_search_results()
        
        logger.info(f"Found {len(outlets)} outlets for query: '{query}'")
        logger.info(f"="*50)
        return outlets
    
    async def _scroll_results_panel(self, max_scrolls: int = 8):
        """Scroll the results panel to load more results."""
        try:
            # Find the results panel
            results_panel = await self._page.query_selector('div[role="feed"]')
            if not results_panel:
                results_panel = await self._page.query_selector('.m6QErb.DxyBCb')
            
            if results_panel:
                for i in range(max_scrolls):
                    await results_panel.evaluate('el => el.scrollBy(0, 800)')
                    await asyncio.sleep(1.5)
                    logger.info(f"Scrolled {i+1}/{max_scrolls}")
        except Exception as e:
            logger.warning(f"Error scrolling results: {e}")
    
    async def _extract_search_results(self) -> List[ScrapedOutlet]:
        """Extract outlet data from search results page using JavaScript."""
        outlets = []
        
        try:
            # Use JavaScript to extract all data at once - more reliable than CSS selectors
            js_code = """
            () => {
                const results = [];
                
                // Find all result containers - they are divs with class Nv2PK
                const items = document.querySelectorAll('div.Nv2PK');
                
                items.forEach(item => {
                    try {
                        // Get the link element
                        const link = item.querySelector('a.hfpxzc');
                        if (!link) return;
                        
                        const url = link.href;
                        const name = link.getAttribute('aria-label') || '';
                        
                        // Get rating from span with role="img"
                        let rating = null;
                        const ratingEl = item.querySelector('span[role="img"]');
                        if (ratingEl) {
                            const ratingLabel = ratingEl.getAttribute('aria-label');
                            if (ratingLabel) {
                                const match = ratingLabel.match(/(\\d[,.]?\\d?)\\s*(star|bintang)/i);
                                if (match) rating = parseFloat(match[1].replace(',', '.'));
                            }
                        }
                        // Alternative: look for MW4etd class
                        if (!rating) {
                            const ratingText = item.querySelector('.MW4etd, .ZkP5Je');
                            if (ratingText) rating = parseFloat(ratingText.textContent.replace(',', '.'));
                        }
                        
                        // Get review count
                        let reviewCount = null;
                        const reviewEl = item.querySelector('.UY7F9');
                        if (reviewEl) {
                            const text = reviewEl.textContent;
                            const match = text.match(/\\(([\\d.,]+)\\)/);
                            if (match) reviewCount = parseInt(match[1].replace(/[.,]/g, ''));
                        }
                        
                        
                        // Get address - usually in W4Efsd divs
                        let address = '';
                        const possibleAddressContainers = item.querySelectorAll('.W4Efsd');
                        
                        // Iterate through all text containers to find the likely address
                        for (const container of possibleAddressContainers) {
                            const text = container.textContent.trim();
                            
                            // Skip empty, short digits (reviews), or status messages
                            if (!text || text.match(/^[\\d.,() ]+$/)) continue;
                            if (text.includes('Buka') || text.includes('Tutup') || text.includes('Open') || text.includes('Closed')) continue;
                            if (text.match(/\\d{1,2}:\\d{2}/)) continue; // Skip times like 17:00
                            if (text.includes('·')) { 
                                // Split by dot usually separates "Category · Address" or "Address · Status"
                                const parts = text.split('·');
                                for (const part of parts) {
                                    const cleanPart = part.trim();
                                    if (cleanPart.includes('Jl') || cleanPart.includes('Jalan') || cleanPart.length > 20) {
                                        address = cleanPart;
                                        break; 
                                    }
                                }
                            }
                            
                            // If we found a good address candidate containing "Jalan" or typical address format
                            if (!address && (text.includes('Jl') || text.includes('Jalan') || text.includes('No.') || text.includes(','))) {
                                address = text;
                            }
                            
                            // Fallback: If we assume the longest text block that isn't the name is the address
                            if (!address && text.length > 15 && text !== name) {
                                address = text;
                            }
                        }
                        
                        // Clean up address if it contains the category at the start
                        if (address && address.includes('Kantor Pos')) {
                             address = address.replace('Kantor Pos', '').replace(/^\\s*[·.,]\\s*/, '').trim();
                        }
                        
                        if (name && url) {
                            results.push({
                                name: name,
                                url: url,
                                rating: rating,
                                reviewCount: reviewCount,
                                address: address
                            });
                        }
                    } catch(e) {
                        console.error('Error parsing item:', e);
                    }
                });
                
                return results;
            }
            """
            
            raw_results = await self._page.evaluate(js_code)
            logger.info(f"JavaScript extracted {len(raw_results)} results")
            
            for item in raw_results:
                try:
                    url = item.get('url', '')
                    name = item.get('name', 'Unknown')
                    
                    # Extract place_id from URL
                    place_id_match = re.search(r'/maps/place/[^/]+/data=!3m1!4b1!4m[^/]+!3m[^/]+!1s([^!]+)', url)
                    if place_id_match:
                        place_id = place_id_match.group(1)
                    else:
                        place_id = f"scraped_{hash(url) % 10000000}"
                    
                    # Extract coordinates from URL
                    lat, lng = None, None
                    coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
                    if coord_match:
                        lat = float(coord_match.group(1))
                        lng = float(coord_match.group(2))
                    
                    outlet = ScrapedOutlet(
                        place_id=place_id,
                        name=name.strip(),
                        address=item.get('address', '').strip() or "Bandung Area",
                        rating=item.get('rating'),
                        total_reviews=item.get('reviewCount'),
                        latitude=lat,
                        longitude=lng,
                        url=url,
                        category="Kantor Pos"
                    )
                    outlets.append(outlet)
                    
                except Exception as e:
                    logger.warning(f"Error processing result item: {e}")
                    continue
            
            # Remove duplicates by name (since place_id might vary)
            seen_names = set()
            unique_outlets = []
            for outlet in outlets:
                normalized_name = outlet.name.lower().strip()
                if normalized_name not in seen_names:
                    seen_names.add(normalized_name)
                    unique_outlets.append(outlet)
            
            logger.info(f"Returning {len(unique_outlets)} unique outlets")
            return unique_outlets
            
        except Exception as e:
            logger.error(f"Error extracting results: {e}")
            return []
    
    async def _parse_result_item(self, element) -> Optional[ScrapedOutlet]:
        """Parse a single search result element."""
        try:
            # Get URL and extract place_id
            url = await element.get_attribute('href')
            if not url:
                return None
            
            # Extract place_id from URL
            place_id_match = re.search(r'/maps/place/[^/]+/[^/]+/([^/]+)', url)
            if place_id_match:
                place_id = place_id_match.group(1)
            else:
                # Generate a pseudo place_id from URL
                place_id = f"scraped_{hash(url) % 10000000}"
            
            # Extract name from URL first (more reliable)
            name = "Unknown"
            name_from_url = re.search(r'/maps/place/([^/]+)', url)
            if name_from_url:
                # Decode URL-encoded name
                name = name_from_url.group(1).replace('+', ' ').replace('%2C', ',')
                # Handle URL encoding
                import urllib.parse
                try:
                    name = urllib.parse.unquote(name)
                except:
                    pass
            
            # Try CSS selectors for name (may not work with current Google Maps UI)
            try:
                name_el = await element.query_selector('.qBF1Pd, .fontHeadlineSmall, .hfpxzc')
                if name_el:
                    css_name = await name_el.inner_text()
                    if css_name and css_name.strip():
                        name = css_name.strip()
            except:
                pass
            
            # Try aria-label attribute (often contains the name)
            try:
                aria_label = await element.get_attribute('aria-label')
                if aria_label and aria_label.strip():
                    name = aria_label.strip()
            except:
                pass
            
            # Extract rating
            rating = None
            rating_el = await element.query_selector('.MW4etd, .ZkP5Je')
            if rating_el:
                rating_text = await rating_el.inner_text()
                try:
                    rating = float(rating_text.replace(',', '.'))
                except:
                    pass
            
            # Extract review count
            total_reviews = None
            reviews_el = await element.query_selector('.UY7F9, .HypWnf')
            if reviews_el:
                reviews_text = await reviews_el.inner_text()
                reviews_match = re.search(r'\(?([\d.,]+)\)?', reviews_text)
                if reviews_match:
                    try:
                        total_reviews = int(reviews_match.group(1).replace('.', '').replace(',', ''))
                    except:
                        pass
            
            # Extract address from URL structure or CSS
            address = ""
            # Try to get address from aria-label if it contains more info
            try:
                addr_el = await element.query_selector('.W4Efsd, .fontBodyMedium, .rogA2c')
                if addr_el:
                    address = await addr_el.inner_text()
                    # Clean up address
                    if '·' in address:
                        parts = address.split('·')
                        address = parts[-1].strip() if len(parts) > 1 else parts[0].strip()
            except:
                pass
            
            # If no address, try to extract from URL
            if not address and name_from_url:
                # Some URLs contain city info
                address_match = re.search(r',\s*([^/]+)(?:/|$)', url)
                if address_match:
                    address = address_match.group(1).replace('+', ' ')
            
            # Extract coordinates from URL if available
            lat, lng = None, None
            coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
            if coord_match:
                lat = float(coord_match.group(1))
                lng = float(coord_match.group(2))
            
            # Skip if name is still Unknown and we couldn't parse anything useful
            if name == "Unknown" and not rating and not address:
                return None
            
            return ScrapedOutlet(
                place_id=place_id,
                name=name.strip(),
                address=address.strip() if address else "Bandung Area",
                rating=rating,
                total_reviews=total_reviews,
                latitude=lat,
                longitude=lng,
                url=url,
                category="Kantor Pos"
            )
            
        except Exception as e:
            logger.warning(f"Error parsing result item: {e}")
            return None
    
    async def get_outlet_reviews(self, outlet_url: str, max_reviews: int = 30) -> List[ScrapedReview]:
        """
        Scrape reviews for a specific outlet.
        Must navigate to the outlet page first.
        """
        reviews = []
        
        try:
            logger.info(f"Starting review scrape for: {outlet_url}")
            
            # Ensure we have a browser context and page
            if not self._page or not self._context:
                logger.info("Creating new browser context...")
                self._context = await self._browser.new_context(
                    locale='id-ID',
                    viewport={'width': 1280, 'height': 900},
                    permissions=[],
                    storage_state=None
                )
                self._page = await self._context.new_page()
                logger.info("✓ Browser context created")
            
            # Navigate to outlet page
            logger.info(f"Navigating to outlet page...")
            await self._page.goto(outlet_url, wait_until='domcontentloaded', timeout=60000)
            await asyncio.sleep(4)
            logger.info("✓ Page loaded")
            
            # Click on reviews tab
            logger.info("Looking for reviews tab...")
            reviews_tab = await self._page.query_selector('button[data-tab-index="1"]')
            if reviews_tab:
                logger.info("✓ Found reviews tab, clicking...")
                await reviews_tab.click()
                await asyncio.sleep(2)
            else:
                logger.warning("Reviews tab not found, trying reviews count link...")
                # Try clicking on the reviews count
                reviews_link = await self._page.query_selector('.F7nice')
                if reviews_link:
                    logger.info("✓ Found reviews link, clicking...")
                    await reviews_link.click()
                    await asyncio.sleep(2)
                else:
                    logger.error("Could not find any way to open reviews!")
            
            # Scroll to load more reviews
            logger.info("Scrolling to load reviews...")
            await self._scroll_reviews_panel(max_scrolls=max_reviews // 5)
            
            # DEBUG: Take screenshot to inspect page structure
            from datetime import datetime
            screenshot_name = f"debug_reviews_{datetime.now().strftime('%H%M%S')}.png"
            await self._page.screenshot(path=screenshot_name)
            logger.info(f"📸 Debug screenshot saved: {screenshot_name}")
            
            # Extract reviews
            logger.info("Extracting reviews...")
            reviews = await self._extract_reviews()
            
            logger.info(f"✅ Scraped {len(reviews)} reviews")
            
        except Exception as e:
            import traceback
            logger.error(f"Error scraping reviews: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
        
        return reviews[:max_reviews]
    
    async def _scroll_reviews_panel(self, max_scrolls: int = 6):
        """Scroll the reviews panel to load more reviews."""
        try:
            reviews_panel = await self._page.query_selector('.m6QErb.DxyBCb.kA9KIf.dS8AEf')
            if not reviews_panel:
                reviews_panel = await self._page.query_selector('.m6QErb')
            
            if reviews_panel:
                for _ in range(max_scrolls):
                    await reviews_panel.evaluate('el => el.scrollBy(0, 1000)')
                    await asyncio.sleep(1.5)
        except Exception as e:
            logger.warning(f"Error scrolling reviews: {e}")
    
    async def _extract_reviews(self) -> List[ScrapedReview]:
        """Extract review data from the page."""
        reviews = []
        
        try:
            # Primary selector based on HTML analysis: .jftiEf
            # This is the actual review container class Google Maps uses
            selectors_to_try = [
                '.jftiEf[data-review-id]',  # Most specific - reviews with IDs
                '.jftiEf',  # Original selector - confirmed correct from HTML analysis
                'div[data-review-id]',  # Reviews by ID attribute
                'div[role="article"]',  # Semantic fallback
            ]
            
            review_elements = []
            for selector in selectors_to_try:
                logger.info(f"Trying selector: {selector}")
                elements = await self._page.query_selector_all(selector)
                logger.info(f"  → Found {len(elements)} elements")
                if elements and len(elements) >= 3:  # Need at least 3 reviews
                    logger.info(f"✓ Using {len(elements)} elements from {selector}")
                    review_elements = elements
                    break
            
            if not review_elements:
                logger.error("❌ No review elements found with any selector!")
                # Dump page HTML for debugging
                html_sample = await self._page.evaluate('document.querySelector("[role=main]")?.innerHTML.substring(0, 1000)')
                logger.error(f"HTML Sample: {html_sample}")
                return []
            
            for el in review_elements:
                try:
                    review = await self._parse_review_element(el)
                    if review:
                        reviews.append(review)
                except Exception as e:
                    logger.warning(f"Error parsing review: {e}")
                    continue
            
        except Exception as e:
            import traceback
            logger.error(f"Error extracting reviews: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
        
        return reviews
    
    async def _parse_review_element(self, element) -> Optional[ScrapedReview]:
        """Parse a single review element using semantic selectors."""
        try:
            # Get all text content from element
            full_text = await element.inner_text()
            
            # Author name - aria-label contains the name directly!
            # From HTML: <div class="jftiEf" aria-label="Fachreza Maulana">
            author_name = "Anonymous"
            aria_label = await element.get_attribute('aria-label')
            if aria_label and len(aria_label.strip()) > 2:
                author_name = aria_label.strip()
            else:
                # Fallback: try heading
                author_heading = await element.query_selector('h3')
                if author_heading:
                    author_name = await author_heading.inner_text()
            
            # Rating - look for star images or aria-label with rating
            rating = 0
            # Try to find rating from images (stars usually have alt="X stars")
            star_imgs = await element.query_selector_all('img[alt*="star"]')
            if star_imgs:
                for img in star_imgs:
                    alt = await img.get_attribute('alt')
                    if alt:
                        rating_match = re.search(r'(\d+)\s*(?:star|bintang)', alt, re.IGNORECASE)
                        if rating_match:
                            rating = int(rating_match.group(1))
                            break
            
            # If no rating from images, try aria-label
            if rating == 0:
                elements_with_aria = await element.query_selector_all('[aria-label]')
                for el in elements_with_aria:
                    aria = await el.get_attribute('aria-label')
                    if aria:
                        rating_match = re.search(r'(\d+)\s*(?:star|bintang)', aria, re.IGNORECASE)
                        if rating_match:
                            rating = int(rating_match.group(1))
                            break
            
            # Review text - usually the longest text block
            text = ""
            # Try to find span elements with substantial text
            text_elements = await element.query_selector_all('span')
            max_length = 0
            for text_el in text_elements:
                el_text = await text_el.inner_text()
                if len(el_text) > max_length and len(el_text) > 20:  # Minimum 20 chars for review text
                    text = el_text
                    max_length = len(el_text)
            
            # Relative time - look for time element or text with "ago" pattern
            relative_time = ""
            time_patterns = [r'(\d+\s+(?:second|minute|hour|day|week|month|year|detik|menit|jam|hari|minggu|bulan|tahun)s?\s+(?:ago|lalu|yang lalu))']
            for pattern in time_patterns:
                match = re.search(pattern, full_text, re.IGNORECASE)
                if match:
                    relative_time = match.group(1)
                    break
            
            # Parse relative time to approximate datetime
            review_time = self._parse_relative_time(relative_time) if relative_time else None
            
            # Only return if we have at least rating or text
            if rating > 0 or len(text) > 10:
                return ScrapedReview(
                    author_name=author_name.strip(),
                    rating=rating,
                    text=text.strip(),
                    relative_time=relative_time.strip(),
                    review_time=review_time
                )
            
            return None
            
        except Exception as e:
            logger.warning(f"Error parsing review element: {e}")
            return None
    
    def _parse_relative_time(self, relative_time: str) -> Optional[datetime]:
        """Parse relative time string to datetime."""
        now = datetime.now()
        
        # Indonesian patterns
        patterns = [
            (r'(\d+)\s*jam', lambda m: now - timedelta(hours=int(m.group(1)))),
            (r'(\d+)\s*hari', lambda m: now - timedelta(days=int(m.group(1)))),
            (r'(\d+)\s*minggu', lambda m: now - timedelta(weeks=int(m.group(1)))),
            (r'(\d+)\s*bulan', lambda m: now - timedelta(days=int(m.group(1)) * 30)),
            (r'(\d+)\s*tahun', lambda m: now - timedelta(days=int(m.group(1)) * 365)),
            # English patterns
            (r'(\d+)\s*hour', lambda m: now - timedelta(hours=int(m.group(1)))),
            (r'(\d+)\s*day', lambda m: now - timedelta(days=int(m.group(1)))),
            (r'(\d+)\s*week', lambda m: now - timedelta(weeks=int(m.group(1)))),
            (r'(\d+)\s*month', lambda m: now - timedelta(days=int(m.group(1)) * 30)),
            (r'(\d+)\s*year', lambda m: now - timedelta(days=int(m.group(1)) * 365)),
        ]
        
        for pattern, func in patterns:
            match = re.search(pattern, relative_time, re.IGNORECASE)
            if match:
                return func(match)
        
        return now  # Default to now if can't parse


# Synchronous wrapper for use in non-async contexts
def search_kantor_pos_bandung(headless: bool = True) -> List[Dict[str, Any]]:
    """
    Synchronous wrapper to search for Kantor Pos in Bandung.
    Returns list of outlet dictionaries.
    """
    async def _search():
        async with GoogleMapsScraper(headless=headless) as scraper:
            outlets = await scraper.search_outlets("Kantor Pos Bandung")
            return [o.to_dict() for o in outlets]
    
    return asyncio.run(_search())


def get_outlet_reviews(outlet_url: str, max_reviews: int = 30, headless: bool = True) -> List[Dict[str, Any]]:
    """
    Synchronous wrapper to get reviews for an outlet.
    Returns list of review dictionaries.
    """
    async def _get_reviews():
        async with GoogleMapsScraper(headless=headless) as scraper:
            reviews = await scraper.get_outlet_reviews(outlet_url, max_reviews)
            return [r.to_dict() for r in reviews]
    
    return asyncio.run(_get_reviews())
