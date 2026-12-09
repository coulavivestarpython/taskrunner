import os
import random
import time
from datetime import datetime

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