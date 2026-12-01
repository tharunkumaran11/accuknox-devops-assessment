import sys
import psutil

# Collect system information
cpu = psutil.cpu_percent(interval=1)
memory = psutil.virtual_memory().percent
disk = psutil.disk_usage("/").percent
processes = len(psutil.pids())

# Display the results
print(f"CPU usage: {cpu}%")
print(f"Memory usage: {memory}%")
print(f"Disk usage: {disk}%")
print(f"Process count: {processes}")

# Check predefined thresholds
alert = False

if cpu > 80:
    print("ALERT: CPU usage is above 80%")
    alert = True

if memory > 80:
    print("ALERT: Memory usage is above 80%")
    alert = True

if disk > 85:
    print("ALERT: Disk usage is above 85%")
    alert = True

if processes > 500:
    print("ALERT: Process count is above 500")
    alert = True

if alert:
    sys.exit(1)
else:
    print("OK: All metrics are within limits")
    sys.exit(0)
