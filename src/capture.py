import os
import time
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Create artifacts directory
artifacts_dir = Path("artifacts")
artifacts_dir.mkdir(exist_ok=True)

# Generate a simple status image
img = Image.new('RGB', (800, 600), color='white')
draw = ImageDraw.Draw(img)

# Add text
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
draw.text((50, 50), f"Session completed: {timestamp}", fill='black')
draw.text((50, 100), f"Task count: {os.environ.get('TASK_COUNT', '3')}", fill='black')
draw.text((50, 150), f"Region: {os.environ.get('REGION_MODE', 'random')}", fill='black')
draw.text((50, 200), f"Device: {os.environ.get('DEVICE_MODE', 'random')}", fill='black')

# Save image
img.save(artifacts_dir / "status.png")

# Generate log file
log_content = f"""
Session Summary
===============
Timestamp: {timestamp}
Task Count: {os.environ.get('TASK_COUNT', '3')}
Region Mode: {os.environ.get('REGION_MODE', 'random')}
Device Mode: {os.environ.get('DEVICE_MODE', 'random')}
Click Target: {os.environ.get('CLICK_TARGET', 'all')}
Registration Count: {os.environ.get('REG_COUNT', '0')}
Source Mix: {os.environ.get('SOURCE_MIX', 'mix')}
Compute Tier: {os.environ.get('COMPUTE_TIER', '2')}
Session Minutes: {os.environ.get('SESSION_MINUTES', '30')}
"""

with open(artifacts_dir / "session.log", "w") as f:
    f.write(log_content)

print(f"Artifacts created in {artifacts_dir}")