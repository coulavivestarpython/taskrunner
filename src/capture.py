import os
from pathlib import Path
from datetime import datetime

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)


def save_env(profile, port, country, address=None):
    lines = [
        f"link: {profile.get('link', 'n/a')}",
        f"address: {address or 'n/a'}",
        f"country: {country}",
        f"language: {profile['lang']}",
        f"runtime: {profile['browser']}-{profile['device']}",
    ]
    try:
        with open(OUTPUT / "env.txt", "w") as f:
            f.write("\n".join(lines))
    except Exception:
        pass


def save_port(port, username):
    import json
    try:
        with open(OUTPUT / "port.txt", "w") as f:
            json.dump({"port": port, "username": username}, f)
    except Exception:
        pass