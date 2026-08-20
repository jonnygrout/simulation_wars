import time
for z in range(10):
    time.sleep(1)
    print(f"Countdown: {10-z}", end="\r")