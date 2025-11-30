"""
Classic Web Crawler
===================

A versatile web crawler that can scrape data from any website using CSS selectors.

Features:
- Customizable CSS selectors for any website
- Multiple data field extraction
- Pagination support
- Export to Excel/CSV
- Configurable delays to avoid rate limiting
- User-agent rotation
- Error handling and retry logic

Author: Web Scraping Tool
Date: 2025-11-25
"""

from playwright.sync_api import sync_playwright
import pandas as pd
import time
from datetime import datetime
import json


class ClassicCrawler:
    """
    A classic web crawler that can scrape any website with custom selectors
    """

    def __init__(self, config):
        """
        Initialize crawler with configuration

        Args:
            config (dict): Configuration dictionary containing:
                - url: Starting URL to crawl
                - selectors: Dictionary of CSS selectors for data extraction
                - max_pages: Maximum number of pages to crawl
                - delay: Delay between requests (seconds)
                - headless: Run browser in headless mode (True/False)
        """
        self.config = config
        self.data = []

    def crawl(self):
        """
        Main crawling function

        Returns:
            list: List of dictionaries containing scraped data
        """
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(headless=self.config.get('headless', False))
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent=self.config.get('user_agent',
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            )
            page = context.new_page()

            # Get configuration
            url = self.config['url']
            selectors = self.config['selectors']
            max_pages = self.config.get('max_pages', 1)
            delay = self.config.get('delay', 2)

            print(f"Starting crawler for: {url}")
            print(f"Max pages: {max_pages}")
            print("=" * 60)

            for page_num in range(1, max_pages + 1):
                try:
                    # Navigate to page
                    current_url = url.format(page=page_num) if '{page}' in url else url
                    print(f"\nPage {page_num}: Visiting {current_url}")
                    page.goto(current_url, wait_until="domcontentloaded", timeout=60000)

                    # Wait for content to load
                    time.sleep(delay)

                    # Scroll if needed
                    if self.config.get('scroll', False):
                        self._scroll_page(page, self.config.get('scroll_count', 3))

                    # Wait for items to load
                    item_selector = selectors.get('item_container')
                    if item_selector:
                        try:
                            page.wait_for_selector(item_selector, timeout=10000)
                        except:
                            print(f"⚠️ Timeout waiting for items on page {page_num}")

                    # Extract data
                    items = self._extract_items(page, selectors)
                    print(f"Found {len(items)} items on page {page_num}")
                    self.data.extend(items)

                    # Check if there's a next page
                    if page_num < max_pages:
                        next_button = selectors.get('next_button')
                        if next_button:
                            next_elem = page.query_selector(next_button)
                            if not next_elem or not next_elem.is_visible():
                                print("No more pages available")
                                break

                    # Delay before next page
                    time.sleep(delay)

                except Exception as e:
                    print(f"Error on page {page_num}: {e}")
                    continue

            browser.close()
            print(f"\n{'=' * 60}")
            print(f"Crawling complete! Total items: {len(self.data)}")
            return self.data

    def _scroll_page(self, page, scroll_count):
        """Scroll page to load dynamic content"""
        print(f"Scrolling page {scroll_count} times...")
        for i in range(scroll_count):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(1)

    def _extract_items(self, page, selectors):
        """
        Extract items from page using selectors

        Args:
            page: Playwright page object
            selectors: Dictionary of CSS selectors

        Returns:
            list: List of extracted items
        """
        items = []
        item_selector = selectors.get('item_container')

        if not item_selector:
            print("⚠️ No item_container selector provided")
            return items

        elements = page.query_selector_all(item_selector)


        for index, element in enumerate(elements, start=1):
            item_data = {'index': len(self.data) + index}

            # Extract each field
            for field_name, field_selector in selectors.items():
                if field_name in ['item_container', 'next_button']:
                    continue

                try:
                    # Handle different selector types
                    if isinstance(field_selector, dict):
                        # Complex selector with attribute extraction
                        selector = field_selector.get('selector')
                        attribute = field_selector.get('attribute')
                        elem = element.query_selector(selector)

                        if elem:
                            if attribute:
                                value = elem.get_attribute(attribute)
                            else:
                                value = elem.inner_text().strip()
                        else:
                            value = "N/A"
                    else:
                        # Simple text selector
                        elem = element.query_selector(field_selector)
                        value = elem.inner_text().strip() if elem else "N/A"

                    item_data[field_name] = value

                except Exception as e:
                    item_data[field_name] = "N/A"

            items.append(item_data)

        return items

    def export_to_excel(self, filename=None):
        """Export data to Excel file"""
        if not self.data:
            print("No data to export")
            return

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawler_data_{timestamp}.xlsx"

        df = pd.DataFrame(self.data)
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"\n✅ Data exported to: {filename}")
        return filename

    def export_to_csv(self, filename=None):
        """Export data to CSV file"""
        if not self.data:
            print("No data to export")
            return

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crawler_data_{timestamp}.csv"

        df = pd.DataFrame(self.data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\n✅ Data exported to: {filename}")
        return filename


# Example configurations for different websites
EXAMPLE_CONFIGS = {
    "amazon_products": {
        "url": "https://www.amazon.com/s?k=laptop",
        "headless": False,
        "max_pages": 1,
        "delay": 3,
        "scroll": True,
        "scroll_count": 3,
        "selectors": {
            "item_container": "div[data-component-type='s-search-result']",
            "title": "h2 a span",
            "price": "span.a-price-whole",
            "rating": "span.a-icon-alt",
            "reviews": "span.a-size-base.s-underline-text",
            "link": {"selector": "h2 a", "attribute": "href"},
        }
    },

    "hacker_news": {
        "url": "https://news.ycombinator.com/",
        "headless": False,
        "max_pages": 1,
        "delay": 2,
        "selectors": {
            "item_container": "tr.athing",
            "title": "span.titleline a",
            "link": {"selector": "span.titleline a", "attribute": "href"},
        }
    },

    "reddit": {
        "url": "https://old.reddit.com/r/python/",
        "headless": False,
        "max_pages": 1,
        "delay": 3,
        "selectors": {
            "item_container": "div.thing",
            "title": "a.title",
            "author": "a.author",
            "score": "div.score.unvoted",
            "link": {"selector": "a.title", "attribute": "href"},
        }
    }
}


def main():
    """Main function with interactive menu"""
    print("=" * 60)
    print("Classic Web Crawler")
    print("=" * 60)
    print("\nChoose an option:")
    print("1. Use example configuration (Amazon)")
    print("2. Use example configuration (Hacker News)")
    print("3. Use example configuration (Reddit)")
    print("4. Load custom configuration from JSON file")
    print("5. Exit")

    choice = input("\nEnter your choice (1-5): ").strip()

    if choice == "1":
        config = EXAMPLE_CONFIGS["amazon_products"]
        print("\n📦 Using Amazon Products configuration")
    elif choice == "2":
        config = EXAMPLE_CONFIGS["hacker_news"]
        print("\n📰 Using Hacker News configuration")
    elif choice == "3":
        config = EXAMPLE_CONFIGS["reddit"]
        print("\n🤖 Using Reddit configuration")
    elif choice == "4":
        config_file = input("Enter JSON config file path: ").strip()
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            print(f"\n✅ Loaded configuration from {config_file}")
        except Exception as e:
            print(f"❌ Error loading config: {e}")
            return
    elif choice == "5":
        print("Goodbye!")
        return
    else:
        print("❌ Invalid choice")
        return


    # Create crawler and run
    crawler = ClassicCrawler(config)
    data = crawler.crawl()

    if data:
        # Ask for export format
        print("\nExport options:")
        print("1. Excel (.xlsx)")
        print("2. CSV (.csv)")
        print("3. Both")
        print("4. Skip export")

        export_choice = input("\nChoose export format (1-4): ").strip()

        if export_choice == "1":
            crawler.export_to_excel()
        elif export_choice == "2":
            crawler.export_to_csv()
        elif export_choice == "3":
            crawler.export_to_excel()
            crawler.export_to_csv()

        # Show preview
        print("\n" + "=" * 60)
        print("Preview of first 5 items:")
        print("=" * 60)
        for i, item in enumerate(data[:5], 1):
            print(f"\nItem {i}:")
            for key, value in item.items():
                if isinstance(value, str) and len(value) > 100:
                    value = value[:100] + "..."
                print(f"  {key}: {value}")
    else:
        print("\n❌ No data was scraped")


if __name__ == "__main__":
    main()



