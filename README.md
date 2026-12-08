# Taskrunner

Distributed task processing system.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python src/session.py
```

## Configuration

Set environment variables:

- `TASK_COUNT`: Number of tasks to execute
- `REGION_MODE`: Region selection (random/single/multi)
- `DEVICE_MODE`: Device mix (random/manual)
- `CLICK_TARGET`: Click target (all/specific)
- `REG_COUNT`: Registration count
- `SOURCE_MIX`: Source mix (adsterra/bluesky/mix/ratio)
- `COMPUTE_TIER`: Compute tier (2/4/8/16/32)
- `SESSION_MINUTES`: Session duration in minutes