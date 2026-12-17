// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

Scope {
    id: tools
    required property var options
    property int escapeEpoch: 0
    signal settingsRequested(var screen)
    signal inventoryRequested(var screen)
    signal utilitiesRequested(var screen)
    signal powerRequested(var screen)
    FontLoader { id: pixel; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    component Pixel: Text {
        font.family: pixel.status === FontLoader.Ready ? pixel.name : "monospace"
        font.pixelSize: 13; color: MinecraftTheme.text; elide: Text.ElideRight
        verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter
        textFormat: Text.PlainText
    }
    component Stone: Rectangle {
        id: stone
        property string label: ""
        property bool selected: false
        signal clicked()
        Layout.fillWidth: true; implicitHeight: 34; implicitWidth: 90
        color: !enabled ? "#777777" : selected ? MinecraftTheme.selected : hover.hovered ? MinecraftTheme.hover : MinecraftTheme.button
        border.width: 2; border.color: "#202020"
        Rectangle { x: 2; y: 2; width: parent.width-4; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: parent.height-4; width: parent.width-4; height: 2; color: MinecraftTheme.buttonShadow }
        Rectangle { x: parent.width-4; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 5; text: stone.label; color: "white"; fontSizeMode: Text.Fit; minimumPixelSize: 9; style: Text.Outline; styleColor: MinecraftTheme.buttonShadow }
        HoverHandler { id: hover; blocking: false; cursorShape: stone.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor }
        TapHandler { onTapped: { MinecraftSoundHub.play("click"); stone.clicked() } }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: win
                required property var modelData
                screen: modelData
                property bool opened: false
                Connections {
                    target: tools
                    function onEscapeEpochChanged() { win.opened = false }
                }
                property string song: "No media playing"
                property string playing: ""
                property bool mediaAvailable: false
                property string pending: ""
                function refresh() { if (opened && !poll.running) poll.running = true }
                function action(args) { Quickshell.execDetached(args) }
                function closeThen(op) { opened = false; pending = op; delayed.restart() }
                anchors { top: true }
                implicitWidth: Math.min(440, Math.max(180, modelData.width - 24))
                implicitHeight: 238
                exclusionMode: ExclusionMode.Ignore
                color: "transparent"
                WlrLayershell.layer: WlrLayer.Overlay
                WlrLayershell.namespace: "minecraft-native-top-tools"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                mask: Region { item: panel }
                onOpenedChanged: { if (opened) refresh(); MinecraftSoundHub.play(opened ? "open" : "close"); }
                Process {
                    id: poll
                    command: ["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/top_tools_backend.py", "media"]
                    stdout: StdioCollector { onStreamFinished: { try { const r = JSON.parse(text); win.song = r.title; win.playing = r.status; win.mediaAvailable = r.available } catch(e) {} } }
                }
                Timer { interval: 2000; repeat: true; running: win.opened; onTriggered: win.refresh() }
                Timer { id: hide; interval: 400; onTriggered: if (!pointer.hovered) win.opened = false }
                Timer { id: delayed; interval: 350; onTriggered: {
                    if (win.pending === "lock") win.action(["bash", Quickshell.env("HOME") + "/.local/share/quickshell-lockscreen/lock.sh", "minecraft"])
                    else if (win.pending === "capture") { MinecraftSoundHub.play("capture"); win.action(["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/top_tools_backend.py", "capture"]) }
                } }
                Item {
                    id: panel
                    anchors.top: parent.top; anchors.horizontalCenter: parent.horizontalCenter
                    width: win.opened ? parent.width : 80
                    height: win.opened ? 238 : 10
                    clip: true
                    Behavior on width { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
                    Behavior on height { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
                    HoverHandler { id: pointer; onHoveredChanged: { if (hovered) { hide.stop(); win.opened = true } else hide.restart() } }
                    Rectangle {
                        visible: !win.opened
                        anchors.top: parent.top; anchors.horizontalCenter: parent.horizontalCenter
                        width: 72; height: 8; color: "#a0333333"; border.width: 1; border.color: "#a0aaaaaa"
                        Rectangle { anchors.centerIn: parent; width: 28; height: 2; color: "#cccccc" }
                    }
                    Rectangle {
                        visible: win.opened; anchors.top: parent.top; anchors.horizontalCenter: parent.horizontalCenter
                        width: win.width; height: 236; color: MinecraftTheme.panel; border.width: 3; border.color: "#202020"
                        Rectangle { x: 4; y: 4; width: parent.width-8; height: 2; color: "white" }
                        Rectangle { x: 4; y: 4; width: 2; height: parent.height-8; color: "white" }
                        Rectangle { x: parent.width-6; y: 4; width: 2; height: parent.height-8; color: MinecraftTheme.shadow }
                        Rectangle { x: 4; y: parent.height-6; width: parent.width-8; height: 2; color: MinecraftTheme.shadow }
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 12; spacing: 5
                            Pixel { text: "Game Menu"; font.pixelSize: 20; Layout.fillWidth: true; Layout.preferredHeight: 25 }
                            Pixel { text: win.song; Layout.fillWidth: true; Layout.preferredHeight: 20 }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 4
                                Stone { label: "Previous"; enabled: win.mediaAvailable; onClicked: win.action(["playerctl","previous"]) }
                                Stone { label: win.playing === "Playing" ? "Pause" : "Play"; enabled: win.mediaAvailable; onClicked: win.action(["playerctl","play-pause"]) }
                                Stone { label: "Next"; enabled: win.mediaAvailable; onClicked: win.action(["playerctl","next"]) }
                            }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 4
                                Stone { label: "Inventory"; onClicked: { win.opened=false; tools.inventoryRequested(win.screen) } }
                                Stone { label: "Options"; onClicked: { win.opened=false; tools.settingsRequested(win.screen) } }
                            }
                            RowLayout {
                                Layout.fillWidth: true; spacing: 4
                                Stone { label: "Screenshot"; onClicked: win.closeThen("capture") }
                                Stone { label: "Power"; onClicked: { win.opened = false; tools.powerRequested(win.screen) } }
                                Stone { label: "Tools"; onClicked: { win.opened=false; tools.utilitiesRequested(win.screen) } }
                            }
                            Stone { label: tools.options.notificationsEnabled ? "Do Not Disturb: OFF" : "Do Not Disturb: ON"; selected: !tools.options.notificationsEnabled; onClicked: tools.options.notificationsEnabled = !tools.options.notificationsEnabled }
                            Item { Layout.fillHeight: true }
                        }
                    }
                }
            }
        }
    }
}
