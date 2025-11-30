from playwright.sync_api import sync_playwright


def crawl_best_sellers():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto("https://www.amazon.com/Best-Sellers/zgbs")

        products = page.query_selector_all("div.zg-grid-general-faceout")
        data = []
        for item in products:
            title = item.query_selector("div.p13n-sc-truncate").inner_text().strip()
            price = item.query_selector("span.p13n-sc-price")
            price = price.inner_text() if price else None
            data.append({"title": title, "price": price})

        return data


if __name__ == "__main__":
    print(crawl_best_sellers())

