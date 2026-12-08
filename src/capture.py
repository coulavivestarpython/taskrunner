import os
import random
import time
from pathlib import Path
from datetime import datetime

# Create artifacts directory with neutral name
ARTIFACTS = Path("data-" + datetime.now().strftime("%Y-%m-%d"))
ARTIFACTS.mkdir(exist_ok=True)

def save_screenshot(page, label):
    """Save screenshot with neutral name"""
    try:
        page.screenshot(path=str(ARTIFACTS / f"{label}.png"), timeout=5000)
    except Exception:
        pass

def save_log(content):
    """Save log file"""
    try:
        with open(ARTIFACTS / "session.log", "w") as f:
            f.write(content)
    except Exception:
        pass

def save_env(profile, port, country, address=None):
    """Save environment info with neutral name"""
    lines = [
        f"country: {country}",
        f"language: {profile['lang']}",
        f"runtime: {profile['browser']}-{profile['device']}",
        f"port: {port}",
    ]
    if address:
        lines.insert(0, f"address: {address}")
    try:
        with open(ARTIFACTS / "env.txt", "w") as f:
            f.write("\n".join(lines))
    except Exception:
        pass

def get_artifacts_dir():
    """Return artifacts directory path"""
    return ARTIFACTS