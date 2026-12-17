// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

Scope {
    id: tools
    // ESSENTIALS REPAIR V1
    readonly property var pageNames: ["Notes", "Clipboard", "Power", "Wallpaper", "Updates", "Keys"]
    property var targetScreen
    property var chosenScreen: null
    property bool opened: false
    onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")
    property string page: "Notes"
    property string status: ""
    property var shelf: []
    property string power: ""
    property var profiles: []
    property string updates: "Press Check for updates."
    property string backend: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/essentials_backend.py"
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    function call(args) {
        if (job.running) { status = "Another action is running"; return }
        status = "Working..."; job.command = ["python3",backend].concat(args); job.running=true
    }
    function showPage(which, screen) {
        chosenScreen=screen;
        page=pageNames.indexOf(which) >= 0 ? which : "Notes";
        status="";
        opened=true;
        if (page==="Notes" && !notes.dirty) call(["notes-read"])
        else if (page==="Power") call(["power-read"])
    }
    function changePage(which) { if (which===page) return; page=which; status=""; if (which==="Notes" && !notes.dirty) call(["notes-read"]); else if (which==="Power") call(["power-read"]) }
    Process {
        id: job
        stderr: StdioCollector { onStreamFinished: { if (text.trim().length > 0) tools.status = text.trim().slice(0, 400) } }
        stdout: StdioCollector { onStreamFinished: {
            try {
                let r=JSON.parse(text); tools.status=r.message || "Done"; if (r.ok && ["notes-save","clipboard-write","clipboard-read","wallpaper-original","wallpaper-choose","power-set"].includes(r.op)) MinecraftSoundHub.play("success")
                if (r.op==="notes-read" && r.ok && !notes.dirty) notes.text=r.value || ""
                if (r.op==="notes-save" && r.ok && notes.text===r.saved) notes.dirty=false
                if (r.op==="clipboard-read" && r.ok && r.value) {
                    const value=r.value; tools.shelf=[value].concat(tools.shelf.filter(x=>x!==value)).slice(0,20)
                }
                if (r.profiles) {tools.profiles=r.profiles; tools.power=r.current || ""}
                if (r.op==="updates" && r.ok) tools.updates=r.value || "System is up to date."
            } catch(e) {tools.status="Could not read the tool response"}
        } }
    }
    component Pixel: Text {
        font.family: fontLoader.status===FontLoader.Ready?fontLoader.name:"monospace"; font.pixelSize:14
        color:MinecraftTheme.text; textFormat:Text.PlainText; wrapMode:Text.WordWrap
    }
    component Stone: Rectangle {
        id:b; property string label:""; property bool selected:false; signal clicked()
        implicitHeight:36; implicitWidth:100
        color:!enabled?"#777777":selected?MinecraftTheme.selected:hover.containsMouse?MinecraftTheme.hover:MinecraftTheme.button
        border.width:2; border.color:"#202020"
        Rectangle {x:2;y:2;width:parent.width-4;height:2;color:MinecraftTheme.buttonRim}
        Rectangle {x:2;y:2;width:2;height:parent.height-4;color:MinecraftTheme.buttonRim}
        Rectangle {x:2;y:parent.height-4;width:parent.width-4;height:2;color:MinecraftTheme.buttonShadow}
        Rectangle {x:parent.width-4;y:2;width:2;height:parent.height-4;color:MinecraftTheme.buttonShadow}
        Pixel {anchors.fill:parent;anchors.margins:5;text:b.label;color:"white";horizontalAlignment:Text.AlignHCenter;verticalAlignment:Text.AlignVCenter;wrapMode:Text.NoWrap;fontSizeMode:Text.Fit;minimumPixelSize:9;style:Text.Outline;styleColor:MinecraftTheme.buttonShadow}
        MouseArea {
            id: hover
            anchors.fill: parent
            hoverEnabled: true
            enabled: b.enabled
            cursorShape: Qt.PointingHandCursor
            onClicked: { MinecraftSoundHub.play("click"); b.clicked() }
        }
    }
    // Explicit geometry: no nested RowLayout/ColumnLayout/StackLayout.
    PanelWindow {
        id: win
        screen: Array.from(Quickshell.screens).includes(tools.chosenScreen) ? tools.chosenScreen : tools.targetScreen
        visible: tools.opened
        implicitWidth: Math.min(800, screen ? screen.width - 36 : 800)
        implicitHeight: Math.min(540, screen ? screen.height - 36 : 540)
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "minecraft-native-essentials"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: tools.opened ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

        Rectangle {
            id: frame
            anchors.fill: parent
            color: MinecraftTheme.panel
            border.width: 3
            border.color: "#202020"
            focus: tools.opened
            Keys.onEscapePressed: tools.opened = false
            Shortcut { sequence: "Escape"; onActivated: tools.opened = false }

            Pixel {
                id: titleLabel
                x: 16; y: 14
                width: Math.max(0, doneButton.x - x - 12)
                height: 36
                verticalAlignment: Text.AlignVCenter
                font.pixelSize: 23
                wrapMode: Text.NoWrap
                elide: Text.ElideRight
                text: tools.page === "Notes" ? "Quick Notes" : tools.page === "Clipboard" ? "Clipboard Shelf" : tools.page
            }
            Stone {
                id: doneButton
                anchors.right: parent.right
                anchors.rightMargin: 14
                y: 14; width: 100; height: 36
                label: "Done"
                onClicked: tools.opened = false
            }
            Rectangle {
                id: sidebar
                x: 14; y: 62
                width: Math.min(158, Math.floor(frame.width * 0.26))
                height: Math.max(0, frame.height - y - 44)
                color: "transparent"
                clip: true
                Column {
                    anchors.fill: parent
                    spacing: 6
                    Repeater {
                        model: tools.pageNames
                        delegate: Stone {
                            required property string modelData
                            width: sidebar.width
                            height: 39
                            label: modelData
                            selected: tools.page === modelData
                            onClicked: tools.changePage(modelData)
                        }
                    }
                }
            }
            Rectangle {
                id: body
                anchors.left: sidebar.right
                anchors.leftMargin: 10
                anchors.right: parent.right
                anchors.rightMargin: 14
                y: 62
                height: Math.max(0, frame.height - y - 44)
                color: MinecraftTheme.card
                border.color: "#555555"
                border.width: 2
                clip: true
                Item {
                    id: pages
                    anchors.fill: parent
                    anchors.margins: 12
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Notes"
                        Pixel {
                            id: notesIntro
                            width: parent.width
                            text: "Write a note. Save to keep it after restarting."
                        }
                        Stone {
                            id: saveNotes
                            anchors.bottom: parent.bottom
                            width: parent.width; height: 38
                            label: notes.dirty ? "Save notes *" : "Save notes"
                            enabled: !job.running && notes.text.length <= 30000
                            onClicked: tools.call(["notes-save", notes.text])
                        }
                        ScrollView {
                            anchors.top: notesIntro.bottom
                            anchors.topMargin: 10
                            anchors.bottom: saveNotes.top
                            anchors.bottomMargin: 10
                            width: parent.width
                            clip: true
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                            TextArea {
                                id: notes
                                property bool dirty: false
                                placeholderText: "Write something..."
                                placeholderTextColor: "#aaaaaa"
                                wrapMode: TextEdit.Wrap
                                color: MinecraftTheme.text
                                font.family: fontLoader.name
                                font.pixelSize: 15
                                background: Rectangle { color: MinecraftTheme.field; border.color: "#666666" }
                                onTextChanged: if (activeFocus) dirty = true
                            }
                        }
                    }
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Clipboard"
                        Pixel {
                            id: clipboardIntro
                            width: parent.width
                            text: "Copy text in any app, then save it here. Saved items are kept until the shell restarts."
                        }
                        Item {
                            id: clipboardButtons
                            anchors.top: clipboardIntro.bottom
                            anchors.topMargin: 10
                            width: parent.width; height: 38
                            Stone {
                                width: Math.floor((parent.width - 6) * 0.62)
                                height: parent.height
                                label: "Save current text"
                                enabled: !job.running
                                onClicked: tools.call(["clipboard-read"])
                            }
                            Stone {
                                anchors.right: parent.right
                                width: Math.floor((parent.width - 6) * 0.38)
                                height: parent.height
                                label: "Clear shelf"
                                onClicked: tools.shelf = []
                            }
                        }
                        Pixel {
                            anchors.top: clipboardButtons.bottom
                            anchors.topMargin: 15
                            width: parent.width
                            visible: tools.shelf.length === 0
                            text: "No saved text yet."
                        }
                        ListView {
                            anchors.top: clipboardButtons.bottom
                            anchors.topMargin: 10
                            anchors.bottom: parent.bottom
                            width: parent.width
                            clip: true; spacing: 5
                            model: tools.shelf
                            delegate: Rectangle {
                                required property string modelData
                                required property int index
                                width: ListView.view.width; height: 46
                                color: MinecraftTheme.card; border.color: "#777777"
                                Stone {
                                    id: deleteEntry
                                    anchors.right: parent.right; anchors.rightMargin: 4
                                    anchors.verticalCenter: parent.verticalCenter
                                    width: 32; height: 34; label: "X"
                                    onClicked: tools.shelf = tools.shelf.filter((v, i) => i !== index)
                                }
                                Stone {
                                    id: copyEntry
                                    anchors.right: deleteEntry.left; anchors.rightMargin: 5
                                    anchors.verticalCenter: parent.verticalCenter
                                    width: 64; height: 34; label: "Copy"
                                    enabled: !job.running
                                    onClicked: tools.call(["clipboard-write", modelData])
                                }
                                Pixel {
                                    anchors.left: parent.left; anchors.leftMargin: 6
                                    anchors.right: copyEntry.left; anchors.rightMargin: 5
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: modelData
                                    wrapMode: Text.NoWrap
                                    elide: Text.ElideRight
                                    clip: true
                                }
                            }
                        }
                    }
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Power"
                        Column {
                            width: parent.width; spacing: 9
                            Pixel { width: parent.width; text: "Current profile: " + (tools.power || "Unknown") }
                            Repeater {
                                model: tools.profiles
                                delegate: Stone {
                                    required property string modelData
                                    width: pages.width; height: 38
                                    label: modelData
                                    selected: tools.power === modelData
                                    enabled: !job.running
                                    onClicked: tools.call(["power-set", modelData])
                                }
                            }
                            Stone { width: parent.width; height: 38; label: "Refresh profiles"; enabled: !job.running; onClicked: tools.call(["power-read"]) }
                            Pixel { width: parent.width; text: "Power profiles do not change lock or suspend settings." }
                        }
                    }
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Wallpaper"
                        Column {
                            width: parent.width; spacing: 9
                            Pixel { width: parent.width; text: "Choose an image for both displays. The selection is restored at login." }
                            Stone { width: parent.width; height: 40; label: "Choose wallpaper"; enabled: !job.running; onClicked: { tools.opened = false; tools.call(["wallpaper-choose"]) } }
                            Stone { width: parent.width; height: 40; label: "Restore original Minecraft wallpaper"; enabled: !job.running; onClicked: tools.call(["wallpaper-original"]) }
                        }
                    }
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Updates"
                        Pixel { id: updateIntro; width: parent.width; text: "Check for available package updates without installing them." }
                        Stone {
                            id: updateCheck
                            anchors.top: updateIntro.bottom; anchors.topMargin: 10
                            width: parent.width; height: 38
                            label: job.running ? "Working..." : "Check for updates"
                            enabled: !job.running
                            onClicked: tools.call(["updates"])
                        }
                        ScrollView {
                            anchors.top: updateCheck.bottom; anchors.topMargin: 10
                            anchors.bottom: parent.bottom
                            width: parent.width; clip: true
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
                            TextArea {
                                readOnly: true
                                text: tools.updates
                                wrapMode: TextEdit.Wrap
                                color: MinecraftTheme.text
                                font.family: "monospace"
                                background: Rectangle { color: MinecraftTheme.field }
                            }
                        }
                    }
                    Item {
                        anchors.fill: parent
                        visible: tools.page === "Keys"
                        Pixel {
                            width: parent.width
                            text: "Super: Creative Inventory\nSuper + L: Lock\nSuper + I: Settings\nSuper + V: Clipboard shelf\nSuper + Shift + N: Notes\nSuper + Shift + S: Region screenshot\nSuper + Print: Full screenshot\nMedia and brightness keys: Direct controls"
                            lineHeight: 1.45
                        }
                    }
                }
            }
            Pixel {
                anchors.left: parent.left; anchors.leftMargin: 14
                anchors.right: parent.right; anchors.rightMargin: 14
                anchors.bottom: parent.bottom; anchors.bottomMargin: 10
                height: 24
                text: tools.status
                wrapMode: Text.NoWrap
                elide: Text.ElideRight
                verticalAlignment: Text.AlignVCenter
            }
        }
    }
}
