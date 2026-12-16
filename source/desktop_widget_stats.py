import json, shutil
from pathlib import Path

def pct(used, total):
    return round(100 * used / total) if total else -1

stats = dict(ram=-1, disk=-1, uptime="--")
try:
    info = {line.split(":")[0]: int(line.split(":")[1].split()[0]) for line in Path("/proc/meminfo").read_text().splitlines() if ":" in line and line.split(":")[1].split()}
    stats["ram"] = pct(info["MemTotal"] - info["MemAvailable"], info["MemTotal"])
except (OSError, KeyError, ValueError):
    pass
try:
    total, used, free = shutil.disk_usage(Path.home())
    stats["disk"] = pct(used, total)
except OSError:
    pass
try:
    minutes = int(float(Path("/proc/uptime").read_text().split()[0])) // 60
    days, minutes = divmod(minutes, 1440)
    hours, minutes = divmod(minutes, 60)
    stats["uptime"] = (f"{days}d " if days else "") + f"{hours}h {minutes:02}m"
except (OSError, ValueError, IndexError):
    pass
print(json.dumps(stats), flush=True)
