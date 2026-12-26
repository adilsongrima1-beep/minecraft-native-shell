#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
[[ $EUID != 0 ]] || { echo 'Run as your regular user, not root.'; exit 1; }
[[ -f source/shell.qml ]] || { echo 'This is the release preparation kit, not the exported repository. Run python3 prepare-release.py on the development PC first.'; exit 1; }
[[ ! -e "$HOME/.config/quickshell/minecraft-native" ]] || { echo 'Minecraft Shell already installed; no files overwritten.'; exit 1; }
. /etc/os-release
printf 'Minecraft Native Shell setup — %s\n' "${PRETTY_NAME:-Linux}"
command -v Hyprland >/dev/null || command -v hyprland >/dev/null || command -v hyprctl >/dev/null || { echo 'Install Hyprland first. Other compositors are not supported.'; exit 1; }
family=manual
case " ${ID:-} ${ID_LIKE:-} " in
 *' arch '*) family=arch;;
 *' cachyos '*|*' manjaro '*|*' endeavouros '*) family=arch;;
 *' fedora '*|*' rhel '*) family=fedora;;
 *' opensuse '*|*' suse '*|*' opensuse-tumbleweed '*) family=suse;;
 *' debian '*|*' ubuntu '*) family=apt;;
esac
# One package per missing command; preserve existing audio/network services and QS variants.
packages=()
missing=()
need() {
  local cmd=$1 pkg=$2
  if ! command -v "$cmd" >/dev/null; then
    missing+=("$cmd")
    [[ -z "$pkg" ]] || packages+=("$pkg")
  fi
}
case $family in
 arch) need python3 python; need fc-match fontconfig; need nmcli networkmanager; need bluetoothctl bluez-utils; need wpctl wireplumber; need pactl libpulse; need notify-send libnotify; need checkupdates pacman-contrib;;
 fedora) need python3 python3; need fc-match fontconfig; need nmcli NetworkManager; need bluetoothctl bluez; need wpctl wireplumber; need pactl pulseaudio-utils; need notify-send libnotify;;
 apt) need python3 python3; need fc-match fontconfig; need nmcli network-manager; need bluetoothctl bluez; need wpctl wireplumber; need pactl pulseaudio-utils; need notify-send libnotify-bin;;
 suse) need python3 python3; need fc-match fontconfig; need nmcli NetworkManager; need bluetoothctl bluez; need wpctl wireplumber; need pactl pulseaudio-utils; need notify-send libnotify-tools;;
 *) need python3 ''; need fc-match ''; need nmcli ''; need bluetoothctl ''; need wpctl ''; need pactl ''; need notify-send '';;
esac
wizard=yes
for arg in "$@"; do [[ $arg != --defaults ]] || wizard=no; done
if [[ $wizard == yes ]] && command -v python3 >/dev/null && ! python3 -c 'from PyQt6 import QtWidgets' 2>/dev/null; then
  missing+=(PyQt6)
  case $family in
    arch) packages+=(python-pyqt6);;
    fedora) packages+=(python3-qt6);;
    apt) packages+=(python3-pyqt6);;
    suse) echo "Install the PyQt6 bindings for your Python version or run with --defaults.";;
  esac
fi
for cmd in brightnessctl playerctl grim slurp swaybg zenity foot; do need "$cmd" "$cmd"; done
case $family in
 arch) need paplay libpulse;;
 fedora|apt) need paplay pulseaudio-utils;;
 suse) need paplay pulseaudio-utils;;
 *) need paplay '';;
esac
need wl-copy wl-clipboard
need wtype wtype
if ! command -v qs >/dev/null && ! command -v quickshell >/dev/null; then missing+=(quickshell); packages+=(quickshell); fi
if ((${#missing[@]})); then
  printf 'Missing commands: %s\n' "${missing[*]}"
  if [[ $family != manual && ${#packages[@]} -gt 0 ]]; then
    case $family in
      arch) manager=(sudo pacman -S --needed);;
      fedora) manager=(sudo dnf install);;
      apt) manager=(sudo apt install);;
      suse) manager=(sudo zypper install);;
    esac
    printf 'Suggested dependency command: '; printf '%q ' "${manager[@]}" "${packages[@]}"; printf '\n'
    read -r -p 'Install these available dependencies now? [y/N] ' answer
    if [[ ${answer,,} == y || ${answer,,} == yes ]]; then
      if ! "${manager[@]}" "${packages[@]}"; then
        echo 'Some packages may not be available in your repositories. See README for Quickshell installation and retry; no shell files have been installed.'; exit 1
      fi
    fi
  fi
fi
command -v python3 >/dev/null || { echo 'Python 3 is required.'; exit 1; }
command -v qs >/dev/null || command -v quickshell >/dev/null || { echo 'Quickshell 0.3.2 or newer compatible build required. See https://quickshell.org/docs/v0.3.2/guide/install-setup/'; exit 1; }
python3 setup.py "$@"

