import random

# Country codes with language + timezone
REGIONS = {
    "us": ("en-US", "America/New_York"),
    "uk": ("en-GB", "Europe/London"),
    "fr": ("fr-FR", "Europe/Paris"),
    "de": ("de-DE", "Europe/Berlin"),
    "jp": ("ja-JP", "Asia/Tokyo"),
    "in": ("hi-IN", "Asia/Kolkata"),
    "br": ("pt-BR", "America/Sao_Paulo"),
    "ca": ("en-CA", "America/Toronto"),
    "au": ("en-AU", "Australia/Sydney"),
    "nl": ("nl-NL", "Europe/Amsterdam"),
    "it": ("it-IT", "Europe/Rome"),
    "es": ("es-ES", "Europe/Madrid"),
    "mx": ("es-MX", "America/Mexico_City"),
    "kr": ("ko-KR", "Asia/Seoul"),
    "ru": ("ru-RU", "Europe/Moscow"),
    "cn": ("zh-CN", "Asia/Shanghai"),
    "tr": ("tr-TR", "Europe/Istanbul"),
    "pl": ("pl-PL", "Europe/Warsaw"),
    "sa": ("ar-SA", "Asia/Riyadh"),
    "ae": ("ar-AE", "Asia/Dubai"),
    "eg": ("ar-EG", "Africa/Cairo"),
    "id": ("id-ID", "Asia/Jakarta"),
    "th": ("th-TH", "Asia/Bangkok"),
    "vn": ("vi-VN", "Asia/Ho_Chi_Minh"),
    "ph": ("en-PH", "Asia/Manila"),
    "sg": ("en-SG", "Asia/Singapore"),
    "my": ("ms-MY", "Asia/Kuala_Lumpur"),
    "pk": ("en-PK", "Asia/Karachi"),
    "bd": ("bn-BD", "Asia/Dhaka"),
    "ng": ("en-NG", "Africa/Lagos"),
    "za": ("en-ZA", "Africa/Johannesburg"),
    "ke": ("en-KE", "Africa/Nairobi"),
    "gh": ("en-GH", "Africa/Accra"),
    "tz": ("sw-TZ", "Africa/Dar_es_Salaam"),
    "ar": ("es-AR", "America/Buenos_Aires"),
    "cl": ("es-CL", "America/Santiago"),
    "co": ("es-CO", "America/Bogota"),
    "pe": ("es-PE", "America/Lima"),
    "ve": ("es-VE", "America/Caracas"),
    "ec": ("es-EC", "America/Guayaquil"),
    "uy": ("es-UY", "America/Montevideo"),
    "py": ("es-PY", "America/Asuncion"),
    "bo": ("es-BO", "America/La_Paz"),
    "gt": ("es-GT", "America/Guatemala"),
    "cu": ("es-CU", "America/Havana"),
    "do": ("es-DO", "America/Santo_Domingo"),
    "hn": ("es-HN", "America/Tegucigalpa"),
    "ni": ("es-NI", "America/Managua"),
    "sv": ("es-SV", "America/El_Salvador"),
    "cr": ("es-CR", "America/Costa_Rica"),
    "pa": ("es-PA", "America/Panama"),
}

DEFAULT_LANG = "en-US"
DEFAULT_TZ = "UTC"

# Device profiles
DEVICES = {
    "android": {
        "ua": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 2.6,
        "platform": "Linux armv81",
    },
    "ios": {
        "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 3,
        "platform": "iPhone",
    },
    "desktop": {
        "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "viewport": {"width": 1366, "height": 768},
        "touch": 0,
        "dpr": 1,
        "platform": "Win32",
    },
}

# Browser per device
BROWSERS = {
    "android": ["chrome", "edge", "firefox", "opera"],
    "ios": ["safari", "chrome"],
    "desktop": ["chrome", "edge", "firefox", "opera"],
}

# Links
ADSTERRA = [
    "https://asiafilm.org/4/128400cc77dee6c47bf81712561b08b8",
    "https://asiafilm.org/4/aa421aaaf6d01b465ab51c4143c24907",
    "https://auctionr.org/4/4639ef4586aadfb9b6052c175cb96611",
]
BLUESKY = [
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlmucr3224",
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlbzsyi224",
]
XDABO = [
    "https://xdabo.com/zqCY",
]

# Middle East countries -> Arabic language (mandatory)
MIDDLE_EAST = {
    "sa": "ar-SA", "ae": "ar-AE", "eg": "ar-EG", "ma": "ar-MA", "dz": "ar-DZ",
    "tn": "ar-TN", "ly": "ar-LY", "jo": "ar-JO", "lb": "ar-LB", "sy": "ar-SY",
    "iq": "ar-IQ", "ir": "ar-IR", "ye": "ar-YE", "om": "ar-OM", "bh": "ar-BH",
    "kw": "ar-KW", "qa": "ar-QA", "ps": "ar-PS",
}

# Top 50 countries by web traffic -> use own language
TOP_50 = {
    "us", "cn", "in", "jp", "de", "gb", "fr", "br", "ru", "kr",
    "it", "ca", "es", "mx", "id", "tr", "au", "nl", "sa", "pl",
    "tw", "th", "va", "sg", "my", "ph", "vn", "ua", "eg", "co",
    "ir", "ar", "ro", "nl", "ch", "at", "be", "cl", "pe", "ve",
    "ec", "gt", "cu", "do", "hn", "ni", "sv", "cr", "pa", "uy", "py",
}

def resolve_lang(country):
    """Middle East -> Arabic, top 50 -> own language, rest -> English"""
    if country in MIDDLE_EAST:
        return MIDDLE_EAST[country]
    if country in TOP_50:
        return REGIONS.get(country, (DEFAULT_LANG, DEFAULT_TZ))[0]
    return "en-US"

# Captcha patterns
CAPTCHA_SELECTORS = [
    "iframe[src*='captcha']", "iframe[src*='turnstile']",
    ".g-recaptcha", ".h-captcha", "[class*='cf-turnstile']",
]
CAPTCHA_TEXT = ["verify you are human", "attention required", "checking your browser", "are you a human"]

def lang_for(code):
    return REGIONS.get(code, (DEFAULT_LANG, DEFAULT_TZ))[0]

def tz_for(code):
    return REGIONS.get(code, (DEFAULT_LANG, DEFAULT_TZ))[1]