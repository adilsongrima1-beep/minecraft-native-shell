#!/usr/bin/env python3
"""Install the optional Minecraft desktop rain, or publish the same source update."""
import argparse
from pathlib import Path
import shutil
import subprocess
import time

RAIN = r'''import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland

Scope {
    id: weather
    required property var options
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: rainPanel
                required property var modelData
                screen: modelData
                readonly property var monitor: Hyprland.monitorFor(rainPanel.screen)
                readonly property var workspace: monitor ? monitor.activeWorkspace : null
                readonly property bool emptyWorkspace: !!workspace && workspace.toplevels.values.length === 0
                visible: weather.options.desktopRain && emptyWorkspace
                anchors { top: true; bottom: true; left: true; right: true }
                exclusionMode: ExclusionMode.Ignore
                WlrLayershell.layer: WlrLayer.Bottom
                WlrLayershell.namespace: "minecraft-native-desktop-rain"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                mask: Region { width: 0; height: 0 }
                color: "transparent"
                Item {
                    id: field
                    anchors.fill: parent
                    clip: true
                    property int tick: 0
                    function seed(n, salt) {
                        let v = Math.sin(n * 127.1 + salt * 311.7) * 43758.5453;
                        return v - Math.floor(v);
                    }
                    Timer {
                        interval: 50
                        repeat: true
                        running: rainPanel.visible && field.width > 0 && field.height > 0
                        onTriggered: field.tick = (field.tick + 1) % 1000000
                    }
                    // Minecraft-style falling pixel streaks.
                    Repeater {
                        model: rainPanel.visible ? Math.min(112, Math.max(36, Math.round(field.width / 20))) : 0
                        delegate: Rectangle {
                            id: streak
                            required property int index
                            readonly property int cycle: Math.max(24, Math.round((field.height + 80) / (20 + field.seed(index, 2) * 15)))
                            readonly property real phase: ((field.tick + Math.floor(field.seed(index, 3) * cycle)) % cycle) / cycle
                            width: field.seed(index, 4) > 0.75 ? 3 : 2
                            height: 22 + Math.floor(field.seed(index, 5) * 24)
                            x: Math.round(field.seed(index, 1) * Math.max(1, field.width - 22) + phase * 14)
                            y: Math.round(phase * (field.height + 64) - 32)
                            color: "#c2e0fa"
                            opacity: (0.36 + field.seed(index, 6) * 0.24) * Math.min(1, phase * 12, (1 - phase) * 12)
                            rotation: -5
                        }
                    }
                    // Glass beads linger, slide down slowly and leave short trails.
                    Repeater {
                        model: rainPanel.visible ? 15 : 0
                        delegate: Item {
                            id: bead
                            required property int index
                            readonly property int cycle: 150 + Math.floor(field.seed(index, 11) * 180)
                            readonly property real phase: ((field.tick + Math.floor(field.seed(index, 12) * cycle)) % cycle) / cycle
                            readonly property real slide: Math.max(0, (phase - 0.52) / 0.48)
                            readonly property real drift: slide * slide
                            width: 6; height: 11; scale: 1.5; transformOrigin: Item.TopLeft
                            x: Math.round(12 + field.seed(index, 13) * Math.max(1, field.width - 26) + drift * 5)
                            y: Math.round(12 + field.seed(index, 14) * Math.max(1, field.height - 155) + drift * 105)
                            opacity: 0.9 * Math.min(1, phase * 15, (1 - phase) * 12)
                            Rectangle {
                                x: 2; y: -Math.round(bead.drift * 17)
                                width: 2; height: 2 + Math.round(bead.drift * 17)
                                color: "#8590bad1"
                            }
                            Rectangle { x: 1; y: 1; width: 4; height: 8; color: "#a0729ebc" }
                            Rectangle { x: 0; y: 3; width: 6; height: 5; color: "#997babc7" }
                            Rectangle { x: 2; y: 0; width: 2; height: 3; color: "#edd9f0ff" }
                            Rectangle { x: 1; y: 3; width: 1; height: 3; color: "#d9effaff" }
                            Rectangle { x: 2; y: 8; width: 3; height: 2; color: "#933b5f80" }
                        }
                    }
                }
            }
        }
    }
}
'''
EDITS = [
    ('shell.qml', '    MinecraftDesktopWidgets { options: mcOptions;}', '    MinecraftDesktopRain { options: mcOptions }\n    MinecraftDesktopWidgets { options: mcOptions;}'),
    ('shell.qml', '        property bool widgetsEnabled: true', '        property bool desktopRain: true\n        property bool widgetsEnabled: true'),
    ('shell.qml', 'function resetOptions() { mcOptions.hotbarEnabled = true;', 'function resetOptions() { mcOptions.desktopRain = true; mcOptions.hotbarEnabled = true;'),
    ('MinecraftSettingsPanel.qml', '{title:"World & Widgets",subtitle:"Arrange the widgets behind your windows",controls:[', '{title:"World & Widgets",subtitle:"Arrange the widgets behind your windows",controls:[\n            {key:"desktopRain",label:"Minecraft rain",desc:"Light rain and slow glass droplets. Enabled by default; pauses on occupied workspaces."},'),
]
FEATURE = '- Optional Minecraft-style desktop rain, enabled by default, with slow-moving glass droplets. Toggle in Options → World & Widgets → Minecraft rain. Updates approximately 20 times per second per empty workspace and stops when windows are present. Native QML rectangles; no video or browser. Live performance has not yet been benchmarked.'
UPDATE = '### Update an existing installation with desktop rain\n\nFrom the updated repository, stop Minecraft Shell and run `python3 update-rain.py`, then restart the shell. The updater preserves pins, settings, assets and wallpaper, and backs up the files it changes. New installations include rain automatically.\n\n'


def regular(path):
    if path.is_symlink() or not path.is_file():
        raise SystemExit(f'Expected regular file: {path}; nothing changed.')
    return path.read_text(encoding='utf-8')


def patch(base):
    result = {}
    for name, old, new in EDITS:
        f = base / name
        text = result.get(f, regular(f))
        if new in text:
            continue
        if text.count(old) != 1:
            raise SystemExit(f'Unexpected source in {f}; nothing changed.')
        result[f] = text.replace(old, new)
    f = base / 'MinecraftDesktopRain.qml'
    if f.is_symlink():
        raise SystemExit(f'Unexpected symlink: {f}; nothing changed.')
    if not f.exists() or regular(f) != RAIN:
        result[f] = RAIN
    return result


def write_files(changes, backup=None):
    if not changes:
        print('Already up to date.')
        return
    if backup is not None:
        backup.mkdir(parents=True, exist_ok=False)
        for path in changes:
            if path.exists():
                shutil.copy2(path, backup / path.name)
        print('Backup:', backup)
    before = {p: p.read_bytes() if p.exists() else None for p in changes}
    written = []
    try:
        for path in sorted(changes, key=lambda p: (p.name == 'shell.qml', str(p))):
            tmp = path.with_name(path.name + '.rain-tmp-' + str(time.time_ns()))
            tmp.write_text(changes[path], encoding='utf-8')
            if path.exists(): shutil.copymode(path, tmp)
            tmp.replace(path)
            written.append(path)
    except Exception:
        for path in reversed(written):
            if before[path] is None: path.unlink(missing_ok=True)
            else: path.write_bytes(before[path])
        raise


def git(repo, *args, capture=False):
    r = subprocess.run(['git', '-C', str(repo), *args], check=True, text=True, capture_output=capture)
    return r.stdout.strip() if capture else None


def publish(repo):
    repo = repo.expanduser().resolve()
    root = Path(git(repo, 'rev-parse', '--show-toplevel', capture=True)).resolve()
    if root != repo: raise SystemExit('Pass the repository root directory.')
    if git(repo, 'status', '--porcelain', capture=True):
        raise SystemExit('Repository has uncommitted changes. Review/commit them first; nothing overwritten.')
    if git(repo, 'branch', '--show-current', capture=True) != 'main':
        raise SystemExit('Switch to main first.')
    remote = git(repo, 'remote', 'get-url', 'origin', capture=True)
    if remote.rstrip('/').removesuffix('.git') not in ('https://github.com/adilsongrima1-beep/minecraft-native-shell', 'git@github.com:adilsongrima1-beep/minecraft-native-shell'):
        raise SystemExit('Origin is not the Minecraft Native Shell public repository.')
    git(repo, 'pull', '--ff-only', 'origin', 'main')
    changes = patch(repo / 'source')
    readme = repo / 'README.md'
    doc = regular(readme)
    if FEATURE not in doc:
        anchor = '- Ten numbered workspace buttons, a bottom-right clock and desktop-only system widgets.'
        if doc.count(anchor) != 1: raise SystemExit('Unexpected README; no patch applied.')
        doc = doc.replace(anchor, anchor+'\n'+FEATURE)
    if UPDATE not in doc:
        anchor = '### Start and shortcuts'
        if doc.count(anchor) != 1: raise SystemExit('Unexpected README; no patch applied.')
        doc = doc.replace(anchor, UPDATE+anchor)
    if doc != regular(readme): changes[readme] = doc
    updater = repo / 'update-rain.py'
    if updater.is_symlink(): raise SystemExit('Unexpected updater symlink.')
    code = Path(__file__).read_text(encoding='utf-8')
    if not updater.exists() or regular(updater) != code: changes[updater] = code
    write_files(changes)
    if changes:
        git(repo, 'add', '--', *(str(p.relative_to(repo)) for p in changes))
        git(repo, 'commit', '-m', 'Improve desktop rain and glass droplet visibility')
    git(repo, 'push', 'origin', 'main')
    print('Published rain update to GitHub.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--publish', type=Path, metavar='REPO', help='Publish code-only changes to the existing GitHub repository instead of modifying local shell')
    args = parser.parse_args()
    if args.publish:
        publish(args.publish)
    else:
        base = Path.home() / '.config/quickshell/minecraft-native'
        backup = Path.home() / '.local/state/minecraft-native/backups' / ('rain-' + str(time.time_ns()))
        write_files(patch(base), backup)
        print('Rain installed. Toggle Options > World & Widgets > Minecraft rain. Restart the shell.')

if __name__ == '__main__':
    main()
