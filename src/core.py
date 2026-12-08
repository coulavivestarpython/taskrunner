import os
import random
import time
from datetime import datetime

from playwright.sync_api import sync_playwright

from data import DEVICES, ADSTERRA, BLUESKY, REGIONS, lang_for, tz_for
from logs import log, log_line, human_sleep
from ports import free_port_scan, repo_hash_offset, proxy_url, STICKY_HOST
from profile import pick_device, pick_browser, pick_country, build_profile
from utils import human_scroll, random_click, is_captcha, dismiss_dialog, check_proxy
from capture import save_screenshot, save_env, get_artifacts_dir

# Environment variables from workflow
TIER = os.environ.get("COMPUTE_TIER", "2")
TASK_COUNT = int(os.environ.get("TASK_COUNT", "3"))
REGION_MODE = os.environ.get("REGION_MODE", "random")
DEVICE_MODE = os.environ.get("DEVICE_MODE", "random")
CLICK_TARGET = os.environ.get("CLICK_TARGET", "0")
SOURCE_MIX = os.environ.get("SOURCE_MIX", "adsterra")
SESSION_MIN = int(os.environ.get("SESSION_MINUTES", "30"))

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")

def pick_link(source):
    if source == "adsterra":
        return random.choice(ADSTERRA)
    if source == "bluesky":
        return random.choice(BLUESKY)
    return random.choice(ADSTERRA + BLUESKY)

def run_job(index, tier, country, device, click_target):
    """Run a single job with full proxy + human behavior"""
    log(tier, f"task {index + 1} initiated")
    
    # Select link
    link = pick_link(SOURCE_MIX)
    log(tier, f"open {link}")
    
    # Build profile
    profile = build_profile(device, country, tier)
    
    # Port selection
    port = free_port_scan(repo_hash_offset(os.environ.get("GITHUB_REPO_NAME", "repo")))
    proxy = proxy_url(port, PROXY_USER, PROXY_KEY, country, refresh=9)
    log(tier, f"connection established")
    
    # Launch browser with proxy
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            proxy={"server": f"http://{STICKY_HOST}:{port}"},
            args=["--disable-blink-features=AutomationControlled", "--no-first-run"]
        )
        context = browser.new_context(
            user_agent=profile["ua"],
            viewport=profile["viewport"],
            has_touch=profile["touch"] > 0,
            locale=profile["lang"],
            timezone_id=profile["tz"],
        )
        page = context.new_page()
        
        try:
            # Verify proxy first
            check_proxy(page)
            dismiss_dialog(page)
            
            # Navigate to target link
            page.goto(link, timeout=30000, wait_until="domcontentloaded")
            log(tier, f"page loaded")
            
            # Check captcha
            if is_captcha(page):
                log(tier, "verify required")
                save_screenshot(page, "captcha")
                return False
            
            # Wait for session duration (human-like)
            wait_time = random.randint(60, 120)
            log(tier, f"session active ({wait_time}s)")
            time.sleep(wait_time)
            
            # Human scroll
            human_scroll(page)
            save_screenshot(page, "scrolled")
            
            # Random click if target set
            if click_target and click_target > 0:
                if random_click(page):
                    log(tier, "interaction")
                    save_screenshot(page, "clicked")
            
            log(tier, "completed")
            return True
            
        except Exception as e:
            log(tier, f"error: {str(e)[:100]}")
            return False
        finally:
            context.close()
            browser.close()

def main():
    log(TIER, "session initialized")
    
    # Calculate click target
    click_count = int(CLICK_TARGET) if CLICK_TARGET != "0" else 0
    
    for i in range(TASK_COUNT):
        # Pick country
        country = pick_country(REGION_MODE, list(REGIONS.keys()))
        
        # Pick device
        device = pick_device(DEVICE_MODE)
        
        # Run job
        run_job(i, TIER, country, device, click_count)
        
        # Gap between jobs
        human_sleep(2, 8)
    
    log(TIER, "session ended")

if __name__ == "__main__":
    main()