# Minecraft Native Shell

A Minecraft-inspired native Linux desktop shell for **Hyprland and Quickshell**, developed iteratively on CachyOS. It brings the look of Minecraft's inventory, survival HUD and menus to the desktop without using a browser-based shell.

> v1.1 preview — developed and used on a dual-monitor CachyOS setup. Other distributions and hardware have not been independently tested.

## Screenshots

### Desktop & animated rain

![Minecraft desktop with rain, survival HUD, hotbar and workspaces](screenshots/desktop.png)

### Creative Inventory

![Searchable application launcher](screenshots/creative-inventory.png)

### Shell Options

![Minecraft-style settings and customization](screenshots/settings.png)

### Emoji Inventory

![Searchable emoji picker](screenshots/emoji-picker.png)

### GIF Inventory

![GIPHY search and previews](screenshots/gif-picker.png)

### Quick Notes and Tools

![Notes and desktop utilities](screenshots/quick-notes.png)

### Game Menu

![Top-edge hover menu and media controls](screenshots/minecraft-game-menu.png)

### Control Centre

![Left-edge system controls](screenshots/minecraft-control-centre.png)

### System Tray

![Tray icons and running-app controls](screenshots/minecraft-system-tray.png)

The desktop wallpaper was **made by AI (OpenAI image generation)**. The username in the desktop screenshot has been obscured for privacy.

## Features

- Global Light / Classic and Dark appearance, applied live across shell panels, menus and desktop widgets. Choose Options → Appearance; the selection is saved automatically. Classic is the default.

- Automatically restores the saved wallpaper on shell startup, including after logging in or rebooting. Select a wallpaper once in Tools → Wallpaper.

- Dedicated Minecraft-style power menu from the bottom-left Power button and top Game Menu. Lock, sleep, logout, restart and shutdown with confirmation for session-ending actions and sleep. No sudo or forced power actions.

- Configurable Minecraft-style sound effects (Options → Sound Effects): notification chimes, AC connect/disconnect, low battery, UI clicks, menu open/close, app launch, hotbar equip, workspace buttons, emoji/GIF selection, volume/brightness, successful utility actions and Game Menu screenshots. Master volume, Mute All / Unmute All and individual toggles. Original generated audio is bundled; optional local game audio overrides are not redistributed. Requires `paplay` (PulseAudio-compatible PipeWire works).

- Emoji & GIF inventory (Super+period), searchable emoji categories, GIPHY trending/search, hover previews, and automatic insertion into the previously focused application using wtype and wl-clipboard. The picker stays open for multiple selections; GIFs insert direct animation URLs. Emoji search works offline.
- Escape dismisses open shell panels, including the emoji picker, with optional non-consuming Hyprland integration. Normal applications still receive Escape.

- Minecraft-style system tray with native StatusNotifier icons, app menus, and a running-app manager. Open or close windows, and confirm termination of verified user-owned app processes. Background process controls cover identifiable tray owners, not arbitrary services. Toggle under Options → World & Widgets → System tray. Requires Quickshell SystemTray support; background process lookup uses busctl and safe signalling uses Linux pidfds.

- The tray button and popup hide automatically on occupied workspaces, independently on each monitor. The popup closes and polling stops when an application opens on its workspace.

- Tray icons include Open, Menu, Close app and Force close buttons. Termination controls are enabled only when the tray item can be matched to a unique, verified user-owned process. Both termination actions require confirmation.

- Minecraft-themed native cursor set (diamond sword, Steve hands, animated grass block and utility cursors), enabled by default at 24px. Options → Cursor lets you adjust the size or restore the previous theme. Some running applications need restarting. No persistent cursor process.

- Nine-slot Minecraft-inspired hotbar with configurable application shortcuts.
- Creative Inventory launcher that discovers installed desktop applications and supports search and categories.
- Survival HUD: hearts represent battery charge, hunger icons represent available RAM; the HUD hides when the current workspace contains windows.
- Ten numbered workspace buttons, a bottom-right clock and desktop-only system widgets.
- Optional Minecraft-style desktop rain, enabled by default, with slow-moving glass droplets. Toggle in Options → World & Widgets → Minecraft rain. Updates approximately 20 times per second per empty workspace and stops when windows are present. Native QML rectangles; no video or browser. Live performance has not yet been benchmarked.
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

## Quick setup

You need a working **Hyprland** session and a compatible Quickshell 0.3.2-series (or newer compatible) build. This is not a standalone compositor or a replacement for your operating system.

Clone this repository from its GitHub page, open the repository folder in a terminal, and run:

```bash
bash install.sh
```

The installer detects the distribution, checks missing commands, offers the appropriate package-manager command, and installs the shell locally. It keeps existing Quickshell variants, refuses to overwrite an installed Minecraft shell, and never enables new package repositories automatically. You may opt in to startup and shortcuts for Lua or legacy Hyprland configurations. Back up your desktop first and review shortcut conflicts; disable your old shell and notification daemon manually before starting Minecraft Shell.

### First installation: Craft Your Desktop

Run `bash install.sh` from the clone. The installer checks dependencies and opens a pixel-styled PyQt6 wizard before copying the shell. Pick a preset, adjust the hotbar and HUD, choose nine pinned apps, select a wallpaper and configure widgets, alerts, sounds, cursor and controls. The preview illustrates the layout. You can jump between pages or return with Back. Close the window to cancel before installing. Packages you already agreed to install remain installed.

- **Existing installation:** run `python3 setup.py --preview` in the clone to try the wizard without writing files. PyQt6 is required (CachyOS: `sudo pacman -S python-pyqt6`). The normal installer refuses to overwrite an existing shell.
- **Defaults or headless install:** `bash install.sh --defaults` skips the wizard. Integration stays off unless requested with `--integrate lua` or `--integrate legacy`.
- **Integration:** choose your Hyprland format before enabling autostart or keybindings. Both are optional. Launching immediately is also optional. Stop other shells and notification services first. Selected wallpaper files are copied locally and restored using swaybg.
- **After installation:** ordinary preferences remain in Options. Panel details are applied to the new shell files at install time. There is no separate Setup tab. Vault5 and screen lock software are separate installs.
- **Removing the earlier experimental tab:** if you installed the old updater, run `python3 ~/update-setup.py remove` with that original script, then restart Minecraft Shell. It checks for later edits before restoring. Skip this if you already rolled back.

### Distribution compatibility

| Distribution | Installer route | Status |
|---|---|---|
| CachyOS / Arch / EndeavourOS / Manjaro | pacman | CachyOS is the development platform; other derivatives untested |
| Fedora | dnf | Experimental; Quickshell availability depends on release/repositories |
| Ubuntu / Debian | apt | Experimental; may require a separately installed Quickshell build |
| openSUSE | zypper | Experimental; Quickshell may require a separate repository |
| NixOS / Gentoo / other | existing dependencies, user-local setup | Manual dependency setup; untested |

See the [official Quickshell installation guide](https://quickshell.org/docs/v0.3.2/guide/install-setup/) for current packages, including Ubuntu PPA, Fedora COPR, Debian testing/unstable and Nix. The installer does not add external repositories, change audio stacks, or enable system services. On unsupported distributions install the dependencies yourself before running the installer. Network controls require NetworkManager and BlueZ; audio requires PipeWire/WirePlumber and a PulseAudio-compatible server. Some optional packages may have different names or not be available. The built-in display editor requires Lua-based Hyprland; the update checker uses Arch's `checkupdates`. Other compositors (including Niri, Sway and KDE) are not supported by this release.

### Assets and appearance

The installer generates original hotbar graphics and uses a locally available monospace font by default. For the exact appearance in the screenshots, provide compatible textures and the pixel font you have permission to use:

```bash
bash install.sh --assets /path/to/assets
```

The expected files are `hotbar.png`, `hotbar_selection.png`, and `font/Minecraft.otf`. The default asset lookup is `~/MinecraftHotbar/app/assets`. Third-party textures and fonts are not redistributed. The included wallpaper was **made by AI** and is available through Tools → Wallpaper → Restore original Minecraft wallpaper.

### Update an existing installation with desktop rain

From the updated repository, stop Minecraft Shell and run `python3 update-rain.py`, then restart the shell. The updater preserves pins, settings, assets and wallpaper, and backs up the files it changes. New installations include rain automatically.

### Update the cursor settings on an existing installation

From the repository, run `python3 update-cursor.py` and restart the shell. The update backs up changed files and preserves the existing configuration. The cursor is applied on shell startup. Older standalone cursor installations may fall back to the system default on disable if the previous GTK setting was not recorded.

### Update the system tray on an existing installation

Run `python3 update-tray.py` from the repository and restart the shell. Changed files are backed up; other settings and pinned apps remain unchanged.

### Emoji & GIF picker and Escape dismissal

New installations include both features. On existing installations, run these commands in the repository, in this order:

```bash
python3 update-emoji.py
python3 update-escape.py
```

Restart Minecraft Shell and reload Hyprland. Use **Super + period** to open the picker. The emoji picker uses `wl-clipboard` and `wtype` (install them through your distribution if missing). It verifies the original focused window before pasting and falls back to clipboard copy if insertion is unavailable. The receiving app controls GIF embedding.

GIF search requires your own GIPHY API key and official attribution logo. Create a key at https://developers.giphy.com/dashboard/ and run:

```bash
python3 update-emoji.py --giphy-key
python3 update-emoji.py --check-giphy
```

If automatic attribution setup fails, download the official Powered by GIPHY PNG and use `python3 update-emoji.py --giphy-logo /path/to/logo.png`. Credentials and logo remain in your local configuration outside the repository. Never commit your key. Searches are sent to GIPHY only when using the GIF tab; the API has its own rate limits and terms.

Escape integration passes the key through to applications and dismisses shell panels simultaneously. If you do not want this global binding, omit the Escape entry in your Hyprland configuration. Existing custom shortcut conflicts should be reviewed manually.

### Sound effects

New installations include the original generated sound pack. Existing users can run `python3 update-sounds.py` from the repository and restart the shell. Install `paplay` (Arch/CachyOS: `libpulse`; Debian/Ubuntu: `pulseaudio-utils`; Fedora: `pulseaudio-utils`; other distributions: your PulseAudio client utilities). Options → Sound Effects includes master mute, per-event switches, test buttons and volume. Sound playback is local, with at most four short concurrent players and a single four-second AC-state poll when power sounds are enabled. The first power sample is silent. Do Not Disturb suppresses notification sounds.

For authentic Minecraft sounds, run `python3 update-sounds.py --minecraft-assets ~/.minecraft/assets` (or use `~/.fastclient/assets` for FastClient). All UI actions share the classic button click; notifications, charger, low battery and successful saves use distinct game effects when available. Individual toggles remain independent. Locally imported audio stays in the user data directory and is never committed. Missing game assets retain the original generated fallback.

### Start and shortcuts

```bash
~/.local/bin/minecraft-shell start
```

The launch command prevents duplicate instances of the same configuration. Open the inventory with `~/.local/bin/minecraft-shell inventory`, settings with `~/.local/bin/minecraft-shell settings`, and stop with `~/.local/bin/minecraft-shell stop`. Use `debug` for foreground diagnostics after stopping the existing instance.

If you opted into integration, Super opens Inventory, Super+I opens Settings, Super+V opens Clipboard, Super+Shift+N opens Notes, Super+period opens Emoji & GIFs, and Escape dismisses shell panels. Review `hyprland-example.lua` or `hyprland-example.conf` to merge the integration manually instead. No lock-screen changes are made automatically: install and test [Qylock](https://github.com/Darkkal44/qylock) separately if desired. Neither your previous shell nor your existing login configuration is removed.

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
