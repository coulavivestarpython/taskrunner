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
    # --- expansion to top 150 (il excluded) ---
    "ro": ("ro-RO", "Europe/Bucharest"),
    "ch": ("de-CH", "Europe/Zurich"),
    "at": ("de-AT", "Europe/Vienna"),
    "be": ("nl-BE", "Europe/Brussels"),
    "se": ("sv-SE", "Europe/Stockholm"),
    "no": ("nb-NO", "Europe/Oslo"),
    "dk": ("da-DK", "Europe/Copenhagen"),
    "fi": ("fi-FI", "Europe/Helsinki"),
    "ie": ("en-IE", "Europe/Dublin"),
    "pt": ("pt-PT", "Europe/Lisbon"),
    "cz": ("cs-CZ", "Europe/Prague"),
    "gr": ("el-GR", "Europe/Athens"),
    "hu": ("hu-HU", "Europe/Budapest"),
    "ua": ("uk-UA", "Europe/Kyiv"),
    "rs": ("sr-RS", "Europe/Belgrade"),
    "bg": ("bg-BG", "Europe/Sofia"),
    "hr": ("hr-HR", "Europe/Zagreb"),
    "sk": ("sk-SK", "Europe/Bratislava"),
    "si": ("sl-SI", "Europe/Ljubljana"),
    "lt": ("lt-LT", "Europe/Vilnius"),
    "lv": ("lv-LV", "Europe/Riga"),
    "ee": ("et-EE", "Europe/Tallinn"),
    "by": ("be-BY", "Europe/Minsk"),
    "md": ("ro-MD", "Europe/Chisinau"),
    "al": ("sq-AL", "Europe/Tirane"),
    "mk": ("mk-MK", "Europe/Skopje"),
    "ba": ("bs-BA", "Europe/Sarajevo"),
    "is": ("is-IS", "Atlantic/Reykjavik"),
    "cy": ("el-CY", "Asia/Nicosia"),
    "mt": ("mt-MT", "Europe/Malta"),
    "lu": ("lb-LU", "Europe/Luxembourg"),
    "tw": ("zh-TW", "Asia/Taipei"),
    "hk": ("zh-HK", "Asia/Hong_Kong"),
    "kz": ("kk-KZ", "Asia/Almaty"),
    "az": ("az-AZ", "Asia/Baku"),
    "ge": ("ka-GE", "Asia/Tbilisi"),
    "am": ("hy-AM", "Asia/Yerevan"),
    "lk": ("si-LK", "Asia/Colombo"),
    "np": ("ne-NP", "Asia/Kathmandu"),
    "mm": ("my-MM", "Asia/Yangon"),
    "kh": ("km-KH", "Asia/Phnom_Penh"),
    "la": ("lo-LA", "Asia/Vientiane"),
    "mv": ("dv-MV", "Indian/Maldives"),
    "af": ("ps-AF", "Asia/Kabul"),
    "pg": ("en-PG", "Pacific/Port_Moresby"),
    "nz": ("en-NZ", "Pacific/Auckland"),
    "sd": ("ar-SD", "Africa/Khartoum"),
    "cm": ("fr-CM", "Africa/Douala"),
    "ci": ("fr-CI", "Africa/Abidjan"),
    "sn": ("fr-SN", "Africa/Dakar"),
    "ml": ("fr-ML", "Africa/Bamako"),
    "bf": ("fr-BF", "Africa/Ouagadougou"),
    "ne": ("fr-NE", "Africa/Niamey"),
    "td": ("fr-TD", "Africa/Ndjamena"),
    "cf": ("fr-CF", "Africa/Bangui"),
    "cg": ("fr-CG", "Africa/Brazzaville"),
    "cd": ("fr-CD", "Africa/Kinshasa"),
    "ao": ("pt-AO", "Africa/Luanda"),
    "mz": ("pt-MZ", "Africa/Maputo"),
    "zw": ("en-ZW", "Africa/Harare"),
    "zm": ("en-ZM", "Africa/Lusaka"),
    "mw": ("en-MW", "Africa/Blantyre"),
    "mg": ("fr-MG", "Indian/Antananarivo"),
    "mu": ("en-MU", "Indian/Mauritius"),
    "sc": ("en-SC", "Indian/Mahe"),
    "et": ("am-ET", "Africa/Addis_Ababa"),
    "ug": ("en-UG", "Africa/Kampala"),
    "rw": ("rw-RW", "Africa/Kigali"),
    "bi": ("fr-BI", "Africa/Bujumbura"),
    "sl": ("en-SL", "Africa/Freetown"),
    "lr": ("en-LR", "Africa/Monrovia"),
    "ga": ("fr-GA", "Africa/Libreville"),
    "gq": ("es-GQ", "Africa/Malabo"),
    "tg": ("fr-TG", "Africa/Lome"),
    "bj": ("fr-BJ", "Africa/Porto-Novo"),
    "gm": ("en-GM", "Africa/Banjul"),
    "gw": ("pt-GW", "Africa/Bissau"),
    "cv": ("pt-CV", "Atlantic/Cape_Verde"),
    "jm": ("en-JM", "America/Jamaica"),
    "tt": ("en-TT", "America/Port_of_Spain"),
    "bs": ("en-BS", "America/Nassau"),
    "bz": ("en-BZ", "America/Belize"),
    "gy": ("en-GY", "America/Guyana"),
    # --- expansion to 180 (il excluded) ---
    "li": ("de-LI", "Europe/Vaduz"),
    "ad": ("ca-AD", "Europe/Andorra"),
    "mc": ("fr-MC", "Europe/Monaco"),
    "gi": ("en-GI", "Europe/Gibraltar"),
    "dm": ("en-DM", "America/Dominica"),
    "gd": ("en-GD", "America/Grenada"),
    "vc": ("en-VC", "America/St_Vincent"),
    "lc": ("en-LC", "America/St_Lucia"),
    "ag": ("en-AG", "America/Antigua"),
    "kn": ("en-KN", "America/St_Kitts"),
    "pm": ("fr-PM", "America/Miquelon"),
    "gl": ("kl-GL", "America/Nuuk"),
    "wf": ("fr-WF", "Pacific/Wallis"),
    "nu": ("to-NR", "Pacific/Niue"),
    "tk": ("tk-TK", "Pacific/Fakaofo"),
    "tv": ("en-TV", "Pacific/Funafuti"),
    "ck": ("en-CK", "Pacific/Rarotonga"),
    "ki": ("en-KI", "Pacific/Tarawa"),
    "na": ("en-NA", "Africa/Windhoek"),
    "ls": ("en-LS", "Africa/Maseru"),
    "sz": ("en-SZ", "Africa/Mbabane"),
    "er": ("ti-ER", "Africa/Asmara"),
    "dj": ("fr-DJ", "Africa/Djibouti"),
    "km": ("fr-KM", "Indian/Comoro"),
    "bt": ("dz-BT", "Asia/Thimphu"),
    "tl": ("tet-TL", "Asia/Dili"),
    "nr": ("en-NR", "Pacific/Nauru"),
    "fm": ("en-FM", "Pacific/Ponape"),
    "mh": ("mh-MH", "Pacific/Majuro"),
    "pw": ("pwi-PW", "Pacific/Palau"),
}
# gb is the ISO code used in workflows — alias uk to gb
REGIONS["gb"] = REGIONS["uk"]

DEFAULT_LANG = "en-US"
DEFAULT_TZ = "UTC"

# Device profiles
DEVICES = {
    "android": {
        "ua_base": "Mozilla/5.0 (Linux; Android 14; Pixel 8)",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 2.6,
        "platform": "Linux armv81",
    },
    "ios": {
        "ua_base": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X)",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
        "dpr": 3,
        "platform": "iPhone",
    },
    "desktop": {
        "ua_base": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "viewport": {"width": 1366, "height": 768},
        "touch": 0,
        "dpr": 1,
        "platform": "Win32",
    },
}

# Real browser UAs — appended to device base per browser
BROWSER_UA = {
    "android": {
        "chrome": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "edge": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 EdgA/120.0.0.0",
        "firefox": " Gecko/121.0 Firefox/121.0",
        "opera": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36 OPR/76.0.0.0",
    },
    "ios": {
        "safari": " AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "chrome": " AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.6099.119 Mobile/15E148 Safari/604.1",
    },
    "desktop": {
        "chrome": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "edge": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "firefox": " Gecko/20100101 Firefox/121.0",
        "opera": " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 OPR/106.0.0.0",
    },
}

def make_ua(device, browser):
    """Build real UA string: device base + browser suffix"""
    base = DEVICES[device]["ua_base"]
    if browser == "firefox":
        # Firefox has a different format entirely — build from scratch
        if device == "desktop":
            return "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
        return "Mozilla/5.0 (Android 14; Mobile; rv:121.0) Gecko/121.0 Firefox/121.0"
    return base + BROWSER_UA[device][browser]

# Browser per device
BROWSERS = {
    "android": ["chrome", "edge", "firefox", "opera"],
    "ios": ["safari", "chrome"],
    "desktop": ["chrome", "edge", "firefox", "opera"],
}

# Links
ADSTERRA = [
    "https://asiafilm.org/4/2559795d14eee0bb17e7e9f65c7a3282?utm_source=bluesky&utm_medium=social",
    "https://asiafilm.org/4/7b1701ff1fe7dd6a1caaf7ad8f271385?utm_source=bluesky&utm_medium=social",
    "https://auctionr.org/4/8cf01a61cf3ef984c45b507e299103e2?utm_source=bluesky&utm_medium=social",
    "https://asiafilm.org/4/c6dc0f6bab48cb237c30b3fbbab81cbe?utm_source=youtube&utm_medium=video_description",
    "https://asiafilm.org/4/fad578f4161094abf806fdfd4b3fe72b?utm_source=youtube&utm_medium=video_description",
]
BLUESKY = [
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlmucr3224",
    "https://bsky.app/profile/techthings.bsky.social/post/3n3wlbzsyi224",
]
XDABO = [
    "https://xdabo.com/67Xb5l?utm_source=youtube&utm_medium=video_description",
    "https://xdabo.com/tCj4b?utm_source=youtube&utm_medium=video_description",
    "https://xdabo.com/RMRlzX?utm_source=youtube&utm_medium=video_description",
    "https://xdabo.com/aqEZuQ?utm_source=youtube&utm_medium=video_description",
    "https://xdabo.com/zqCY?utm_source=youtube&utm_medium=video_description",
]
SHRINEARN = [
    "https://srnky.com/Bgb06RY",
]
EARNPASTE = [
    "https://earnpaste.com/paste/mxggfgr",
]
CUTW = [
    "https://www.youtube.com/watch?v=ufbXnJQKMes",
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
    if code in MIDDLE_EAST:
        return MIDDLE_EAST[code]
    return REGIONS.get(code, (DEFAULT_LANG, DEFAULT_TZ))[0]

def tz_for(code):
    if code in MIDDLE_EAST:
        # MIDDLE_EAST only has language; derive a timezone from the language tag
        tz_map = {
            "ar-SA": "Asia/Riyadh", "ar-AE": "Asia/Dubai", "ar-EG": "Africa/Cairo",
            "ar-MA": "Africa/Casablanca", "ar-DZ": "Africa/Algiers", "ar-TN": "Africa/Tunis",
            "ar-LY": "Africa/Tripoli", "ar-JO": "Asia/Amman", "ar-LB": "Asia/Beirut",
            "ar-SY": "Asia/Damascus", "ar-IQ": "Asia/Baghdad", "ar-IR": "Asia/Tehran",
            "ar-YE": "Asia/Aden", "ar-OM": "Asia/Muscat", "ar-BH": "Asia/Bahrain",
            "ar-KW": "Asia/Kuwait", "ar-QA": "Asia/Qatar", "ar-PS": "Asia/Gaza",
        }
        return tz_map.get(MIDDLE_EAST[code], DEFAULT_TZ)
    return REGIONS.get(code, (DEFAULT_LANG, DEFAULT_TZ))[1]