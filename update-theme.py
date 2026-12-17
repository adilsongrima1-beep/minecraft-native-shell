#!/usr/bin/env python3
"""Install a live, persistent global Minecraft shell colour palette. No game assets needed."""
from pathlib import Path
import re, shutil, time, argparse, tempfile, os, subprocess

MARK='// MINECRAFT GLOBAL THEME V1'
THEME='''pragma Singleton
import QtQuick
import Quickshell
Singleton {
    property var options: null
    readonly property bool dark: !!options && options.darkTheme
    readonly property color panel: dark ? "#292929" : "#c6c6c6"
    readonly property color outer: dark ? "#171717" : "#b0b0b0"
    readonly property color card: dark ? "#383838" : "#b0b0b0"
    readonly property color field: dark ? "#161616" : "#eeeeee"
    readonly property color text: dark ? "#eeeeee" : "#303030"
    readonly property color muted: dark ? "#bcbcbc" : "#454545"
    readonly property color heading: dark ? "#ffff55" : "#353535"
    readonly property color edge: dark ? "#929292" : "#202020"
    readonly property color highlight: dark ? "#919191" : "#ffffff"
    readonly property color shadow: dark ? "#141414" : "#555555"
    readonly property color button: dark ? "#535353" : "#858585"
    readonly property color hover: dark ? "#77778c" : "#9999bb"
    readonly property color selected: dark ? "#596d3f" : "#82965d"
    readonly property color buttonText: "#ffffff"
    readonly property color buttonOutline: "#292929"
    readonly property color buttonRim: dark ? "#a5a5a5" : "#dddddd"
    readonly property color buttonShadow: dark ? "#292929" : "#454545"
    readonly property color accent: dark ? "#a6d575" : "#385b1c"
    readonly property color warning: dark ? "#573232" : "#e6b3ac"
    readonly property color warningText: dark ? "#e0cda0" : "#663b25"
}
'''
# Each mapping is component-specific to avoid converting white button labels,
# translucent backgrounds, progress indicators or gameplay textures by accident.
MAP={
'MinecraftSettingsPanel.qml': {'e5e5e5':'text','596d3f':'selected','696b70':'hover','535353':'button','969696':'buttonRim','282828':'buttonShadow','090909':'edge','a8a8a8':'muted','a0a0a0':'muted','ffff55':'heading','b3b3b3':'muted','383838':'card','a6d575':'accent','bdbdbd':'muted'},
'MinecraftSystemTray.qml': {'e5e5e5':'text','596d3f':'selected','77778c':'hover','535353':'button','a5a5a5':'buttonRim','292929':'buttonShadow','262626':'panel','929292':'edge','ffff55':'heading','bcbcbc':'muted','3b3b3b':'card','383838':'card','ffffd0':'text','573232':'warning','e0cda0':'warningText'},
'MinecraftPowerMenu.qml': {'626262':'button','9999bb':'hover','bcbcbc':'buttonRim','303030':'buttonShadow','292929':'panel','141414':'edge','919191':'highlight','ffff55':'heading','dddddd':'muted'},
'MinecraftEssentials.qml': {'353535':'text','82965d':'selected','9999bb':'hover','858585':'button','dddddd':'buttonRim','454545':'buttonShadow','c6c6c6':'panel','b0b0b0':'card','d0d0d0':'card','303030':'field'},
'MinecraftControlCenter.qml': {'353535':'text','9ba87c':'selected','9999bb':'hover','858585':'button','dedede':'buttonRim','454545':'buttonShadow','c6c6c6':'panel','ffffff':'highlight','555555':'shadow','ffff55':'heading','bbbbbb':'muted'},
'MinecraftEmojiPicker.qml': {'eeeeee':'text','596d3f':'selected','727272':'hover','505050':'button','a2a2a2':'buttonRim','242424':'buttonShadow','252525':'panel','a5a5a5':'edge','ffff55':'heading','b2b2b2':'muted','414141':'card','393939':'card','c2c2c2':'muted','c5c5c5':'muted'},
'MinecraftTopTools.qml': {'353535':'text','82965d':'selected','9999bb':'hover','858585':'button','dddddd':'buttonRim','454545':'buttonShadow','c6c6c6':'panel','555555':'shadow'},
'MinecraftNotifications.qml': {'151515':'outer','242424':'panel','373737':'card','ffff55':'heading','c6c6c6':'muted','888888':'muted'},
'MinecraftOsd.qml': {'c6c6c6':'panel','ffffff':'highlight','555555':'shadow','353535':'text','282828':'field','4a4a4a':'card'},
'MinecraftDisplaySettings.qml': {'ededed':'text','768b52':'hover','555555':'button','151a13':'field','a7b49d':'muted','ffff55':'heading'},
'MinecraftBottomUi.qml': {'596d3f':'selected','9696ae':'hover','626262':'button','bcbcbc':'buttonRim','353535':'buttonShadow','c4282828':'panel','919191':'highlight','dddddd':'muted'},
'MinecraftDesktopWidgets.qml': {'e4e4e4':'text','bd262626':'panel','808080':'highlight','ffff55':'heading','d5d5d5':'muted'},
'shell.qml': {'9ba87c':'selected','9c9cbe':'hover','858585':'button','dfdfdf':'buttonRim','444444':'buttonShadow','3e3e3e':'heading','181818':'text','424242':'muted'},
}

def expr(key): return 'MinecraftTheme.'+key

def require_replace(s,a,b,name):
    if s.count(a)!=1: raise ValueError(f'{name}: expected one occurrence of {a!r}, found {s.count(a)}; no changes made')
    return s.replace(a,b,1)

def transform(name,s):
    if MARK in s: return s
    # Replace ONLY colour-property values, including conditional button colours.
    # Avoid string data (e.g. inventory material choices / persisted defaults).
    mapping=MAP[name]
    lines=[]
    for line in s.splitlines(keepends=True):
        def colorprop(m):
            value=m.group(2)
            value=re.sub(r'"#([0-9a-fA-F]{6,8})"',lambda v: expr(mapping[v[1].lower()]) if v[1].lower() in mapping else v[0],value)
            return m[1]+value
        line=re.sub(r'((?<![\w.])(?:border\.color|styleColor|placeholderTextColor|color)\s*:\s*)([^;\n}]+)',colorprop,line)
        lines.append(line)
    s=''.join(lines)
    # Role-specific fixes: labels on grey buttons always white; text on panels follows theme.
    if name in ('MinecraftSettingsPanel.qml','MinecraftSystemTray.qml','MinecraftEmojiPicker.qml','MinecraftDisplaySettings.qml','MinecraftPowerMenu.qml'):
        pattern=r'((?:Pixel|Text)\s*\{[^\n}]*\btext\s*:\s*(?:b|stone|button)\.label)([^\n}]*)'
        def white(m):
            tail=m[2]
            if re.search(r'(?<![\w.])color\s*:',tail): tail=re.sub(r'(?<![\w.])color\s*:\s*[^;]+','color: MinecraftTheme.buttonText',tail,1)
            else: tail='; color: MinecraftTheme.buttonText'+tail
            return m[1]+tail
        s=re.sub(pattern,white,s)
    if name=='shell.qml':
        s=require_replace(s,'        id: mcOptions','        id: mcOptions\n        property bool darkTheme: false',name)
        s=require_replace(s,'ShellRoot {','ShellRoot {\n    Binding { target: MinecraftTheme; property: "options"; value: mcOptions }',name)
        s=require_replace(s,'function resetOptions() {','function resetOptions() { mcOptions.darkTheme = false;',name)
        s=require_replace(s,'color: mcOptions.inventoryColor','color: MinecraftTheme.dark ? MinecraftTheme.panel : mcOptions.inventoryColor',name)
        # Text inputs keep the classic dark interior; inventory slot tiles adapt separately.
        s=s.replace('color: "#8b8b8b"; border.width: 1','color: MinecraftTheme.dark ? "#454545" : "#8b8b8b"; border.width: 1')
        s=s.replace('height: 3; color: "#ffffff"','height: 3; color: MinecraftTheme.highlight').replace('width: 3; height: parent.height - 10; color: "#ffffff"','width: 3; height: parent.height - 10; color: MinecraftTheme.highlight').replace('height: 3; color: "#555555"','height: 3; color: MinecraftTheme.shadow').replace('width: 3; height: parent.height - 10; color: "#555555"','width: 3; height: parent.height - 10; color: MinecraftTheme.shadow')
    elif name=='MinecraftSettingsPanel.qml':
        s=require_replace(s,'\n    ]\n    component Pixel:',',\n        {title:"Appearance",subtitle:"Choose a single theme for the entire Minecraft Shell",controls:[]}\n    ]\n    component Pixel:',name)
        target='                                RowLayout {\n                                    visible: settings.pages[settings.page].title === "Sound Effects"'
        ui='''                                ColumnLayout {
                                    visible: settings.pages[settings.page].title === "Appearance"
                                    Layout.fillWidth: true; spacing: 10
                                    Pixel { Layout.fillWidth: true; text: "Global shell theme"; font.pixelSize: 17; color: MinecraftTheme.heading }
                                    RowLayout {
                                        Layout.fillWidth: true
                                        BlockButton { label: "Light / Classic"; selected: !settings.options.darkTheme; Layout.fillWidth: true; onClicked: settings.options.darkTheme = false }
                                        BlockButton { label: "Dark"; selected: settings.options.darkTheme; Layout.fillWidth: true; onClicked: settings.options.darkTheme = true }
                                    }
                                    Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: "Applies immediately to shell menus, widgets and notifications. Your theme is saved automatically."; color: MinecraftTheme.muted }
                                }
'''
        s=require_replace(s,target,ui+target,name)
        s=s.replace('anchors.fill: parent; color: "#171717"; border.color: MinecraftTheme.buttonRim','anchors.fill: parent; color: MinecraftTheme.outer; border.color: MinecraftTheme.edge')
        s=s.replace('anchors.margins: 5; color: "#292929"','anchors.margins: 5; color: MinecraftTheme.panel')
        s=s.replace('text: "Options"; font.pixelSize: 27; color: "#ffffff"','text: "Options"; font.pixelSize: 27; color: MinecraftTheme.heading')
        s=s.replace('text: "Inventory material"','text: "Inventory material (Light theme)"')
    elif name=='MinecraftPowerMenu.qml':
        s=s.replace('color: "white"; font.family:', 'color: MinecraftTheme.text; font.family:')
    elif name=='MinecraftDesktopWidgets.qml':
        # Keep the clock over wallpaper white; explicitly style status-card text instead.
        s=s.replace('text: meter.amount < 0 ? "--" : meter.amount + "%"; font.pixelSize: 13','text: meter.amount < 0 ? "--" : meter.amount + "%"; font.pixelSize: 13; color: MinecraftTheme.text')
        s=s.replace('style: Text.Outline; styleColor: "#252525"','style: color === MinecraftTheme.text || color === MinecraftTheme.heading || color === MinecraftTheme.muted ? Text.Normal : Text.Outline; styleColor: "#252525"')
    elif name=='MinecraftBottomUi.qml':
        s=s.replace('text: Qt.formatTime(timeSource.date,','color: MinecraftTheme.text; text: Qt.formatTime(timeSource.date,')
        s=s.replace('color: MinecraftTheme.muted; text: Qt.formatDate','color: MinecraftTheme.muted; style: Text.Normal; text: Qt.formatDate')
        s=s.replace('color: MinecraftTheme.text; text: Qt.formatTime','color: MinecraftTheme.text; style: Text.Normal; text: Qt.formatTime')
    elif name=='MinecraftDisplaySettings.qml':
        s=s.replace('text: tile.modelData.name+', 'color: MinecraftTheme.buttonText; text: tile.modelData.name+')
        s=s.replace('ComboBox { Layout.fillWidth:', 'ComboBox { palette.base: MinecraftTheme.field; palette.text: MinecraftTheme.text; palette.window: MinecraftTheme.panel; palette.windowText: MinecraftTheme.text; palette.button: MinecraftTheme.button; palette.buttonText: MinecraftTheme.buttonText; Layout.fillWidth:')
    elif name=='MinecraftEmojiPicker.qml':
        s=s.replace('color: "white"; placeholderTextColor:', 'color: MinecraftTheme.text; placeholderTextColor:')
        s=s.replace('background: Rectangle { color: "#161616"','background: Rectangle { color: MinecraftTheme.field')
    elif name=='MinecraftEssentials.qml':
        # The notes/update fields follow the theme; white text on classic buttons remains unchanged.
        s=re.sub(r'(?m)^(\s*)color: "white"\s*$',r'\1color: MinecraftTheme.text',s)
        s=re.sub(r'(TextArea\s*\{[^\n}]*?)(?<![\w.])color\s*:\s*"white"',r'\1color: MinecraftTheme.text',s)
    elif name=='MinecraftControlCenter.qml':
        s=s.replace('implicitHeight: msg.implicitHeight+16; color: "#252525"','implicitHeight: msg.implicitHeight+16; color: MinecraftTheme.card')
        s=s.replace('color: "white"; text: modelData.title','color: MinecraftTheme.text; text: modelData.title')
    elif name=='MinecraftNotifications.qml':
        s=s.replace('color: "#ffffff"; font.family: pixelFont.name','color: MinecraftTheme.text; font.family: pixelFont.name')
        s=s.replace('hover.containsMouse ? "#ffffff" : MinecraftTheme.muted','hover.containsMouse ? MinecraftTheme.text : MinecraftTheme.muted')
    # Mark after imports, not before a pragma.
    return MARK+'\n'+s

def install(base):
    pending={}
    for name in MAP:
        path=base/name
        if not path.is_file(): raise SystemExit(f'Missing {path}; install current shell updates first.')
        original=path.read_text(); updated=transform(name,original)
        if name == 'shell.qml' and WALL_MARK not in updated:
            updated = require_replace(updated, 'ShellRoot {', WALL_TIMER, name)
        if updated!=original: pending[path]=updated
    theme=base/'MinecraftTheme.qml'
    if not theme.exists() or theme.read_text()!=THEME: pending[theme]=THEME
    if not pending: print('Theme already installed.'); return
    backup=base.parent/('minecraft-theme-backup-'+str(time.time_ns())); backup.mkdir()
    for path in pending:
        if path.exists(): shutil.copy2(path,backup/path.name)
    try:
        for path,content in pending.items():
            tmp=path.with_name(path.name+'.theme.tmp'); tmp.write_text(content); os.replace(tmp,path)
    except BaseException:
        for path in pending:
            if (backup/path.name).exists(): shutil.copy2(backup/path.name,path)
            elif path.exists(): path.unlink()
        raise
    print(f'Updated {len(pending)} files. Backup: {backup}')
    print('Restart the shell; Options > Appearance. Light is the default.')

REPO = "https://github.com/adilsongrima1-beep/minecraft-native-shell.git"
WALL_MARK = "// AUTO RESTORE WALLPAPER"
WALL_TIMER = """ShellRoot {
    // AUTO RESTORE WALLPAPER
    Timer {
        interval: 1500
        running: true
        repeat: false
        onTriggered: Quickshell.execDetached(["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/essentials_backend.py", "wallpaper-restore"])
    }
"""


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def prepare(repo):
    base = repo / "source"
    changes = {}
    for name in MAP:
        path = base / name
        before = path.read_text()
        after = transform(name, before)
        if name == "shell.qml" and WALL_MARK not in after:
            after = require_replace(after, "ShellRoot {", WALL_TIMER, name)
        if after != before:
            changes[path] = after
    theme = base / "MinecraftTheme.qml"
    if theme.exists() and theme.read_text() != THEME:
        raise ValueError("Remote palette differs from this release; refusing to overwrite it.")
    if not theme.exists():
        changes[theme] = THEME
    readme = repo / "README.md"
    before = readme.read_text()
    after = before
    entries = [
        "- Global Light / Classic and Dark appearance, applied live across shell panels, menus and desktop widgets. Choose Options → Appearance; the selection is saved automatically. Classic is the default.",
        "- Automatically restores the saved wallpaper on shell startup, including after logging in or rebooting. Select a wallpaper once in Tools → Wallpaper."
    ]
    for entry in reversed(entries):
        if entry not in after:
            after = require_replace(after, "## Features\n", "## Features\n\n" + entry + "\n", "README.md")
    if after != before:
        changes[readme] = after
    # Publish only this reviewed updater and explicit source files, never local runtime data.
    updater = repo / "update-theme.py"
    code = Path(__file__).read_text()
    if not updater.exists() or updater.read_text() != code:
        changes[updater] = code
    for path, content in changes.items():
        path.write_text(content)
    return [str(path.relative_to(repo)) for path in changes]


def publish(dry_run=False):
    with tempfile.TemporaryDirectory(prefix="minecraft-theme-publish-") as temp:
        repo = Path(temp) / "repo"
        run("git", "clone", "--single-branch", "--branch", "main", REPO, str(repo))
        changed = prepare(repo)
        if not changed:
            print("Already published; no changes needed.")
            return
        run("git", "add", "--", *changed, cwd=repo)
        run("git", "diff", "--cached", "--check", cwd=repo)
        run("git", "diff", "--cached", "--stat", cwd=repo)
        if dry_run:
            print("Dry run complete. Nothing uploaded.")
            return
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo).returncode == 0:
            print("Already published; no changes needed.")
            return
        run("git", "commit", "-m", "Add global Minecraft light and dark themes and restore wallpaper on startup", cwd=repo)
        run("git", "push", "origin", "HEAD:main", cwd=repo)
        run("git", "log", "-1", "--oneline", cwd=repo)
        print("Published successfully.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path.home()/".config/quickshell/minecraft-native")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        if args.publish:
            publish(args.dry_run)
        elif args.dry_run:
            parser.error("--dry-run requires --publish")
        else:
            install(args.base)
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        raise SystemExit(str(e))
