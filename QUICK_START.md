# Classic Web Crawler - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Run the Crawler
```bash
python classic_crawler.py
```

### Step 2: Choose a Configuration
```
1. Amazon Products (example)
2. Hacker News (example)
3. Reddit (example)
4. Custom JSON config
5. Exit
```

### Step 3: Export Your Data
```
1. Excel (.xlsx)
2. CSV (.csv)
3. Both
4. Skip
```

---

## 📋 What You'll Get

The crawler will:
1. ✅ Open a browser window (or run headless)
2. ✅ Navigate to the target website
3. ✅ Extract data using CSS selectors
4. ✅ Save to Excel/CSV with timestamp
5. ✅ Show you a preview of the data

---

## 🎯 Example Output

**Console Output:**
```
============================================================
Classic Web Crawler
============================================================
Starting crawler for: https://news.ycombinator.com/
Max pages: 1
============================================================

Page 1: Visiting https://news.ycombinator.com/
Found 30 items on page 1

============================================================
Crawling complete! Total items: 30

✅ Data exported to: crawler_data_20251125_143022.xlsx

Preview of first 5 items:
============================================================

Item 1:
  index: 1
  title: Show HN: I built a web scraper
  link: https://example.com/article1

Item 2:
  index: 2
  title: Python 3.12 Released
  link: https://example.com/article2
...
```

**Excel File:**
| index | title | link | score |
|-------|-------|------|-------|
| 1 | Show HN: I built... | https://... | 245 |
| 2 | Python 3.12... | https://... | 189 |

---

## 🛠️ Create Your Own Config

### 1. Find Your Selectors

Open the website in Chrome:
1. Right-click on an item → **Inspect**
2. Find the container that repeats for each item
3. Right-click in DevTools → **Copy** → **Copy selector**

### 2. Create JSON File

Save as `my_config.json`:

```json
{
  "url": "https://yourwebsite.com",
  "headless": false,
  "max_pages": 1,
  "delay": 2,
  "selectors": {
    "item_container": "div.your-item-class",
    "title": "h2.title",
    "price": "span.price",
    "link": {
      "selector": "a.product-link",
      "attribute": "href"
    }
  }
}
```

### 3. Run with Your Config

```bash
python classic_crawler.py
# Choose option 4
# Enter: my_config.json
```

---

## 💡 Common Use Cases

### E-commerce Products
```json
{
  "url": "https://store.com/products",
  "selectors": {
    "item_container": "div.product",
    "title": "h3.product-name",
    "price": "span.price",
    "image": {"selector": "img", "attribute": "src"}
  }
}
```

### News Articles
```json
{
  "url": "https://news.com",
  "selectors": {
    "item_container": "article",
    "headline": "h2.headline",
    "author": "span.author",
    "date": "time.published"
  }
}
```

### Job Listings
```json
{
  "url": "https://jobs.com/search",
  "selectors": {
    "item_container": "div.job-card",
    "title": "h3.job-title",
    "company": "span.company-name",
    "location": "span.location",
    "salary": "span.salary"
  }
}
```

---

## ⚠️ Important Tips

### ✅ DO:
- Start with `max_pages: 1` to test
- Use `headless: false` to see what's happening
- Set `delay: 2-5` seconds between requests
- Test selectors in browser console first
- Check website's terms of service

### ❌ DON'T:
- Set delay too low (< 1 second)
- Scrape too many pages at once
- Ignore rate limiting errors
- Violate website terms of service
- Scrape personal/private data

---

## 🐛 Troubleshooting

### No items found?
- Check `item_container` selector is correct
- Increase `delay` to let page load
- Enable `scroll: true` for dynamic content

### Fields showing "N/A"?
- Verify selectors in browser DevTools
- Try alternative selectors
- Check if content loads dynamically

### Getting blocked?
- Increase `delay` parameter
- Use `headless: false`
- Check if website allows scraping

---

## 📚 Full Documentation

For detailed documentation, see: **CRAWLER_USAGE_GUIDE.md**

Topics covered:
- Complete configuration reference
- Advanced features
- Multiple examples
- CSS selector guide
- Best practices
- Programmatic usage

---

## 🎓 Next Steps

1. ✅ Try the built-in examples
2. ✅ Create your first custom config
3. ✅ Read the full usage guide
4. ✅ Build your own scrapers!

Happy Crawling! 🚀

