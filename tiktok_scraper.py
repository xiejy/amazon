from playwright.sync_api import sync_playwright
import pandas as pd
import re
from datetime import datetime
import time


def crawl_tiktok_trending(max_scroll=5, max_videos=50):
    """
    Scrape TikTok trending/best sellers videos

    Args:
        max_scroll: Maximum number of scrolls to load more videos
        max_videos: Maximum number of videos to scrape

    Returns:
        list: List of dictionaries containing video information
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()

        # Navigate to TikTok trending/explore page
        url = "https://www.tiktok.com/explore"
        print(f"Visiting: {url}")
        page.goto(url, wait_until="domcontentloaded", timeout=60000)

        # Wait for page to load
        time.sleep(5)

        # Scroll to load more videos
        print("Scrolling to load more videos...")
        for i in range(max_scroll):
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(3)
            print(f"Scroll {i+1}/{max_scroll}")

        # Wait for video elements to load - try multiple selectors
        video_selectors = [
            "div[data-e2e='user-post-item']",
            "div[data-e2e='explore-item']",
            "div.tiktok-x6y88p-DivItemContainerV2",
        ]

        videos = []
        for selector in video_selectors:
            try:
                page.wait_for_selector(selector, timeout=10000)
                videos = page.query_selector_all(selector)
                if videos:
                    print(f"Found videos using selector: {selector}")
                    break
            except:
                continue

        if not videos:
            print("⚠️ No video elements found, trying alternative selectors...")
            # Try to get any video links as fallback
            videos = page.query_selector_all("a[href*='/video/']")

        print(f"Found {len(videos)} videos")

        if not videos:
            print("⚠️ No video elements found, page structure may have changed")
            # Debug: Print page HTML snippet
            print("\n=== DEBUG: Page HTML snippet ===")
            print(page.content()[:1000])
            print("=== END DEBUG ===\n")
            browser.close()
            return []

        data = []

        for index, video in enumerate(videos[:max_videos], start=1):
            try:
                # Extract video link
                link_elem = video.query_selector("a")
                video_url = link_elem.get_attribute("href") if link_elem else "N/A"
                if video_url and not video_url.startswith("http"):
                    video_url = "https://www.tiktok.com" + video_url

                # Extract video ID from URL
                video_id = "N/A"
                if video_url != "N/A":
                    id_match = re.search(r'/video/(\d+)', video_url)
                    if id_match:
                        video_id = id_match.group(1)

                # Extract description/caption
                desc_selectors = [
                    "a[title]",
                    "img[alt]",
                ]
                description = "N/A"
                for selector in desc_selectors:
                    desc_elem = video.query_selector(selector)
                    if desc_elem:
                        if selector == "a[title]":
                            description = desc_elem.get_attribute("title")
                        elif selector == "img[alt]":
                            description = desc_elem.get_attribute("alt")
                        if description and description != "N/A":
                            break

                # Extract view count
                views = "N/A"
                view_selectors = [
                    "strong[data-e2e='video-views']",
                    "strong[data-e2e='browse-video-views']",
                    "div[data-e2e='video-views']",
                ]
                for selector in view_selectors:
                    view_elem = video.query_selector(selector)
                    if view_elem:
                        views = view_elem.inner_text().strip()
                        break

                # Extract author/creator
                author = "N/A"
                author_selectors = [
                    "p[data-e2e='browse-username']",
                    "span[data-e2e='browse-username']",
                    "a[data-e2e='browse-username']",
                ]
                for selector in author_selectors:
                    author_elem = video.query_selector(selector)
                    if author_elem:
                        author = author_elem.inner_text().strip()
                        break

                # Extract likes count
                likes = "N/A"
                likes_selectors = [
                    "strong[data-e2e='browse-like-count']",
                    "strong[data-e2e='like-count']",
                ]
                for selector in likes_selectors:
                    likes_elem = video.query_selector(selector)
                    if likes_elem:
                        likes = likes_elem.inner_text().strip()
                        break

                data.append({
                    "Rank": index,
                    "Video ID": video_id,
                    "Author": author,
                    "Description": description,
                    "Views": views,
                    "Likes": likes,
                    "Video URL": video_url
                })

                print(f"Scraped video {index}/{min(max_videos, len(videos))}")

            except Exception as e:
                print(f"Error processing video {index}: {e}")
                continue

        browser.close()
        return data


def export_to_excel(data, filename=None):
    """
    Export data to Excel file

    Args:
        data: List of video data
        filename: Output filename (optional)
    """
    if not data:
        print("No data to export")
        return

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tiktok_videos_{timestamp}.xlsx"

    df = pd.DataFrame(data)

    # Ensure column order
    columns_order = ["Rank", "Video ID", "Author", "Description", "Views", "Likes", "Video URL"]
    df = df.reindex(columns=columns_order)

    # Export to Excel
    df.to_excel(filename, index=False, engine='openpyxl')
    print(f"\nData successfully exported to: {filename}")
    print(f"Total {len(data)} video records exported")

    return filename





def main():
    """Main function"""
    print("=" * 60)
    print("TikTok Trending/Best Sellers Scraper")
    print("=" * 60)

    # Scrape trending videos
    print("\nScraping TikTok trending videos...")
    data = crawl_tiktok_trending(
        max_scroll=5,  # Adjust scroll count as needed
        max_videos=50  # Adjust max videos as needed
    )

    if data:
        # Export to Excel
        filename = export_to_excel(data)
        print(f"\n✅ Complete! File saved: {filename}")

        # Display preview of first 5 items
        print("\nPreview of first 5 trending videos:")
        print("-" * 60)
        for i, item in enumerate(data[:5], 1):
            desc_preview = item['Description'][:50] + "..." if len(item['Description']) > 50 else item['Description']
            print(f"{i}. Rank: {item['Rank']}, Author: {item['Author']}, Views: {item['Views']}, Likes: {item['Likes']}")
            print(f"   Desc: {desc_preview}")
    else:
        print("❌ Failed to scrape data")


if __name__ == "__main__":
    main()
