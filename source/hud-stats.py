from pathlib import Path
import json
battery=-1
for p in Path("/sys/class/power_supply").glob("*"):
    try:
        if (p/"type").read_text().strip()=="Battery" and (p/"capacity").exists():
            battery=int((p/"capacity").read_text().strip()); break
    except (OSError,ValueError): pass
mem={}
for line in Path("/proc/meminfo").read_text().splitlines():
    k,v=line.split(":",1); mem[k]=int(v.split()[0])
print(json.dumps([battery,round(100*mem.get("MemAvailable",0)/mem["MemTotal"])]))
