pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

Singleton {
    id: hub
    property var options: null
    readonly property var keys: ({"notification":"soundNotification","charge":"soundCharge","unplug":"soundUnplug","lowBattery":"soundLowBattery","click":"soundClick","open":"soundOpen","close":"soundClose","launch":"soundLaunch","equip":"soundEquip","world":"soundWorld","emoji":"soundEmoji","volume":"soundVolumeFeedback","brightness":"soundBrightness","success":"soundSuccess","capture":"soundCapture"})
    property var lastPlayed: ({})
    readonly property var clickEvents: ["click", "open", "close", "launch", "equip", "world", "emoji", "volume", "brightness", "capture"]
    property double lastUiClick: 0
    property var powerState: null
    readonly property string backend: decodeURIComponent(Qt.resolvedUrl("sound_backend.py").toString().replace(/^file:\/\//, ""))
    readonly property bool powerEnabled: !!options && !options.soundMuted && options.soundVolume > 0 && (options.soundCharge || options.soundUnplug || options.soundLowBattery)
    function stopAll() {
        for (const p of [voice0,voice1,voice2,voice3]) if (p.running) p.running = false;
    }
    function play(event) {
        if (!options || options.soundMuted || options.soundVolume <= 0 || !keys[event] || !options[keys[event]]) return;
        const now = Date.now();
        const uiClick = clickEvents.includes(event);
        if (uiClick && now - lastUiClick < 100) return;
        const minimum = event === "notification" ? 1400 : event === "volume" || event === "brightness" ? 180 : event === "click" ? 45 : 120;
        if (lastPlayed[event] !== undefined && now - lastPlayed[event] < minimum) return;
        const players = event === "notification" || event === "lowBattery" || event === "charge" || event === "unplug" ? [voice3,voice2,voice1,voice0] : [voice0,voice1,voice2];
        const p = players.find(v => !v.running);
        if (!p) return;
        lastPlayed[event] = now;
        if (uiClick) lastUiClick = now;
        p.command = ["python3", backend, "play", event, String(options.soundVolume)];
        p.running = true;
    }
    function samplePower() { if (powerEnabled && !powerPoll.running) powerPoll.running = true; }
    function updatePower(state) {
        if (!powerEnabled) return;
        const before = powerState;
        powerState = state;
        if (!before || before.ac === null || state.ac === null) return;
        if (before.ac !== state.ac) play(state.ac ? "charge" : "unplug");
        if (!state.ac && state.percent !== null && state.percent <= 15 && (before.ac || (before.percent !== null && before.percent > 15))) play("lowBattery");
    }
    onPowerEnabledChanged: { powerState = null; if (powerEnabled) Qt.callLater(() => hub.samplePower()); }
    Connections {
        target: hub.options
        function onSoundMutedChanged() { if (hub.options.soundMuted) hub.stopAll(); }
        function onSoundVolumeChanged() { if (hub.options.soundVolume === 0) hub.stopAll(); }
    }
    Process { id: voice0 }
    Process { id: voice1 }
    Process { id: voice2 }
    Process { id: voice3 }
    Process {
        id: powerPoll
        command: ["python3", hub.backend, "power"]
        stdout: StdioCollector { onStreamFinished: { try { hub.updatePower(JSON.parse(text)); } catch (e) {} } }
    }
    Timer { interval: 4000; repeat: true; running: hub.powerEnabled; onTriggered: hub.samplePower() }
    Component.onCompleted: samplePower()
}
