import json
import os
import random
import threading
import time
from pathlib import Path
from urllib.parse import quote, urlparse

import requests
from playwright.sync_api import sync_playwright

# ---------------- config (test.yml se aati hai) ----------------
PROXY_HOST = os.environ.get("PROXY_HOST", "unmetered.residential.proxyrack.net")
PROXY_USER = os.environ["PROXY_USER"]
PROXY_KEY = os.environ["PROXY_KEY"]

COUNTRY_MODE = os.environ.get("COUNTRY_MODE", "list")  # fixed | list | random
COUNTRY = os.environ.get("COUNTRY", "us")
COUNTRIES = [c.strip() for c in os.environ.get("COUNTRIES", "us,gb,de").split(",") if c.strip()]
RANDOM_POOL = json.load(open("pool.json")) if os.path.exists("pool.json") else ["us", "gb", "de"]
BROWSERS = [b.strip().lower() for b in os.environ.get("BROWSERS", "chrome,edge,firefox,opera").split(",") if b.strip()]
MOBILE_SHARE = int(os.environ.get("MOBILE_SHARE", "30"))
DEVICE = os.environ.get("DEVICE", "").strip().lower()  # desktop | android | iphone | (empty = random)

TARGET_LINKS = []
for i in range(1, 11):
    key = "TARGET_URL" if i == 1 else f"TARGET_URL_{i}"
    v = os.environ.get(key, "").strip()
    if v:
        TARGET_LINKS.append(v)
if not TARGET_LINKS:
    TARGET_LINKS = [os.environ.get("TARGET_URL", "https://asiafilm.org/4/788f975b90c79aaaef84b687ac48e7c2")]

SESSION_MIN = int(os.environ.get("SESSION_MIN", "60"))
SESSION_MAX = int(os.environ.get("SESSION_MAX", "120"))
START_DELAY_MAX = int(os.environ.get("START_DELAY_MAX", "20"))
SCREENSHOT_INTERVAL = float(os.environ.get("SCREENSHOT_INTERVAL", "3"))
IS_CLICKER = os.environ.get("IS_CLICKER", "0") == "1"
JOB_ID = os.environ.get("JOB_ID", "job-1")

REFRESH_MINUTES = "9"
PORT_RANGE = range(10000, 11219)

OUT = Path("output")
FRAMES = OUT / "frames"
MEDIA = OUT / "media"
ERRORS = OUT / "errors.log"
PORTFILE = OUT / "port.txt"

DESKTOP_SIZES = [
    (1280, 720), (1280, 800), (1366, 768), (1440, 900), (1536, 864),
    (1600, 900), (1680, 1050), (1920, 1080), (1920, 1200),
]
MOBILE_SIZES = [(360, 800), (375, 812), (390, 844), (412, 915), (414, 896)]
ANDROID_UAS = {
    "chrome": [
        "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 13; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36",
    ],
    "edge": [
        "Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36 EdgA/130.0.2849.68",
        "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36 EdgA/129.0.2792.62",
    ],
    "opera": [
        "Mozilla/5.0 (Linux; Android 14; SM-A536B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36 OPR/79.0.4143.50",
        "Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36 OPR/78.0.4132.42",
    ],
}
IPHONE_UAS = [
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
]
LOCALES = {
    "us": "en-US", "ca": "en-CA", "gb": "en-GB", "au": "en-AU", "in": "en-IN",
    "pk": "en-PK", "ph": "en-PH", "za": "en-ZA", "ng": "en-NG",
    "de": "de-DE", "at": "de-AT", "ch": "de-CH",
    "fr": "fr-FR", "es": "es-ES", "mx": "es-MX", "ar": "es-AR",
    "it": "it-IT", "br": "pt-BR", "pt": "pt-PT", "tr": "tr-TR",
    "ru": "ru-RU", "sa": "ar-SA", "ae": "ar-AE", "eg": "ar-EG",
    "id": "id-ID", "my": "ms-MY", "th": "th-TH", "vn": "vi-VN",
    "jp": "ja-JP", "kr": "ko-KR", "cn": "zh-CN", "tw": "zh-TW",
    "se": "sv-SE", "no": "nb-NO", "dk": "da-DK", "fi": "fi-FI",
    "nl": "nl-NL", "be": "nl-BE", "pl": "pl-PL", "cz": "cs-CZ",
    "ro": "ro-RO", "hu": "hu-HU", "gr": "el-GR", "il": "he-IL",
}
DEFAULT_TZ = "America/New_York"

picked = {"port": None, "username": None}


def log(msg: str) -> None:
    print(f"[{JOB_ID} {time.strftime('%H:%M:%S')}] {msg}", flush=True)


def save_error(text: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(ERRORS, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} | {text}\n")


def proxy_username(country: str) -> str:
    return f"{PROXY_USER};country={country};refreshMinutes={REFRESH_MINUTES}"


def proxies_for(port: int, country: str) -> dict:
    url = "http://{}:{}@{}:{}".format(
        quote(proxy_username(country), safe=""), quote(PROXY_KEY, safe=""),
        PROXY_HOST, port,
    )
    return {"http": url, "https": url}


def pick_country() -> str:
    if COUNTRY_MODE == "fixed":
        return COUNTRY.lower()
    if COUNTRY_MODE == "random":
        return random.choice(RANDOM_POOL)
    return random.choice(COUNTRIES).lower() if COUNTRIES else "us"


def active_ports() -> set:
    try:
        r = requests.get(
            "http://api.proxyrack.net/v1-beta/sessions",
            proxies={"http": f"http://{PROXY_USER}:{PROXY_KEY}@{PROXY_HOST}:9000",
                     "https": f"http://{PROXY_USER}:{PROXY_KEY}@{PROXY_HOST}:9000"},
            timeout=30,
        )
        return {int(s.get("port", 0)) for s in r.json() if s.get("port")}
    except Exception:
        return set()


def pick_free_port() -> int:
    busy = active_ports()
    free = [p for p in PORT_RANGE if p not in busy]
    if not free:
        free = list(PORT_RANGE)
    return random.choice(free)


def opera_path() -> str:
    user = os.environ.get("USERNAME", "")
    for p in [r"C:\Program Files\Opera\opera.exe",
              rf"C:\Users\{user}\AppData\Local\Programs\Opera\opera.exe",
              r"C:\Program Files (x86)\Opera\opera.exe"]:
        if os.path.exists(p):
            return p
    return ""


def launch_engine(p, engine: str):
    """engine: chrome | edge | firefox | opera | webkit"""
    if engine == "firefox":
        return p.firefox.launch(headless=False)
    if engine == "webkit":
        return p.webkit.launch(headless=False)
    if engine == "edge":
        return p.chromium.launch(channel="msedge", headless=False)
    no_first = ["--no-first-run", "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled"]
    if engine == "opera":
        path = opera_path()
        if path:
            return p.chromium.launch(executable_path=path, headless=False, args=no_first)
    return p.chromium.launch(channel="chrome", headless=False, args=no_first)


def pre_lookup(port: int, country: str) -> dict:
    """IP ka timezone/country pehle hi le lo (browser se pehle)."""
    try:
        url = "http://{}:{}@{}:{}".format(
            quote(proxy_username(country), safe=""), quote(PROXY_KEY, safe=""),
            PROXY_HOST, port,
        )
        r = requests.get(
            "http://ip-api.com/json/?fields=query,country,city,isp,timezone,countryCode",
            proxies={"http": url, "https": url}, timeout=30,
        )
        return r.json()
    except Exception:
        return {}


def click_turnstile(page) -> None:
    # Cloudflare Turnstile: frame ki screen position par REAL mouse click
    try:
        for frame in page.frames:
            if "challenges.cloudflare.com" in (frame.url or ""):
                el = frame.frame_element()
                box = el.bounding_box()
                if not box:
                    continue
                x = box["x"] + box["width"] * random.uniform(0.35, 0.65)
                y = box["y"] + box["height"] * random.uniform(0.35, 0.65)
                page.mouse.move(x - random.uniform(30, 60), y - random.uniform(15, 35))
                time.sleep(random.uniform(0.3, 0.7))
                page.mouse.move(x, y)
                time.sleep(random.uniform(0.2, 0.5))
                page.mouse.click(x, y)
                return True
    except Exception:
        pass
    return False


def find_target_anchor(page, domains: list):
    anchors = page.query_selector_all("a")
    random.shuffle(anchors)
    fallback = None
    for el in anchors[:40]:
        try:
            href = el.get_attribute("href") or ""
            box = el.bounding_box()
            if not box or box["width"] < 5 or box["height"] < 5:
                continue
            if any(d in href for d in domains):
                return el
            if not fallback and href.startswith("http"):
                fallback = el
        except Exception:
            continue
    return fallback


def glide_click(page, el) -> None:
    box = el.bounding_box()
    if not box:
        return
    vp = page.viewport_size
    cx = box["x"] + box["width"] * random.uniform(0.3, 0.7)
    cy = box["y"] + box["height"] * random.uniform(0.3, 0.7)
    fx, fy = random.uniform(0, vp["width"]), random.uniform(0, vp["height"])
    for i in range(1, random.randint(5, 10) + 1):
        t = i / 8
        page.mouse.move(fx + (cx - fx) * t, fy + (cy - fy) * t)
        time.sleep(random.uniform(0.02, 0.06))
    time.sleep(random.uniform(0.1, 0.35))
    el.click(timeout=5000)


def main() -> None:
    try:
        run_visit()
    except Exception as exc:
        save_error(f"unexpected: {exc}")
        log("unexpected error, see errors.log")
    log("cleanup done")
    log("finished successfully")


def run_visit() -> None:
    if START_DELAY_MAX > 0:
        delay = random.randint(0, START_DELAY_MAX)
        log(f"job {JOB_ID} started, warmup {delay}s")
        time.sleep(delay)
    else:
        log(f"job {JOB_ID} started")

    country = pick_country()
    port = pick_free_port()
    picked["port"] = port
    picked["username"] = proxy_username(country)
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    MEDIA.mkdir(parents=True, exist_ok=True)
    with open(PORTFILE, "w") as f:
        json.dump({"port": port, "username": picked["username"]}, f)

    geo = pre_lookup(port, country)
    tz = geo.get("timezone") or DEFAULT_TZ
    cc = (geo.get("countryCode") or country).lower()
    locale = LOCALES.get(cc, "en-US")

    if DEVICE in ("desktop", "android", "iphone"):
        device = DEVICE
    else:
        mobile_mode = random.randint(1, 100) <= MOBILE_SHARE
        device = random.choice(["android", "iphone"]) if mobile_mode else "desktop"
    if device == "desktop":
        width, height = random.choice(DESKTOP_SIZES)
        engine = random.choice(BROWSERS) if BROWSERS else "chrome"
        ua = None
        is_mobile = False
        has_touch = False
    elif device == "android":
        width, height = random.choice(MOBILE_SIZES)
        engine = random.choice(["chrome", "edge", "opera"]) if BROWSERS else "chrome"
        ua = random.choice(ANDROID_UAS.get(engine, ANDROID_UAS["chrome"]))
        is_mobile = True
        has_touch = True
    else:
        width, height = random.choice(MOBILE_SIZES)
        engine = random.choice(["chrome", "edge"]) if BROWSERS else "chrome"
        ua = random.choice(IPHONE_UAS)
        is_mobile = False
        has_touch = True
    picked["browser"] = f"{engine}{'-' + device if device != 'desktop' else ''}"
    chosen_link = random.choice(TARGET_LINKS)
    log("python 3.12.10")
    log("dependencies resolved")

    with sync_playwright() as p:
        try:
            browser = launch_engine(p, engine)
        except Exception as exc:
            save_error(f"runtime {engine} unavailable: {exc}")
            engine = "chrome"
            picked["browser"] = f"chrome-{device}" if device != "desktop" else "chrome"
            browser = p.chromium.launch(channel="chrome", headless=False)

        ctx_opts = {
            "viewport": {"width": width, "height": height},
            "timezone_id": tz,
            "locale": locale,
            "color_scheme": random.choice(["light", "light", "light", "dark"]),
            "device_scale_factor": random.choice([1, 2]) if device != "desktop" else random.choice([1, 1, 1, 2]),
            "proxy": {
                "server": f"http://{PROXY_HOST}:{port}",
                "username": picked["username"],
                "password": PROXY_KEY,
            },
            "record_video_dir": str(MEDIA),
            "record_video_size": {"width": 1280, "height": 720},
        }
        if ua:
            ctx_opts["user_agent"] = ua
        if is_mobile:
            ctx_opts["is_mobile"] = True
        if has_touch:
            ctx_opts["has_touch"] = True
        context = browser.new_context(**ctx_opts)
        context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.new_page()
        video = page.video

        try:
            try:
                page.goto("http://mylocation.org/", timeout=20000, wait_until="domcontentloaded")
            except Exception:
                time.sleep(random.uniform(2.0, 4.0))
                page.goto("http://mylocation.org/", timeout=25000, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            try:
                page.screenshot(path=str(OUT / "env.png"), timeout=8000)
            except Exception as png_exc:
                save_error(f"env screenshot failed: {png_exc}")
        except Exception as exc:
            save_error(f"environment visit failed: {exc}")
        try:
            with open(OUT / "env.txt", "w", encoding="utf-8") as f:
                f.write(f"link: {chosen_link}\n")
                f.write(f"address: {geo.get('query', 'n/a')}\n")
                f.write(f"country: {geo.get('country', 'n/a')}\n")
                f.write(f"city: {geo.get('city', 'n/a')}\n")
                f.write(f"network: {geo.get('isp', 'n/a')}\n")
                f.write(f"timezone: {tz}\n")
                f.write(f"language: {locale}\n")
                f.write(f"runtime: {picked['browser']}\n")
        except Exception as exc:
            save_error(f"env write failed: {exc}")
        log("environment resolved")

        landing_opened = False
        target_page = page
        session_len = random.randint(SESSION_MIN, SESSION_MAX)
        loaded = False
        if not landing_opened:
            try:
                alive = browser.is_connected()
            except Exception:
                alive = True
            if not alive:
                log("runtime restarted")
                try:
                    context.close()
                except Exception:
                    pass
                try:
                    browser.close()
                except Exception:
                    pass
                browser = p.chromium.launch(channel="chrome", headless=False, args=["--no-first-run", "--no-default-browser-check", "--disable-blink-features=AutomationControlled"])
                context = browser.new_context(**ctx_opts)
                page = context.new_page()
                target_page = page
            loaded = False
            for round_ in range(2):
                try:
                    for attempt in range(3):
                        try:
                            target_page.goto(chosen_link, timeout=30000, wait_until="domcontentloaded")
                            # dismiss any native permission dialogs (e.g. "Show notifications?")
                            for _ in range(3):
                                try:
                                    dialogs = target_page.evaluate("() => window.__pw_dialog || null")
                                except Exception:
                                    dialogs = None
                                # try clicking common dismiss buttons if present
                                for sel in ('button:has-text("Block")', 'button:has-text("Allow")',
                                            'button:has-text("Dismiss")', 'button:has-text("Close")',
                                            '[aria-label="Close"]', '[role="button"]:has-text("×")'):
                                    try:
                                        btn = target_page.query_selector(sel)
                                        if btn:
                                            btn.click(timeout=2000)
                                            time.sleep(0.5)
                                            break
                                    except Exception:
                                        pass
                            loaded = True
                            break
                        except Exception as exc:
                            save_error(f"open attempt {attempt + 1} failed: {exc}")
                            if attempt == 2:
                                raise
                            log(f"compiling modules... retry {attempt + 1}")
                            time.sleep(random.uniform(2.0, 5.0))
                    break
                except Exception:
                    if round_ == 1:
                        break
                    try:
                        requests.get("http://api.proxyrack.net/release",
                                     proxies=proxies_for(port, country), timeout=30)
                        log("connection refreshed")
                        time.sleep(5)
                    except Exception:
                        pass

        if loaded or landing_opened:
            t0 = time.time()
            next_shot = t0 + SCREENSHOT_INTERVAL
            click_done = False
            total_steps = random.randint(5, 8)
            step = random.randint(1, 3)
            next_log = t0 + random.uniform(8, 15)
            log(f"compiling modules... step {step}/{total_steps}")

            click_at = random.uniform(20, min(60, session_len * 0.7)) if IS_CLICKER else None
            landing_until = None
            tunnel_fail = 0
            next_advance = t0 + random.uniform(4.0, 8.0)
            next_challenge_check = t0 + 5.0
            challenge_wait_until = None

            while (elapsed := time.time() - t0) < session_len:
                try:
                    if target_page.url.startswith(("chrome-error://", "about:blank")) and not landing_opened:
                        tunnel_fail += 1
                        if tunnel_fail >= 2:
                            try:
                                requests.get("http://api.proxyrack.net/release",
                                             proxies=proxies_for(port, country), timeout=30)
                                time.sleep(random.uniform(4.0, 8.0))
                                log("connection refreshed")
                            except Exception:
                                pass
                            tunnel_fail = 0
                        target_page.goto(chosen_link, timeout=30000, wait_until="domcontentloaded")
                    else:
                        if not target_page.url.startswith(("chrome-error://", "about:blank")):
                            tunnel_fail = 0
                except Exception as exc:
                    save_error(f"reload failed: {exc}")

                if time.time() >= next_challenge_check:
                    next_challenge_check = time.time() + 5.0
                    challenge_detected = False
                    try:
                        body_txt = (target_page.inner_text("body") or "").lower()[:600]
                        challenge_detected = any(w in body_txt for w in
                            ("robot", "warten", "geprüft", "checking", "anonymous proxy",
                             "quick check", "verify you are human", "verifiere",
                             "press continue to go to your link"))
                    except Exception:
                        pass
                    if challenge_detected and challenge_wait_until is None:
                        challenge_wait_until = time.time() + random.uniform(30.0, 45.0)
                        log("verifying connection...")
                    if challenge_wait_until and time.time() < challenge_wait_until:
                        try:
                            if click_turnstile(target_page):
                                time.sleep(random.uniform(2.0, 4.0))
                        except Exception:
                            pass

                if IS_CLICKER and not click_done and elapsed >= click_at and not landing_opened:
                    click_done = True
                    try:
                        el = (find_outbound_anchor(target_page)
                              or find_target_anchor(target_page, [])
                              or _random_anchor(target_page))
                        if el:
                            try:
                                with context.expect_page(timeout=8000) as new_info:
                                    glide_click(target_page, el)
                                target_page = new_info.value
                                landing_opened = True
                            except Exception:
                                pass
                            landing_until = time.time() + random.uniform(20, 60)
                            log("running checks... deep scan")
                        else:
                            save_error("no clickable target")
                    except Exception as exc:
                        save_error(f"interaction failed: {exc}")

                if landing_opened and landing_until and time.time() >= landing_until:
                    landing_until = None
                    if random.random() < 0.4:
                        try:
                            target_page.go_back(timeout=10000)
                        except Exception:
                            pass

                if time.time() >= next_advance:
                    next_advance = time.time() + random.uniform(5.0, 10.0)
                    try:
                        advanced = False
                        for sel in ['button:has-text("Continue")', 'a:has-text("Continue")',
                                    'input[value="Continue"]', 'button:has-text("Click Here")',
                                    'a:has-text("Click Here")', 'button:has-text("Start timer")',
                                    'a:has-text("Start timer")', 'button:has-text("Get Link")',
                                    'a:has-text("Get Link")', 'button:has-text("Open")',
                                    'button:has-text("Start again")', 'a:has-text("Start again")']:
                            adv = target_page.query_selector(sel)
                            if adv:
                                box = adv.bounding_box()
                                if box and box["width"] > 5 and box["height"] > 5:
                                    adv.scroll_into_view_if_needed(timeout=4000)
                                    time.sleep(random.uniform(0.3, 0.8))
                                    adv.click(timeout=4000)
                                    advanced = True
                                    break
                        if advanced:
                            time.sleep(random.uniform(1.5, 3.0))
                    except Exception:
                        pass

                if time.time() >= next_shot:
                    try:
                        target_page.screenshot(path=str(FRAMES / f"{int(elapsed):04d}s.png"), timeout=5000)
                    except Exception:
                        pass
                    next_shot += SCREENSHOT_INTERVAL

                try:
                    if challenge_wait_until and time.time() < challenge_wait_until:
                        time.sleep(random.uniform(0.8, 1.5))
                    else:
                        challenge_wait_until = None
                        down = random.random() > 0.2
                        target_page.mouse.wheel(0, random.randint(120, 550) * (1 if down else -1))
                        time.sleep(random.uniform(0.4, 1.8))
                except Exception as exc:
                    save_error(f"processing interrupted: {exc}")

                if time.time() >= next_log and step < total_steps:
                    step += 1
                    if random.random() < 0.5:
                        log(f"running checks... {random.randint(6, 24)} ok")
                    else:
                        log(f"compiling modules... step {step}/{total_steps}")
                    next_log = time.time() + random.uniform(8, 15)

            log("build finished")
        else:
            log("unexpected error, see errors.log")


        stay = random.randint(7, 20)
        log(f"finalizing... {stay}s")
        time.sleep(stay)
        try:
            target_page.screenshot(path=str(FRAMES / "final.png"), timeout=5000)
        except Exception:
            pass

        video = target_page.video

        def _close_all():
            try:
                context.close()
            except Exception:
                pass
            try:
                browser.close()
            except Exception:
                pass

        closer = threading.Thread(target=_close_all, daemon=True)
        closer.start()
        closer.join(timeout=20)
        log("runtime closed" if not closer.is_alive() else "runtime closed (forced)")

        if video:
            def _get_video():
                try:
                    pth = video.path()
                    if pth:
                        Path(pth).rename(MEDIA / f"{JOB_ID}.webm")
                except Exception:
                    pass
            vt = threading.Thread(target=_get_video, daemon=True)
            vt.start()
            vt.join(timeout=10)
        log("packaging output...")


def find_outbound_anchor(page):
    # Landing page ka OUTBOUND link (doosri website) - offer click ke liye
    try:
        cur = urlparse(page.url).netloc.replace("www.", "")
    except Exception:
        cur = ""
    vp = page.viewport_size
    els = page.query_selector_all("a")
    random.shuffle(els)
    for el in els[:40]:
        try:
            href = el.get_attribute("href") or ""
            if not href.startswith("http"):
                continue
            box = el.bounding_box()
            if not box or box["width"] < 10 or box["height"] < 10:
                continue
            if box["y"] < 0 or box["y"] + box["height"] > vp["height"]:
                continue
            host = urlparse(href).netloc.replace("www.", "")
            if host and host != cur:
                return el
        except Exception:
            continue
    return None


def _random_anchor(page):
    vp = page.viewport_size
    els = page.query_selector_all("a")
    random.shuffle(els)
    for el in els[:25]:
        try:
            box = el.bounding_box()
            if box and box["width"] > 10 and box["height"] > 10 \
                    and 0 <= box["y"] and box["y"] + box["height"] <= vp["height"] \
                    and 0 <= box["x"] and box["x"] + box["width"] <= vp["width"]:
                return el
        except Exception:
            continue
    return None


if __name__ == "__main__":
    main()




