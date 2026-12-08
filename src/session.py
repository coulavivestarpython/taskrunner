import os
import random
import time
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

from config import DEVICES, ADSTERRA, BLUESKY, CAPTCHA_SELECTORS, CAPTCHA_TEXT, log_line, lang_for, tz_for

TIER = os.environ.get("COMPUTE_TIER", "2")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)
SHOT_COUNT = 0


def human_sleep(lo, hi):
    time.sleep(random.uniform(lo, hi))


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def pick_device(mode):
    if mode == "manual":
        return DEVICES["desktop"]
    return random.choice(list(DEVICES.values()))


def pick_link(source):
    if source == "adsterra":
        return random.choice(ADSTERRA)
    if source == "bluesky":
        return random.choice(BLUESKY)
    return random.choice(ADSTERRA + BLUESKY)


def is_captcha(page):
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


def capture_shot(page, label):
    global SHOT_COUNT
    SHOT_COUNT += 1
    try:
        page.screenshot(path=str(ARTIFACTS / f"shot-{SHOT_COUNT:03d}-{label}.png"))
    except Exception:
        pass


def human_scroll(page):
    """Variable-speed scroll with random pauses and occasional scroll-up."""
    for _ in range(random.randint(3, 7)):
        delta = random.randint(200, 600)
        page.mouse.wheel(0, delta if random.random() > 0.2 else -delta)
        human_sleep(0.4, 1.8)
        if random.random() < 0.15:
            human_sleep(1.5, 4)


def random_click(page):
    """Click an ad-like element with random offset."""
    candidates = page.query_selector_all("a, [class*='ad'], iframe")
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


def run_task(page, idx):
    log(log_line(TIER))
    link = pick_link(os.environ.get("SOURCE_MIX", "mix"))
    log(f"open {link}")
    page.goto(link, timeout=30000, wait_until="domcontentloaded")

    capture_shot(page, "loaded")

    if is_captcha(page):
        capture_shot(page, "captcha")
        log("verify required")
        return False

    human_scroll(page)
    capture_shot(page, "scrolled")
    human_sleep(2, 6)

    if random.random() < 0.7:
        if random_click(page):
            capture_shot(page, "clicked")
            log("interaction")
        human_sleep(1, 4)

    log("completed")
    return True


def main():
    count = int(os.environ.get("TASK_COUNT", "3"))
    device = pick_device(os.environ.get("DEVICE_MODE", "random"))
    region = os.environ.get("REGION_MODE", "random")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=device["ua"],
            viewport=device["viewport"],
            has_touch=device["touch"] > 0,
            locale=lang_for("us") if region == "random" else "en-US",
            timezone_id=tz_for("us"),
        )
        page = context.new_page()

        for i in range(count):
            ok = run_task(page, i)
            if not ok:
                log("retry later")
            human_sleep(2, 8)

        context.close()
        browser.close()
    log("session ended")


if __name__ == "__main__":
    main()