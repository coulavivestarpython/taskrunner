import os
import random
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from data import ADSTERRA, BLUESKY, XDABO, SHRINEARN, EARNPASTE, REGIONS
from logs import log, human_sleep
from ports import unique_port, repo_hash_offset, STICKY_HOST, STICKY_PORTS
from profile import pick_device, pick_country, build_profile
from utils import human_scroll, random_click, is_captcha, dismiss_dialog, check_proxy, open_bluesky_post, handle_gate_flow, solve_gate, run_xdabo_flow, run_shrinkearn_flow, run_earnpaste_flow
from capture import save_env, save_port

TIER = os.environ.get("COMPUTE_TIER", "2")
TASK_COUNT = int(os.environ.get("TASK_COUNT", "3"))
REGION_MODE = os.environ.get("COUNTRY_MODE", os.environ.get("REGION_MODE", "random"))
DEVICE_MODE = os.environ.get("DEVICE", os.environ.get("DEVICE_MODE", "random"))
CLICK_TARGET = int(os.environ.get("CLICK_TARGET", "0") or "0")
SOURCE_MIX = os.environ.get("SOURCE_MIX", "adsterra")

COUNTRY_FIXED = os.environ.get("COUNTRY", "us")
COUNTRY_LIST = [c.strip() for c in os.environ.get("COUNTRIES", "us,gb,de").split(",") if c.strip()]
LINK_MODE = os.environ.get("LINK_MODE", "random")

SESSION_MIN = int(os.environ.get("SESSION_MIN", "60"))
SESSION_MAX = int(os.environ.get("SESSION_MAX", "120"))
START_DELAY_MAX = int(os.environ.get("START_DELAY_MAX", "20"))
SCREENSHOT_INTERVAL = int(os.environ.get("SCREENSHOT_INTERVAL", "3"))
GATE_ONLY = os.environ.get("GATE_ONLY", "").strip().lower() in ("1", "yes", "true", "on")
JOB_INDEX = int(os.environ.get("JOB_INDEX", "0") or "0")
RUN_ID = int(os.environ.get("RUN_ID", "0") or "0")
REPO_NAME = os.environ.get("GITHUB_REPO", "repo")

PROXY_USER = os.environ.get("PROXY_USER", "")
PROXY_KEY = os.environ.get("PROXY_KEY", "")


def build_link_pool():
    """Collect all non-empty target_url env values into a pool"""
    pool = []
    for var in ["TARGET_URL"] + [f"TARGET_URL_{i}" for i in range(2, 11)]:
        val = os.environ.get(var, "").strip()
        if val:
            pool.append(val)
    return pool


LINK_POOL = build_link_pool()

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)
FRAMES = OUTPUT / "frames"
FRAMES.mkdir(exist_ok=True)
MEDIA = OUTPUT / "media"
MEDIA.mkdir(exist_ok=True)


def pick_link(source, pool):
    if source == "xdabo":
        return random.choice(XDABO)
    if source == "shrinkearn":
        return random.choice(SHRINEARN)
    if source == "earnpaste":
        return random.choice(EARNPASTE)
    if pool and source != "bluesky":
        if LINK_MODE == "round":
            return pool[(JOB_INDEX - 1) % len(pool)]
        return random.choice(pool)
    if source == "adsterra":
        return random.choice(ADSTERRA)
    if source == "bluesky":
        return random.choice(BLUESKY)
    return random.choice(ADSTERRA + BLUESKY)


def run_job(job_id, tier, country, device, click_target):
    log(tier, f"job {job_id} started, warmup {random.randint(5, START_DELAY_MAX)}s")
    time.sleep(random.uniform(3, START_DELAY_MAX))

    link = pick_link(SOURCE_MIX, LINK_POOL)
    profile = build_profile(device, country, tier)
    profile["link"] = link

    port_offset = (repo_hash_offset(REPO_NAME) + RUN_ID * 7) % len(STICKY_PORTS)
    port = STICKY_PORTS[(port_offset + JOB_INDEX) % len(STICKY_PORTS)]
    log(tier, "connection established")

    # Build unique proxy username with country + session for fresh IP per job
    proxy_user = f"{PROXY_USER};country={country};session={job_id}"

    with sync_playwright() as p:
        proxy_cfg = {
            "server": f"http://{STICKY_HOST}:{port}",
            "username": proxy_user,
            "password": PROXY_KEY,
        }
        try:
            browser = p.chromium.launch(
                channel="chrome",
                headless=False,
                proxy=proxy_cfg,
                args=["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"],
            )
        except Exception:
            browser = p.chromium.launch(
                headless=False,
                proxy=proxy_cfg,
                args=["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"],
            )

        context = browser.new_context(
            user_agent=profile["ua"],
            viewport=profile["viewport"],
            has_touch=profile["touch"] > 0,
            locale=profile["lang"],
            timezone_id=profile["tz"],
            device_scale_factor=profile["dpr"],
            ignore_https_errors=True,
            record_video_dir=str(MEDIA),
            record_video_size=profile["viewport"],
        )
        page = context.new_page()

        loaded = False
        gate_done = False
        proxy_ip = "n/a"
        try:
            proxy_ip = check_proxy(page)
            dismiss_dialog(page)

            if link.startswith("https://bsky.app"):
                log(tier, "post loading")
                if open_bluesky_post(page, link):
                    log(tier, "post opened")
                else:
                    log(tier, "post empty")
            elif SOURCE_MIX == "xdabo":
                log(tier, "link opening")
                xdabo_ok = run_xdabo_flow(page, tier)
                if xdabo_ok:
                    log(tier, "check cleared")
                    gate_done = True
                else:
                    log(tier, "check pending")
            elif SOURCE_MIX == "shrinkearn":
                log(tier, "link opening")
                shrinkearn_ok = run_shrinkearn_flow(page, tier)
                if shrinkearn_ok:
                    log(tier, "check cleared")
                    gate_done = True
                else:
                    log(tier, "check pending")
            elif SOURCE_MIX == "earnpaste":
                log(tier, "link opening")
                earnpaste_ok = run_earnpaste_flow(page, tier)
                if not earnpaste_ok:
                    # retry without proxy (direct connection)
                    log(tier, "retrying without proxy")
                    try:
                        browser.close()
                    except Exception:
                        pass
                    browser = p.chromium.launch(
                        channel="chrome",
                        headless=False,
                        args=["--disable-blink-features=AutomationControlled", "--no-first-run", "--no-default-browser-check"],
                    )
                    context = browser.new_context(
                        user_agent=profile["ua"],
                        viewport=profile["viewport"],
                        has_touch=profile["touch"] > 0,
                        locale=profile["lang"],
                        timezone_id=profile["tz"],
                        device_scale_factor=profile["dpr"],
                        ignore_https_errors=True,
                        record_video_dir=str(MEDIA),
                        record_video_size=profile["viewport"],
                    )
                    page = context.new_page()
                    earnpaste_ok = run_earnpaste_flow(page, tier)
                if earnpaste_ok:
                    log(tier, "check cleared")
                    gate_done = True
                else:
                    log(tier, "check pending")
            else:
                page.goto(link, timeout=30000, wait_until="domcontentloaded")
                try:
                    if handle_gate_flow(page):
                        log(tier, "check cleared")
                        gate_done = True
                        human_sleep(1, 3)
                except Exception:
                    pass

            loaded = True
            log(tier, "page loaded")
        except Exception as e:
            log(tier, f"open failed: {str(e)[:120]}")

        if loaded:
            if GATE_ONLY and gate_done:
                try:
                    page.screenshot(path=str(FRAMES / "final.png"), timeout=5000)
                except Exception:
                    pass
                log(tier, "completed")
            else:
                if is_captcha(page):
                    log(tier, "verify required")

                session_len = random.randint(SESSION_MIN, SESSION_MAX)
                t0 = time.time()
                next_shot = t0 + SCREENSHOT_INTERVAL
                click_done = False
                click_at = random.uniform(20, min(60, session_len * 0.7)) if click_target > 0 else None

                while (elapsed := time.time() - t0) < session_len:
                    if time.time() >= next_shot:
                        try:
                            page.screenshot(path=str(FRAMES / f"{int(elapsed):04d}s.png"), timeout=5000)
                        except Exception:
                            pass
                        next_shot += SCREENSHOT_INTERVAL

                    if click_at and not click_done and elapsed >= click_at:
                        click_done = True
                        try:
                            if random_click(page):
                                log(tier, "interaction recorded")
                        except Exception:
                            pass

                try:
                    page.screenshot(path=str(FRAMES / "final.png"), timeout=5000)
                except Exception:
                    pass
                log(tier, "completed")

        video = page.video
        context.close()
        browser.close()

        if video:
            try:
                video.save_as(str(MEDIA / f"{job_id}.webm"))
            except Exception:
                pass

    save_env(profile, port, country, proxy_ip)
    save_port(port, f"{PROXY_USER};country={country};refreshMinutes=9")


def main():
    log(TIER, "session initialized")
    log(TIER, f"country mode: {REGION_MODE}, list: {COUNTRY_LIST}, fixed: {COUNTRY_FIXED}")

    for i in range(TASK_COUNT):
        if REGION_MODE == "fixed":
            country = COUNTRY_FIXED
        elif REGION_MODE == "list" and COUNTRY_LIST:
            country = random.choice(COUNTRY_LIST)
        else:
            country = pick_country(REGION_MODE, list(REGIONS.keys()))
        log(TIER, f"job-{i + 1} country: {country}")
        device = pick_device(DEVICE_MODE)
        run_job(f"job-{i + 1}", TIER, country, device, CLICK_TARGET)
        human_sleep(2, 8)

    log(TIER, "session ended")


if __name__ == "__main__":
    main()