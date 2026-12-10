import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from playwright.sync_api import sync_playwright

YT_URL = "https://www.youtube.com/watch?v=ufbXnJQKMes"

def test_comments(p):
    print("Testing comment link extraction WITHOUT proxy...")
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(
        viewport={"width": 1280, "height": 800},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    )
    start = time.time()
    try:
        page.goto(YT_URL, timeout=90000, wait_until="commit")
        print(f"[goto] done in {time.time() - start:.1f}s")
        time.sleep(6)

        # Scroll down to load comments
        for _ in range(3):
            page.evaluate("window.scrollBy(0, 800);")
            time.sleep(2)

        # List all anchors that look like external links or redirects
        anchors = page.evaluate("""(() => {
            const out = [];
            const links = document.querySelectorAll('a');
            for (const a of links) {
                const href = a.href || '';
                if (href.includes('cutw.in') || href.includes('masrawytrend') || href.includes('youtube.com/redirect')) {
                    out.push({ href: href.slice(0, 120), text: (a.textContent || '').trim().slice(0, 60) });
                }
            }
            return out.slice(0, 15);
        })()""")
        print("\n[anchors] found:")
        for a in anchors:
            print(f"  text='{a['text']}' href={a['href']}")

        # Also check raw text for cutw.in string anywhere on page
        has_cutw = page.evaluate("document.documentElement.innerHTML.includes('cutw.in')")
        print(f"\n[raw] page HTML contains 'cutw.in': {has_cutw}")

        if has_cutw:
            idx = page.evaluate("document.documentElement.innerHTML.indexOf('cutw.in')")
            snippet = page.evaluate(f"document.documentElement.innerHTML.slice({max(0, idx - 150)}, {idx + 150})")
            print(f"[raw] snippet: ...{snippet}...")

        # Test the actual extraction logic: anchor whose visible text starts with http
        link = page.evaluate("""(() => {
            const links = document.querySelectorAll('a');
            for (const a of links) {
                const text = (a.textContent || '').trim();
                if (text.startsWith('http') && a.offsetParent !== null) {
                    return text;
                }
            }
            return null;
        })()""")
        print(f"\n[extract] link text: {link}")

        print("\n[RESULT]", "LINK FOUND" if link else "NO LINK")
    except Exception as e:
        print(f"[ERROR] {str(e)[:200]}")
    finally:
        browser.close()

if __name__ == "__main__":
    with sync_playwright() as p:
        test_comments(p)