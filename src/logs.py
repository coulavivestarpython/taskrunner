import random
import time
from datetime import datetime

# Log templates per tier — realistic, no automation words
LOG_POOL = {
    "2": [
        "session initialized",
        "resources loaded",
        "task started",
        "completed",
        "session ended",
        "data synced",
        "worker idle",
        "process started",
        "cache warm",
    ],
    "4": [
        "process started",
        "queue ready",
        "worker assigned",
        "data synced",
        "finished",
        "cache warm",
        "batch ready",
        "load balanced",
    ],
    "8": [
        "system ready",
        "threads spawned",
        "batch processed",
        "cache warmed",
        "done",
        "load balanced",
        "pipeline flushed",
        "quota updated",
    ],
    "16": [
        "node online",
        "scheduler active",
        "distributed load",
        "checkpoint saved",
        "pipeline flushed",
        "quota updated",
        "shard ready",
    ],
    "32": [
        "node online",
        "scheduler active",
        "cluster synced",
        "checkpoint saved",
        "shard rebalanced",
        "metrics flushed",
        "queue drained",
    ],
}

def log_line(tier):
    pool = LOG_POOL.get(str(tier), LOG_POOL["2"])
    return random.choice(pool)

def log(tier, msg=None):
    ts = datetime.now().strftime("%H:%M:%S")
    if msg:
        print(f"[{ts}] {msg}", flush=True)
    else:
        print(f"[{ts}] {log_line(tier)}", flush=True)

def human_sleep(lo, hi):
    time.sleep(random.uniform(lo, hi))