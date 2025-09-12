# your_app_name/tasks.py

from celery import shared_task
import time

@shared_task
def add(x, y):
    print(f"Executing task: add({x}, {y})")
    # Simulate a delay to represent a long-running task
    time.sleep(5)
    result = x + y
    print(f"Task complete: {x} + {y} = {result}")
    return result