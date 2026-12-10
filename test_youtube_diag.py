import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from playwright.sync_api import sync_playwright
from ports import STICKY_HOST

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")

YT_URL = "https://www.youtube.com/watch?v=ufbXnJQKMes"


def try_strategy(p, name, url, wait_until, consent_check, extra_sleep=0):
    print(f"\n{'=' * 60}")
    print(f"Strategy: {name}")
    print(f"URL: {url}")
    print(f"wait_until: {wait_until}")
    print("=" * 60)

    browser = p.chromium.launch(
        headless=True,
        proxy={
            "server": f"http://{STICKY_HOST}:9001",
            "username": f"{PROXY_USER};country=us;session=diag-{int(time.time())}-{name}",
            "password": PROXY_KEY,
        },
    )
    context = browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    )
    page = context.new_page()
    start = time.time()
    try:
        resp = page.goto(url, timeout=90000, wait_until=wait_until)
        print(f"[goto] done in {time.time() - start:.1f}s")
        if resp:
            print(f"[goto] HTTP status: {resp.status}")
        time.sleep(3)
        print(f"[state] final URL: {page.url[:100]}")
        print(f"[state] title: '{page.title()[:80]}'")
        content = page.content()
        print(f"[state] content length: {len(content)}")

        # check for consent page
        if "consent" in page.url.lower():
            print("[consent] consent page detected")
        if consent_check:
            try:
                clicked = page.evaluate(consent_check)
                print(f"[consent] clicked: {clicked}")
                time.sleep(3)
                print(f"[state] after consent URL: {page.url[:100]}")
                print(f"[state] after consent title: '{page.title()[:80]}'")
            except Exception as e:
                print(f"[consent] check failed: {str(e)[:100]}")

        if extra_sleep:
            time.sleep(extra_sleep)

        # check video title element
        try:
            vt = page.evaluate(
                "document.querySelector('yt-formatted-string#video-title')?.textContent || document.querySelector('h1')?.textContent || document.querySelector('title')?.textContent || 'NONE'"
            )
            print(f"[video] title element: '{vt[:80] if vt else 'NONE'}'")
        except Exception:
            print("[video] title check failed")

        print(f"\n[RESULT] {name}: URL={page.url[:60]} title='{page.title()[:50]}'")
        return True
    except Exception as e:
        print(f"[ERROR] {name} failed after {time.time() - start:.1f}s: {str(e)[:150]}")
        return False
    finally:
        browser.close()


def main():
    if not PROXY_USER or not PROXY_KEY:
        print("ERROR: PROXY_USER or PROXY_KEY not set")
        sys.exit(1)

    consent_selector = """(() => {
        const btns = document.querySelectorAll('button');
        for (const b of btns) {
            const t = (b.textContent || '').toLowerCase();
            if (t.includes('accept') || t.includes('reject') || t.includes('agree')) {
                b.click();
                return b.textContent.trim();
            }
        }
        return null;
    })()"""

    results = {}

    with sync_playwright() as p:
        # Strategy 1: domcontentloaded + consent handling
        results["domcontentloaded"] = try_strategy(
            p, "domcontentloaded+consent", YT_URL, "domcontentloaded", consent_selector
        )

        # Strategy 2: hl=en parameter + commit + longer settle
        results["hl_en"] = try_strategy(
            p, "hl_en+consent", YT_URL + "&hl=en&gl=US", "commit", consent_selector, extra_sleep=5
        )

        # Strategy 3: load wait condition
        results["load"] = try_strategy(p, "load", YT_URL, "load", None)

    print(f"\n{'=' * 60}")
    print("SUMMARY:")
    for k, v in results.items():
        print(f"  {k}: {'WORKED' if v else 'FAILED'}")
    print("=" * 60)


if __name__ == "__main__":
    main()