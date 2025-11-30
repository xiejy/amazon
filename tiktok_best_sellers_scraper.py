"""
TikTok Shop Best Sellers Scraper - Philippines
Scrape best selling products from TikTok Shop Philippines
"""

import re
import time
from datetime import datetime
from playwright.sync_api import sync_playwright
import pandas as pd


def extract_product_id(url: str) -> str:
    """Extract product ID from URL"""
    if not url:
        return None
    # TikTok product URL pattern: /product/1234567890
    match = re.search(r'/product/(\d+)', url)
    if match:
        return match.group(1)
    return None


def clean_price(price_text: str) -> str:
    """Clean price text"""
    if not price_text:
        return None
    return price_text.strip()


def clean_number(text: str) -> str:
    """Clean number text (reviews, sales, etc.)"""
    if not text:
        return None
    match = re.search(r'[\d,.]+[KkMm]?', text)
    if match:
        return match.group()
    return text.strip()


def crawl_tiktok_best_sellers(max_scroll: int = 10, headless: bool = False):
    """
    Scrape TikTok Shop Philippines best sellers
    
    Args:
        max_scroll: Maximum number of scroll actions
        headless: Whether to use headless mode
    
    Returns:
        list: List of product data
    """
    print("=" * 60)
    print("TikTok Shop Best Sellers Scraper - Philippines")
    print("=" * 60)
    
    # TikTok Shop Philippines Best Sellers URL
    url = "https://www.tiktok.com/view/product/best_sellers?region=PH"
    
    # Alternative URLs to try
    alternative_urls = [
        "https://seller-ph.tiktok.com/bestsellers",
        "https://www.tiktok.com/shop/ph",
        "https://shop.tiktok.com/view/product/best_sellers?region=PH",
    ]
    
    with sync_playwright() as p:
        # Launch browser
        browser = p.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-dev-shm-usage',
            ]
        )
        
        # Create browser context to simulate real user
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-PH',
            timezone_id='Asia/Manila',
        )
        
        page = context.new_page()
        
        # Set timeout
        page.set_default_timeout(60000)
        
        print(f"\nNavigating to: {url}")
        
        try:
            page.goto(url, wait_until='networkidle', timeout=60000)
        except Exception as e:
            print(f"Failed to access main URL: {e}")
            print("Trying alternative URLs...")
            for alt_url in alternative_urls:
                try:
                    print(f"Trying: {alt_url}")
                    page.goto(alt_url, wait_until='networkidle', timeout=60000)
                    break
                except Exception as e2:
                    print(f"Failed: {e2}")
                    continue
        
        # Wait for page to load
        time.sleep(3)
        
        # Wait for manual login/verification
        print("\n" + "=" * 60)
        print("⏳ WAITING 60 SECONDS FOR MANUAL LOGIN/VERIFICATION")
        print("=" * 60)
        print("Please complete any login or verification in the browser.")
        print("The script will continue automatically after 60 seconds...")
        print("=" * 60 + "\n")
        
        for remaining in range(60, 0, -10):
            print(f"⏳ {remaining} seconds remaining...")
            time.sleep(10)
        
        print("✅ Continuing with scraping...\n")
        
        print("Scrolling page to load more products...")
        
        # Scroll page to load more content
        for i in range(max_scroll):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(2)
            print(f"Scroll progress: {i + 1}/{max_scroll}")
        
        # Scroll back to top
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)
        
        data = []
        
        # TikTok Shop product selectors (multiple possible selectors)
        product_selectors = [
            '[data-e2e="product-card"]',
            '[class*="ProductCard"]',
            '[class*="product-card"]',
            '[class*="ProductItem"]',
            '[class*="product-item"]',
            'div[class*="DivProductCard"]',
            'div[class*="StyledProductCard"]',
            'a[href*="/product/"]',
        ]
        
        products = []
        used_selector = None
        
        for selector in product_selectors:
            try:
                products = page.query_selector_all(selector)
                if products and len(products) > 0:
                    used_selector = selector
                    print(f"\nUsing selector: {selector}")
                    print(f"Found {len(products)} products")
                    break
            except Exception:
                continue
        
        if not products:
            print("\nWarning: No product elements found, trying generic extraction...")
            all_links = page.query_selector_all('a[href*="product"]')
            print(f"Found {len(all_links)} product links")
            products = all_links
        
        # Extract product data
        rank = 0
        for item in products:
            try:
                rank += 1
                product_data = {
                    'Rank': rank,
                    'Product ID': None,
                    'Title': None,
                    'Price': None,
                    'Original Price': None,
                    'Discount': None,
                    'Sales': None,
                    'Rating': None,
                    'Reviews': None,
                    'Shop Name': None,
                    'Product Link': None,
                }
                
                # Get product link
                href = item.get_attribute('href')
                if not href:
                    link_elem = item.query_selector('a[href*="product"]')
                    if link_elem:
                        href = link_elem.get_attribute('href')
                
                if href:
                    if not href.startswith('http'):
                        href = 'https://www.tiktok.com' + href
                    product_data['Product Link'] = href
                    product_data['Product ID'] = extract_product_id(href)
                
                # Extract title (try multiple selectors)
                title_selectors = [
                    '[data-e2e="product-title"]',
                    '[class*="ProductTitle"]',
                    '[class*="product-title"]',
                    '[class*="title"]',
                    'span[class*="Title"]',
                    'p[class*="Title"]',
                    'h3',
                    'h4',
                ]
                for sel in title_selectors:
                    title_elem = item.query_selector(sel)
                    if title_elem:
                        title_text = title_elem.inner_text().strip()
                        if title_text and len(title_text) > 2:
                            product_data['Title'] = title_text
                            break
                
                # Extract price
                price_selectors = [
                    '[data-e2e="product-price"]',
                    '[class*="ProductPrice"]',
                    '[class*="product-price"]',
                    '[class*="Price"]',
                    '[class*="price"]',
                    'span[class*="price"]',
                ]
                for sel in price_selectors:
                    price_elem = item.query_selector(sel)
                    if price_elem:
                        price_text = price_elem.inner_text().strip()
                        if price_text and ('₱' in price_text or 'PHP' in price_text or any(c.isdigit() for c in price_text)):
                            product_data['Price'] = clean_price(price_text)
                            break
                
                # Extract original/strikethrough price
                original_price_selectors = [
                    '[class*="OriginalPrice"]',
                    '[class*="original-price"]',
                    '[class*="line-through"]',
                    's',
                    'del',
                ]
                for sel in original_price_selectors:
                    orig_elem = item.query_selector(sel)
                    if orig_elem:
                        orig_text = orig_elem.inner_text().strip()
                        if orig_text and any(c.isdigit() for c in orig_text):
                            product_data['Original Price'] = clean_price(orig_text)
                            break
                
                # Extract sales
                sales_selectors = [
                    '[class*="sold"]',
                    '[class*="Sales"]',
                    '[class*="sales"]',
                    'span:has-text("sold")',
                ]
                for sel in sales_selectors:
                    try:
                        sales_elem = item.query_selector(sel)
                        if sales_elem:
                            sales_text = sales_elem.inner_text().strip()
                            if sales_text:
                                product_data['Sales'] = clean_number(sales_text)
                                break
                    except Exception:
                        continue
                
                # Extract rating
                rating_selectors = [
                    '[class*="Rating"]',
                    '[class*="rating"]',
                    '[class*="Star"]',
                    '[class*="star"]',
                ]
                for sel in rating_selectors:
                    rating_elem = item.query_selector(sel)
                    if rating_elem:
                        rating_text = rating_elem.inner_text().strip()
                        if rating_text:
                            match = re.search(r'(\d+\.?\d*)', rating_text)
                            if match:
                                product_data['Rating'] = match.group(1)
                                break
                
                # Extract shop name
                shop_selectors = [
                    '[class*="ShopName"]',
                    '[class*="shop-name"]',
                    '[class*="seller"]',
                    '[class*="Seller"]',
                    '[class*="store"]',
                    '[class*="Store"]',
                ]
                for sel in shop_selectors:
                    shop_elem = item.query_selector(sel)
                    if shop_elem:
                        shop_text = shop_elem.inner_text().strip()
                        if shop_text and len(shop_text) > 1:
                            product_data['Shop Name'] = shop_text
                            break
                
                # Only add valid data
                if product_data['Title'] or product_data['Product ID']:
                    data.append(product_data)
                    
            except Exception as e:
                print(f"Error extracting product {rank}: {e}")
                continue
        
        # Close browser
        context.close()
        browser.close()
        
        print(f"\nSuccessfully extracted {len(data)} products")
        return data


def export_to_excel(data: list, filename: str = None) -> str:
    """
    Export data to Excel file
    
    Args:
        data: List of product data
        filename: Filename (optional)
    
    Returns:
        str: Saved file path
    """
    if not data:
        print("No data to export")
        return None
    
    if not filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'tiktok_bestsellers_ph_{timestamp}.xlsx'
    
    df = pd.DataFrame(data)
    
    # Reorder columns
    columns_order = ['Rank', 'Product ID', 'Title', 'Price', 'Original Price', 'Discount', 
                     'Sales', 'Rating', 'Reviews', 'Shop Name', 'Product Link']
    existing_columns = [col for col in columns_order if col in df.columns]
    df = df[existing_columns]
    
    # Export to Excel
    df.to_excel(filename, index=False, engine='openpyxl')
    
    print(f"\nData successfully exported to: {filename}")
    print(f"Total records exported: {len(data)}")
    
    return filename


def main():
    """Main function"""
    # Configuration
    MAX_SCROLL = 5  # Number of scrolls
    HEADLESS = False  # Set to True for headless mode
    
    # Scrape data
    products = crawl_tiktok_best_sellers(
        max_scroll=MAX_SCROLL,
        headless=HEADLESS
    )
    
    if products:
        # Export to Excel
        filepath = export_to_excel(products)
        
        print(f"\n✅ Done! File saved: {filepath}")
        
        # Preview data
        print("\nFirst 5 products preview:")
        print("-" * 60)
        for i, product in enumerate(products[:5], 1):
            title = product.get('Title', 'N/A')
            if title and len(title) > 40:
                title = title[:40] + '...'
            print(f"{i}. Rank: {product.get('Rank', 'N/A')}, "
                  f"ID: {product.get('Product ID', 'N/A')}, "
                  f"Title: {title}")
    else:
        print("\n❌ Failed to retrieve product data")
        print("\nPossible reasons:")
        print("1. TikTok Shop page structure may have changed")
        print("2. Login might be required")
        print("3. Region restriction")
        print("\nSuggestions:")
        print("1. Set HEADLESS = False to see browser behavior")
        print("2. Manually visit TikTok Shop to confirm accessibility")
        print("3. Update selectors to match current page structure")


if __name__ == "__main__":
    main()
