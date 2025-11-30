# TikTok Shop Best Sellers Scraper - Philippines 🇵🇭

Scrape best selling product data from TikTok Shop Philippines

## Features

- ✅ Scrape TikTok Shop Philippines best sellers
- ✅ Extract Product ID, Title, Price
- ✅ Extract Sales, Rating, Reviews
- ✅ Extract Shop Name
- ✅ Auto-scroll to load more products
- ✅ Export data to Excel file
- ✅ Support headless and visual mode

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

## Usage

### Basic Usage

```bash
python tiktok_best_sellers_scraper.py
```

### Configuration

Modify parameters in the `main()` function:

```python
# Number of scrolls (load more products)
MAX_SCROLL = 5

# Headless mode (True=background, False=show browser)
HEADLESS = False
```

## Output Format

Excel file contains the following columns:

| Rank | Product ID | Title | Price | Original Price | Discount | Sales | Rating | Reviews | Shop Name | Product Link |
|------|------------|-------|-------|----------------|----------|-------|--------|---------|-----------|--------------|
| 1 | 123456 | Product Name | ₱199 | ₱299 | 33% | 10K | 4.8 | 500 | Shop Name | https://... |

## TikTok Shop URLs

The script attempts to access these URLs:

1. `https://www.tiktok.com/view/product/best_sellers?region=PH`
2. `https://seller-ph.tiktok.com/bestsellers`
3. `https://www.tiktok.com/shop/ph`

## Technical Details

### Anti-Detection Measures

The script includes the following measures to avoid detection:

1. **User Agent**: Simulates real Chrome browser
2. **Viewport**: Sets normal screen resolution
3. **Locale/Timezone**: Set to Philippines region
4. **Random Delays**: Appropriate delays between scrolls

### Selector Strategy

Since TikTok's page structure may change frequently, the script uses multiple selector strategies:

```python
# Product card selectors (tried in order of priority)
product_selectors = [
    '[data-e2e="product-card"]',
    '[class*="ProductCard"]',
    '[class*="product-card"]',
    'a[href*="/product/"]',
]
```

## Troubleshooting

### Problem: Page won't load

**Possible causes**:
- Network issues
- TikTok region restrictions
- Login required

**Solutions**:
1. Set `HEADLESS = False` to see browser
2. Manually visit TikTok Shop in browser
3. Check if VPN is needed

### Problem: Can't find product elements

**Possible causes**:
- Page structure updated
- Selectors no longer valid

**Solutions**:
1. Use browser developer tools to inspect page structure
2. Update `product_selectors` list

### Problem: Incomplete data extraction

**Possible causes**:
- Page not fully loaded
- Dynamic content loading

**Solutions**:
1. Increase `MAX_SCROLL` value
2. Increase `time.sleep()` delays

## Important Notes

⚠️ **Important Reminders**:

1. **Compliance**: Please comply with TikTok's Terms of Service
2. **Rate Limiting**: Avoid frequent scraping, run with intervals
3. **Data Usage**: Use only for legitimate data analysis purposes
4. **Page Changes**: TikTok may update page structure at any time

## Sample Output

```
============================================================
TikTok Shop Best Sellers Scraper - Philippines
============================================================

Navigating to: https://www.tiktok.com/view/product/best_sellers?region=PH
Scrolling page to load more products...
Scroll progress: 1/5
Scroll progress: 2/5
...

Using selector: [data-e2e="product-card"]
Found 50 products

Successfully extracted 50 products

Data successfully exported to: tiktok_bestsellers_ph_20250129_143022.xlsx
Total records exported: 50

✅ Done! File saved: tiktok_bestsellers_ph_20250129_143022.xlsx

First 5 products preview:
------------------------------------------------------------
1. Rank: 1, ID: 1234567890, Title: Premium Skin Care Set...
2. Rank: 2, ID: 0987654321, Title: Wireless Bluetooth Earbuds...
...
```

## File Structure

```
amazon/
├── main.py                         # Amazon scraper
├── tiktok_best_sellers_scraper.py  # TikTok scraper
├── requirements.txt                # Dependencies
├── README.md                       # Amazon documentation
└── README_TIKTOK.md               # TikTok documentation
```
