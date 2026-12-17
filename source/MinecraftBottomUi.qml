// MINECRAFT GLOBAL THEME V1
import QtQuick
import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland

Scope {
    id: ui
    required property var options
    signal inventoryRequested(var screen)
    signal settingsRequested(var screen)
    signal powerRequested(var screen)
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    SystemClock { id: timeSource; precision: SystemClock.Minutes }
    component Pixel: Text {
        font.family: fontLoader.status === FontLoader.Ready ? fontLoader.name : "monospace"
        color: "white"; style: Text.Outline; styleColor: "#242424"
        horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    component Stone: Rectangle {
        id: stone
        property string label: ""
        property bool selected: false
        signal clicked()
        color: selected ? MinecraftTheme.selected : pointer.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button
        border.color: selected ? "#c2e78f" : "#171717"; border.width: 2
        Rectangle { x: 2; y: 2; width: parent.width-4; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: parent.height-4; width: parent.width-4; height: 2; color: MinecraftTheme.buttonShadow }
        Rectangle { x: parent.width-4; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 4; text: stone.label; font.pixelSize: 13; fontSizeMode: Text.Fit; minimumPixelSize: 9 }
        MouseArea { id: pointer; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); stone.clicked() } }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: leftPanel
                required property var modelData
                screen: modelData
                property int availableWidth: Math.floor((modelData.width - 480) / 2) - 32
                property var monitor: Hyprland.monitorFor(modelData)
                // WORLD_BUTTONS_V2
                readonly property var spaces: Array.from(Hyprland.workspaces.values).filter(w => w.id > 0)
                readonly property var worldIds: Array.from({length: 10}, (_, i) => i+1).concat(spaces.filter(w => w.id > 10).map(w => w.id))
                function switchWorld(n) {
                    MinecraftSoundHub.play("world");
                    const existing = spaces.find(w => w.id === n);
                    if (Hyprland.usingLua) {
                        let command = "";
                        // New worlds should be created on the monitor whose button was clicked.
                        if (!existing && monitor) command = 'hl.dispatch(hl.dsp.focus({ monitor = ' + JSON.stringify(monitor.name) + ' })); ';
                        command += 'hl.dispatch(hl.dsp.focus({ workspace = "' + n + '" }))';
                        Quickshell.execDetached(["hyprctl", "eval", command]);
                    } else {
                        if (!existing && monitor) Hyprland.dispatch("focusmonitor " + monitor.name);
                        Hyprland.dispatch("workspace " + n);
                    }
                }
                visible: ui.options.hotbarEnabled && availableWidth >= 148
                anchors { bottom: true; left: true }
                margins { bottom: ui.options.dockGap; left: 16 }
                implicitWidth: Math.min(290, Math.max(148, availableWidth)); implicitHeight: 64
                exclusionMode: ExclusionMode.Ignore
                WlrLayershell.layer: WlrLayer.Top
                WlrLayershell.namespace: "minecraft-native-bottom-left"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                color: "transparent"
                Column {
                    anchors.fill: parent; spacing: 4
                    Row {
                        width: parent.width; height: 28; spacing: 4
                        Stone { width: Math.floor((parent.width-8)/3); height: 28; label: "Inventory"; onClicked: ui.inventoryRequested(leftPanel.modelData) }
                        Stone { width: Math.floor((parent.width-8)/3); height: 28; label: "Options"; onClicked: ui.settingsRequested(leftPanel.modelData) }
                        Stone { width: parent.width-8-2*Math.floor((parent.width-8)/3); height: 28; label: "Power"; onClicked: ui.powerRequested(leftPanel.modelData) }
                    }
                    Flickable {
                        id: worlds; width: parent.width; height: 32; clip: true
                        contentWidth: slots.implicitWidth; contentHeight: height
                        flickableDirection: Flickable.HorizontalFlick; boundsBehavior: Flickable.StopAtBounds
                        interactive: contentWidth > width
                        Row {
                            id: slots; height: worlds.height; spacing: 3
                            Repeater {
                                model: leftPanel.worldIds
                                delegate: Stone {
                                    id: worldButton
                                    required property var modelData
                                    readonly property var workspace: leftPanel.spaces.find(w => w.id === modelData) || null
                                    readonly property bool occupied: workspace ? workspace.toplevels.values.length > 0 : false
                                    width: Math.max(23, Math.floor((worlds.width - 27) / 10)); height: 32
                                    label: String(modelData)
                                    selected: leftPanel.monitor && leftPanel.monitor.activeWorkspace ? leftPanel.monitor.activeWorkspace.id === modelData : false
                                    onClicked: leftPanel.switchWorld(modelData)
                                    Rectangle {
                                        anchors.horizontalCenter: parent.horizontalCenter
                                        anchors.bottom: parent.bottom; anchors.bottomMargin: 5
                                        width: 8; height: 2; color: "#e4cb73"
                                        visible: worldButton.occupied
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: rightPanel
                required property var modelData
                screen: modelData
                property int availableWidth: Math.floor((modelData.width - 480)/2) - 32
                visible: ui.options.hotbarEnabled && ui.options.hudEnabled && ui.options.showHudClock && availableWidth >= 130
                anchors { bottom: true; right: true }
                margins { bottom: ui.options.dockGap; right: 16 }
                implicitWidth: Math.min(184, Math.max(130, availableWidth)); implicitHeight: 58
                exclusionMode: ExclusionMode.Ignore
                WlrLayershell.layer: WlrLayer.Top
                WlrLayershell.namespace: "minecraft-native-bottom-right"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                mask: Region { width: 0; height: 0 }
                color: "transparent"
                Rectangle {
                    anchors.fill: parent; color: MinecraftTheme.panel; border.color: "#171717"; border.width: 2
                    Rectangle { x: 2; y: 2; width: parent.width-4; height: 2; color: MinecraftTheme.highlight }
                    Rectangle { x: 2; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.highlight }
                    Pixel { x: 7; y: 4; width: parent.width-14; height: 29; font.pixelSize: 24; fontSizeMode: Text.Fit; minimumPixelSize: 14; color: MinecraftTheme.text; style: Text.Normal; text: Qt.formatTime(timeSource.date, ui.options.clock24h ? "HH:mm" : "h:mm AP") }
                    Pixel { x: 7; y: 32; width: parent.width-14; height: 20; font.pixelSize: 12; color: MinecraftTheme.muted; style: Text.Normal; text: Qt.formatDate(timeSource.date, "ddd, d MMM") }
                }
            }
        }
    }
}
