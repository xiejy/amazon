# Classic Web Crawler - Usage Guide

## 📖 Overview

The Classic Web Crawler is a versatile, configuration-based web scraping tool that can extract data from any website using CSS selectors. It's built with Playwright for robust browser automation and supports both static and dynamic websites.

---

## 🚀 Quick Start

### 1. Run the Crawler

```bash
python classic_crawler.py
```

### 2. Choose a Configuration

The crawler will present you with options:
- **Option 1**: Amazon Products (search results)
- **Option 2**: Hacker News (front page stories)
- **Option 3**: Reddit (subreddit posts)
- **Option 4**: Custom JSON configuration
- **Option 5**: Exit

### 3. Select Export Format

After scraping, choose how to export your data:
- Excel (.xlsx)
- CSV (.csv)
- Both formats
- Skip export

---

## 🎯 Features

### Core Features
- ✅ **CSS Selector-based extraction** - Works with any website
- ✅ **Pagination support** - Crawl multiple pages automatically
- ✅ **Dynamic content handling** - Scrolls to load lazy-loaded content
- ✅ **Attribute extraction** - Extract href, src, or any HTML attribute
- ✅ **Export options** - Excel and CSV formats
- ✅ **Configurable delays** - Avoid rate limiting
- ✅ **Headless/visible mode** - See the browser or run in background
- ✅ **Error handling** - Continues on errors, logs issues

### Advanced Features
- 🔄 **Retry logic** - Handles timeouts gracefully
- 🎭 **User-agent customization** - Mimic different browsers
- 📊 **Data preview** - See results before export
- 🔍 **Debug mode** - Inspect page structure when selectors fail

---

## 📝 Configuration Structure

### Basic Configuration

```json
{
  "url": "https://example.com/products",
  "headless": false,
  "max_pages": 3,
  "delay": 2,
  "selectors": {
    "item_container": "div.product",
    "title": "h2.product-title",
    "price": "span.price"
  }
}
```

### Configuration Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `url` | string | ✅ Yes | Starting URL to crawl |
| `headless` | boolean | No | Run browser in headless mode (default: false) |
| `max_pages` | integer | No | Maximum pages to crawl (default: 1) |
| `delay` | integer | No | Delay between requests in seconds (default: 2) |
| `scroll` | boolean | No | Enable page scrolling (default: false) |
| `scroll_count` | integer | No | Number of scrolls (default: 3) |
| `user_agent` | string | No | Custom user agent string |
| `selectors` | object | ✅ Yes | CSS selectors for data extraction |

### Selector Types

#### 1. Simple Text Selector
Extracts text content from an element:

```json
"title": "h2.product-title"
```

#### 2. Attribute Selector
Extracts HTML attributes (href, src, data-*, etc.):

```json
"link": {
  "selector": "a.product-link",
  "attribute": "href"
}
```

#### 3. Item Container (Required)
Defines the repeating element that contains each item:

```json
"item_container": "div.product-card"
```

---

## 💡 Usage Examples

### Example 1: Scrape E-commerce Products

```json
{
  "url": "https://www.amazon.com/s?k=headphones",
  "headless": false,
  "max_pages": 2,
  "delay": 3,
  "scroll": true,
  "scroll_count": 5,
  "selectors": {
    "item_container": "div[data-component-type='s-search-result']",
    "title": "h2 a span",
    "price": "span.a-price-whole",
    "rating": "span.a-icon-alt",
    "reviews": "span.a-size-base",
    "image": {"selector": "img.s-image", "attribute": "src"},
    "link": {"selector": "h2 a", "attribute": "href"}
  }
}
```

**What it does:**
- Searches Amazon for "headphones"
- Crawls 2 pages of results
- Scrolls 5 times per page to load all products
- Extracts: title, price, rating, reviews, image URL, product link

### Example 2: Scrape News Articles

```json
{
  "url": "https://news.ycombinator.com/",
  "headless": true,
  "max_pages": 1,
  "delay": 2,
  "selectors": {
    "item_container": "tr.athing",
    "title": "span.titleline a",
    "link": {"selector": "span.titleline a", "attribute": "href"},
    "score": "span.score"
  }
}
```

**What it does:**
- Scrapes Hacker News front page
- Runs in headless mode (no visible browser)
- Extracts: article title, link, and score

### Example 3: Scrape Job Listings

```json
{
  "url": "https://www.indeed.com/jobs?q=python+developer",
  "headless": false,
  "max_pages": 3,
  "delay": 4,
  "selectors": {
    "item_container": "div.job_seen_beacon",
    "job_title": "h2.jobTitle span",
    "company": "span.companyName",
    "location": "div.companyLocation",
    "salary": "div.salary-snippet",
    "description": "div.job-snippet",
    "link": {"selector": "h2.jobTitle a", "attribute": "href"}
  }
}
```

**What it does:**
- Searches Indeed for Python developer jobs
- Crawls 3 pages
- Extracts: job title, company, location, salary, description, link

---

## 🛠️ How to Create Custom Configurations

### Step 1: Identify the Target Website
Choose the website you want to scrape.

### Step 2: Inspect the Page Structure
1. Open the website in Chrome/Edge
2. Right-click on an item → "Inspect"
3. Find the repeating container element
4. Identify selectors for each data field

### Step 3: Create Configuration File

Save as `my_config.json`:

```json
{
  "url": "https://yourwebsite.com",
  "headless": false,
  "max_pages": 1,
  "delay": 2,
  "selectors": {
    "item_container": "YOUR_CONTAINER_SELECTOR",
    "field1": "YOUR_FIELD1_SELECTOR",
    "field2": "YOUR_FIELD2_SELECTOR"
  }
}
```

### Step 4: Run with Custom Config

```bash
python classic_crawler.py
# Choose option 4
# Enter: my_config.json
```

---

## 🔍 Finding CSS Selectors

### Method 1: Browser DevTools
1. Right-click element → Inspect
2. Right-click in DevTools → Copy → Copy selector
3. Simplify the selector (remove unnecessary parts)

### Method 2: Common Patterns

| Element Type | Example Selector |
|--------------|------------------|
| Class | `div.product-card` |
| ID | `#main-content` |
| Attribute | `div[data-id='123']` |
| Child | `div.parent > span.child` |
| Descendant | `div.parent span.descendant` |
| Multiple classes | `div.class1.class2` |
| Nth child | `li:nth-child(2)` |

### Method 3: Test in Console
Open browser console (F12) and test:

```javascript
document.querySelectorAll("YOUR_SELECTOR")
```

---

## 📊 Output Format

### Excel Output
- Filename: `crawler_data_YYYYMMDD_HHMMSS.xlsx`
- One row per item
- Column headers from selector names
- UTF-8 encoding

### CSV Output
- Filename: `crawler_data_YYYYMMDD_HHMMSS.csv`
- Comma-separated values
- UTF-8 with BOM (Excel-compatible)

---

## ⚠️ Best Practices

### 1. Respect Robots.txt
Check `https://website.com/robots.txt` before scraping.

### 2. Use Appropriate Delays
- Set `delay: 2-5` seconds between requests
- Avoid overwhelming servers

### 3. Start Small
- Test with `max_pages: 1` first
- Verify selectors work correctly
- Then increase page count

### 4. Handle Rate Limiting
If you get blocked:
- Increase `delay` parameter
- Use `headless: false` to appear more human-like
- Add random delays (modify code)

### 5. Check Terms of Service
Ensure scraping is allowed by the website's terms.

---

## 🐛 Troubleshooting

### Problem: No items found

**Solution:**
1. Set `headless: false` to see the page
2. Check if `item_container` selector is correct
3. Increase `delay` to allow page to load
4. Enable `scroll: true` for dynamic content

### Problem: Fields showing "N/A"

**Solution:**
1. Verify selectors in browser DevTools
2. Check if content loads dynamically (increase delay)
3. Try alternative selectors
4. Use attribute extraction if needed

### Problem: Timeout errors

**Solution:**
1. Increase `delay` parameter
2. Check internet connection
3. Website might be blocking automated access
4. Try different `user_agent`

### Problem: Incomplete data

**Solution:**
1. Enable scrolling: `scroll: true`
2. Increase `scroll_count`
3. Add longer delays
4. Check if pagination is working

---

## 🎓 Advanced Usage

### Programmatic Usage

```python
from classic_crawler import ClassicCrawler

# Define configuration
config = {
    "url": "https://example.com",
    "headless": True,
    "max_pages": 5,
    "delay": 3,
    "selectors": {
        "item_container": "div.item",
        "title": "h2",
        "price": "span.price"
    }
}

# Create and run crawler
crawler = ClassicCrawler(config)
data = crawler.crawl()

# Export data
crawler.export_to_excel("my_data.xlsx")
crawler.export_to_csv("my_data.csv")

# Access raw data
for item in data:
    print(item)
```

---

## 📚 Summary

The Classic Web Crawler is a powerful, flexible tool for web scraping that:

✅ Works with any website using CSS selectors
✅ Handles both static and dynamic content
✅ Supports pagination and scrolling
✅ Exports to Excel and CSV
✅ Includes built-in examples
✅ Easy to customize with JSON configs

**Perfect for:**
- E-commerce product data
- News articles and blogs
- Job listings
- Social media posts
- Real estate listings
- Any structured web data

---

## 📞 Need Help?

1. Check the troubleshooting section
2. Review example configurations
3. Test selectors in browser DevTools
4. Start with `headless: false` to debug visually

Happy Scraping! 🚀
  "delay": 2,
  "selectors": {
    "item_container": "tr.athing",
    "title": "span.titleline a",
    "link": {"selector": "span.titleline a", "attribute": "href"},
    "score": "span.score"
  }
}
```

**What it does:**
- Scrapes Hacker News front page
- Runs in headless mode (no visible browser)
- Extracts: article title, link, and score

