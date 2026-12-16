import QtQuick
import Quickshell
import Quickshell.Io

Scope {
    id: cursor
    required property var options
    property bool ready: false
    property bool pending: false
    function schedule() {
        if (ready) { pending = true; delay.restart() }
    }
    Component.onCompleted: { ready = true; schedule() }
    Connections {
        target: cursor.options
        function onCursorThemeEnabledChanged() { cursor.schedule() }
        function onCursorThemeSizeChanged() { cursor.schedule() }
    }
    Timer {
        id: delay
        interval: 450
        repeat: false
        onTriggered: {
            if (worker.running || !cursor.pending) return
            cursor.pending = false
            worker.command = ["python3", Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/cursor_backend.py", cursor.options.cursorThemeEnabled ? "on" : "off", String(cursor.options.cursorThemeSize)]
            worker.running = true
        }
    }
    Process {
        id: worker
        stdout: StdioCollector { onStreamFinished: if (text.trim()) console.log(text.trim()) }
        stderr: StdioCollector { onStreamFinished: if (text.trim()) console.warn(text.trim()) }
        onExited: (exitCode, exitStatus) => {
            if (exitCode !== 0) console.warn("Minecraft cursor update failed", exitCode)
            if (cursor.pending) delay.restart()
        }
    }
}
