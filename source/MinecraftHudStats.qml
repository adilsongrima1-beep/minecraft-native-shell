import QtQuick
import QtQuick.Controls
import Quickshell
import Quickshell.Io

Item {
    id: hud
    property bool showHearts: true
    property bool showHunger: true
    property string pixelFamily
    property int battery: -1
    property int ramFree: -1
    Process {
        id: statReader
        command: ["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/hud-stats.py"]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try { let v = JSON.parse(text); hud.battery = v[0]; hud.ramFree = v[1]; } catch(e) {}
            }
        }
    }
    Timer { interval: 5000; running: true; repeat: true; onTriggered: if (!statReader.running) statReader.running = true }
    component Meter: Item {
        id: meter
        property int percent: -1
        property string kind
        property string label
        width: 199; height: 20
        Row {
        anchors.fill: parent; spacing: 1
        Repeater {
            model: 10
            delegate: Item {
                required property int index
                width: 19; height: 19
                Image { anchors.fill: parent; source: Qt.resolvedUrl("assets/hud-" + meter.kind + "-empty.svg"); smooth: false }
                Item {
                    width: parent.width * Math.max(0, Math.min(1, (meter.percent - index * 10) / 10)); height: parent.height; clip: true
                    Image { width: 19; height: 19; source: Qt.resolvedUrl("assets/hud-" + meter.kind + "-full.svg"); smooth: false }
                }
            }
        }
        }
        MouseArea { id: meterHover; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.NoButton }
        ToolTip.visible: meterHover.containsMouse
        ToolTip.delay: 350
        ToolTip.text: meter.label + ": " + (meter.percent < 0 ? "Unavailable" : meter.percent + "%")
    }
    Meter { visible: hud.showHearts; anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; kind: "heart"; label: "Battery"; percent: hud.battery }
    Meter { visible: hud.showHunger; anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; kind: "hunger"; label: "Available RAM"; percent: hud.ramFree }
}
