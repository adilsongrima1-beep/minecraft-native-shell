#!/usr/bin/env python3
"""Install or publish the Minecraft Native Shell power menu. No power action runs during installation."""
import argparse, datetime, pathlib, re, shutil, subprocess, tempfile
from pathlib import Path
REPO='https://github.com/adilsongrima1-beep/minecraft-native-shell.git'
MARK='// MINECRAFT_POWER_MENU_V1'
QML='''import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland

Scope {
    id: power
    property var targetScreen
    property bool opened: false
    property string pending: ""
    property string status: ""
    readonly property var actions: [
        {key:"lock", label:"Lock Screen", detail:"Return to the lock screen"},
        {key:"sleep", label:"Sleep", detail:"Suspend the computer"},
        {key:"logout", label:"Save & Quit to Login", detail:"End this desktop session"},
        {key:"restart", label:"Restart", detail:"Reboot the computer"},
        {key:"shutdown", label:"Shut Down", detail:"Turn off the computer"}
    ]
    function show(screen) {
        targetScreen = screen; pending = ""; status = ""; opened = true;
    }
    function close() { opened = false; pending = ""; status = "" }
    function back() { if (pending !== "") pending = ""; else close() }
    function choose(key) {
        if (key === "lock") execute(key);
        else pending = key;
    }
    function execute(key) {
        if (!actions.some(a => a.key === key)) return;
        close();
        Quickshell.execDetached(["python3", decodeURIComponent(Qt.resolvedUrl("power_backend.py").toString().replace("file://", "")), key, Hyprland.usingLua ? "lua" : "legacy"]);
    }
    // SOUND_OPEN_CLOSE
    FontLoader { id: pixel; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    component Pixel: Text {
        color: "white"; font.family: pixel.status === FontLoader.Ready ? pixel.name : "monospace"
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        textFormat: Text.PlainText; wrapMode: Text.WordWrap
    }
    component Stone: Rectangle {
        id: stone
        property string label: ""
        property bool danger: false
        signal clicked()
        Layout.fillWidth: true; implicitHeight: 40
        color: danger ? (hover.containsMouse ? "#9c4f43" : "#763c36") : (hover.containsMouse ? "#9999bb" : "#626262")
        border.color: "#171717"; border.width: 2
        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: "#bcbcbc" }
        Rectangle { x: 3; y: 3; width: 2; height: parent.height-6; color: "#bcbcbc" }
        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: "#303030" }
        Rectangle { x: parent.width-5; y: 3; width: 2; height: parent.height-6; color: "#303030" }
        Pixel { anchors.fill: parent; anchors.margins: 5; text: stone.label; font.pixelSize: 15; style: Text.Outline; styleColor: "#252525"; fontSizeMode: Text.Fit; minimumPixelSize: 9 }
        MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { /* SOUND_CLICK */ stone.clicked() } }
    }
    PanelWindow {
        id: window
        screen: power.targetScreen
        visible: power.opened && !!power.targetScreen
        implicitWidth: Math.min(450, screen ? screen.width - 24 : 450)
        implicitHeight: Math.min(420, screen ? screen.height - 24 : 420)
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "minecraft-native-power"
        WlrLayershell.keyboardFocus: power.opened ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
        color: "transparent"
        Rectangle {
            anchors.fill: parent; color: "#292929"; border.color: "#141414"; border.width: 3
            Rectangle { x: 5; y: 5; width: parent.width-10; height: 2; color: "#919191" }
            Rectangle { x: 5; y: 5; width: 2; height: parent.height-10; color: "#919191" }
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 8
                Pixel { text: power.pending === "" ? "Game Menu - Power" : "Are you sure?"; color: "#ffff55"; font.pixelSize: 23; Layout.fillWidth: true; Layout.preferredHeight: 32 }
                ColumnLayout {
                    visible: power.pending === ""; Layout.fillWidth: true; Layout.fillHeight: true; spacing: 6
                    Repeater {
                        model: power.actions
                        delegate: Stone { required property var modelData; label: modelData.label; danger: modelData.key === "shutdown"; onClicked: power.choose(modelData.key) }
                    }
                    Item { Layout.fillHeight: true }
                    Stone { label: "Back to Desktop"; onClicked: power.close() }
                }
                ColumnLayout {
                    visible: power.pending !== ""; Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
                    Item { Layout.fillHeight: true }
                    Pixel { Layout.fillWidth: true; font.pixelSize: 20; text: (power.actions.find(a => a.key === power.pending) || {}).label || "" }
                    Pixel { Layout.fillWidth: true; font.pixelSize: 14; color: "#dddddd"; text: power.pending === "sleep" ? "Your computer will suspend. Sleep does not itself guarantee that the session locks." : "Save your work first. Unsaved changes may be lost." }
                    Item { Layout.fillHeight: true }
                    Stone { label: "Cancel"; onClicked: power.back() }
                    Stone { label: "Confirm"; danger: true; onClicked: power.execute(power.pending) }
                }
            }
        }
        Shortcut { sequence: "Escape"; enabled: power.opened; onActivated: power.back() }
    }
}
'''
BACKEND='''#!/usr/bin/env python3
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
'''

def replace(s, old, new):
    if s.count(old)!=1: raise ValueError('Unexpected source: '+old[:100])
    return s.replace(old,new,1)

def plan(base):
    shell=(base/'shell.qml').read_text(); top=(base/'MinecraftTopTools.qml').read_text(); bottom=(base/'MinecraftBottomUi.qml').read_text()
    sound='MinecraftSoundHub' in shell
    if MARK not in shell:
        shell=replace(shell,'        emojiPicker.close()','        emojiPicker.close()\n        powerMenu.close()')
        shell=replace(shell,'    MinecraftTopTools {',f'''    {MARK}
    MinecraftPowerMenu {{ id: powerMenu }}
    function openPower(screen) {{ root.dismissAllShellUi(); powerMenu.show(screen || root.focusedScreen) }}
    IpcHandler {{ target: "minecraft-power"; function open(): void {{ root.openPower(root.focusedScreen) }} }}
    MinecraftTopTools {{''')
        shell=replace(shell,'        onUtilitiesRequested: screen =>','        onPowerRequested: screen => root.openPower(screen)\n        onUtilitiesRequested: screen =>')
        shell=replace(shell,'    MinecraftBottomUi {\n        options: mcOptions','    MinecraftBottomUi {\n        options: mcOptions\n        onPowerRequested: screen => root.openPower(screen)')
    if 'signal powerRequested' not in top:
        top=replace(top,'    signal utilitiesRequested(var screen)','    signal utilitiesRequested(var screen)\n    signal powerRequested(var screen)')
        top=replace(top,'Stone { label: "Lock"; onClicked: win.closeThen("lock") }','Stone { label: "Power"; onClicked: { win.opened = false; tools.powerRequested(win.screen) } }')
    if 'signal powerRequested' not in bottom:
        bottom=replace(bottom,'    signal settingsRequested(var screen)','    signal settingsRequested(var screen)\n    signal powerRequested(var screen)')
        bottom=replace(bottom,'width: Math.floor((parent.width-4)/2); height: 28; label: "Inventory"','width: Math.floor((parent.width-8)/3); height: 28; label: "Inventory"')
        bottom=replace(bottom,'width: parent.width - 4 - Math.floor((parent.width-4)/2); height: 28; label: "Options"','width: Math.floor((parent.width-8)/3); height: 28; label: "Options"')
        bottom=replace(bottom,'onClicked: ui.settingsRequested(leftPanel.modelData) }','onClicked: ui.settingsRequested(leftPanel.modelData) }\n                        Stone { width: parent.width-8-2*Math.floor((parent.width-8)/3); height: 28; label: "Power"; onClicked: ui.powerRequested(leftPanel.modelData) }')
    qml=QML.replace('// SOUND_OPEN_CLOSE','onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")' if sound else '').replace('/* SOUND_CLICK */','MinecraftSoundHub.play("click");' if sound else '')
    compile(BACKEND,'power_backend.py','exec')
    return {'shell.qml':shell,'MinecraftTopTools.qml':top,'MinecraftBottomUi.qml':bottom,'MinecraftPowerMenu.qml':qml,'power_backend.py':BACKEND}

def apply(base, changes, backup=None):
    changed={n:s for n,s in changes.items() if not (base/n).exists() or (base/n).read_text()!=s}
    if not changed: print('Already up to date.'); return
    if backup:
        backup.mkdir(parents=True,exist_ok=False)
        for n in changed:
            if (base/n).exists(): shutil.copy2(base/n,backup/n)
        print('Backup:',backup)
    for n,s in changed.items():
        tmp=base/(n+'.power-tmp'); tmp.write_text(s); tmp.replace(base/n)
    print('Updated:',', '.join(changed))

def run(*args,cwd=None): subprocess.run(args,cwd=cwd,check=True)

def publish(dry):
    with tempfile.TemporaryDirectory(prefix='minecraft-power-') as tmp:
        repo=Path(tmp)/'repo'; run('git','clone','--single-branch','--branch','main',REPO,str(repo))
        changes=plan(repo/'source'); apply(repo/'source',changes)
        readme=repo/'README.md'; s=readme.read_text()
        entry='- Dedicated Minecraft-style power menu from the bottom-left Power button and top Game Menu. Lock, sleep, logout, restart and shutdown with confirmation for session-ending actions and sleep. No sudo or forced power actions.\n'
        if entry not in s: readme.write_text(replace(s,'## Features\n','## Features\n\n'+entry))
        shutil.copyfile(__file__,repo/'update-power.py')
        run('git','add','--',*['source/'+n for n in changes],'README.md','update-power.py',cwd=repo)
        run('git','diff','--cached','--check',cwd=repo); run('git','diff','--cached','--stat',cwd=repo)
        if dry or subprocess.run(['git','diff','--cached','--quiet'],cwd=repo).returncode==0: return
        run('git','commit','-m','Add Minecraft power and session menu',cwd=repo); run('git','push','origin','HEAD:main',cwd=repo)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--publish',action='store_true'); p.add_argument('--dry-run',action='store_true'); p.add_argument('--source-only',type=Path); a=p.parse_args()
    if a.publish: return publish(a.dry_run)
    base=a.source_only or Path.home()/'.config/quickshell/minecraft-native'; changes=plan(base)
    if a.dry_run: print('Validated source anchors. No files changed.'); return
    backup=None if a.source_only else Path.home()/'.local/state/minecraft-native/backups'/('power-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    apply(base,changes,backup); print('Restart Quickshell. Open Power from the bottom-left buttons or Game Menu.')
if __name__=='__main__': main()
