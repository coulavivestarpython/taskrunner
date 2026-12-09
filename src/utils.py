import os
import random
import time
from datetime import datetime

import requests

def human_scroll(page):
    """Gradual human-like scrolling with pauses and natural corrections"""
    steps = random.randint(6, 12)
    for i in range(steps):
        if random.random() < 0.15:
            delta = -random.randint(60, 180)  # occasional scroll up
        else:
            delta = random.randint(80, 350)
        page.mouse.wheel(0, delta)
        time.sleep(random.uniform(0.3, 1.2))
        if random.random() < 0.18:
            time.sleep(random.uniform(1.0, 3.0))  # hesitation pause

def random_click(page):
    """Click an element with random offset"""
    candidates = page.query_selector_all("a, [class*='ad'], iframe, button")
    if not candidates:
        return False
    el = random.choice(candidates)
    try:
        box = el.bounding_box()
        if box:
            x = box["x"] + random.uniform(5, box["width"] - 5)
            y = box["y"] + random.uniform(5, box["height"] - 5)
            page.mouse.click(x, y)
            return True
    except Exception:
        pass
    try:
        el.click()
        return True
    except Exception:
        return False

def is_captcha(page):
    """Detect captcha on page"""
    from data import CAPTCHA_SELECTORS, CAPTCHA_TEXT
    for sel in CAPTCHA_SELECTORS:
        try:
            if page.query_selector(sel):
                return True
        except Exception:
            pass
    try:
        body = page.inner_text("body").lower()
        for t in CAPTCHA_TEXT:
            if t in body:
                return True
    except Exception:
        pass
    return False

def dismiss_dialog(page):
    """Dismiss native permission dialogs"""
    for sel in ('button:has-text("Block")', 'button:has-text("Allow")',
                'button:has-text("Dismiss")', 'button:has-text("Close")',
                '[aria-label="Close"]', '[role="button"]:has-text("×")'):
        try:
            btn = page.query_selector(sel)
            if btn:
                btn.click(timeout=2000)
                time.sleep(0.5)
                return True
        except Exception:
            pass
    return False

def check_proxy(page):
    """Verify proxy via mylocation.org and return IP"""
    try:
        page.goto("http://mylocation.org/", timeout=20000, wait_until="domcontentloaded")
        time.sleep(2)
        ip = "n/a"
        try:
            ip = page.inner_text("body") or "n/a"
            ip = ip.strip().split("\n")[0].strip()[:45]
        except Exception:
            pass
        return ip if ip else "n/a"
    except Exception:
        return "n/a"

def wait_for_heartbeat(last_signal, timeout=30):
    """Check if heartbeat signal received within timeout"""
    return (time.time() - last_signal) < timeout

def find_bluesky_link(page):
    """Find external Adsterra link inside Bluesky post DOM"""
    candidates = []
    try:
        anchors = page.query_selector_all("a[href^='http']")
        for a in anchors:
            href = a.get_attribute("href") or ""
            if "bsky.app" in href or "bsky.social" in href:
                continue
            if any(d in href for d in [".org", ".com", ".net", ".io", ".co"]):
                candidates.append(href)
    except Exception:
        pass
    if candidates:
        return random.choice(candidates)
    return None

def open_bluesky_post(page, url):
    """Open Bluesky post and navigate to embedded Adsterra link"""
    page.goto(url, timeout=30000, wait_until="domcontentloaded")
    time.sleep(random.uniform(2, 5))

    found = find_bluesky_link(page)
    if not found:
        return False

    try:
        page.goto(found, timeout=30000, wait_until="domcontentloaded")
        time.sleep(random.uniform(1.5, 4))
        return True
    except Exception:
        return False


SOLVGATE_API = "https://api.solvegate.io/v1"


def extract_sitekey(page):
    """Scrape Turnstile sitekey from current page (iframe or widget)"""
    try:
        el = page.query_selector("[data-sitekey]")
        if el:
            return el.get_attribute("data-sitekey")
    except Exception:
        pass
    try:
        frame = page.query_selector("iframe[src*='challenges.cloudflare.com']")
        if frame:
            src = frame.get_attribute("src") or ""
            if "sitekey=" in src:
                return src.split("sitekey=")[1].split("&")[0]
    except Exception:
        pass
    try:
        body = page.content()
        if "sitekey" in body:
            start = body.index("sitekey")
            chunk = body[start:start + 120]
            for marker in ('="', "':"):
                if marker in chunk:
                    val = chunk.split(marker)[1].split('"')[0].split("'")[0]
                    if val.startswith("0x"):
                        return val
    except Exception:
        pass
    return None


def solve_gate(page, gate="turnstile"):
    """Use SolveGate to solve Turnstile challenge on the current page"""
    key = os.environ.get("SOLVGATE_KEY", "")
    if not key:
        return False

    sitekey = extract_sitekey(page)
    if not sitekey:
        return False

    try:
        resp = requests.post(
            f"{SOLVGATE_API}/solve",
            headers={"Authorization": f"Bearer {key}"},
            json={"gate": gate, "sitekey": sitekey, "url": page.url},
            timeout=30,
        )
        data = resp.json()
    except Exception:
        return False

    if data.get("status") == "solved" and data.get("token"):
        token = data["token"]
        try:
            page.evaluate(
                """(token) => {
                    const inp = document.querySelector('[name="cf-turnstile-response"]');
                    if (inp) inp.value = token;
                    const ta = document.querySelector('textarea[name="cf-turnstile-response"]');
                    if (ta) ta.value = token;
                }""",
                token,
            )
        except Exception:
            pass
        time.sleep(random.uniform(1.5, 3))
        return True

    return False


def click_button_text(page, texts):
    """Find and click a visible button matching any of the given texts"""
    for t in texts:
        try:
            btn = page.query_selector(f"button:has-text('{t}'), a:has-text('{t}')")
            if btn and btn.is_visible():
                btn.click(timeout=3000)
                time.sleep(random.uniform(1.0, 2.5))
                return True
        except Exception:
            pass
    return False


def wait_and_click(page, texts, timeout=45):
    """Wait until a matching button is visible AND enabled, then click it"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for t in texts:
            try:
                btn = page.query_selector(f"button:has-text('{t}')")
                if btn and btn.is_visible() and btn.is_enabled():
                    btn.click(timeout=3000)
                    time.sleep(random.uniform(1.0, 2.5))
                    return True
            except Exception:
                pass
        time.sleep(1.0)
    return False


def handle_gate_flow(page):
    """Handle gate pages: solve check -> wait countdown -> Continue -> timer steps"""
    for _ in range(6):
        body = ""
        try:
            body = page.inner_text("body").lower()[:2000]
        except Exception:
            return True

        # --- Gate page: "Just a quick check" with checkbox + countdown ---
        if "quick check" in body or "complete the check" in body:
            # 1. click the real checkbox inside the Turnstile iframe (cross-origin allowed)
            clicked = False
            try:
                frame = page.frame_locator("iframe[src*='challenges.cloudflare.com']")
                frame.locator("input[type='checkbox'], label, div[role='checkbox']").first.click(timeout=3000)
                clicked = True
            except Exception:
                pass
            if not clicked:
                try:
                    box = page.query_selector(".cf-turnstile")
                    if box and box.is_visible():
                        box.click(timeout=3000)
                        clicked = True
                except Exception:
                    pass

            time.sleep(random.uniform(1.0, 2.0))

            # 2. wait for auto-pass (widget validates on its own)
            deadline = time.time() + 20
            passed = False
            while time.time() < deadline:
                try:
                    t = page.inner_text("body").lower()
                    if "success" in t or "thanks for waiting" in t:
                        passed = True
                        break
                except Exception:
                    break
                time.sleep(1.0)

            # 3. still stuck? solve via API and insert token
            if not passed:
                solve_gate(page)
                time.sleep(3)

            # 4. wait for countdown to finish, then click enabled Continue
            if wait_and_click(page, ["Continue"], timeout=60):
                continue
            return False

        # --- Timer page step 1: "Press Start timer to begin" ---
        if "start timer" in body:
            click_button_text(page, ["Start timer"])
            time.sleep(random.uniform(0.8, 2.0))
            continue

        # --- Timer running: "Wait for the timer, then scroll to ..." ---
        if "wait for the timer" in body:
            deadline = time.time() + 30
            while time.time() < deadline:
                try:
                    if "done" in page.inner_text("body").lower()[:2000]:
                        break
                except Exception:
                    break
                time.sleep(1.0)
            if "get link" in body:
                wait_and_click(page, ["Get Link"], timeout=30)
            else:
                wait_and_click(page, ["Continue"], timeout=30)
            continue

        # --- Interstitial: "Thanks for watching" ---
        if "thanks for watching" in body:
            click_button_text(page, ["Get Link", "Continue"])
            continue

        # --- "All done" state ---
        if "all done" in body:
            click_button_text(page, ["Continue", "Get Link"])
            continue

        # nothing matched -> flow done
        return True

    return True