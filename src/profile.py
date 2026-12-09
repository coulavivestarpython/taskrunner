import random
from data import DEVICES, BROWSERS, REGIONS, MIDDLE_EAST, make_ua, lang_for, tz_for, resolve_lang

# Screen resolutions (mobile + desktop)
MOBILE_SIZES = [
    (360, 640), (360, 720), (360, 780), (360, 800),
    (375, 667), (375, 812), (390, 844), (414, 896),
    (412, 915), (428, 926), (430, 932),
]
DESKTOP_SIZES = [
    (1366, 768), (1920, 1080), (1600, 900), (1440, 900),
    (1280, 720), (1536, 864), (1680, 1050), (1920, 1200),
]

def pick_device(mode, ios_count=0, android_count=0, desktop_count=0):
    """Pick device based on mode or manual counts"""
    if mode in DEVICES:
        return mode
    if mode == "manual":
        # Return devices based on counts
        devices = []
        devices.extend(["ios"] * ios_count)
        devices.extend(["android"] * android_count)
        devices.extend(["desktop"] * desktop_count)
        if devices:
            return random.choice(devices)
    return random.choice(list(DEVICES.keys()))

def pick_browser(device):
    """Pick browser for device"""
    browsers = BROWSERS.get(device, ["chrome"])
    return random.choice(browsers)

def pick_country(mode, countries=None):
    """Pick country based on mode — includes REGIONS + MIDDLE_EAST (150 total)"""
    all_countries = list(REGIONS.keys()) + [c for c in MIDDLE_EAST if c not in REGIONS]
    if mode in ("fixed", "single"):
        return countries[0] if countries else random.choice(all_countries)
    if mode in ("list", "multi") and countries:
        return random.choice(countries)
    return random.choice(all_countries)

def screen_size(device):
    """Pick random screen size for device"""
    if device in ("android", "ios"):
        return random.choice(MOBILE_SIZES)
    return random.choice(DESKTOP_SIZES)

def build_profile(device, country, tier, browser=None):
    """Build complete browser profile with real UA"""
    dev = DEVICES[device]
    browser = browser or pick_browser(device)
    lang = resolve_lang(country)
    tz = tz_for(country)
    w, h = screen_size(device)

    ua = make_ua(device, browser)

    return {
        "device": device,
        "browser": browser,
        "ua": ua,
        "viewport": dev["viewport"],
        "touch": dev["touch"],
        "dpr": dev["dpr"],
        "platform": dev["platform"],
        "lang": lang,
        "tz": tz,
        "screen": {"width": w, "height": h},
        "country": country,
        "tier": tier,
    }