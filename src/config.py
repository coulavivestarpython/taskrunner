import random
import string

# --- Regions: top 50 with native language, rest default English ---
REGIONS = {
    "us": "en-US", "uk": "en-GB", "fr": "fr-FR", "de": "de-DE", "jp": "ja-JP",
    "in": "hi-IN", "br": "pt-BR", "ca": "en-CA", "au": "en-AU", "nl": "nl-NL",
    "it": "it-IT", "es": "es-ES", "mx": "es-MX", "kr": "ko-KR", "ru": "ru-RU",
    "cn": "zh-CN", "it2": "it-IT", "tr": "tr-TR", "pl": "pl-PL", "sa": "ar-SA",
    "ae": "ar-AE", "eg": "ar-EG", "id": "id-ID", "th": "th-TH", "vn": "vi-VN",
    "ph": "en-PH", "sg": "en-SG", "my": "ms-MY", "pk": "en-PK", "bd": "bn-BD",
    "ng": "en-NG", "za": "en-ZA", "ke": "en-KE", "gh": "en-GH", "tz": "sw-TZ",
    "ar": "es-AR", "cl": "es-CL", "co": "es-CO", "pe": "es-PE", "ve": "es-VE",
    "ec": "es-EC", "uy": "es-UY", "py": "es-PY", "bo": "es-BO", "gt": "es-GT",
    "cu": "es-CU", "do": "es-DO", "hn": "es-HN", "ni": "es-NI", "sv": "es-SV",
    "cr": "es-CR", "pa": "es-PA",
}
DEFAULT_LANG = "en-US"

# Timezone map (subset; others fall back to a neutral one)
TZ = {
    "us": "America/New_York", "uk": "Europe/London", "fr": "Europe/Paris",
    "de": "Europe/Berlin", "jp": "Asia/Tokyo", "in": "Asia/Kolkata",
    "br": "America/Sao_Paulo", "ca": "America/Toronto", "au": "Australia/Sydney",
    "nl": "Europe/Amsterdam", "it": "Europe/Rome", "es": "Europe/Madrid",
    "mx": "America/Mexico_City", "kr": "Asia/Seoul", "ru": "Europe/Moscow",
}
DEFAULT_TZ = "UTC"

# --- Devices ---
DEVICES = {
    "android": {
        "ua": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "viewport": {"width": 390, "height": 844}, "touch": 5, "dpr": 2.6,
    },
    "ios": {
        "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "viewport": {"width": 390, "height": 844}, "touch": 5, "dpr": 3,
    },
    "desktop": {
        "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "viewport": {"width": 1366, "height": 768}, "touch": 0, "dpr": 1,
    },
}

# --- Links ---
ADSTERRA = [
    "https://asiafilm.org/4/128400cc77dee6c47bf81712561b08b8",
    "https://asiafilm.org/4/aa421aaaf6d01b465ab51c4143c24907",
    "https://auctionr.org/4/4639ef4586aadfb9b6052c175cb96611",
]
BLUESKY = [
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlmucr3224",
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlbzsyi224",
]

# --- Captcha patterns ---
CAPTCHA_SELECTORS = [
    "iframe[src*='captcha']", "iframe[src*='turnstile']",
    ".g-recaptcha", ".h-captcha", "[class*='cf-turnstile']",
]
CAPTCHA_TEXT = ["verify you are human", "attention required", "checking your browser", "are you a human"]

# --- Log message pools per tier (no automation words) ---
LOG_POOL = {
    "2": ["session initialized", "resources loaded", "task started", "completed", "session ended", "data synced", "worker idle"],
    "4": ["process started", "queue ready", "worker assigned", "data synced", "finished", "cache warm", "batch ready"],
    "8": ["system ready", "threads spawned", "batch processed", "cache warmed", "done", "load balanced", "pipeline flushed"],
    "16": ["node online", "scheduler active", "distributed load", "checkpoint saved", "pipeline flushed", "quota updated"],
    "32": ["node online", "scheduler active", "cluster synced", "checkpoint saved", "shard rebalanced", "metrics flushed"],
}

def log_line(tier: str) -> str:
    pool = LOG_POOL.get(str(tier), LOG_POOL["2"])
    return random.choice(pool)

def lang_for(code: str) -> str:
    return REGIONS.get(code, DEFAULT_LANG)

def tz_for(code: str) -> str:
    return TZ.get(code, DEFAULT_TZ)