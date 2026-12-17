// MINECRAFT GLOBAL THEME V1
import QtQuick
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
    onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")
    FontLoader { id: pixel; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    component Pixel: Text {
        color: MinecraftTheme.text; font.family: pixel.status === FontLoader.Ready ? pixel.name : "monospace"
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        textFormat: Text.PlainText; wrapMode: Text.WordWrap
    }
    component Stone: Rectangle {
        id: stone
        property string label: ""
        property bool danger: false
        signal clicked()
        Layout.fillWidth: true; implicitHeight: 40
        color: danger ? (hover.containsMouse ? "#9c4f43" : "#763c36") : (hover.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button)
        border.color: "#171717"; border.width: 2
        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 3; y: 3; width: 2; height: parent.height-6; color: MinecraftTheme.buttonRim }
        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: MinecraftTheme.buttonShadow }
        Rectangle { x: parent.width-5; y: 3; width: 2; height: parent.height-6; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 5; text: stone.label; color: MinecraftTheme.buttonText; font.pixelSize: 15; style: Text.Outline; styleColor: "#252525"; fontSizeMode: Text.Fit; minimumPixelSize: 9 }
        MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); stone.clicked() } }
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
            anchors.fill: parent; color: MinecraftTheme.panel; border.color: MinecraftTheme.edge; border.width: 3
            Rectangle { x: 5; y: 5; width: parent.width-10; height: 2; color: MinecraftTheme.highlight }
            Rectangle { x: 5; y: 5; width: 2; height: parent.height-10; color: MinecraftTheme.highlight }
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 8
                Pixel { text: power.pending === "" ? "Game Menu - Power" : "Are you sure?"; color: MinecraftTheme.heading; font.pixelSize: 23; Layout.fillWidth: true; Layout.preferredHeight: 32 }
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
                    Pixel { Layout.fillWidth: true; font.pixelSize: 14; color: MinecraftTheme.muted; text: power.pending === "sleep" ? "Your computer will suspend. Sleep does not itself guarantee that the session locks." : "Save your work first. Unsaved changes may be lost." }
                    Item { Layout.fillHeight: true }
                    Stone { label: "Cancel"; onClicked: power.back() }
                    Stone { label: "Confirm"; danger: true; onClicked: power.execute(power.pending) }
                }
            }
        }
        Shortcut { sequence: "Escape"; enabled: power.opened; onActivated: power.back() }
    }
}
