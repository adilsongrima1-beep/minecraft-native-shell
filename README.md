# Minecraft Native Shell

A Minecraft-inspired native Linux desktop shell for **Hyprland and Quickshell**, developed iteratively on CachyOS. It brings the look of Minecraft's inventory, survival HUD and menus to the desktop without using a browser-based shell.

> v1.0 preview — developed and used on a dual-monitor CachyOS setup. Other distributions and hardware have not been independently tested.

## Screenshots

### Desktop

![Minecraft-themed desktop with HUD, workspaces and clock](screenshots/desktop.png)

### Creative Inventory

![Searchable application launcher](screenshots/creative-inventory.png)

The desktop wallpaper was **made by AI (OpenAI image generation)**. The username in the desktop screenshot has been obscured for privacy.

## Features

- Nine-slot Minecraft-inspired hotbar with configurable application shortcuts.
- Creative Inventory launcher that discovers installed desktop applications and supports search and categories.
- Survival HUD: hearts represent battery charge, hunger icons represent available RAM; the HUD hides when the current workspace contains windows.
- Ten numbered workspace buttons, a bottom-right clock and desktop-only system widgets.
- Advancement-style notifications with history and Do Not Disturb.
- Auto-hiding left control centre for Wi-Fi, Ethernet, Bluetooth, VPN, audio, microphone and brightness.
- Top-centre hover menu with media controls and utilities.
- Volume and brightness on-screen displays.
- Settings for shell appearance and behavior, and display arrangement, resolution, refresh rate, scaling and orientation.
- Quick notes, manual clipboard shelf, screenshots, wallpaper controls and other utilities.
- Multi-monitor support, synchronized pinned applications and focus-aware popups.
- Optional Qylock Minecraft login/lock screen integration (installed separately).

## Architecture

Qt Quick / QML, Quickshell and small Python system backends. Uses existing Linux services and command-line utilities instead of reimplementing network, audio and display management. The initial prototype was inspired by Jpsb3's MinecraftHotbar; this version replaces its GTK/WebKit interface with native QML.

## Installation (manual, experimental)

Target: CachyOS / Arch Linux with a working Hyprland and Quickshell installation. Use an existing working `quickshell` or `quickshell-git` package; do not install both. The Lua keybinding examples assume a compatible Lua-based Hyprland version.

Common dependencies: Python, Qt Quick/Quickshell, NetworkManager (`nmcli`), BlueZ (`bluetoothctl`), PipeWire/WirePlumber (`wpctl`), PulseAudio-compatible utilities (`pactl`), `brightnessctl`, `playerctl`, `grim`, `slurp`, `wl-clipboard`, `zenity`, `pacman-contrib`, `swaybg` and optionally `powerprofilesctl`. Install only what is missing on your system. External-monitor brightness control is not guaranteed.

1. Review the source and dependencies. Back up your existing desktop config first.
2. Obtain the hotbar PNG textures and Minecraft-compatible font from a source you have permission to use. The original implementation expects `assets/hotbar.png`, `assets/hotbar_selection.png` and `assets/font/Minecraft.otf`. See [MinecraftHotbar](https://github.com/Jpsb3/MinecraftHotbar) for the original asset layout. Third-party textures and fonts are intentionally not redistributed here.
3. Run `bash install.sh` from the repository root. It copies source to `~/.config/quickshell/minecraft-native` and installs shell launchers. It refuses to overwrite an existing shell configuration. Set `MC_ASSET_DIR` to the directory containing the required assets; by default it uses `~/MinecraftHotbar/app/assets`.
4. Stop your previous shell and notification daemon before starting this one. Do not start a second copy.
5. Run `~/.local/bin/minecraft-shell start`. To launch the inventory use `~/.local/bin/minecraft-shell inventory`. For diagnostics use `~/.local/bin/minecraft-shell debug`.
6. Configure your compositor startup and keybindings manually. For compatible Hyprland Lua configs, see `hyprland-example.lua`. Use your own existing config rather than replacing it. The optional lock screen requires a separately installed [Qylock](https://github.com/Darkkal44/qylock) Minecraft theme.

The AI wallpaper is included under `wallpapers/`. To use the original wallpaper restore button, place a copy in `~/Downloads/Voxel Sunset Valley with Waterfall and Mountains.png`.

## Performance

One idle measurement on the development laptop (24 GB RAM, two displays) reported about **509 MiB resident memory** and **0.0% CPU** at that moment. The system reported 78 MiB total NVIDIA VRAM usage, with no separate Quickshell entry in `nvidia-smi`. These are sample measurements, not guaranteed resource usage or a dedicated GPU benchmark.

## Notes and credits

- This is an unofficial fan-inspired project, not affiliated with Mojang or Microsoft.
- Minecraft belongs to its respective rights holders. Third-party textures, fonts and Qylock files are not included in the exported source; obtain them under their applicable terms. Screenshots show the locally configured appearance.
- [Jpsb3/MinecraftHotbar](https://github.com/Jpsb3/MinecraftHotbar) — initial hotbar inspiration and asset layout.
- [Quickshell](https://quickshell.org/) and [Hyprland](https://hypr.land/) — desktop framework and compositor.
- [Darkkal44/Qylock](https://github.com/Darkkal44/qylock) — optional Minecraft SDDM and lock-screen theme.
- AI-assisted implementation and AI-generated wallpaper.

Personal notes, notification history, pinned applications, private configuration, credentials and local backups are excluded from this public export. A formal source license has not yet been selected; third-party assets remain subject to their own terms.
