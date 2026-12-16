#!/usr/bin/env python3
"""Execute only an explicitly selected power action, without sudo or force."""
import pathlib, shutil, subprocess, sys

def command(action, mode):
    if action == "lock":
        lock = pathlib.Path.home()/".local/share/quickshell-lockscreen/lock.sh"
        if lock.is_file(): return ["bash", str(lock), "minecraft"]
        if shutil.which("hyprlock"): return ["hyprlock"]
        raise RuntimeError("No supported lock screen found. Install Qylock or hyprlock.")
    if action in ("sleep", "restart", "shutdown"):
        return ["systemctl", {"sleep":"suspend", "restart":"reboot", "shutdown":"poweroff"}[action]]
    if action == "logout":
        if shutil.which("hyprshutdown"): return ["hyprshutdown"]
        # Older Hyprland versions have no hyprshutdown; only exit the compositor.
        return ["hyprctl", "eval", "hl.dispatch(hl.dsp.exit())"] if mode == "lua" else ["hyprctl", "dispatch", "exit"]
    raise ValueError("Unknown power action")

def main():
    try:
        if len(sys.argv) != 3 or sys.argv[2] not in ("lua", "legacy"): raise ValueError("Invalid arguments")
        subprocess.run(command(sys.argv[1], sys.argv[2]), check=True)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as e:
        if shutil.which("notify-send"):
            subprocess.run(["notify-send", "-u", "critical", "Power Menu", str(e)], check=False)
        print(e, file=sys.stderr)
        return 1
    return 0
if __name__ == "__main__": sys.exit(main())
