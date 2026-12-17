// MINECRAFT GLOBAL THEME V1
import QtQuick
import Qt.labs.settings 1.0 as LocalSettings
import Quickshell
import Quickshell.Wayland
import Quickshell.Services.Notifications

Scope {
    id: service
    property var options
    LocalSettings.Settings {
        id: historyStore
        fileName: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/notification-history.ini"
        property string historyJson: "[]"
    }
    property var history: {
        try { const h = JSON.parse(historyStore.historyJson); return Array.isArray(h) ? h : []; } catch(e) { return []; }
    }
    function remember(n) {
        if (n.lastGeneration) return;
        let entry = {app: n.appName || "Notification", title: n.summary || "", body: n.body || "", time: Qt.formatDateTime(new Date(), "ddd HH:mm")};
        historyStore.historyJson = JSON.stringify([entry].concat(history).slice(0, 60));
    }
    function clearHistory() { historyStore.historyJson = "[]"; }

    property var targetScreen
    FontLoader { id: pixelFont; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    NotificationServer {
        id: server
        bodySupported: true
        imageSupported: true
        actionsSupported: false
        keepOnReload: true
        onNotification: n => { service.remember(n); n.tracked = service.options.notificationsEnabled; if (service.options.notificationsEnabled) MinecraftSoundHub.play("notification"); }
    }
    PanelWindow {
        id: popup
        screen: service.targetScreen
        anchors { top: true; right: true; bottom: true }
        margins { top: service.options.toastGap; right: service.options.toastGap; bottom: 0 }
        implicitWidth: service.options.toastWidth
        visible: true
        color: "transparent"
        exclusionMode: ExclusionMode.Ignore
        WlrLayershell.namespace: "minecraft-native-notifications"
        WlrLayershell.layer: WlrLayer.Overlay
        WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
        mask: Region { x: 0; y: 0; width: service.options.notificationsEnabled && cards.count > 0 ? stack.width : 0; height: Math.min(stack.implicitHeight, popup.height) }
        Column {
            id: stack
            x: 0; y: 0; visible: service.options.notificationsEnabled; width: parent.width; height: implicitHeight
            spacing: 6
            Repeater {
                id: cards
                model: server.trackedNotifications
                delegate: Item {
                    id: toast
                    required property var modelData
                    property var note: modelData
                    width: stack.width
                    height: Math.max(84, messageColumn.implicitHeight + 20)
                    clip: true
                    Rectangle {
                        id: frame
                        width: parent.width; height: parent.height
                        x: 0
                        color: MinecraftTheme.outer; border.color: "#080808"; border.width: 2
                        Rectangle { anchors.fill: parent; anchors.margins: 3; color: MinecraftTheme.panel; border.color: "#88816b"; border.width: 2 }
                        Rectangle { x: 5; y: 5; width: parent.width - 10; height: 2; color: "#b0a58a" }
                        Rectangle { x: 5; y: 5; width: 2; height: parent.height - 10; color: "#b0a58a" }
                        Rectangle { x: 5; y: parent.height - 7; width: parent.width - 10; height: 2; color: "#494338" }
                        Rectangle { x: parent.width - 7; y: 5; width: 2; height: parent.height - 10; color: "#494338" }
                        Rectangle {
                            x: 12; y: 15; width: 48; height: 48; color: MinecraftTheme.card; border.color: "#777777"
                            Image {
                                anchors.fill: parent; anchors.margins: 5
                                source: toast.note.image || (toast.note.appIcon ? (toast.note.appIcon.startsWith("/") ? "file://" + toast.note.appIcon : Quickshell.iconPath(toast.note.appIcon, "dialog-information")) : Quickshell.iconPath("dialog-information"))
                                fillMode: Image.PreserveAspectFit
                            }
                        }
                        Column {
                            id: messageColumn
                            x: 70; y: 10; width: parent.width - 100; spacing: 4
                            Text { width: parent.width; text: toast.note.appName || "Advancement Made!"; color: MinecraftTheme.heading; font.family: pixelFont.name; font.pixelSize: 13; elide: Text.ElideRight; textFormat: Text.PlainText }
                            Text { width: parent.width; text: toast.note.summary; color: MinecraftTheme.text; font.family: pixelFont.name; font.pixelSize: 14; wrapMode: Text.WrapAnywhere; maximumLineCount: 2; elide: Text.ElideRight; textFormat: Text.PlainText }
                            Text { width: parent.width; visible: text.length > 0; text: toast.note.body; color: MinecraftTheme.muted; font.family: pixelFont.name; font.pixelSize: 12; wrapMode: Text.WrapAnywhere; maximumLineCount: 3; elide: Text.ElideRight; textFormat: Text.PlainText }
                        }
                        Text { anchors.top: parent.top; anchors.right: parent.right; anchors.margins: 10; text: "X"; color: hover.containsMouse ? MinecraftTheme.text : MinecraftTheme.muted; font.family: pixelFont.name; font.pixelSize: 12 }
                        MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { MinecraftSoundHub.play("click"); toast.note.dismiss() } }
                    }
                    Timer {
                        interval: service.options.toastSeconds * 1000
                        running: !hover.containsMouse && toast.note.expireTimeout !== 0
                        repeat: false
                        onTriggered: toast.note.expire()
                    }
                }
            }
        }
    }
}
