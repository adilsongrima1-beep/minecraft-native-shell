#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
base="$HOME/.config/quickshell/minecraft-native"
assets="${MC_ASSET_DIR:-$HOME/MinecraftHotbar/app/assets}"
command -v qs >/dev/null || { echo 'Install a compatible Quickshell package first.' >&2; exit 1; }
[[ -f source/shell.qml ]] || { echo 'Exported source is missing.' >&2; exit 1; }
[[ ! -e "$base" ]] || { echo "Existing configuration at $base; refusing to overwrite it." >&2; exit 1; }
for f in hotbar.png hotbar_selection.png font/Minecraft.otf; do
  [[ -f "$assets/$f" ]] || { echo "Missing locally supplied asset: $assets/$f" >&2; exit 1; }
done
mkdir -p "$base" "$HOME/.local/bin"
cp -r source/. "$base/"
mkdir -p "$base/assets/font"
for f in hotbar.png hotbar_selection.png font/Minecraft.otf; do cp "$assets/$f" "$base/assets/$f"; done
if [[ ! -e "$HOME/.local/bin/minecraft-shell" ]]; then
cat > "$HOME/.local/bin/minecraft-shell" <<'WRAPPER'
#!/usr/bin/env bash
set -euo pipefail
config="$HOME/.config/quickshell/minecraft-native/shell.qml"
case "${1:-start}" in
  start) qs -p "$config" kill >/dev/null 2>&1 || true; exec qs -p "$config" -d ;;
  debug) qs -p "$config" kill >/dev/null 2>&1 || true; exec qs -p "$config" ;;
  stop) exec qs -p "$config" kill ;;
  inventory) exec qs -p "$config" ipc call minecraft toggle ;;
  *) echo 'Usage: minecraft-shell start|stop|inventory|debug'; exit 2 ;;
esac
WRAPPER
chmod +x "$HOME/.local/bin/minecraft-shell"
fi
if [[ ! -e "$HOME/.local/bin/minecraft-shell-settings" ]]; then
cat > "$HOME/.local/bin/minecraft-shell-settings" <<'WRAPPER'
#!/usr/bin/env bash
exec qs -p "$HOME/.config/quickshell/minecraft-native/shell.qml" ipc call minecraft settings
WRAPPER
chmod +x "$HOME/.local/bin/minecraft-shell-settings"
fi
mkdir -p "$HOME/.local/share/applications"
entry="$HOME/.local/share/applications/minecraft-shell-settings.desktop"
if [[ ! -e "$entry" ]]; then
printf '[Desktop Entry]\nType=Application\nName=Minecraft Shell Settings\nExec=%s/.local/bin/minecraft-shell-settings\nIcon=preferences-system\nCategories=Settings;\n' "$HOME" > "$entry"
fi
printf 'Installed. Run: %s/.local/bin/minecraft-shell start\n' "$HOME"
