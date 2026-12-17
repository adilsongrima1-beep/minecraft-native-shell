// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import Quickshell.Services.SystemTray

Scope {
    id: tray
    required property var options
    property var targetScreen: null
    readonly property var targetMonitor: targetScreen ? Hyprland.monitorFor(targetScreen) : null
    readonly property var targetWorkspace: targetMonitor ? targetMonitor.activeWorkspace : null
    readonly property bool targetWorkspaceOccupied: targetWorkspace ? targetWorkspace.toplevels.values.length > 0 : false
    onTargetWorkspaceOccupiedChanged: if (targetWorkspaceOccupied) opened = false
    property int escapeEpoch: 0
    onEscapeEpochChanged: tray.opened = false
    property bool opened: false
    property int page: 0
    property var windows: []
    property var background: []
    property var owners: []
    function ownerFor(item) {
        if (!item || !item.id) return null;
        let matches = tray.owners.filter(w => w.itemId === item.id);
        if (matches.length !== 1) return null;
        return matches[0].canEnd ? matches[0] : null;
    }
    function endOwner(owner, force) {
        if (!owner || job.running) return;
        tray.pending = {label: owner.name + " (" + owner.exe + ", PID " + owner.pid + ")", args: [force ? "force" : "terminate", "tray", owner.service, String(owner.pid), owner.start]};
    }
    property var pending: null
    property string message: ""
    property string backend: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/tray_backend.py"
    readonly property var trayItems: SystemTray.items.values
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    function refresh() { if (opened && !poll.running && !job.running) poll.running = true }
    function toggle(screen) {
        if (opened && targetScreen === screen) { opened = false; return }
        let monitor = screen ? Hyprland.monitorFor(screen) : null;
        let workspace = monitor ? monitor.activeWorkspace : null;
        if (workspace && workspace.toplevels.values.length > 0) return;
        targetScreen = screen; page = 0; pending = null; message = ""; opened = true; refresh()
    }
    function act(args) {
        if (job.running) return;
        pending = null; message = "Working..."; job.command = ["python3", tray.backend].concat(args); job.running = true
    }
    onOpenedChanged: { if (opened) refresh(); else pending = null; MinecraftSoundHub.play(opened ? "open" : "close"); }
    Connections { target: tray.options; function onSystemTrayEnabledChanged() { if (!tray.options.systemTrayEnabled) tray.opened = false } }
    Process {
        id: poll
        command: ["python3", tray.backend, "snapshot"]
        stdout: StdioCollector { onStreamFinished: {
            try { let v = JSON.parse(text); if (v.error) tray.message = v.error; else { tray.windows = v.windows; tray.background = v.background; tray.owners = v.owners || [] } }
            catch(e) { tray.message = "Unable to read running apps" }
        } }
    }
    Process {
        id: job
        stdout: StdioCollector { onStreamFinished: {
            try { tray.message = JSON.parse(text).message } catch(e) { tray.message = "Action failed" }
        } }
        onExited: (code, status) => settle.restart()
    }
    Timer { id: settle; interval: 600; onTriggered: tray.refresh() }
    Timer { interval: 4000; repeat: true; running: tray.opened; onTriggered: tray.refresh() }
    component Pixel: Text {
        font.family: fontLoader.status === FontLoader.Ready ? fontLoader.name : "monospace"
        font.pixelSize: 13; color: MinecraftTheme.text; textFormat: Text.PlainText
    }
    component Stone: Rectangle {
        id: stone
        property string label: ""
        property bool selected: false
        property bool danger: false
        signal clicked()
        implicitWidth: 76; implicitHeight: 32
        color: !enabled ? "#373737" : danger ? (pointer.containsMouse ? "#a84f4f" : "#783d3d") : selected ? MinecraftTheme.selected : pointer.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button
        border.width: 2; border.color: selected ? "#a4d16a" : "#171717"
        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 5; text: stone.label; color: MinecraftTheme.buttonText; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; fontSizeMode: Text.Fit; minimumPixelSize: 9; elide: Text.ElideRight }
        MouseArea { id: pointer; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); stone.clicked() } }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: buttonPanel
                required property var modelData
                screen: modelData
                readonly property var trayMonitor: Hyprland.monitorFor(buttonPanel.screen)
                readonly property var trayWorkspace: trayMonitor ? trayMonitor.activeWorkspace : null
                readonly property bool workspaceOccupied: trayWorkspace ? trayWorkspace.toplevels.values.length > 0 : false
                visible: tray.options.systemTrayEnabled && !workspaceOccupied
                anchors { bottom: true; right: true }
                margins { bottom: tray.options.dockGap + 64; right: 16 }
                implicitWidth: 150; implicitHeight: 32
                exclusionMode: ExclusionMode.Ignore
                WlrLayershell.layer: WlrLayer.Top
                WlrLayershell.namespace: "minecraft-native-tray-button"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                color: "transparent"
                Stone { anchors.fill: parent; label: "Tray  [" + tray.trayItems.length + "]"; selected: tray.opened && tray.targetScreen === buttonPanel.modelData; onClicked: tray.toggle(buttonPanel.modelData) }
            }
        }
    }
    PanelWindow {
        id: panel
        screen: tray.targetScreen
        visible: tray.opened && tray.options.systemTrayEnabled && !!tray.targetScreen && !tray.targetWorkspaceOccupied
        anchors { bottom: true; right: true }
        margins { bottom: tray.options.dockGap + 103; right: 16 }
        implicitWidth: Math.min(510, screen ? screen.width-32 : 510)
        implicitHeight: Math.min(440, screen ? screen.height-140 : 440)
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "minecraft-native-tray"
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        color: "transparent"
        Rectangle {
            anchors.fill: parent; color: MinecraftTheme.panel; border.width: 3; border.color: MinecraftTheme.edge
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 12; spacing: 7
                RowLayout {
                    Layout.fillWidth: true
                    Pixel { text: "System Tray"; color: MinecraftTheme.heading; font.pixelSize: 22; Layout.fillWidth: true }
                    Stone { label: "Done"; onClicked: tray.opened = false }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Stone { label: "Tray icons"; selected: tray.page === 0; Layout.fillWidth: true; onClicked: { tray.page = 0; tray.pending = null } }
                    Stone { label: "Running apps"; selected: tray.page === 1; Layout.fillWidth: true; onClicked: { tray.page = 1; tray.pending = null; tray.refresh() } }
                    Stone { label: "Refresh"; onClicked: tray.refresh() }
                }
                ScrollView {
                    id: scroll
                    Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                    contentWidth: availableWidth; ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                    ColumnLayout {
                        width: scroll.availableWidth; spacing: 5
                        Pixel { visible: tray.page === 0; Layout.fillWidth: true; wrapMode: Text.WordWrap; text: "Open or use Menu for the app’s own Quit command. Close app requests termination; Force close stops it immediately."; color: MinecraftTheme.muted }
                        Pixel { visible: tray.page === 0 && !tray.trayItems.length; text: "No tray apps registered." }
                        Repeater {
                            model: tray.page === 0 ? tray.trayItems : []
                            delegate: Rectangle {
                                id: iconRow
                                required property var modelData
                                readonly property var owner: tray.ownerFor(modelData)
                                Layout.fillWidth: true; implicitHeight: 103; color: MinecraftTheme.card; border.color: "#181818"; border.width: 2
                                ColumnLayout {
                                    anchors.fill: parent; anchors.margins: 6; spacing: 4
                                    Item {
                                        Layout.fillWidth: true; Layout.preferredHeight: 30
                                        RowLayout {
                                            anchors.fill: parent
                                            Image { source: iconRow.modelData.icon; Layout.preferredWidth: 25; Layout.preferredHeight: 25; fillMode: Image.PreserveAspectFit }
                                            Pixel { Layout.fillWidth: true; text: iconRow.modelData.title || iconRow.modelData.id; elide: Text.ElideRight }
                                        }
                                        MouseArea {
                                            anchors.fill: parent; acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                            onClicked: m => {
                                                if (m.button === Qt.MiddleButton) iconRow.modelData.secondaryActivate();
                                                else if (m.button === Qt.RightButton || iconRow.modelData.onlyMenu) { if (iconRow.modelData.hasMenu) menu.open() }
                                                else iconRow.modelData.activate()
                                            }
                                            onWheel: w => iconRow.modelData.scroll(w.angleDelta.y || w.angleDelta.x, !w.angleDelta.y)
                                        }
                                    }
                                    RowLayout {
                                        Layout.fillWidth: true; spacing: 4
                                        Stone { label: "Open"; Layout.fillWidth: true; enabled: !iconRow.modelData.onlyMenu; onClicked: iconRow.modelData.activate() }
                                        Stone { label: "Menu"; Layout.fillWidth: true; enabled: iconRow.modelData.hasMenu; onClicked: menu.open() }
                                        Stone { label: "Close app"; Layout.fillWidth: true; enabled: !!iconRow.owner && !job.running; onClicked: tray.endOwner(iconRow.owner, false) }
                                        Stone { label: "Force close"; danger: true; Layout.fillWidth: true; enabled: !!iconRow.owner && !job.running; onClicked: tray.endOwner(iconRow.owner, true) }
                                    }
                                    Pixel { Layout.fillWidth: true; text: iconRow.owner ? "Process: " + iconRow.owner.exe + " (" + iconRow.owner.pid + ")" : "Process not verified — use Menu or Running apps."; elide: Text.ElideRight; font.pixelSize: 10; color: MinecraftTheme.muted }
                                }
                                QsMenuAnchor { id: menu; menu: iconRow.modelData.menu; anchor.item: iconRow }
                            }
                        }
                        Pixel { visible: tray.page === 1; text: "Open windows"; color: MinecraftTheme.heading; font.pixelSize: 16 }
                        Pixel { visible: tray.page === 1 && !tray.windows.length; text: "No open windows." }
                        Repeater {
                            model: tray.page === 1 ? tray.windows : []
                            delegate: Rectangle {
                                id: winRow
                                required property var modelData
                                Layout.fillWidth: true; implicitHeight: 82; color: MinecraftTheme.card; border.width: 2; border.color: "#171717"
                                ColumnLayout {
                                    anchors.fill: parent; anchors.margins: 6; spacing: 4
                                    Pixel { Layout.fillWidth: true; text: winRow.modelData.name + "  |  World " + winRow.modelData.workspace; elide: Text.ElideRight; color: MinecraftTheme.text }
                                    Pixel { Layout.fillWidth: true; text: winRow.modelData.title; elide: Text.ElideRight; font.pixelSize: 11 }
                                    RowLayout {
                                        Layout.fillWidth: true; spacing: 4
                                        Stone { label: "Open"; Layout.fillWidth: true; onClicked: { let w = winRow.modelData; tray.act(["focus",w.address,String(w.pid),w.start]); tray.opened = false } }
                                        Stone { label: "Close"; Layout.fillWidth: true; onClicked: { let w = winRow.modelData; tray.act(["close",w.address,String(w.pid),w.start]) } }
                                        Stone { label: "Force close"; danger: true; enabled: winRow.modelData.canEnd; Layout.fillWidth: true; onClicked: { let w = winRow.modelData; tray.pending = {label:w.name,args:["force","window",w.address,String(w.pid),w.start]} } }
                                    }
                                }
                            }
                        }
                        Pixel { visible: tray.page === 1; text: "Background tray apps"; color: MinecraftTheme.heading; font.pixelSize: 16 }
                        Pixel { visible: tray.page === 1; Layout.fillWidth: true; wrapMode: Text.WordWrap; text: "For a normal quit, use the tray app's menu. Only verified tray process owners are listed here."; color: MinecraftTheme.muted; font.pixelSize: 11 }
                        Pixel { visible: tray.page === 1 && !tray.background.length; text: "No identifiable background tray apps." }
                        Repeater {
                            model: tray.page === 1 ? tray.background : []
                            delegate: Rectangle {
                                id: bgRow
                                required property var modelData
                                Layout.fillWidth: true; implicitHeight: 82; color: MinecraftTheme.card; border.width: 2; border.color: "#171717"
                                ColumnLayout {
                                    anchors.fill: parent; anchors.margins: 6; spacing: 4
                                    Pixel { Layout.fillWidth: true; text: bgRow.modelData.name; elide: Text.ElideRight; color: MinecraftTheme.text }
                                    Pixel { Layout.fillWidth: true; text: bgRow.modelData.exe + "  PID " + bgRow.modelData.pid; elide: Text.ElideRight; font.pixelSize: 11 }
                                    RowLayout {
                                        Layout.fillWidth: true; spacing: 4
                                        Stone { label: "Close app"; Layout.fillWidth: true; onClicked: { let w=bgRow.modelData; tray.pending={label:w.name,args:["terminate","tray",w.service,String(w.pid),w.start]} } }
                                        Stone { label: "Force close"; danger: true; Layout.fillWidth: true; onClicked: { let w=bgRow.modelData; tray.pending={label:w.name,args:["force","tray",w.service,String(w.pid),w.start]} } }
                                    }
                                }
                            }
                        }
                    }
                }
                Rectangle {
                    visible: !!tray.pending; Layout.fillWidth: true; implicitHeight: confirmBox.implicitHeight+12; color: MinecraftTheme.warning; border.color: "#a85b5b"; border.width: 2
                    ColumnLayout {
                        id: confirmBox; anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 6
                        Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: tray.pending ? "End " + tray.pending.label + "? Unsaved work and other windows of this process may be lost." : "" }
                        RowLayout {
                            Layout.fillWidth: true
                            Stone { Layout.fillWidth: true; label: "Cancel"; onClicked: tray.pending = null }
                            Stone { Layout.fillWidth: true; label: "Confirm"; danger: true; enabled: !job.running; onClicked: if (tray.pending) tray.act(tray.pending.args) }
                        }
                    }
                }
                Pixel { visible: !!tray.message; Layout.fillWidth: true; text: tray.message; wrapMode: Text.WordWrap; font.pixelSize: 11; color: MinecraftTheme.warningText }
            }
        }
    }
}
