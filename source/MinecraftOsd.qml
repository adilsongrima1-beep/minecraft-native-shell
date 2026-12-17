// MINECRAFT GLOBAL THEME V1
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Services.Pipewire

Scope {
    id: osd
    property var options
    property var targetScreen
    readonly property var sink: Pipewire.defaultAudioSink
    readonly property int volumeValue: sink && sink.audio ? Math.round(sink.audio.volume * 100) : -1
    readonly property bool volumeMuted: sink && sink.audio ? sink.audio.muted : false
    property bool audioReady: false
    property int brightnessValue: -1
    property string kind: "Volume"
    property int amount: 0
    property bool muted: false
    property bool shown: false

    PwObjectTracker { objects: osd.sink ? [osd.sink] : [] }
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    function popup(label, level, isMuted) {
        if (!options.osdEnabled || (label === "Volume" && !options.volumeOsd) || (label === "Brightness" && !options.brightnessOsd) || level < 0 || !isFinite(level)) return;
        kind = label; amount = level; muted = isMuted;
        shown = true; hideTimer.restart();
    }
    function audioChanged() {
        if (audioReady && volumeValue >= 0) audioTimer.restart();
    }
    onVolumeValueChanged: audioChanged()
    onVolumeMutedChanged: audioChanged()
    Timer { interval: 1800; running: true; onTriggered: osd.audioReady = true }
    Timer { id: audioTimer; interval: 60; onTriggered: { MinecraftSoundHub.play("volume"); osd.popup("Volume", osd.volumeValue, osd.volumeMuted); } }
    Timer { id: hideTimer; interval: osd.options.osdSeconds * 1000; onTriggered: osd.shown = false }
    Process {
        id: backlightWatcher
        running: true
        command: ["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/osd_backlight.py"]
        stdout: SplitParser {
            onRead: line => {
                let value = Number(line.trim());
                if (!line.trim() || !Number.isFinite(value) || value < 0 || value > 100) return;
                let previous = osd.brightnessValue;
                osd.brightnessValue = value;
                if (previous >= 0 && previous !== value) { MinecraftSoundHub.play("brightness"); osd.popup("Brightness", value, false); }
            }
        }
        onExited: (code, status) => { if (code !== 0) retry.restart(); }
    }
    Timer { id: retry; interval: 5000; onTriggered: backlightWatcher.running = true }
    IpcHandler {
        target: "minecraft-osd"
        function previewVolume(): void { osd.popup("Volume", Math.max(0, osd.volumeValue), osd.volumeMuted); }
        function previewBrightness(): void { osd.popup("Brightness", Math.max(0, osd.brightnessValue), false); }
    }
    PanelWindow {
        screen: osd.targetScreen
        anchors { right: true }
        margins.right: 18
        implicitWidth: 250
        implicitHeight: 84
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "minecraft-native-osd"
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        mask: Region { width: 0; height: 0 }
        color: "transparent"
        // Keep the layer mapped, but entirely transparent when idle.
        Item {
            anchors.fill: parent
            opacity: osd.options.osdEnabled && osd.shown ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutQuad } }
            Rectangle {
                anchors.fill: parent; color: "#151515"
                Rectangle { anchors.fill: parent; anchors.margins: 3; color: MinecraftTheme.panel }
                Rectangle { x: 4; y: 4; width: parent.width-8; height: 3; color: MinecraftTheme.highlight }
                Rectangle { x: 4; y: 4; width: 3; height: parent.height-8; color: MinecraftTheme.highlight }
                Rectangle { x: parent.width-7; y: 4; width: 3; height: parent.height-8; color: MinecraftTheme.shadow }
                Rectangle { x: 4; y: parent.height-7; width: parent.width-8; height: 3; color: MinecraftTheme.shadow }
                Text {
                    x: 15; y: 12; text: osd.kind
                    color: MinecraftTheme.text; font.family: fontLoader.name; font.pixelSize: 17
                }
                Text {
                    anchors.right: parent.right; anchors.rightMargin: 15; y: 12
                    text: osd.muted ? "Muted" : osd.amount + "%"
                    color: MinecraftTheme.text; font.family: fontLoader.name; font.pixelSize: 17
                }
                // A segmented experience-style progress bar.
                Rectangle {
                    x: 15; y: 42; width: parent.width-30; height: 24
                    color: MinecraftTheme.field; border.width: 2; border.color: "#151515"
                    Row {
                        anchors.fill: parent; anchors.margins: 4; spacing: 2
                        Repeater {
                            model: 20
                            delegate: Rectangle {
                                required property int index
                                width: (parent.width - 38) / 20; height: parent.height
                                color: index < Math.round(20 * Math.min(1, osd.amount / 100)) && !osd.muted ? "#78b93e" : MinecraftTheme.card
                                Rectangle { width: parent.width; height: 2; color: Qt.lighter(parent.color, 1.4) }
                            }
                        }
                    }
                }
            }
        }
    }
}
