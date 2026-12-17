// MINECRAFT GLOBAL THEME V1
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Quickshell
import Quickshell.Io

ColumnLayout {
    id: view
    property bool activePage: false
    property var monitors: []
    property int selected: 0
    property real zoom: 0.1
    property real originX: 0
    property real originY: 0
    property string status: ""
    property bool pending: false
    property int seconds: 0
    property string backend: Quickshell.env("HOME") + "/.config/quickshell/minecraft-native/display_backend.py"
    readonly property var current: monitors[selected] || null
    FontLoader { id: fontLoader; source: Qt.resolvedUrl("assets/font/Minecraft.otf") }
    function call(args) {
        if (job.running) return
        job.command = ["python3",backend].concat(args); job.running = true
    }
    function refresh() { if (!pending) call(["read"]) }
    onActivePageChanged: if (activePage && !pending) refresh()
    function dims(m) {
        let match = /^(\d+)x(\d+)@/.exec(m.mode)
        let w = match ? Number(match[1]) : m.width
        let h = match ? Number(match[2]) : m.height
        return m.transform % 2 ? [Math.round(h/m.scale),Math.round(w/m.scale)] : [Math.round(w/m.scale),Math.round(h/m.scale)]
    }
    function fit() {
        if (!monitors.length || canvas.width < 1) return
        let x1=Infinity,y1=Infinity,x2=-Infinity,y2=-Infinity
        for (let m of monitors) { let d=dims(m); x1=Math.min(x1,m.x);y1=Math.min(y1,m.y);x2=Math.max(x2,m.x+d[0]);y2=Math.max(y2,m.y+d[1]) }
        zoom=Math.min((canvas.width-48)/Math.max(1,x2-x1),(canvas.height-48)/Math.max(1,y2-y1),0.2)*0.82
        zoom=Math.max(0.005,zoom)
        originX=(canvas.width-(x2-x1)*zoom)/2-x1*zoom
        originY=(canvas.height-(y2-y1)*zoom)/2-y1*zoom
    }
    function change(i,key,value) {
        let a=monitors.slice(); let m=Object.assign({},a[i]); m[key]=value; a[i]=m; monitors=a
    }
    function drop(i,x,y) {
        let a=monitors.slice(); let m=Object.assign({},a[i]); let d=dims(m)
        let bestX=80,bestY=80,nx=x,ny=y
        for (let j=0;j<a.length;j++) if(j!==i) {
            let o=a[j], od=dims(o)
            for(let edge of [o.x-d[0],o.x,o.x+od[0]-d[0],o.x+od[0]]) if(Math.abs(x-edge)<bestX) {bestX=Math.abs(x-edge);nx=edge}
            for(let edge of [o.y-d[1],o.y,o.y+od[1]-d[1],o.y+od[1]]) if(Math.abs(y-edge)<bestY) {bestY=Math.abs(y-edge);ny=edge}
        }
        m.x=Math.round(nx);m.y=Math.round(ny);a[i]=m;monitors=a
    }
    Process {
        id: job
        stdout: StdioCollector { onStreamFinished: {
            try {
                let r=JSON.parse(text); view.status=r.message || ""
                if (r.monitors) { view.monitors=r.monitors; view.selected=Math.min(view.selected,Math.max(0,r.monitors.length-1));view.fit() }
                if (r.pending !== undefined) {view.pending=r.pending;view.seconds=r.seconds || 0}
            } catch(e) {view.status="Could not read display settings: "+e}
        } }
    }
    Timer { interval: 1000; repeat: true; running: view.pending; onTriggered: { if(view.seconds>0) view.seconds--; else view.call(["status"]) } }
    component Pixel: Text { font.family: fontLoader.status===FontLoader.Ready?fontLoader.name:"monospace"; font.pixelSize: 13; color: MinecraftTheme.text; textFormat: Text.PlainText }
    component ButtonMC: Rectangle {
        id: b; property string label: ""; signal clicked(); implicitHeight: 34; implicitWidth: 105
        color: !enabled?"#353535":mouse.containsMouse?MinecraftTheme.hover:MinecraftTheme.button; border.width: 2; border.color: "#171717"
        Pixel { anchors.fill: parent; anchors.margins: 5; text: b.label; color: MinecraftTheme.buttonText; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter; fontSizeMode: Text.Fit; minimumPixelSize: 10 }
        MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onClicked: { MinecraftSoundHub.play("click"); b.clicked() } }
    }
    Rectangle {
        id: canvas; Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumHeight: 155; Layout.preferredHeight: 245
        color: MinecraftTheme.field; border.color: "#666666"; border.width: 2; clip: true
        onWidthChanged: view.fit(); onHeightChanged: view.fit()
        Repeater {
            model: view.monitors
            Rectangle {
                id: tile; required property int index; required property var modelData
                property real px: 0; property real py: 0
                x: drag.pressed ? px : view.originX+modelData.x*view.zoom
                y: drag.pressed ? py : view.originY+modelData.y*view.zoom
                width: Math.max(12,view.dims(modelData)[0]*view.zoom); height: Math.max(12,view.dims(modelData)[1]*view.zoom)
                color: view.selected===index?"#536d37":"#384b33"; border.width: 2; border.color: view.selected===index?"#c2e78f":"#849477"
                Pixel { anchors.centerIn: parent; width: parent.width-6; height: parent.height-6; color: MinecraftTheme.buttonText; text: tile.modelData.name+"\n"+tile.modelData.mode; wrapMode: Text.WrapAnywhere; fontSizeMode: Text.Fit; minimumPixelSize: 8; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                MouseArea {
                    id: drag; anchors.fill: parent; enabled: !view.pending && !job.running; preventStealing: true; cursorShape: Qt.SizeAllCursor
                    property real dx: 0; property real dy: 0
                    onPressed: m => { tile.px=tile.x;tile.py=tile.y;dx=m.x;dy=m.y;view.selected=tile.index }
                    onPositionChanged: m => { if(pressed) {let p=mapToItem(canvas,m.x,m.y);tile.px=Math.max(0,Math.min(canvas.width-tile.width,p.x-dx));tile.py=Math.max(0,Math.min(canvas.height-tile.height,p.y-dy))} }
                    onReleased: m => view.drop(tile.index,(tile.px-view.originX)/view.zoom,(tile.py-view.originY)/view.zoom)
                }
            }
        }
    }
    RowLayout { Layout.fillWidth: true
        Pixel { Layout.fillWidth: true; text: "Drag screens to arrange. Edges snap together."; wrapMode: Text.WordWrap; color: MinecraftTheme.muted }
        ButtonMC { label: "Fit"; enabled: !view.pending; onClicked: view.fit() }
        ButtonMC { label: "Reload"; enabled: !view.pending && !job.running; onClicked: view.refresh() }
    }
    GridLayout {
        columns: 2; Layout.fillWidth: true; visible: !!view.current; enabled: !view.pending && !job.running
        Pixel { text: "Selected screen" }
        ComboBox { palette.base: MinecraftTheme.field; palette.text: MinecraftTheme.text; palette.window: MinecraftTheme.panel; palette.windowText: MinecraftTheme.text; palette.button: MinecraftTheme.button; palette.buttonText: MinecraftTheme.buttonText; Layout.fillWidth: true; model: view.monitors.map(m=>m.name); currentIndex: view.selected; onActivated: i=>view.selected=i }
        Pixel { text: "Resolution / refresh" }
        ComboBox { palette.base: MinecraftTheme.field; palette.text: MinecraftTheme.text; palette.window: MinecraftTheme.panel; palette.windowText: MinecraftTheme.text; palette.button: MinecraftTheme.button; palette.buttonText: MinecraftTheme.buttonText; Layout.fillWidth: true; model: view.current ? view.current.modes : []; currentIndex: view.current?model.indexOf(view.current.mode):-1; onActivated: i=>{view.change(view.selected,"mode",model[i]);view.fit()} }
        Pixel { text: "Display scale" }
        ComboBox { palette.base: MinecraftTheme.field; palette.text: MinecraftTheme.text; palette.window: MinecraftTheme.panel; palette.windowText: MinecraftTheme.text; palette.button: MinecraftTheme.button; palette.buttonText: MinecraftTheme.buttonText; Layout.fillWidth: true; model: view.current ? Array.from(new Set([1,1.25,1.5,1.75,2,view.current.scale])).sort((a,b)=>a-b) : []; currentIndex: view.current?model.indexOf(view.current.scale):-1; onActivated: i=>{view.change(view.selected,"scale",model[i]);view.fit()} }
        Pixel { text: "Rotation / flip" }
        ComboBox { palette.base: MinecraftTheme.field; palette.text: MinecraftTheme.text; palette.window: MinecraftTheme.panel; palette.windowText: MinecraftTheme.text; palette.button: MinecraftTheme.button; palette.buttonText: MinecraftTheme.buttonText; Layout.fillWidth: true; model: ["Normal","90°","180°","270°","Flipped","Flipped 90°","Flipped 180°","Flipped 270°"]; currentIndex: view.current?view.current.transform:0; onActivated: i=>{view.change(view.selected,"transform",i);view.fit()} }
    }
    Pixel { Layout.fillWidth: true; wrapMode: Text.WordWrap; color: MinecraftTheme.heading; text: view.pending ? "Keep these settings? Reverting in "+view.seconds+" seconds." : (view.status || "Changes are tested before being saved.") }
    RowLayout { Layout.fillWidth: true
        ButtonMC { Layout.fillWidth: true; label: view.pending?"Revert":"Discard changes"; enabled: !job.running; onClicked: view.pending?view.call(["revert"]):view.refresh() }
        ButtonMC { Layout.fillWidth: true; label: view.pending?"Keep & save":"Test display changes"; enabled: !job.running && view.monitors.length>0; onClicked: view.pending?view.call(["keep"]):view.call(["test",JSON.stringify(view.monitors)]) }
    }
}
