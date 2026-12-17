// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Wayland

Scope {
    id: settings
    property var targetScreen
    property var options
    property bool opened: false
    property int page: 0
    property bool confirming: false
    signal closeRequested()
    signal resetRequested()
    signal clearHistoryRequested()
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    property var pages: [
        {title:"Hotbar & HUD", subtitle:"Customize your survival HUD and item bar", controls:[
            {key:"hotbarEnabled",label:"Hotbar",desc:"Show the application hotbar on all displays."},
            {key:"hudEnabled",label:"Survival HUD",desc:"Show player information and status meters above the hotbar."},
            {key:"hideHudWithWindows",label:"Hide HUD when using apps",desc:"Leave the hotbar visible while hiding the survival meters."},
            {key:"showPlayer",label:"Player name"},{key:"showHudClock",label:"HUD clock"},
            {key:"showHearts",label:"Battery hearts"},{key:"showHunger",label:"Available RAM hunger meter"},
            {key:"dockGap",label:"Bottom spacing",min:0,max:30,step:1,unit:" px"}]},
        {title:"World & Widgets",subtitle:"Arrange the widgets behind your windows",controls:[
            {key:"desktopRain",label:"Minecraft rain",desc:"Light rain and slow glass droplets. Enabled by default; pauses on occupied workspaces."},
            {key:"systemTrayEnabled",label:"System tray",desc:"Show the tray and running-app manager above the clock."},
            {key:"widgetsEnabled",label:"Desktop widgets"},{key:"desktopClock",label:"Large desktop clock"},
            {key:"desktopDate",label:"Desktop date"},{key:"desktopStats",label:"World status card",desc:"Memory, storage and system uptime."},
            {key:"clock24h",label:"24-hour clock",desc:"Turn off for AM/PM time."},
            {key:"clockSize",label:"Clock font size",min:30,max:65,step:1,unit:" px"},
            {key:"widgetInset",label:"Distance from screen edge",min:12,max:100,step:2,unit:" px"}]},
        {title:"Advancements",subtitle:"Control notification popups",controls:[
            {key:"notificationsEnabled",label:"Show notification popups",desc:"Turn off for Do Not Disturb. History continues recording."},
            {key:"toastSeconds",label:"Popup duration",min:3,max:20,step:1,unit:" s"},
            {key:"toastGap",label:"Top / right edge spacing",min:0,max:40,step:2,unit:" px"},
            {key:"toastWidth",label:"Notification width",min:280,max:460,step:10,unit:" px"}]},
        {title:"Quick Controls",subtitle:"Control centre and keyboard feedback",controls:[
            {key:"controlEnabled",label:"Left edge control centre"},
            {key:"controlDelay",label:"Auto-hide delay",min:150,max:1500,step:50,unit:" ms"},
            {key:"osdEnabled",label:"Volume / brightness popups"},
            {key:"volumeOsd",label:"Volume popup"},{key:"brightnessOsd",label:"Brightness popup"},
            {key:"osdSeconds",label:"Popup duration",min:1,max:6,step:1,unit:" s"}]},
        {title:"Creative Inventory",subtitle:"Customize the application launcher",controls:[
            {key:"inventoryWidth",label:"Inventory width",min:620,max:1000,step:10,unit:" px"},
            {key:"inventoryHeight",label:"Inventory height",min:440,max:800,step:10,unit:" px"},
            {key:"showSettingsButton",label:"Options button in inventory",desc:"The settings app remains accessible from the launcher."}]},
        {title:"System",subtitle:"Session tools and Minecraft Shell information",controls:[]},
        {title:"Displays",subtitle:"Arrange and configure connected monitors",controls:[]},
        {title:"Devices",subtitle:"System audio, connections and hardware settings",controls:[]},
        {title:"Cursor",subtitle:"Customize your Minecraft pointer",controls:[
            {key:"cursorThemeEnabled",label:"Minecraft cursor",desc:"Turn off to restore your previous cursor or system default. Some apps need restarting."},
            {key:"cursorThemeSize",label:"Minecraft cursor size",desc:"24 px is the normal size. Applies only to the Minecraft theme.",min:16,max:48,step:8,unit:" px"}]},
        {title:"Sound Effects",subtitle:"Minecraft desktop audio. Mute all temporarily without losing your choices.",controls:[
            {key:"soundMuted",label:"Mute all sounds",desc:"Master mute. Your individual sound choices are preserved."},
            {key:"soundVolume",label:"Sound volume",min:0,max:100,step:5,unit:"%"},
            {"key":"soundNotification","label":"Achievement notification","desc":"Play a chime when a new notification appears."},
            {"key":"soundCharge","label":"Charger connected","desc":"Play when AC power is connected."},
            {"key":"soundUnplug","label":"Charger disconnected","desc":"Play when switching to battery power."},
            {"key":"soundLowBattery","label":"Low battery","desc":"Warn once when battery falls to 15% while unplugged."},
            {"key":"soundClick","label":"Classic UI clicks","desc":"Short clicks on shell buttons."},
            {"key":"soundOpen","label":"Open menus","desc":"Opening the inventory, settings, tools, tray or emoji picker."},
            {"key":"soundClose","label":"Close menus","desc":"Closing a shell menu, including Escape."},
            {"key":"soundLaunch","label":"Launch apps","desc":"When launching an application from the inventory or hotbar."},
            {"key":"soundEquip","label":"Equip items","desc":"When pinning or clearing a hotbar slot."},
            {"key":"soundWorld","label":"Switch worlds","desc":"When selecting a workspace button."},
            {"key":"soundEmoji","label":"Emoji and GIF selection","desc":"When selecting an emoji or GIF."},
            {"key":"soundVolumeFeedback","label":"Volume changes","desc":"A quiet tick after a volume change."},
            {"key":"soundBrightness","label":"Brightness changes","desc":"A soft tick when display brightness changes."},
            {"key":"soundSuccess","label":"Saved / copied","desc":"When notes, clipboard or wallpaper actions succeed."},
            {"key":"soundCapture","label":"Screenshot","desc":"When requesting a screenshot from the Game Menu."}
        ]},
        {title:"Appearance",subtitle:"Choose a single theme for the entire Minecraft Shell",controls:[]}
    ]
    component Pixel: Text {
        font.family: fontLoader.status === FontLoader.Ready ? fontLoader.name : "monospace"
        font.pixelSize: 14; color: MinecraftTheme.text; textFormat: Text.PlainText
    }
    component BlockButton: Rectangle {
        id: b
        property string label: ""
        property bool selected: false
        signal clicked()
        implicitHeight: 38; implicitWidth: 105
        color: selected ? MinecraftTheme.selected : mouse.containsMouse ? MinecraftTheme.hover : MinecraftTheme.button
        border.color: selected ? "#a4d16a" : "#171717"; border.width: 2
        Rectangle { x: 3; y: 3; width: parent.width-6; height: 2; color: MinecraftTheme.buttonRim }
        Rectangle { x: 3; y: parent.height-5; width: parent.width-6; height: 2; color: MinecraftTheme.buttonShadow }
        Pixel { anchors.fill: parent; anchors.margins: 7; text: b.label; color: MinecraftTheme.buttonText; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; elide: Text.ElideRight; fontSizeMode: Text.Fit; minimumPixelSize: 10; style: Text.Outline; styleColor: "#292929" }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { if (b.enabled) { MinecraftSoundHub.play("click"); b.clicked() } } }
    }
    PanelWindow {
        id: panel
        screen: settings.targetScreen
        visible: settings.opened
        implicitWidth: Math.min(1040, screen ? screen.width - 32 : 1040)
        implicitHeight: Math.min(760, screen ? screen.height - 32 : 760)
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.namespace: "minecraft-native-settings"
        WlrLayershell.keyboardFocus: settings.opened ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
        color: "transparent"
        Rectangle {
            anchors.fill: parent; color: MinecraftTheme.outer; border.color: MinecraftTheme.edge; border.width: 3
            Rectangle { anchors.fill: parent; anchors.margins: 5; color: MinecraftTheme.panel; border.color: MinecraftTheme.edge; border.width: 2 }
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 17; spacing: 10
                RowLayout {
                    Layout.fillWidth: true
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 3
                        Pixel { text: "Options"; font.pixelSize: 27; color: MinecraftTheme.heading }
                        Pixel { text: "Minecraft Shell  /  Settings"; color: MinecraftTheme.muted; font.pixelSize: 12 }
                    }
                    BlockButton { label: "Done"; onClicked: settings.closeRequested() }
                }
                Rectangle { Layout.fillWidth: true; height: 2; color: "#555555" }
                RowLayout {
                    Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
                    ColumnLayout {
                        Layout.preferredWidth: 185; Layout.fillHeight: true; spacing: 5
                        Repeater {
                            model: settings.pages
                            delegate: BlockButton {
                                required property int index; required property var modelData
                                Layout.fillWidth: true; label: modelData.title; selected: settings.page === index
                                onClicked: { settings.page = index; settings.confirming = false; flick.contentY = 0 }
                            }
                        }
                        Item { Layout.fillHeight: true }
                        Pixel { text: "Changes save automatically"; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 11; color: MinecraftTheme.muted }
                    }
                    Rectangle { Layout.fillHeight: true; width: 2; color: "#555555" }
                    ColumnLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 8
                        Pixel { Layout.fillWidth: true; text: settings.pages[settings.page].title; font.pixelSize: 22; color: MinecraftTheme.heading }
                        Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: settings.pages[settings.page].subtitle; color: MinecraftTheme.muted; font.pixelSize: 12 }
                        MinecraftDisplaySettings {
                            visible: settings.page === 6
                            activePage: visible && settings.opened
                            Layout.fillWidth: true; Layout.fillHeight: true
                        }
                        Flickable {
                            visible: settings.page !== 6
                            id: flick
                            Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                            contentWidth: width; contentHeight: controls.implicitHeight; boundsBehavior: Flickable.StopAtBounds
                            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                            ColumnLayout {
                                id: controls
                                width: flick.width - 12; spacing: 7
                                ColumnLayout {
                                    visible: settings.pages[settings.page].title === "Appearance"
                                    Layout.fillWidth: true; spacing: 10
                                    Pixel { Layout.fillWidth: true; text: "Global shell theme"; font.pixelSize: 17; color: MinecraftTheme.heading }
                                    RowLayout {
                                        Layout.fillWidth: true
                                        BlockButton { label: "Light / Classic"; selected: !settings.options.darkTheme; Layout.fillWidth: true; onClicked: settings.options.darkTheme = false }
                                        BlockButton { label: "Dark"; selected: settings.options.darkTheme; Layout.fillWidth: true; onClicked: settings.options.darkTheme = true }
                                    }
                                    Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; text: "Applies immediately to shell menus, widgets and notifications. Your theme is saved automatically."; color: MinecraftTheme.muted }
                                }
                                RowLayout {
                                    visible: settings.pages[settings.page].title === "Sound Effects"
                                    Layout.fillWidth: true
                                    BlockButton { label: "Mute All"; selected: settings.options.soundMuted; Layout.fillWidth: true; onClicked: settings.options.soundMuted = true }
                                    BlockButton { label: "Unmute All"; selected: !settings.options.soundMuted; Layout.fillWidth: true; onClicked: settings.options.soundMuted = false }
                                }
                                Repeater {
                                    model: settings.pages[settings.page].controls
                                    delegate: Rectangle {
                                        id: entry
                                        required property var modelData
                                        property var opt: modelData
                                        readonly property bool isToggle: opt.min === undefined
                                        Layout.fillWidth: true; implicitHeight: contents.implicitHeight + 20
                                        color: MinecraftTheme.card; border.color: "#171717"; border.width: 2
                                        ColumnLayout {
                                            id: contents
                                            anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 10; spacing: 5
                                            RowLayout {
                                                Layout.fillWidth: true
                                                Pixel { Layout.fillWidth: true; text: entry.opt.label; wrapMode: Text.WordWrap }
                                                BlockButton {
                                                    visible: entry.isToggle; Layout.preferredWidth: 76; Layout.preferredHeight: 30
                                                    label: settings.options[entry.opt.key] ? "ON" : "OFF"; selected: !!settings.options[entry.opt.key]
                                                    onClicked: settings.options[entry.opt.key] = !settings.options[entry.opt.key]
                                                }
                                                BlockButton {
                                                    visible: settings.pages[settings.page].title === "Sound Effects" && entry.isToggle && entry.opt.key !== "soundMuted"
                                                    Layout.preferredWidth: 75; Layout.preferredHeight: 30
                                                    label: "Test"; enabled: !settings.options.soundMuted && !!settings.options[entry.opt.key]
                                                    onClicked: { let event = Object.keys(MinecraftSoundHub.keys).find(k => MinecraftSoundHub.keys[k] === entry.opt.key); if (event) MinecraftSoundHub.play(event) }
                                                }
                                                Pixel { visible: !entry.isToggle; text: String(settings.options[entry.opt.key]) + (entry.opt.unit || ""); color: MinecraftTheme.accent }
                                            }
                                            Pixel { visible: !!entry.opt.desc; Layout.fillWidth: true; text: entry.opt.desc || ""; wrapMode: Text.WordWrap; font.pixelSize: 11; color: MinecraftTheme.muted }
                                            Item {
                                                id: settingSlider
                                                visible: !entry.isToggle; Layout.fillWidth: true; Layout.preferredHeight: 34
                                                readonly property real low: entry.opt.min || 0
                                                readonly property real high: entry.opt.max || 1
                                                readonly property real step: entry.opt.step || 1
                                                readonly property real fraction: Math.max(0, Math.min(1, (Number(settings.options[entry.opt.key])-low)/Math.max(1,high-low)))
                                                function updateAt(pos) {
                                                    let f = Math.max(0, Math.min(1,(pos-8)/Math.max(1,width-16)))
                                                    settings.options[entry.opt.key] = Math.min(high,low+Math.round(f*(high-low)/step)*step)
                                                }
                                                Rectangle { anchors.verticalCenter: parent.verticalCenter; x: 8; width: Math.max(1,parent.width-16); height: 14; color: "#151515"; border.color: "#777777"; border.width: 2
                                                    Rectangle { x: 2; y: 2; width: Math.max(0,(parent.width-4)*settingSlider.fraction); height: 10; color: "#79a94b" }
                                                }
                                                Rectangle { anchors.verticalCenter: parent.verticalCenter; x: settingSlider.fraction*Math.max(0,parent.width-width); width: 16; height: 26; color: "#c6c6c6"; border.width: 2; border.color: "#171717" }
                                                MouseArea { anchors.fill: parent; preventStealing: true; cursorShape: Qt.PointingHandCursor
                                                    onPressed: m => { flick.cancelFlick(); flick.interactive = false; settingSlider.updateAt(m.x) }
                                                    onPositionChanged: m => { if (pressed) settingSlider.updateAt(m.x) }
                                                    onReleased: m => { settingSlider.updateAt(m.x); flick.interactive = true }
                                                    onCanceled: flick.interactive = true
                                                }
                                            }
                                        }
                                    }
                                }
                                ColumnLayout {
                                    visible: settings.page === 4; Layout.fillWidth: true
                                    Pixel { text: "Inventory material (Light theme)"; color: MinecraftTheme.heading }
                                    RowLayout {
                                        Layout.fillWidth: true
                                        Repeater {
                                            model: [{name:"Classic",value:"#c6c6c6"},{name:"Sand",value:"#d6c6a0"},{name:"Moss",value:"#aebf98"},{name:"Ice",value:"#b7d5e0"}]
                                            delegate: BlockButton { required property var modelData; Layout.fillWidth: true; label: modelData.name; selected: settings.options.inventoryColor === modelData.value; onClicked: settings.options.inventoryColor = modelData.value }
                                        }
                                    }
                                }
                                BlockButton { visible: settings.page === 2; Layout.fillWidth: true; label: "Send test notification"; onClicked: Quickshell.execDetached(["notify-send","-a","Minecraft","Advancement Made!","Notification preview"]) }
                                BlockButton { visible: settings.page === 2; Layout.fillWidth: true; label: "Clear notification history"; onClicked: settings.clearHistoryRequested() }
                                BlockButton { visible: settings.page === 3; Layout.fillWidth: true; label: "Preview volume popup"; onClicked: Quickshell.execDetached(["qs","-p",Quickshell.env("HOME")+"/.config/quickshell/minecraft-native/shell.qml","ipc","call","minecraft-osd","previewVolume"]) }
                                ColumnLayout {
                                    visible: settings.page === 7; Layout.fillWidth: true; spacing: 9
                                    Pixel { Layout.fillWidth: true; text: "Device managers"; font.pixelSize: 17; color: MinecraftTheme.heading }
                                    Repeater {
                                        model: [{label:"Sound devices, per-app volume and microphones",cmd:"pavucontrol"},{label:"Wi-Fi, Ethernet and VPN profiles",cmd:"nm-connection-editor"},{label:"Bluetooth pairing and devices",cmd:"blueman-manager"},{label:"Power profiles (terminal)",cmd:"powerprofilesctl"}]
                                        delegate: BlockButton {
                                            required property var modelData
                                            Layout.fillWidth: true; label: modelData.label
                                            onClicked: {
                                                settings.closeRequested()
                                                if (modelData.cmd === "powerprofilesctl") Quickshell.execDetached(["foot","sh","-c","powerprofilesctl list; printf '\nPress Enter to close: '; read answer"])
                                                else Quickshell.execDetached([modelData.cmd])
                                            }
                                        }
                                    }
                                    Pixel { Layout.fillWidth: true; text: "Audio and brightness quick controls are also available at the left edge of the desktop. Device managers must be installed separately."; wrapMode: Text.WordWrap; color: MinecraftTheme.muted }
                                }
                                ColumnLayout {
                                    visible: settings.page === 5; Layout.fillWidth: true; spacing: 7
                                    Pixel { Layout.fillWidth: true; text: "Minecraft Shell  •  Native Quickshell"; wrapMode: Text.WordWrap; font.pixelSize: 16 }
                                    Pixel { Layout.fillWidth: true; text: "Super opens the inventory. Super+L locks the desktop."; wrapMode: Text.WordWrap; color: MinecraftTheme.muted; font.pixelSize: 12 }
                                    BlockButton { Layout.fillWidth: true; label: "Open shell configuration folder"; onClicked: { settings.closeRequested(); Quickshell.execDetached(["xdg-open",Quickshell.env("HOME")+"/.config/quickshell/minecraft-native"]) } }
                                    BlockButton { Layout.fillWidth: true; label: "Audio device settings"; onClicked: { settings.closeRequested(); Quickshell.execDetached(["pavucontrol"]) } }
                                    BlockButton { Layout.fillWidth: true; label: "Network and VPN settings"; onClicked: { settings.closeRequested(); Quickshell.execDetached(["nm-connection-editor"]) } }
                                    BlockButton { Layout.fillWidth: true; label: "Bluetooth manager"; onClicked: { settings.closeRequested(); Quickshell.execDetached(["blueman-manager"]) } }
                                    Pixel { Layout.fillWidth: true; text: "Reset only shell appearance and behavior. Your pinned apps, wallpaper and notification history are kept."; wrapMode: Text.WordWrap; font.pixelSize: 12; color: MinecraftTheme.muted }
                                    BlockButton { Layout.fillWidth: true; label: settings.confirming ? "Confirm reset to defaults" : "Reset shell preferences"; onClicked: { if (settings.confirming) { settings.resetRequested(); settings.confirming=false } else settings.confirming=true } }
                                }
                            }
                        }
                    }
                }
            }
        }
        Shortcut { sequence: "Escape"; onActivated: settings.closeRequested() }
    }
}
