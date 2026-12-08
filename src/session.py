import os
import random
import time
from datetime import datetime

from config import (
    generate_log_entry,
    select_region,
    select_device,
    select_link,
    human_delay,
    generate_name,
    generate_address,
)


class TaskSession:
    def __init__(self):
        self.task_count = int(os.environ.get("TASK_COUNT", "3"))
        self.region_mode = os.environ.get("REGION_MODE", "random")
        self.device_mode = os.environ.get("DEVICE_MODE", "random")
        self.click_target = os.environ.get("CLICK_TARGET", "all")
        self.reg_count = int(os.environ.get("REG_COUNT", "0"))
        self.source_mix = os.environ.get("SOURCE_MIX", "mix")
        self.compute_tier = os.environ.get("COMPUTE_TIER", "2")
        self.session_minutes = int(os.environ.get("SESSION_MINUTES", "30"))
        
        self.results = []
        self.start_time = datetime.now()

    def log(self, message: str):
        """Log with realistic formatting"""
        print(generate_log_entry(self.compute_tier, message))

    def should_click(self, index: int) -> bool:
        """Determine if this task should have a click"""
        if self.click_target == "all":
            return True
        # Specific: random chance based on count
        return random.random() < 0.7

    def should_signup(self, index: int) -> bool:
        """Determine if this task should signup"""
        if self.reg_count == 0:
            return False
        return index < self.reg_count

    def run_task(self, index: int):
        """Execute a single task"""
        self.log(f"task {index + 1} initiated")
        
        # Select parameters
        region = select_region(self.region_mode)
        device = select_device(self.device_mode)
        link = select_link(self.source_mix)
        
        # Simulate task execution
        human_delay(1000, 5000)
        
        # Check if click should happen
        if self.should_click(index):
            self.log(f"interaction {index + 1}")
            human_delay(500, 2000)
        
        # Check if signup should happen
        if self.should_signup(index):
            self.log(f"registration {index + 1}")
            human_delay(2000, 8000)
        
        self.log(f"task {index + 1} completed")
        
        return {
            "index": index,
            "region": region,
            "device": device,
            "link": link,
            "clicked": self.should_click(index),
            "signed_up": self.should_signup(index),
        }

    def run(self):
        """Main execution loop"""
        self.log("session initialized")
        
        for i in range(self.task_count):
            self.run_task(i)
            human_delay(2000, 10000)  # Gap between tasks
        
        self.log("session ended")
        
        # Store results
        self.results = [self.run_task(i) for i in range(self.task_count)]


def main():
    session = TaskSession()
    session.run()


if __name__ == "__main__":
    main()