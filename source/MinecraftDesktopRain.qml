import QtQuick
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
