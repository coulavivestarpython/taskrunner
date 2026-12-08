import random
import string
import time
from datetime import datetime

# Region data with language mappings
REGIONS = {
    "us": {"tz": "America/New_York", "lang": "en-US"},
    "uk": {"tz": "Europe/London", "lang": "en-GB"},
    "fr": {"tz": "Europe/Paris", "lang": "fr-FR"},
    "de": {"tz": "Europe/Berlin", "lang": "de-DE"},
    "jp": {"tz": "Asia/Tokyo", "lang": "ja-JP"},
    "in": {"tz": "Asia/Kolkata", "lang": "hi-IN"},
    "br": {"tz": "America/Sao_Paulo", "lang": "pt-BR"},
    "ca": {"tz": "America/Toronto", "lang": "en-CA"},
    "au": {"tz": "Australia/Sydney", "lang": "en-AU"},
    "nl": {"tz": "Europe/Amsterdam", "lang": "nl-NL"},
    "it": {"tz": "Europe/Rome", "lang": "it-IT"},
    "es": {"tz": "Europe/Madrid", "lang": "es-ES"},
    "mx": {"tz": "America/Mexico_City", "lang": "es-MX"},
    "kr": {"tz": "Asia/Seoul", "lang": "ko-KR"},
    "ru": {"tz": "Europe/Moscow", "lang": "ru-RU"},
    # Add more regions as needed
}

# Device profiles
DEVICES = {
    "android": {
        "ua": "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "viewport": {"width": 360, "height": 800},
        "touch": 5,
    },
    "ios": {
        "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
        "viewport": {"width": 390, "height": 844},
        "touch": 5,
    },
    "desktop": {
        "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "viewport": {"width": 1920, "height": 1080},
        "touch": 0,
    },
}

# Link sources
LINKS = {
    "adsterra": [
        "https://asiafilm.org/4/128400cc77dee6c47bf81712561b08b8",
        "https://asiafilm.org/4/aa421aaaf6d01b465ab51c4143c24907",
        "https://auctionr.org/4/4639ef4586aadfb9b6052c175cb96611",
    ],
    "bluesky": [
        "https://bsky.app/profile/techthings.bsky.social/post/3n3wlmucr3224",
        "https://bsky.app/profile/techthings.bsky.social/post/3n3wlbzsyi224",
    ],
}

def generate_log_entry(tier: str, action: str) -> str:
    """Generate realistic log entries based on compute tier"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Different log styles per tier
    if tier == "2":
        styles = [
            f"[{timestamp}] session initialized",
            f"[{timestamp}] resources loaded",
            f"[{timestamp}] task started",
            f"[{timestamp}] completed",
            f"[{timestamp}] session ended",
        ]
    elif tier == "4":
        styles = [
            f"[{timestamp}] process started",
            f"[{timestamp}] queue ready",
            f"[{timestamp}] worker assigned",
            f"[{timestamp}] data synced",
            f"[{timestamp}] finished",
        ]
    elif tier == "8":
        styles = [
            f"[{timestamp}] system ready",
            f"[{timestamp}] threads spawned: 8",
            f"[{timestamp}] batch processed",
            f"[{timestamp}] cache warmed",
            f"[{timestamp}] done",
        ]
    else:  # 16, 32
        styles = [
            f"[{timestamp}] node online",
            f"[{timestamp}] scheduler active",
            f"[{timestamp}] distributed load balanced",
            f"[{timestamp}] pipeline flushed",
            f"[{timestamp}] checkpoint saved",
        ]
    
    return random.choice(styles)

def select_region(mode: str) -> dict:
    """Select region based on mode"""
    if mode == "random":
        return random.choice(list(REGIONS.values()))
    elif mode == "single":
        return REGIONS["us"]  # Default single region
    else:  # multi
        return random.choice(list(REGIONS.values()))

def select_device(mode: str) -> dict:
    """Select device based on mode"""
    if mode == "random":
        return random.choice(list(DEVICES.values()))
    else:  # manual
        return DEVICES["desktop"]  # Default device

def select_link(source: str) -> str:
    """Select link based on source"""
    if source == "adsterra":
        return random.choice(LINKS["adsterra"])
    elif source == "bluesky":
        return random.choice(LINKS["bluesky"])
    else:  # mix
        all_links = LINKS["adsterra"] + LINKS["bluesky"]
        return random.choice(all_links)

def human_delay(min_ms: int = 500, max_ms: int = 3000) -> None:
    """Random delay to mimic human behavior"""
    time.sleep(random.uniform(min_ms / 1000, max_ms / 1000))

def generate_name() -> str:
    """Generate random name"""
    first_names = ["James", "John", "Robert", "Michael", "David", "Sarah", "Emily", "Jessica"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def generate_address() -> dict:
    """Generate random US address"""
    streets = ["Main St", "Oak Ave", "Maple Rd", "Cedar Ln", "Pine Dr"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]
    states = ["NY", "CA", "IL", "TX", "AZ"]
    
    return {
        "street": f"{random.randint(100, 9999)} {random.choice(streets)}",
        "city": random.choice(cities),
        "state": random.choice(states),
        "zip": f"{random.randint(10000, 99999)}",
    }