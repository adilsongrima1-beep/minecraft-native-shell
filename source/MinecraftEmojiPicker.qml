// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland

Scope {
    id: picker
    property bool opened: false
    onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")
    property string previousAddress: ""
    property bool searchFocus: false
    property bool capturePending: false
    property var insertionQueue: []
    property string insertionStatus: ""
    property var targetScreen: null
    property int tab: 0
    property var emojis: []
    property var gifs: []
    property string status: ""
    property string category: "All"
    property string emojiQuery: ""
    property string gifQuery: ""
    readonly property string backend: Qt.resolvedUrl("emoji_picker_backend.py").toString().replace("file://", "")
    readonly property var filtered: emojis.filter(e => (category === "All" || e.category === category) && (e.name.toLowerCase().includes(emojiQuery.toLowerCase()) || e.char.includes(emojiQuery)))
    signal opening()
    function toggle() {
        if (opened) { close(); return; }
        if (capturePending) return;
        let m = Hyprland.focusedMonitor;
        let screens = Array.from(Quickshell.screens);
        targetScreen = screens.find(s => m && s.name === m.name) || screens[0] || null;
        if (!targetScreen) return;
        previousAddress = "";
        capturePending = true;
        capture.running = true;
    }
    function showCaptured(address) {
        if (!capturePending) return;
        capturePending = false;
        previousAddress = address || "";
        opening(); tab = 0; category = "All"; emojiQuery = ""; gifQuery = ""; status = "";
        insertionStatus = ""; searchFocus = false; opened = true;
        if (!emojis.length && !emojiLoad.running) emojiLoad.running = true;
    }
    function close() {
        capturePending = false;
        searchFocus = false; opened = false; gifs = []; status = "";
        insertionQueue = [];
        if (gifLoad.running) gifLoad.running = false;
    }
    function focusSearch() {
        searchFocus = true;
        Qt.callLater(() => query.forceActiveFocus());
    }
    function copy(value) {
        MinecraftSoundHub.play("emoji");
        // Release the layer-shell keyboard grab but keep the picker visible.
        searchFocus = false;
        query.focus = false;
        insertionQueue = insertionQueue.concat([{value: value, address: previousAddress}]);
        drainQueue();
    }
    function drainQueue() {
        if (pasteProcess.running || !insertionQueue.length) return;
        let item = insertionQueue[0];
        insertionQueue = insertionQueue.slice(1);
        pasteProcess.command = ["python3", decodeURIComponent(backend), "paste", item.value, item.address];
        pasteProcess.running = true;
    }
    Process {
        id: capture
        command: ["python3", decodeURIComponent(picker.backend), "capture"]
        stdout: StdioCollector {
            onStreamFinished: {
                let address = "";
                try { address = JSON.parse(text).address || ""; } catch(e) {}
                picker.showCaptured(address);
            }
        }
    }
    Process {
        id: pasteProcess
        stdout: StdioCollector {
            onStreamFinished: {
                try { picker.insertionStatus = JSON.parse(text).message || ""; }
                catch(e) { picker.insertionStatus = "Insertion unavailable. Try pasting manually."; }
            }
        }
        onRunningChanged: if (!running) Qt.callLater(() => picker.drainQueue())
    }
    function searchGifs() {
        if (gifLoad.running) return;
        gifs = []; status = "Searching GIPHY...";
        gifLoad.command = ["python3", decodeURIComponent(backend), "gifs", gifQuery];
        gifLoad.running = true;
    }
    IpcHandler { target: "minecraft-emoji"; function toggle(): void { picker.toggle(); } }
    Process {
        id: emojiLoad
        command: ["python3", decodeURIComponent(picker.backend), "emojis"]
        stdout: StdioCollector { onStreamFinished: { try { picker.emojis = JSON.parse(text); } catch(e) { picker.status = "Could not load emojis."; } } }
    }
    Process {
        id: gifLoad
        stdout: StdioCollector {
            onStreamFinished: {
                if (!picker.opened || picker.tab !== 1) return;
                try { let r = JSON.parse(text); picker.gifs = r.items || []; picker.status = r.error || (picker.gifs.length ? "Click a GIF to insert its link." : "No results."); }
                catch(e) { picker.status = "Could not load GIFs."; }
            }
        }
    }
    FontLoader { id: mcFont; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    component Pixel: Text {
        font.family: mcFont.status === FontLoader.Ready ? mcFont.name : "monospace"
        font.pixelSize: 13; color: MinecraftTheme.text; textFormat: Text.PlainText
    }
    component Block: Rectangle {
        id: b
        property string label: ""
        property bool chosen: false
        signal clicked()
        implicitHeight: 34; implicitWidth: 85
        color: chosen ? MinecraftTheme.selected : mouse.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button
        border.width: 2; border.color: chosen ? "#9ac65c" : "#161616"
        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 6; text: b.label; color: MinecraftTheme.buttonText; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; fontSizeMode: Text.Fit; minimumPixelSize: 9 }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); b.clicked() } }
    }
    PanelWindow {
        id: panel
        screen: picker.targetScreen
        visible: picker.opened
        implicitWidth: Math.min(540, screen ? screen.width - 24 : 540)
        implicitHeight: Math.min(530, screen ? screen.height - 24 : 530)
        anchors { bottom: true; right: true }
        margins { bottom: 82; right: 14 }
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "minecraft-emoji-picker"
        WlrLayershell.keyboardFocus: picker.opened && picker.searchFocus ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
        color: "transparent"
        Rectangle {
            anchors.fill: parent; color: MinecraftTheme.panel; border.width: 3; border.color: MinecraftTheme.edge
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 12; spacing: 7
                RowLayout {
                    Layout.fillWidth: true
                    Pixel { text: "Emoji & GIF Inventory"; font.pixelSize: 19; color: MinecraftTheme.heading; Layout.fillWidth: true }
                    Block { label: "X"; Layout.preferredWidth: 34; onClicked: picker.close() }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Block { label: "Emoji"; chosen: picker.tab === 0; Layout.fillWidth: true; onClicked: { picker.tab = 0; picker.gifs = []; picker.status = ""; if (gifLoad.running) gifLoad.running = false; } }
                    Block { label: "GIFs"; chosen: picker.tab === 1; Layout.fillWidth: true; onClicked: { picker.tab = 1; picker.status = "Loading trending GIFs..."; picker.searchGifs(); } }
                }
                RowLayout {
                    Layout.fillWidth: true
                    TextField {
                        id: query
                        Layout.fillWidth: true
                        placeholderText: picker.tab === 0 ? "Search emojis..." : "Search GIFs..."
                        text: picker.tab === 0 ? picker.emojiQuery : picker.gifQuery
                        color: MinecraftTheme.text; placeholderTextColor: MinecraftTheme.muted; font.pixelSize: 14
                        background: Rectangle { color: MinecraftTheme.field; border.color: "#777777"; border.width: 2 }
                        TapHandler { onTapped: picker.focusSearch() }
                        onTextEdited: { if (picker.tab === 0) picker.emojiQuery = text; else picker.gifQuery = text; }
                        onAccepted: { if (picker.tab === 1) picker.searchGifs(); else if (picker.filtered.length) picker.copy(picker.filtered[0].char); }
                        Keys.onEscapePressed: picker.close()
                    }
                    Block { visible: picker.tab === 1; label: gifLoad.running ? "Wait..." : "Search"; onClicked: picker.searchGifs() }
                }
                Flow {
                    Layout.fillWidth: true; visible: picker.tab === 0; spacing: 4
                    Repeater {
                        model: ["All", "Faces", "People", "Nature", "Food", "Activities", "Objects", "Symbols", "Flags"]
                        delegate: Block { required property string modelData; label: modelData; chosen: picker.category === modelData; width: Math.max(44, modelData.length * 7 + 12); height: 29; onClicked: picker.category = modelData }
                    }
                }
                GridView {
                    id: emojiGrid
                    visible: picker.tab === 0; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                    cellWidth: 47; cellHeight: 48; model: picker.opened && picker.tab === 0 ? picker.filtered : []
                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                    delegate: Rectangle {
                        required property var modelData
                        width: 44; height: 45; color: em.containsMouse ? "#66794a" : MinecraftTheme.card; border.color: "#1b1b1b"; border.width: 1
                        Text { anchors.centerIn: parent; text: modelData.char; font.pixelSize: 27 }
                        MouseArea { id: em; anchors.fill: parent; hoverEnabled: true; onClicked: picker.copy(modelData.char) }
                        ToolTip.visible: em.containsMouse; ToolTip.text: modelData.name; ToolTip.delay: 500
                    }
                }
                GridView {
                    visible: picker.tab === 1; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                    cellWidth: Math.floor(width / 3); cellHeight: 110; model: picker.opened && picker.tab === 1 ? picker.gifs : []
                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                    delegate: Rectangle {
                        required property var modelData
                        width: GridView.view.cellWidth - 4; height: 106; color: MinecraftTheme.card; border.color: "#666666"
                        Image { anchors.fill: parent; anchors.margins: 3; source: modelData.preview; fillMode: Image.PreserveAspectFit; asynchronous: true; cache: false; visible: !gm.containsMouse || anim.status !== AnimatedImage.Ready }
                        AnimatedImage { id: anim; anchors.fill: parent; anchors.margins: 3; source: gm.containsMouse ? modelData.animation : ""; fillMode: Image.PreserveAspectFit; playing: gm.containsMouse; cache: false; visible: gm.containsMouse && status === AnimatedImage.Ready }
                        MouseArea { id: gm; anchors.fill: parent; hoverEnabled: true; onClicked: picker.copy(modelData.link) }
                        ToolTip.visible: gm.containsMouse; ToolTip.text: modelData.title + (modelData.creator ? " by " + modelData.creator : ""); ToolTip.delay: 500
                    }
                }
                Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 11; text: picker.tab === 0 ? (picker.insertionStatus || "Click emojis to insert them. Win + . closes the picker.") : (picker.insertionStatus ? picker.status + "  |  " + picker.insertionStatus : picker.status); color: MinecraftTheme.muted }
                RowLayout {
                    visible: picker.tab === 1; Layout.fillWidth: true
                    Image { source: "file://" + Quickshell.env("HOME") + "/.config/minecraft-native/giphy-logo.png"; Layout.preferredWidth: 120; Layout.preferredHeight: 24; fillMode: Image.PreserveAspectFit; visible: status === Image.Ready }
                    Pixel { text: "Powered by GIPHY"; color: MinecraftTheme.muted; Layout.fillWidth: true }
                }
            }
        }
        Shortcut { sequence: "Escape"; onActivated: picker.close() }
    }
}
