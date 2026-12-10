import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from playwright.sync_api import sync_playwright
from ports import STICKY_HOST

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")

YT_URL = "https://www.youtube.com/watch?v=ufbXnJQKMes"

def test_direct(p):
    print("Testing YouTube WITHOUT proxy (direct connection)...")
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    )
    page = context.new_page()
    start = time.time()
    try:
        resp = page.goto(YT_URL, timeout=90000, wait_until="commit")
        print(f"[goto] done in {time.time() - start:.1f}s, status: {resp.status if resp else 'N/A'}")
        time.sleep(5)
        print(f"[state] URL: {page.url[:100]}")
        print(f"[state] title: '{page.title()[:80]}'")
        
        # Check for video content
        video_title = page.evaluate("document.querySelector('yt-formatted-string#video-title')?.textContent || document.querySelector('h1')?.textContent || 'NONE'")
        print(f"[video] title: '{video_title[:80] if video_title else 'NONE'}'")
        
        # Try to find comment link
        link = page.evaluate("""(() => {
            const links = document.querySelectorAll('a');
            for (const a of links) {
                const href = a.href || '';
                if (href.includes('cutw.in') || href.includes('masrawytrend')) {
                    return href;
                }
            }
            return null;
        })()""")
        print(f"[comment] link: {link[:60] if link else 'NOT FOUND'}")
        
        print("\n[RESULT] Direct test: " + ("WORKED" if link else "NO LINK FOUND"))
        return bool(link)
    except Exception as e:
        print(f"[ERROR] {str(e)[:150]}")
        return False
    finally:
        browser.close()

if __name__ == "__main__":
    with sync_playwright() as p:
        test_direct(p)