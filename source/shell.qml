// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Qt.labs.settings 1.0
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland

ShellRoot {
    // AUTO RESTORE WALLPAPER
    Timer {
        interval: 1500
        running: true
        repeat: false
        onTriggered: Quickshell.execDetached(["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/essentials_backend.py", "wallpaper-restore"])
    }

    Binding { target: MinecraftTheme; property: "options"; value: mcOptions }
    property int escapeEpoch: 0
    function dismissAllShellUi() {
        inventoryOpen = false
        settingsOpen = false
        essentials.opened = false
        emojiPicker.close()
        powerMenu.close()
        escapeEpoch += 1
    }
    IpcHandler {
        target: "minecraft-escape"
        function dismiss(): void { root.dismissAllShellUi() }
    }
    MinecraftEmojiPicker { id: emojiPicker; onOpening: { root.inventoryOpen = false; root.settingsOpen = false } }
    MinecraftDesktopRain { options: mcOptions }
    MinecraftCursor { options: mcOptions }
    MinecraftSystemTray { escapeEpoch: root.escapeEpoch; options: mcOptions }
    MinecraftDesktopWidgets { options: mcOptions;}
    MinecraftNotifications { options: mcOptions; id: mcNotifications; targetScreen: root.focusedScreen }
    MinecraftOsd { options: mcOptions; targetScreen: root.focusedScreen }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            MinecraftControlCenter { escapeEpoch: root.escapeEpoch; options: mcOptions;
                required property var modelData
                targetScreen: modelData
                notificationHistory: mcNotifications.history; onClearHistory: mcNotifications.clearHistory()
            }
        }
    }

    id: root
    Binding { target: MinecraftSoundHub; property: "options"; value: mcOptions }
    onInventoryOpenChanged: MinecraftSoundHub.play(inventoryOpen ? "open" : "close")
    onSettingsOpenChanged: MinecraftSoundHub.play(settingsOpen ? "open" : "close")
    MinecraftEssentials {
        id: essentials
        targetScreen: root.focusedScreen
    }
    IpcHandler {
        target: "essentials"
        function open(page: string): void { root.inventoryOpen = false; root.settingsOpen = false; essentials.showPage(page, root.focusedScreen); }
        function clipboard(): void { root.inventoryOpen = false; root.settingsOpen = false; essentials.showPage("Clipboard", root.focusedScreen); }
        function notes(): void { root.inventoryOpen = false; root.settingsOpen = false; essentials.showPage("Notes", root.focusedScreen); }
    }
    // MINECRAFT_POWER_MENU_V1
    MinecraftPowerMenu { id: powerMenu }
    function openPower(screen) { root.dismissAllShellUi(); powerMenu.show(screen || root.focusedScreen) }
    IpcHandler { target: "minecraft-power"; function open(): void { root.openPower(root.focusedScreen) } }
    MinecraftTopTools { escapeEpoch: root.escapeEpoch;
        options: mcOptions
        onSettingsRequested: screen => { root.openSettings(); root.settingsScreen = screen }
        onInventoryRequested: screen => root.toggleInventory(screen)
        onPowerRequested: screen => root.openPower(screen)
        onUtilitiesRequested: screen => { root.inventoryOpen = false; root.settingsOpen = false; essentials.showPage("Notes", screen) }
    }
    MinecraftBottomUi {
        options: mcOptions
        onPowerRequested: screen => root.openPower(screen)
        onInventoryRequested: screen => root.toggleInventory(screen)
        onSettingsRequested: screen => { root.openSettings(); root.settingsScreen = screen }
    }
    // MINECRAFT SETTINGS V1
    property bool settingsOpen: false
    property var settingsScreen: focusedScreen
    Settings {
        id: mcOptions
        property bool darkTheme: false
        fileName: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/options.ini"
        property bool soundMuted: false
        property int soundVolume: 35
        property bool soundNotification: true
        property bool soundCharge: true
        property bool soundUnplug: true
        property bool soundLowBattery: true
        property bool soundClick: true
        property bool soundOpen: true
        property bool soundClose: true
        property bool soundLaunch: true
        property bool soundEquip: true
        property bool soundWorld: true
        property bool soundEmoji: true
        property bool soundVolumeFeedback: true
        property bool soundBrightness: true
        property bool soundSuccess: true
        property bool soundCapture: true
        property bool hotbarEnabled: true
        property bool hudEnabled: true
        property bool hideHudWithWindows: true
        property bool showPlayer: true
        property bool showHudClock: true
        property bool showHearts: true
        property bool showHunger: true
        property int dockGap: 7
        property bool desktopRain: true
        property bool cursorThemeEnabled: true
        property int cursorThemeSize: 24
        property bool systemTrayEnabled: true
        property bool widgetsEnabled: true
        property bool desktopClock: true
        property bool desktopDate: true
        property bool desktopStats: true
        property bool clock24h: true
        property int clockSize: 55
        property int widgetInset: 40
        property bool notificationsEnabled: true
        property int toastSeconds: 7
        property int toastGap: 0
        property int toastWidth: 350
        property bool controlEnabled: true
        property int controlDelay: 350
        property bool osdEnabled: true
        property bool volumeOsd: true
        property bool brightnessOsd: true
        property int osdSeconds: 2
        property int inventoryWidth: 690
        property int inventoryHeight: 500
        property string inventoryColor: "#c6c6c6"
        property bool showSettingsButton: true
    }
    function openSettings() {
        settingsScreen = focusedScreen;
        inventoryOpen = false;
        settingsOpen = true;
    }
    function resetOptions() { mcOptions.darkTheme = false; mcOptions.soundMuted = false; mcOptions.soundVolume = 35; mcOptions.soundNotification = true; mcOptions.soundCharge = true; mcOptions.soundUnplug = true; mcOptions.soundLowBattery = true; mcOptions.soundClick = true; mcOptions.soundOpen = true; mcOptions.soundClose = true; mcOptions.soundLaunch = true; mcOptions.soundEquip = true; mcOptions.soundWorld = true; mcOptions.soundEmoji = true; mcOptions.soundVolumeFeedback = true; mcOptions.soundBrightness = true; mcOptions.soundSuccess = true; mcOptions.soundCapture = true; mcOptions.desktopRain = true; mcOptions.cursorThemeEnabled = true; mcOptions.cursorThemeSize = 24; mcOptions.systemTrayEnabled = true; mcOptions.hotbarEnabled = true; mcOptions.hudEnabled = true; mcOptions.hideHudWithWindows = true; mcOptions.showPlayer = true; mcOptions.showHudClock = true; mcOptions.showHearts = true; mcOptions.showHunger = true; mcOptions.dockGap = 7; mcOptions.widgetsEnabled = true; mcOptions.desktopClock = true; mcOptions.desktopDate = true; mcOptions.desktopStats = true; mcOptions.clock24h = true; mcOptions.clockSize = 55; mcOptions.widgetInset = 40; mcOptions.notificationsEnabled = true; mcOptions.toastSeconds = 7; mcOptions.toastGap = 0; mcOptions.toastWidth = 350; mcOptions.controlEnabled = true; mcOptions.controlDelay = 350; mcOptions.osdEnabled = true; mcOptions.volumeOsd = true; mcOptions.brightnessOsd = true; mcOptions.osdSeconds = 2; mcOptions.inventoryWidth = 690; mcOptions.inventoryHeight = 500; mcOptions.inventoryColor = "#c6c6c6"; mcOptions.showSettingsButton = true }
    MinecraftSettingsPanel {
        targetScreen: root.settingsScreen || root.focusedScreen
        opened: root.settingsOpen
        options: mcOptions
        onCloseRequested: root.settingsOpen = false
        onResetRequested: root.resetOptions()
        onClearHistoryRequested: mcNotifications.clearHistory()
    }
    // MINECRAFT MULTI-MONITOR
    property var focusedScreen: {
        const screens = Array.from(Quickshell.screens);
        const monitor = Hyprland.focusedMonitor;
        return screens.find(s => monitor && s.name === monitor.name) || screens[0] || null;
    }
    property var chosenInventoryScreen: null
    property var inventoryScreen: {
        const screens = Array.from(Quickshell.screens);
        return screens.includes(chosenInventoryScreen) ? chosenInventoryScreen : focusedScreen;
    }
    property bool inventoryOpen: false
    property int selectedSlot: 0
    property int editSlot: -1
    property string query: ""
    property string category: "All"
    property var apps: Array.from(DesktopEntries.applications.values).filter(a => !a.noDisplay).sort((a,b) => a.name.localeCompare(b.name))
    property var results: apps.filter(a => {
        let cat = root.category;
        let cats = a.categories || [];
        let valid = cat === "All" || (cat === "Other" ? !["Game", "Network", "AudioVideo", "Development", "Utility", "System", "Office", "Graphics"].some(c => cats.indexOf(c) >= 0) : cats.indexOf(cat) >= 0);
        return valid && (a.name + " " + (a.genericName || "") + " " + a.id + " " + (a.keywords || []).join(" ")).toLowerCase().includes(root.query.toLowerCase());
    })
    Settings {
        id: prefs
        fileName: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/pins.ini"
        property string pinsJson: "[]"
    }
    property var pins: {
        try { let p = JSON.parse(prefs.pinsJson); if (Array.isArray(p) && p.length === 9) return p; } catch (e) {}
        return ["Firefox|Chromium|Brave|Google Chrome", "Dolphin|Thunar|Nautilus|Files", "foot|Konsole|Kitty|Terminal", "Steam", "Discord|Phoenix", "Spotify", "Bottles", "Visual Studio Code|VSCodium|Kate", "Settings|System Settings"]
    }
    function slotApp(i) {
        let p = pins[i];
        if (!p) return null;
        let exact = apps.find(a => a.id === p);
        if (exact) return exact;
        for (let n of p.split("|")) {
            let a = apps.find(x => x.name.toLowerCase() === n.toLowerCase());
            if (a) return a;
        }
        return null;
    }
    function setPin(i, appId) {
        MinecraftSoundHub.play("equip");
        let p = pins.slice(); p[i] = appId; prefs.pinsJson = JSON.stringify(p);
    }
    function launch(a) {
        if (!a) return;
        MinecraftSoundHub.play("launch");
        inventoryOpen = false;
        if (a.runInTerminal && a.command.length > 0) {
            Quickshell.execDetached({command: ["foot"].concat(Array.from(a.command)), workingDirectory: a.workingDirectory});
        } else a.execute();
    }
    function openInventory(slot, sourceScreen) {
        chosenInventoryScreen = sourceScreen || focusedScreen;
        editSlot = slot; query = ""; category = "All"; inventoryOpen = true;
        Qt.callLater(() => search.forceActiveFocus());
    }
    function toggleInventory(sourceScreen) {
        if (root.settingsOpen) { root.settingsOpen = false; return; }
        if (inventoryOpen) inventoryOpen = false;
        else openInventory(-1, sourceScreen);
    }
    FontLoader { id: mcFont; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    SystemClock { id: clock; precision: SystemClock.Minutes }
    IpcHandler {
        target: "minecraft"
        function toggle(): void { root.toggleInventory(); }
        function open(): void { root.openInventory(-1); }
        function close(): void { root.inventoryOpen = false; }
        function settings(): void { root.openSettings(); }
    }
    component PixelButton: Rectangle {
        id: b
        property string label: ""
        property bool chosen: false
        signal clicked()
        color: chosen ? MinecraftTheme.selected : hover.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button
        border.width: 2; border.color: "#151515"
        Rectangle { x: 2; y: 2; width: parent.width - 4; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: 2; width: 2; height: parent.height - 4; color: MinecraftTheme.buttonRim }
        Rectangle { x: 2; y: parent.height - 4; width: parent.width - 4; height: 2; color: MinecraftTheme.buttonShadow }
        Rectangle { x: parent.width - 4; y: 2; width: 2; height: parent.height - 4; color: MinecraftTheme.buttonShadow }
        Text { anchors.centerIn: parent; width: parent.width - 10; height: parent.height - 6; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; fontSizeMode: Text.Fit; minimumPixelSize: 8; clip: true; text: b.label; color: "white"; font.family: mcFont.name; font.pixelSize: 13; style: Text.Outline; styleColor: MinecraftTheme.buttonShadow }
        MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); b.clicked() } }
    }
    component InventorySlot: Rectangle {
        color: MinecraftTheme.dark ? "#454545" : "#8b8b8b"; border.width: 1; border.color: "#a5a5a5"
        Rectangle { x: 0; y: 0; width: parent.width; height: 2; color: "#373737" }
        Rectangle { x: 0; y: 0; width: 2; height: parent.height; color: "#373737" }
        Rectangle { x: 2; y: parent.height - 2; width: parent.width - 2; height: 2; color: "#ffffff" }
        Rectangle { x: parent.width - 2; y: 2; width: 2; height: parent.height - 2; color: "#ffffff" }
    }
    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                id: dock
                visible: mcOptions.hotbarEnabled
                required property var modelData
                screen: modelData
                // PER_MONITOR_HUD
                readonly property var hudMonitor: Hyprland.monitorFor(dock.screen)
                readonly property var hudWorkspace: hudMonitor ? hudMonitor.activeWorkspace : null
                readonly property bool hudWorkspaceOccupied: hudWorkspace ? hudWorkspace.toplevels.values.length > 0 : false
                property bool showMinecraftHud: mcOptions.hudEnabled && (!mcOptions.hideHudWithWindows || !hudWorkspaceOccupied)
                anchors.bottom: true
                margins.bottom: mcOptions.dockGap
                implicitWidth: 480
                implicitHeight: showMinecraftHud ? 116 : 73
                color: "transparent"
                exclusiveZone: 64
                WlrLayershell.namespace: "minecraft-native-hotbar"
                WlrLayershell.layer: WlrLayer.Top
                WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
                mask: Region { item: dockContent }
                Item {
                    id: dockContent
                    width: 462; height: dock.showMinecraftHud ? 111 : 64; anchors.horizontalCenter: parent.horizontalCenter; anchors.bottom: parent.bottom
                    Item {
                        id: upperHud
                        anchors.horizontalCenter: parent.horizontalCenter
                        width: 455; height: 48; y: 0
                        visible: dock.showMinecraftHud
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: 1
                            text: mcOptions.showPlayer ? (Quickshell.env("USER") || "Player") : ""
                            font.family: mcFont.name; font.pixelSize: 13
                            color: "white"; style: Text.Outline; styleColor: "#151515"
                            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); root.toggleInventory(dock.screen) } }
                        }
                        MinecraftHudStats {
                        showHearts: mcOptions.showHearts; showHunger: mcOptions.showHunger
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: 24; width: 455; height: 22; pixelFamily: mcFont.name
                        }
                    }
                    Image {
                        id: bar
                        source: Qt.resolvedUrl("assets/hotbar.png"); smooth: false
                        width: 455; height: 55; anchors.horizontalCenter: parent.horizontalCenter; y: dockContent.height - 57
                    }
                    Image {
                        source: Qt.resolvedUrl("assets/hotbar_selection.png"); smooth: false
                        width: 60; height: 60; x: bar.x - 2 + root.selectedSlot * 50; y: bar.y - 2.5
                        Behavior on x { NumberAnimation { duration: 110; easing.type: Easing.OutCubic } }
                    }
                    Row {
                        x: bar.x + 2.5; y: bar.y + 2.5; spacing: 0
                        Repeater {
                            model: 9
                            Item {
                                id: dockSlot
                                required property int index
                                property var app: root.slotApp(index)
                                width: 50; height: 50
                                Image { anchors.centerIn: parent; width: 34; height: 34; source: dockSlot.app ? Quickshell.iconPath(dockSlot.app.icon, "application-x-executable") : ""; fillMode: Image.PreserveAspectFit; smooth: true; scale: dockMouse.containsMouse ? 1.12 : 1; Behavior on scale { NumberAnimation { duration: 90 } } }

                                MouseArea {
                                    id: dockMouse; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; cursorShape: Qt.PointingHandCursor
                                    onEntered: root.selectedSlot = dockSlot.index
                                    onClicked: mouse => { if (mouse.button === Qt.RightButton || !dockSlot.app) root.openInventory(dockSlot.index, dock.screen); else root.launch(dockSlot.app); }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    PanelWindow {
        id: inventory
        visible: root.inventoryOpen
        screen: root.inventoryScreen
        implicitWidth: Math.min(mcOptions.inventoryWidth, screen ? screen.width - 30 : mcOptions.inventoryWidth); implicitHeight: Math.min(mcOptions.inventoryHeight, screen ? screen.height - 30 : mcOptions.inventoryHeight)
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "minecraft-native-inventory"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: root.inventoryOpen ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
        onVisibleChanged: if (visible) Qt.callLater(() => search.forceActiveFocus())
        Rectangle {
            id: frame
            anchors.fill: parent; anchors.margins: 3; color: MinecraftTheme.dark ? MinecraftTheme.panel : mcOptions.inventoryColor; radius: 5; border.color: "#161616"; border.width: 3
            Rectangle { x: 5; y: 5; width: parent.width - 10; height: 3; color: MinecraftTheme.highlight }
            Rectangle { x: 5; y: 5; width: 3; height: parent.height - 10; color: MinecraftTheme.highlight }
            Rectangle { x: 5; y: parent.height - 8; width: parent.width - 10; height: 3; color: MinecraftTheme.shadow }
            Rectangle { x: parent.width - 8; y: 5; width: 3; height: parent.height - 10; color: MinecraftTheme.shadow }
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 18; spacing: 7
                RowLayout {
                    Layout.fillWidth: true
                    Text { text: root.editSlot < 0 ? "Creative Inventory" : "Choose app for slot " + (root.editSlot + 1); color: MinecraftTheme.heading; font.family: mcFont.name; font.pixelSize: 21; Layout.fillWidth: true }
                    PixelButton { visible: mcOptions.showSettingsButton; label: "Options"; Layout.preferredWidth: 90; Layout.preferredHeight: 28; onClicked: root.openSettings() }
                    PixelButton { label: "X"; Layout.preferredWidth: 32; Layout.preferredHeight: 28; onClicked: root.inventoryOpen = false }
                }
                RowLayout {
                    Layout.fillWidth: true; spacing: 3
                    Repeater {
                        model: [{t:"All",c:"All"},{t:"Games",c:"Game"},{t:"Internet",c:"Network"},{t:"Media",c:"AudioVideo"},{t:"Code",c:"Development"},{t:"Tools",c:"Utility"},{t:"System",c:"System"},{t:"Office",c:"Office"},{t:"Art",c:"Graphics"},{t:"Other",c:"Other"}]
                        PixelButton { required property var modelData; label: modelData.t; chosen: root.category === modelData.c; Layout.fillWidth: true; Layout.preferredHeight: 30; onClicked: { root.category = modelData.c; grid.currentIndex = 0; search.forceActiveFocus(); } }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; Layout.preferredHeight: 35; color: "#292929"; border.color: "#777777"; border.width: 2
                    TextInput {
                        id: search; anchors.fill: parent; anchors.margins: 8; color: "#ffffff"; font.family: mcFont.name; font.pixelSize: 16; clip: true; selectByMouse: true; focus: true
                        text: root.query; onTextEdited: { root.query = text; grid.currentIndex = 0; }
                        Keys.onEscapePressed: root.inventoryOpen = false
                        Keys.onDownPressed: grid.currentIndex = Math.min(grid.count - 1, grid.currentIndex + 9)
                        Keys.onUpPressed: grid.currentIndex = Math.max(0, grid.currentIndex - 9)
                        Keys.onReturnPressed: { if (grid.currentIndex >= 0 && root.results[grid.currentIndex]) { let a = root.results[grid.currentIndex]; if (root.editSlot >= 0) { root.setPin(root.editSlot, a.id); root.inventoryOpen = false; } else root.launch(a); } }
                        Text { anchors.fill: parent; verticalAlignment: Text.AlignVCenter; text: "Search items..."; color: "#999999"; font: search.font; visible: search.text.length === 0 }
                    }
                }
                GridView {
                    id: grid
                    Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                    cellWidth: 62; cellHeight: 65; model: root.results; currentIndex: 0
                    onCurrentIndexChanged: if (currentIndex >= 0) positionViewAtIndex(currentIndex, GridView.Contain)
                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                    delegate: InventorySlot {
                        id: tile; required property var modelData; required property int index
                        width: 60; height: 63
                        Rectangle { anchors.fill: parent; anchors.margins: 2; color: "#40ffffff"; visible: appMouse.containsMouse || grid.currentIndex === tile.index }
                        Image { width: 36; height: 36; anchors.horizontalCenter: parent.horizontalCenter; y: 5; source: Quickshell.iconPath(tile.modelData.icon, "application-x-executable"); fillMode: Image.PreserveAspectFit; asynchronous: true }
                        Text { x: 3; width: parent.width - 6; y: 43; text: tile.modelData.name; elide: Text.ElideRight; clip: true; horizontalAlignment: Text.AlignHCenter; color: MinecraftTheme.text; font.family: mcFont.name; font.pixelSize: 10 }
                        MouseArea { id: appMouse; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; cursorShape: Qt.PointingHandCursor
                            onClicked: mouse => {
                                if (root.editSlot >= 0) { root.setPin(root.editSlot, tile.modelData.id); root.inventoryOpen = false; }
                                else if (mouse.button === Qt.RightButton) { root.setPin(root.selectedSlot, tile.modelData.id); root.inventoryOpen = false; }
                                else root.launch(tile.modelData);
                            }
                        }
                        ToolTip.visible: appMouse.containsMouse; ToolTip.delay: 450; ToolTip.text: tile.modelData.name
                    }
                }
                Text { text: root.results.length + " items  •  " + (root.editSlot >= 0 ? "Click an app to equip it" : "Click to launch  |  Right-click to equip selected slot"); color: MinecraftTheme.muted; font.family: mcFont.name; font.pixelSize: 12; Layout.fillWidth: true }
                RowLayout {
                    Layout.fillWidth: true; spacing: 3
                    Repeater {
                        model: 9
                        InventorySlot {
                            id: bottomSlot; required property int index; property var app: root.slotApp(index)
                            Layout.fillWidth: true; Layout.preferredHeight: 48
                            Rectangle { anchors.fill: parent; anchors.margins: 2; color: "#40ffffff"; visible: root.selectedSlot === bottomSlot.index }
                            Image { anchors.centerIn: parent; width: 32; height: 32; source: bottomSlot.app ? Quickshell.iconPath(bottomSlot.app.icon, "application-x-executable") : ""; fillMode: Image.PreserveAspectFit }

                            MouseArea { anchors.fill: parent; acceptedButtons: Qt.LeftButton | Qt.RightButton; cursorShape: Qt.PointingHandCursor; onClicked: mouse => { MinecraftSoundHub.play("click"); root.selectedSlot = bottomSlot.index; if (mouse.button === Qt.RightButton) root.setPin(bottomSlot.index, ""); else { root.editSlot = bottomSlot.index; search.forceActiveFocus(); } } }
                        }
                    }
                }
            }
            Shortcut { sequence: "Escape"; onActivated: root.inventoryOpen = false }
        }
    }
}
