// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

Scope {
    id: cc
    property var options
    property var targetScreen
    property var notificationHistory: []
    signal clearHistory()
    property int escapeEpoch: 0
    onEscapeEpochChanged: cc.opened = false
    property bool opened: false
    property string page: "Connect"
    property var state: ({network:{},bluetooth:{},audio:{},brightness:{}})
    property string message: ""
    property string backend: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/control_backend.py"
    property var net: state.network || ({})
    property var bt: state.bluetooth || ({})
    property var audio: state.audio || ({})
    property var light: state.brightness || ({})
    property var outAudio: audio.output || ({})
    property var inAudio: audio.input || ({})
    FontLoader { id: pixel; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    property bool adjustingLevel: false
    property var queuedLevels: ({})
    function refresh() {
        if (!poll.running && !job.running && !adjustingLevel && Object.keys(queuedLevels).length === 0)
            poll.running = true
    }
    function requestLevel(op, value) {
        const next = Object.assign({}, queuedLevels)
        next[op] = String(value)
        queuedLevels = next
        flushLevels()
    }
    function flushLevels() {
        if (job.running) return
        const keys = Object.keys(queuedLevels)
        if (!keys.length) return
        const next = Object.assign({}, queuedLevels)
        const op = keys[0]
        const value = next[op]
        delete next[op]
        queuedLevels = next
        act([op, value])
    }
    Timer {
        interval: 100; repeat: true
        running: Object.keys(cc.queuedLevels).length > 0
        onTriggered: cc.flushLevels()
    }
    function act(args) {
        if (job.running) { message = "Another action is running"; return; }
        message = "Working..."; job.command = ["python3", backend].concat(args); job.running = true;
    }
    onOpenedChanged: { if (opened) refresh(); MinecraftSoundHub.play(opened ? "open" : "close"); }
    Process {
        id: poll
        command: ["python3", cc.backend, "snapshot"]
        stdout: StdioCollector { onStreamFinished: { try { cc.state = JSON.parse(text); } catch(e) { cc.message = "Could not read system state"; } } }
    }
    Process {
        id: job
        stdout: StdioCollector { onStreamFinished: { try { let r = JSON.parse(text); cc.message = r.message; } catch(e) { cc.message = "Action failed"; } } }
        onExited: (code, status) => settle.restart()
    }
    Timer { id: settle; interval: 450; onTriggered: cc.refresh() }
    Timer { interval: 3000; repeat: true; running: cc.opened; onTriggered: cc.refresh() }
    Timer { id: hideTimer; interval: cc.options.controlDelay; onTriggered: if (!pointer.hovered && !cc.adjustingLevel) cc.opened = false }
    component PixelText: Text {
        font.family: pixel.name; font.pixelSize: 13; color: MinecraftTheme.text; textFormat: Text.PlainText
    }
    component MCButton: Rectangle {
        id: button
        property string label: ""
        property bool selected: false
        signal clicked()
        implicitHeight: 34; implicitWidth: 75
        color: selected ? MinecraftTheme.selected : bh.hovered ? MinecraftTheme.hover : MinecraftTheme.button
        border.width: 2; border.color: "#171717"
        Rectangle { x: 2; y: 2; width: parent.width-4; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: parent.height-4; width: parent.width-4; height: 2; color: MinecraftTheme.buttonShadow }
        Rectangle { x: parent.width-4; y: 2; width: 2; height: parent.height-4; color: MinecraftTheme.buttonShadow }
        PixelText { anchors.fill: parent; anchors.margins: 5; text: button.label; color: "white"; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; font.pixelSize: 13; fontSizeMode: Text.Fit; minimumPixelSize: 9; elide: Text.ElideRight; style: Text.Outline; styleColor: "#414141" }
        HoverHandler { id: bh; blocking: false; cursorShape: Qt.PointingHandCursor }
        TapHandler { onTapped: { MinecraftSoundHub.play("click"); button.clicked() } }
    }
    component Heading: PixelText { font.pixelSize: 16; Layout.fillWidth: true; Layout.topMargin: 7 }
    component DeviceRow: MCButton { Layout.fillWidth: true; implicitHeight: 36 }
    component Level: ColumnLayout {
        id: level
        property string label: ""
        property int amount: 0
        property int floor: 0
        property int preview: -1
        readonly property int shown: preview >= 0 ? preview : Math.max(floor, Math.min(100, amount))
        signal committed(int newValue)
        Layout.fillWidth: true
        spacing: 3
        onAmountChanged: if (!drag.pressed && preview >= 0 && Math.abs(amount-preview) <= 1) { preview = -1; resetPreview.stop() }
        Timer { id: resetPreview; interval: 8000; onTriggered: { level.preview = -1; cc.refresh() } }
        RowLayout {
            Layout.fillWidth: true
            PixelText { text: level.label; Layout.fillWidth: true }
            PixelText { text: level.shown + "%" }
        }
        Item {
            id: track
            Layout.fillWidth: true; Layout.preferredHeight: 34
            readonly property real fraction: (level.shown-level.floor) / (100-level.floor)
            function updateAt(pos) {
                const ratio = Math.max(0, Math.min(1, (pos-7)/Math.max(1,width-14)))
                level.preview = Math.round(level.floor + ratio*(100-level.floor))
            }
            Rectangle {
                x: 7; width: Math.max(1,parent.width-14); height: 14
                anchors.verticalCenter: parent.verticalCenter
                color: "#252525"; border.width: 2; border.color: "#666666"
                Rectangle { x: 2; y: 2; width: Math.max(0,(parent.width-4)*track.fraction); height: parent.height-4; color: "#75a33b" }
            }
            Rectangle {
                x: track.fraction * Math.max(0,track.width-width)
                anchors.verticalCenter: parent.verticalCenter
                width: 14; height: 26; color: "#a4a4a4"; border.color: "#242424"; border.width: 2
                Rectangle { x: 2; y: 2; width: parent.width-4; height: 2; color: "white" }
            }
            MouseArea {
                id: drag; anchors.fill: parent
                preventStealing: true; acceptedButtons: Qt.LeftButton
                cursorShape: Qt.PointingHandCursor
                onPressed: mouse => {
                    resetPreview.stop(); hideTimer.stop(); cc.adjustingLevel = true
                    track.updateAt(mouse.x)
                }
                onPositionChanged: mouse => { if (pressed) track.updateAt(mouse.x) }
                onReleased: mouse => {
                    track.updateAt(mouse.x)
                    cc.adjustingLevel = false
                    level.committed(level.preview)
                    resetPreview.restart()
                    if (!pointer.hovered) hideTimer.restart()
                }
                onCanceled: {
                    level.preview = -1; cc.adjustingLevel = false
                    if (!pointer.hovered) hideTimer.restart()
                }
            }
        }
    }
    PanelWindow {
        visible: cc.options.controlEnabled
        id: win
        screen: cc.targetScreen
        anchors { left: true; top: true; bottom: true }
        implicitWidth: 340
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "minecraft-native-control-center"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        mask: Region { item: panel }
        Item {
            id: panel
            anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter
            width: cc.opened ? 340 : 12
            height: cc.opened ? Math.min(650, parent.height - 24) : 64
            Behavior on width { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
            Behavior on height { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
            clip: true
            HoverHandler { id: pointer; onHoveredChanged: { if (hovered) { hideTimer.stop(); cc.opened = true; } else hideTimer.restart(); } }
            Rectangle {
                anchors.left: parent.left; anchors.verticalCenter: parent.verticalCenter; width: 9; height: 58
                visible: !cc.opened; color: "#99222222"; border.color: "#aa9b9b9b"; border.width: 1
                Rectangle { anchors.centerIn: parent; width: 2; height: 20; color: "#bbdddddd" }
            }
            Rectangle {
                visible: cc.opened; width: 336; height: panel.height
                color: MinecraftTheme.panel; border.width: 3; border.color: "#202020"
                Rectangle { x: 4; y: 4; width: parent.width-8; height: 3; color: MinecraftTheme.highlight }
                Rectangle { x: 4; y: 4; width: 3; height: parent.height-8; color: MinecraftTheme.highlight }
                Rectangle { x: parent.width-7; y: 4; width: 3; height: parent.height-8; color: MinecraftTheme.shadow }
                Rectangle { x: 4; y: parent.height-7; width: parent.width-8; height: 3; color: MinecraftTheme.shadow }
                ColumnLayout {
                    anchors.fill: parent; anchors.margins: 12; spacing: 7
                    PixelText { text: "Options"; font.pixelSize: 23; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter }
                    GridLayout {
                        columns: 2; Layout.fillWidth: true; rowSpacing: 4; columnSpacing: 4
                        Repeater { model: ["Connect", "Sound", "Display", "Messages"]; MCButton { required property string modelData; label: modelData; selected: cc.page === modelData; Layout.fillWidth: true; onClicked: cc.page = modelData } }
                    }
                    ScrollView {
                        id: scroll; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                        contentWidth: availableWidth; ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                        ColumnLayout {
                            width: scroll.availableWidth; spacing: 5
                            ColumnLayout {
                                visible: cc.page === "Connect"; Layout.fillWidth: true; spacing: 5
                                Heading { text: "Ethernet" }
                                PixelText { visible: !(cc.net.ethernet || []).length; text: "No wired adapter detected"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                                Repeater {
                                    model: cc.net.ethernet || []
                                    delegate: ColumnLayout {
                                        required property var modelData
                                        Layout.fillWidth: true; spacing: 3
                                        PixelText { Layout.fillWidth: true; text: modelData.name + " - " + (modelData.active ? "Connected" : modelData.carrier === "0" ? "Cable unplugged" : modelData.state); wrapMode: Text.WrapAnywhere }
                                        PixelText { Layout.fillWidth: true; visible: modelData.speed > 0 && modelData.carrier !== "0"; text: "Link: " + modelData.speed + " Mbps"; font.pixelSize: 12 }
                                        PixelText { Layout.fillWidth: true; visible: modelData.ip.length > 0; text: "IP: " + modelData.ip; font.pixelSize: 12; wrapMode: Text.WrapAnywhere }
                                        MCButton { Layout.fillWidth: true; enabled: modelData.managed && (modelData.active || modelData.carrier !== "0"); label: !modelData.managed ? "Externally managed" : modelData.active ? "Disconnect Ethernet" : "Connect Ethernet"; selected: modelData.active; onClicked: cc.act([modelData.active ? "ethernet-disconnect" : "ethernet-connect",modelData.id]) }
                                    }
                                }
                                Heading { text: "Wi-Fi" }
                                RowLayout {
                                    Layout.fillWidth: true
                                    MCButton { Layout.fillWidth: true; label: !cc.net.available ? "Unavailable" : cc.net.wifi ? "Wi-Fi: ON" : "Wi-Fi: OFF"; selected: !!cc.net.wifi; onClicked: if(cc.net.available) cc.act(["wifi-toggle",cc.net.wifi?"off":"on"]) }
                                    MCButton { label: "Scan"; onClicked: cc.act(["wifi-scan"]) }
                                }
                                Repeater { model: cc.net.saved || []; DeviceRow { required property var modelData; label: (modelData.active ? "Connected: " : "Saved: ") + modelData.name; selected: modelData.active; onClicked: cc.act([modelData.active?"wifi-disconnect":"wifi-connect",modelData.id]) } }
                                Repeater { model: (cc.net.networks || []).filter(n => !(cc.net.saved || []).some(s=>s.name===n.name)); DeviceRow { required property var modelData; label: (modelData.active?"Connected: ":"") + modelData.name + "  " + modelData.signal + "%"; selected: modelData.active; onClicked: if (!modelData.active) cc.act(["wifi-new",modelData.name]) } }
                                Heading { text: "Bluetooth" }
                                MCButton { Layout.fillWidth: true; label: !cc.bt.available?"Unavailable":cc.bt.enabled?"Bluetooth: ON":"Bluetooth: OFF"; selected: !!cc.bt.enabled; onClicked: if(cc.bt.available) cc.act(["bt-power",cc.bt.enabled?"off":"on"]) }
                                Repeater { model: cc.bt.devices || []; DeviceRow { required property var modelData; label: (modelData.active?"Connected: ":"") + modelData.name; selected: modelData.active; onClicked: cc.act([modelData.active?"bt-disconnect":"bt-connect",modelData.id]) } }
                                MCButton { Layout.fillWidth: true; label: "Pair / manage devices..."; onClicked: cc.act(["bluetooth-manager"]) }
                                Heading { text: "VPN" }
                                PixelText { visible: !(cc.net.vpn || []).length; text: "No NetworkManager VPN profiles"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                                Repeater { model: cc.net.vpn || []; DeviceRow { required property var modelData; label: (modelData.active?"ON: ":"OFF: ") + modelData.name; selected: modelData.active; onClicked: cc.act([modelData.active?"vpn-down":"vpn-up",modelData.id]) } }
                                MCButton { Layout.fillWidth: true; label: "Edit network / VPN profiles..."; onClicked: cc.act(["network-manager"]) }
                            }
                            ColumnLayout {
                                visible: cc.page === "Sound"; Layout.fillWidth: true; spacing: 6
                                Heading { text: "Sound & Music" }
                                PixelText { visible: !cc.audio.available; text: "PipeWire / PulseAudio unavailable"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                                Level { visible: !!cc.outAudio.valid; label: "Master volume"; amount: Math.min(100,cc.outAudio.volume || 0); onCommitted: newValue => cc.requestLevel("output-volume",newValue) }
                                MCButton { Layout.fillWidth: true; label: cc.outAudio.mute?"Unmute sound":"Mute sound"; onClicked: cc.act(["output-mute"]) }
                                Heading { text: "Output device" }
                                Repeater { model: cc.outAudio.devices || []; DeviceRow { required property var modelData; label: modelData.name; selected: modelData.active; onClicked: cc.act(["output-device",modelData.id]) } }
                                Heading { text: "Microphone" }
                                Level { visible: !!cc.inAudio.valid; label: "Microphone volume"; amount: Math.min(100,cc.inAudio.volume || 0); onCommitted: newValue => cc.requestLevel("input-volume",newValue) }
                                MCButton { Layout.fillWidth: true; label: cc.inAudio.mute?"Unmute microphone":"Mute microphone"; onClicked: cc.act(["input-mute"]) }
                                Heading { text: "Input device" }
                                Repeater { model: cc.inAudio.devices || []; DeviceRow { required property var modelData; label: modelData.name; selected: modelData.active; onClicked: cc.act(["input-device",modelData.id]) } }
                                MCButton { Layout.fillWidth: true; label: "Advanced audio settings..."; onClicked: cc.act(["audio-manager"]) }
                            }
                            ColumnLayout {
                                visible: cc.page === "Display"; Layout.fillWidth: true
                                Heading { text: "Video Settings" }
                                Level { visible: !!cc.light.available; label: "Laptop brightness"; floor: 5; amount: cc.light.level || 5; onCommitted: newValue => cc.requestLevel("brightness",newValue) }
                                PixelText { visible: !cc.light.available; text: "No accessible backlight found"; Layout.fillWidth: true; wrapMode: Text.Wrap }
                                PixelText { text: "External monitors may need their own brightness controls."; Layout.fillWidth: true; wrapMode: Text.Wrap; font.pixelSize: 12 }
                            }
                            ColumnLayout {
                                visible: cc.page === "Messages"; Layout.fillWidth: true; spacing: 6
                                Heading { text: "Advancements" }
                                MCButton { Layout.fillWidth: true; label: "Clear history"; onClicked: cc.clearHistory() }
                                PixelText { visible: cc.notificationHistory.length === 0; text: "No notifications yet"; Layout.fillWidth: true }
                                Repeater {
                                    model: cc.notificationHistory
                                    Rectangle {
                                        required property var modelData; Layout.fillWidth: true; implicitHeight: msg.implicitHeight+16; color: MinecraftTheme.card; border.color: "#80745d"; border.width: 2
                                        ColumnLayout {
                                            id: msg; anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 8; spacing: 4
                                            PixelText { Layout.fillWidth: true; color: MinecraftTheme.heading; text: modelData.app + "  " + modelData.time; elide: Text.ElideRight }
                                            PixelText { Layout.fillWidth: true; color: MinecraftTheme.text; text: modelData.title; wrapMode: Text.WrapAnywhere }
                                            PixelText { Layout.fillWidth: true; color: MinecraftTheme.muted; text: modelData.body; wrapMode: Text.WrapAnywhere; font.pixelSize: 12; visible: text.length>0 }
                                        }
                                    }
                                }
                            }
                            Item { Layout.fillWidth: true; implicitHeight: 2 }
                        }
                    }
                    PixelText { Layout.fillWidth: true; text: cc.message || "Move away to close"; wrapMode: Text.WrapAnywhere; maximumLineCount: 3; elide: Text.ElideRight; font.pixelSize: 11 }
                    MCButton { Layout.fillWidth: true; label: "Done"; onClicked: { hideTimer.stop(); cc.opened = false; } }
                }
            }
        }
    }
}
