import os
import sys
import time
import random

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from playwright.sync_api import sync_playwright
from ports import STICKY_HOST, proxy_url

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")

def test_youtube_proxy_load():
    """Test if YouTube loads via ProxyRack proxy"""
    print("=" * 60)
    print("Testing YouTube load via ProxyRack proxy...")
    print("=" * 60)

    if not PROXY_USER or not PROXY_KEY:
        print("ERROR: PROXY_USER or PROXY_KEY not set")
        sys.exit(1)

    # Build proxy URL with US country
    proxy_user = f"{PROXY_USER};country=us;session=test-{int(time.time())}"
    url = proxy_url(9001, proxy_user, PROXY_KEY, country="us", refresh="9")

    print(f"\nProxy URL: {url[:80]}...")
    print(f"\nOpening: https://www.youtube.com/watch?v=ufbXnJQKMes")
    print(f"Timeout: 120 seconds")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            proxy={
                "server": f"http://{STICKY_HOST}:9001",
                "username": proxy_user,
                "password": PROXY_KEY,
            }
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        start_time = time.time()
        try:
            print("\n[1/4] Navigating to YouTube...")
            page.goto(
                "https://www.youtube.com/watch?v=ufbXnJQKMes",
                timeout=120000,
                wait_until="commit"
            )
            elapsed = time.time() - start_time
            print(f"[2/4] Page loaded in {elapsed:.1f}s")

            # Take screenshot (with extended timeout for slow assets)
            print("\n[3/4] Taking screenshot...")
            screenshot_path = "youtube_test.png"
            try:
                page.screenshot(path=screenshot_path, full_page=False, timeout=60000)
                print(f"Screenshot saved: {screenshot_path}")
            except Exception as e:
                print(f"Screenshot failed (non-critical): {str(e)[:100]}")

            # Check page content
            print("\n[4/4] Checking page content...")
            time.sleep(3)
            title = page.title()
            print(f"Page title: {title}")

            # Try to find video title
            try:
                video_title = page.evaluate("document.querySelector('yt-formatted-string#video-title')?.textContent || document.querySelector('h1.title span')?.textContent || document.title || 'NOT FOUND'")
                print(f"Video title found: {video_title[:100] if video_title else 'NOT FOUND'}")
            except Exception:
                print("Video title check failed")

            # Try to scroll to comments
            print("\nScrolling to comments section...")
            page.evaluate("window.scrollBy(0, 600)")
            time.sleep(2)
            page.screenshot(path="youtube_comments.png", full_page=False)
            print("Comments screenshot saved")

            print("\n" + "=" * 60)
            print("TEST RESULT: YouTube loaded successfully via proxy!")
            print("=" * 60)

        except Exception as e:
            elapsed = time.time() - start_time
            print(f"\n[ERROR] Failed after {elapsed:.1f}s")
            print(f"Error: {str(e)[:200]}")
            print("\n" + "=" * 60)
            print("TEST RESULT: YouTube did NOT load via proxy")
            print("=" * 60)
            sys.exit(1)
        finally:
            browser.close()

if __name__ == "__main__":
    test_youtube_proxy_load()