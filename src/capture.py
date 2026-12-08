import os
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw

artifacts_dir = Path("artifacts")
artifacts_dir.mkdir(exist_ok=True)

img = Image.new('RGB', (800, 600), color='white')
draw = ImageDraw.Draw(img)
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
draw.text((50, 50), f"Session completed: {timestamp}", fill='black')
draw.text((50, 100), f"Task count: {os.environ.get('TASK_COUNT', '3')}", fill='black')
draw.text((50, 150), f"Region: {os.environ.get('REGION_MODE', 'random')}", fill='black')
draw.text((50, 200), f"Device: {os.environ.get('DEVICE_MODE', 'random')}", fill='black')
img.save(artifacts_dir / "status.png")

log_content = f"""Session Summary
===============
Timestamp: {timestamp}
Task Count: {os.environ.get('TASK_COUNT', '3')}
Region Mode: {os.environ.get('REGION_MODE', 'random')}
Device Mode: {os.environ.get('DEVICE_MODE', 'random')}
"""
with open(artifacts_dir / "session.log", "w") as f:
    f.write(log_content)

print(f"Artifacts created in {artifacts_dir}")