from playwright.sync_api import sync_playwright
import pandas as pd
import re
from datetime import datetime
import time


def extract_asin(url):
    """Extract ASIN from product URL"""
    if not url:
        return None
    # ASIN format: BXXXXXXXXXX (10 characters)
    # Usually after /dp/ or /gp/product/ in the URL
    patterns = [
        r'/dp/([A-Z0-9]{10})',
        r'/gp/product/([A-Z0-9]{10})',
        r'/product/([A-Z0-9]{10})',
        r'/([A-Z0-9]{10})(?:[/?]|$)'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def crawl_best_sellers(category_url="https://www.amazon.com/Best-Sellers/zgbs", max_scroll=5):
    """
    Scrape Amazon Best Sellers page

    Args:
        category_url: Amazon Best Sellers page URL
        max_scroll: Maximum number of scrolls (to load more products)

    Returns:
        list: List of dictionaries containing product information
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # Set user agent to simulate real browser
        page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })

        print(f"Visiting: {category_url}")
        page.goto(category_url, wait_until="domcontentloaded", timeout=60000)

        # Wait for page to load
        time.sleep(3)

        # Scroll page to load more products
        print("Scrolling page to load more products...")
        for i in range(max_scroll):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(2)
            # Check if there's a "Load More" button
            load_more = page.query_selector("span.zg-see-all, button[aria-label*='Next']")
            if load_more:
                try:
                    load_more.click()
                    time.sleep(2)
                except:
                    pass

        # Wait for product list to load - using verified selector
        try:
            page.wait_for_selector("div[data-asin]", timeout=30000)
        except:
            print("⚠️ Timeout waiting for product list, continuing to scrape...")
            time.sleep(2)

        # Get all product elements - using verified selector
        products = page.query_selector_all("div[data-asin]")

        print(f"Found {len(products)} products")

        if not products:
            print("⚠️ No product elements found, page structure may have changed")
            browser.close()
            return []
        
        data = []

        # Debug: Print HTML of first product to help identify selectors
        if products:
            print("\n=== DEBUG: First product HTML ===")
            print(products[0].inner_html()[:500])
            print("=== END DEBUG ===\n")

        for index, item in enumerate(products, start=1):
            try:
                # Extract rank - from span.zg-badge-text in "#1" format
                rank = index  # Default to index number
                rank_elem = item.query_selector("span.zg-badge-text")
                if rank_elem:
                    rank_text = rank_elem.inner_text().strip()
                    rank_match = re.search(r'#\s*(\d+)', rank_text)
                    if rank_match:
                        rank = int(rank_match.group(1))

                # Extract ASIN - prioritize from data-asin attribute (verified)
                asin = item.get_attribute("data-asin")
                product_url = None

                if not asin:
                    # Extract from link
                    link_elem = item.query_selector("a[href*='/dp/']")
                    if link_elem:
                        product_url = link_elem.get_attribute("href")
                        if product_url and not product_url.startswith("http"):
                            product_url = "https://www.amazon.com" + product_url
                        asin = extract_asin(product_url)

                # Get product link
                if not product_url:
                    link_elem = item.query_selector("a[href*='/dp/']")
                    if link_elem:
                        product_url = link_elem.get_attribute("href")
                        if product_url and not product_url.startswith("http"):
                            product_url = "https://www.amazon.com" + product_url

                # Extract product title - try multiple selectors
                title = "N/A"
                title_selectors = [
                    "div._cDEzb_p13n-sc-css-line-clamp-3_g3dy1",  # New Amazon layout
                    "div.p13n-sc-truncate",
                    "div.p13n-sc-truncate-desktop-type2",
                    "a.a-link-normal span div",
                    "img[alt]",  # Fallback to image alt text
                ]

                for selector in title_selectors:
                    title_elem = item.query_selector(selector)
                    if title_elem:
                        if selector == "img[alt]":
                            title = title_elem.get_attribute("alt")
                        else:
                            title = title_elem.inner_text().strip()
                        if title and title != "N/A":
                            break

                # Extract price - using verified selector
                price_elem = item.query_selector("span.p13n-sc-price")
                price = price_elem.inner_text().strip() if price_elem else "N/A"

                # Extract rating and review count - from rating link
                rating = "N/A"
                reviews = "N/A"
                rating_link = item.query_selector("a[href*='/product-reviews/']")
                if rating_link:
                    rating_text = rating_link.inner_text().strip()
                    # Extract rating "4.5 out of 5 stars"
                    rating_match = re.search(r'(\d+\.?\d*)\s+out of 5 stars', rating_text)
                    if rating_match:
                        rating = rating_match.group(1)

                    # Extract review count "151,995" or "151,995 ratings"
                    reviews_match = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:ratings?)?', rating_text)
                    if reviews_match:
                        reviews = reviews_match.group(1)

                # If review count not found, try extracting from rating element
                if reviews == "N/A":
                    rating_elem = item.query_selector("span.a-icon-alt")
                    if rating_elem:
                        rating_text = rating_elem.inner_text().strip()
                        reviews_match = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:ratings?)?', rating_text)
                        if reviews_match:
                            reviews = reviews_match.group(1)

                data.append({
                    "Rank": rank,
                    "ASIN": asin or "N/A",
                    "Product Title": title,
                    "Price": price,
                    "Rating": rating,
                    "Reviews": reviews,
                    "Product URL": product_url or "N/A"
                })

            except Exception as e:
                print(f"Error processing product {index}: {e}")
                continue
        
        browser.close()
        return data


def export_to_excel(data, filename=None):
    """
    Export data to Excel file

    Args:
        data: List of product data
        filename: Output filename (optional)
    """
    if not data:
        print("No data to export")
        return

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"amazon_best_sellers_{timestamp}.xlsx"

    df = pd.DataFrame(data)

    # Ensure Rank column is first
    columns_order = ["Rank", "ASIN", "Product Title", "Price", "Rating", "Reviews", "Product URL"]
    df = df.reindex(columns=columns_order)

    # Export to Excel
    df.to_excel(filename, index=False, engine='openpyxl')
    print(f"\nData successfully exported to: {filename}")
    print(f"Total {len(data)} product records exported")

    return filename


def main():
    """Main function"""
    print("=" * 60)
    print("Amazon Best Sellers Scraper")
    print("=" * 60)

    # Scrape data
    data = crawl_best_sellers(
        category_url="https://www.amazon.com/Best-Sellers/zgbs",
        max_scroll=5  # Adjust scroll count as needed
    )

    if data:
        # Export to Excel
        filename = export_to_excel(data)
        print(f"\n✅ Complete! File saved: {filename}")

        # Display preview of first 5 items
        print("\nPreview of first 5 items:")
        print("-" * 60)
        for i, item in enumerate(data[:5], 1):
            print(f"{i}. Rank: {item['Rank']}, ASIN: {item['ASIN']}, Title: {item['Product Title'][:50]}...")
    else:
        print("❌ Failed to scrape data")


if __name__ == "__main__":
    main()

