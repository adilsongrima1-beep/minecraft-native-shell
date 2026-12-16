#!/usr/bin/env python3
# Read the kernel backlight value; never write hardware settings.
from pathlib import Path
import subprocess, time
root = Path('/sys/class/backlight')

def select_device():
    try:
        result = subprocess.run(['brightnessctl','-c','backlight','-m'], capture_output=True, text=True, timeout=2)
        name = result.stdout.split(',', 1)[0].strip()
        if result.returncode == 0 and name and (root / name / 'max_brightness').is_file():
            return root / name
    except (OSError, subprocess.SubprocessError):
        pass
    return next(iter(sorted(root.glob('*'))), None)

def read_level(device):
    maximum = int((device / 'max_brightness').read_text())
    current = int((device / 'brightness').read_text())
    return max(0, min(100, round(100 * current / maximum))) if maximum > 0 else None

def main():
    device = select_device()
    previous = None
    while True:
        if device is None:
            time.sleep(3)
            device = select_device()
            continue
        try:
            level = read_level(device)
            if level is not None and level != previous:
                print(level, flush=True)
                previous = level
        except (OSError, ValueError):
            device = select_device()
            previous = None
            time.sleep(2)
            continue
        time.sleep(0.25)

if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, BrokenPipeError):
        pass
