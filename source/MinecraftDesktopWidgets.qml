// MINECRAFT GLOBAL THEME V1
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

Scope {
    id: widgets
    property var options
    property var stats: ({ram: -1, disk: -1, uptime: "--"})
    FontLoader { id: mcFont; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    SystemClock { id: clock; precision: SystemClock.Minutes }
    Process {
        id: readStats
        command: ["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/desktop_widget_stats.py"]
        stdout: SplitParser {
            onRead: line => {
                try { widgets.stats = JSON.parse(line); } catch (e) {}
            }
        }
    }
    Timer {
        interval: 10000; repeat: true; running: true; triggeredOnStart: true
        onTriggered: if (!readStats.running) readStats.running = true
    }
    component PixelText: Text {
        font.family: mcFont.status === FontLoader.Ready ? mcFont.name : "monospace"
        color: "#ffffff"; style: color === MinecraftTheme.text || color === MinecraftTheme.heading || color === MinecraftTheme.muted ? Text.Normal : Text.Outline; styleColor: "#252525"
        renderType: Text.QtRendering
    }
    component StatBar: Item {
        id: meter
        property string label: ""
        property int amount: -1
        property color fillColor: "#79b83e"
        height: 34
        PixelText { x: 0; y: 0; text: meter.label; font.pixelSize: 13; color: MinecraftTheme.text }
        PixelText { anchors.right: parent.right; y: 0; text: meter.amount < 0 ? "--" : meter.amount + "%"; font.pixelSize: 13; color: MinecraftTheme.text }
        Rectangle {
            x: 0; y: 20; width: parent.width; height: 11; color: "#252525"; border.color: "#111111"; border.width: 1
            Row {
                anchors.fill: parent; anchors.margins: 2; spacing: 2
                Repeater {
                    model: 20
                    delegate: Rectangle {
                        required property int index
                        width: (meter.width - 4 - 38) / 20; height: parent.height
                        color: index < Math.round(20 * meter.amount / 100) ? meter.fillColor : "#555555"
                    }
                }
            }
        }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: panel
                required property var modelData
                screen: modelData
                visible: widgets.options.widgetsEnabled && (widgets.options.desktopClock || widgets.options.desktopDate || widgets.options.desktopStats)
                anchors { top: true; left: true }
                margins { top: widgets.options.widgetInset; left: widgets.options.widgetInset }
                implicitWidth: Math.min(280, Math.max(200, Math.round(panel.modelData.width * 0.25)))
                implicitHeight: (widgets.options.desktopClock || widgets.options.desktopDate ? 90 : 0) + (widgets.options.desktopStats ? 152 : 0)
                exclusionMode: ExclusionMode.Ignore
                WlrLayershell.layer: WlrLayer.Bottom
                WlrLayershell.namespace: "minecraft-native-desktop-widgets"
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                mask: Region { width: 0; height: 0 }
                color: "transparent"
                Column {
                    anchors.fill: parent; spacing: 10
                    Item {
                        visible: widgets.options.desktopClock || widgets.options.desktopDate; width: parent.width; height: 90
                        PixelText {
                            visible: widgets.options.desktopClock; text: Qt.formatTime(clock.date, widgets.options.clock24h ? "HH:mm" : "h:mm AP")
                            font.pixelSize: widgets.options.clockSize; y: 0; x: 2; width: parent.width - 4; height: 65; fontSizeMode: Text.Fit; minimumPixelSize: 20
                        }
                        PixelText {
                            visible: widgets.options.desktopDate; text: Qt.formatDate(clock.date, "dddd, d MMMM")
                            font.pixelSize: 15; x: 3; y: 66
                            width: parent.width - 6; elide: Text.ElideRight
                        }
                    }
                    Rectangle {
                        visible: widgets.options.desktopStats; width: parent.width; height: 142
                        color: MinecraftTheme.panel; border.color: "#151515"; border.width: 2
                        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: MinecraftTheme.highlight }
                        Rectangle { x: 3; y: 3; width: 2; height: parent.height-6; color: MinecraftTheme.highlight }
                        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: "#111111" }
                        Rectangle { x: parent.width-5; y: 3; width: 2; height: parent.height-6; color: "#111111" }
                        Column {
                            anchors.fill: parent; anchors.margins: 12; spacing: 4
                            PixelText { text: "World status"; font.pixelSize: 16; color: MinecraftTheme.heading }
                            StatBar { width: parent.width; label: "Memory used"; amount: widgets.stats.ram; fillColor: "#83c34c" }
                            StatBar { width: parent.width; label: "Storage used"; amount: widgets.stats.disk; fillColor: "#d8b15a" }
                            PixelText { text: "Uptime: " + widgets.stats.uptime; font.pixelSize: 12; color: MinecraftTheme.muted }
                        }
                    }
                }
            }
        }
    }
}
