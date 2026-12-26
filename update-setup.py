#!/usr/bin/env python3
"""Crafting Table | Minecraft Native Shell, optional setup expansion.

From the repo run python3 update-setup.py check, then python3 update-setup.py install.
Restart the shell and open Options > Setup. Run python3 update-setup.py remove
to restore the old QML. Personal preferences and saved slots stay in options.ini.
"""
import json, os, re, shutil, sys, tempfile
from pathlib import Path

defaults = dict(topMenu=True, topCloseDelay=400, cornerMenu=True, worldsVisible=True,
                worldDots=True, inventoryButton=True, powerButton=True,
                hotbarOpacity=100, iconSize=34, hoverZoom=12, slotMotion=True,
                barTexture=True, selectionFrame=True, playerSize=13, edgeInset=16,
                menuMaterial=0, accentIndex=0, customAccent="#557c39",
                restoreWallpaper=True)

def patch(src):
    out = src.copy()
    def change(file, old, new):
        if out[file].count(old)!=1:
            raise SystemExit(f"Unsupported or modified {file}: {old[:55]}. No changes.")
        out[file]=out[file].replace(old,new)
    shell, panel, theme, bottom, top = names
    options = re.findall(r'property (?:bool|string|int) (\w+):',src[shell].split("id: mcOptions",1)[1].split("function openSettings",1)[0])
    if not {"darkTheme","soundVolume","widgetsEnabled","desktopRain"} <= set(options):
        raise SystemExit("Update the base shell first.")
    declarations=[]
    for key,val in dict(defaults,layoutA="",layoutB="",layoutC="").items():
        typ={bool:"bool",int:"int",str:"string"}[type(val)]
        declarations.append(f"property {typ} {key}: {json.dumps(val)}")
    change(shell,"id: mcOptions","id: mcOptions\n        "+"\n        ".join(declarations))
    change(shell,"function resetOptions() {","function resetOptions() { "+" ".join(
        f"mcOptions.{k} = {json.dumps(v)};" for k,v in defaults.items()))
    change(shell,"interval: 1500\n        running: true","interval: 1500\n        running: mcOptions.restoreWallpaper")
    change(shell,"id: dockContent","id: dockContent\n                    opacity: mcOptions.hotbarOpacity / 100")

    change(shell,'text: mcOptions.showPlayer ? (Quickshell.env("USER") || "Player") : ""\n                            font.family: mcFont.name; font.pixelSize: 13',
           'text: mcOptions.showPlayer ? (Quickshell.env("USER") || "Player") : ""\n                            font.family: mcFont.name; font.pixelSize: mcOptions.playerSize')
    change(shell,"id: bar\n","id: bar\n                        visible: mcOptions.barTexture\n")
    change(shell,'source: Qt.resolvedUrl("assets/hotbar_selection.png"); smooth: false\n                        width: 60',
        'visible: mcOptions.selectionFrame\n                        source: Qt.resolvedUrl("assets/hotbar_selection.png"); smooth: false\n                        width: 60')
    change(shell,'duration: 110; easing.type: Easing.OutCubic','duration: mcOptions.slotMotion ? 110 : 0; easing.type: Easing.OutCubic')
    change(shell,'width: 34; height: 34; source: dockSlot.', 'width: mcOptions.iconSize; height: width; source: dockSlot.')
    change(shell,'dockMouse.containsMouse ? 1.12 : 1','dockMouse.containsMouse ? 1 + mcOptions.hoverZoom / 100 : 1')
    change(top,"id: win\n","id: win\n                visible: tools.options.topMenu\n                onVisibleChanged: if (!visible) opened = false\n")
    change(top,"id: hide; interval: 400","id: hide; interval: tools.options.topCloseDelay")
    change(bottom,"ui.options.hotbarEnabled && availableWidth", "(ui.options.cornerMenu || ui.options.worldsVisible) && availableWidth")
    change(bottom,"ui.options.hotbarEnabled && ui.options.hudEnabled && ui.options.showHudClock", "ui.options.showHudClock")
    for side in ["left","right"]:
        change(bottom,"dockGap; "+side+": 16","dockGap; "+side+": ui.options.edgeInset")
    change(bottom,"width: parent.width; height: 28; spacing: 4","visible: ui.options.cornerMenu\n                        width: parent.width; height: 28; spacing: 4")
    change(bottom,"id: worlds;","id: worlds; visible: ui.options.worldsVisible;")
    for label,key in [("Power","powerButton"),("Inventory","inventoryButton")]:
        change(bottom,'label: "'+label+'";','visible: ui.options.'+key+'; label: "'+label+'";')
    out[bottom]=out[bottom].replace("visible: worldButton.occupied","visible: ui.options.worldDots && worldButton.occupied").replace("visible: worldButton.modelData !== 5","visible: ui.options.worldDots && worldButton.modelData !== 5")
    change(theme,'readonly property color panel: dark ? "#292929" : "#c6c6c6"', '''
    readonly property int material: options ? options.menuMaterial : 0
    readonly property color panel: (dark
        ? ["#292929","#26392d","#1c3342","#392736","#3c3024","#322946"]
        : ["#c6c6c6","#bdcfac","#b6d6e5","#e5bdc8","#dec598","#cbc0e6"])[material] || "#777777"
    readonly property int ore: options ? options.accentIndex : 0
    readonly property color oreColor: ore === 6 ? options.customAccent :
        ["#557c39","#17745b","#196e91","#963f38","#906216","#734699"][ore] || "#557c39"
''')
    change(theme,'selected: dark ? "#596d3f" : "#82965d"','selected: ore === 0 ? (dark ? "#596d3f" : "#82965d") : oreColor')
    change(theme,'hover: dark ? "#77778c" : "#9999bb"','hover: ore === 0 ? (dark ? "#77778c" : "#9999bb") : Qt.lighter(oreColor,1.22)')
    change(theme,'card: dark ? "#383838" : "#b0b0b0"','card: material ? (dark ? Qt.lighter(panel,1.22) : Qt.darker(panel,1.1)) : (dark ? "#383838" : "#b0b0b0")')
    change(panel,"property int page: 0","property int page: 11\n    readonly property var setupKeys: "+json.dumps(options+list(defaults))+LOGIC)
    change(panel,'{title:"Appearance",subtitle:"Choose a single theme for the entire Minecraft Shell",controls:[]}',PAGES)
    change(panel,'implicitHeight: 38; implicitWidth: 105','implicitHeight: 36; implicitWidth: 105')
    change(panel,'Layout.fillWidth: true; label: modelData.title; selected: settings.page === index','Layout.fillWidth: true; Layout.preferredHeight: Math.max(23, Math.min(37,(panel.height-202)/12)); label: modelData.title; selected: settings.page === index')
    change(panel,'BlockButton { label: "Done";', '''BlockButton { label: "Undo session"; enabled: settings.before !== ""; opacity: enabled ? 1 : 0.5; onClicked: settings.restore(settings.before) }
                    BlockButton { label: "Done";''')
    change(panel,'width: flick.width - 12; spacing: 7','width: flick.width - 12; spacing: 7\n'+PREVIEW)
    change(panel,'color: "#79a94b"','color: MinecraftTheme.oreColor')

    change(panel,'{key:"hotbarEnabled"', """{key:"iconSize",label:"App icon size",min:22,max:40,step:1,unit:" px"},
            {key:"hotbarOpacity",label:"Hotbar and HUD opacity",min:20,max:100,step:5,unit:"%"},
            {key:"hoverZoom",label:"Icon zoom on hover",min:0,max:25,step:1,unit:"%"},
            {key:"playerSize",label:"Player name size",min:10,max:19,step:1,unit:" px"},
            {key:"barTexture",label:"Hotbar background"},
            {key:"selectionFrame",label:"Selection frame"},
            {key:"slotMotion",label:"Slide selection frame"},
            {key:"hotbarEnabled" """.rstrip())
    change(panel,'{key:"showHudClock",label:"HUD clock"}','{key:"showHudClock",label:"Bottom-right clock and date"}')
    change(panel,'BlockButton { label: "Undo session";','''TextField {
                        id: finder
                        Layout.preferredWidth: 196
                        placeholderText: "Find a setting..."
                        selectByMouse: true
                        onTextChanged: flick.contentY = 0
                    }
                    BlockButton { label: "Clear"; visible: finder.text.length > 0; onClicked: finder.clear() }
                    BlockButton { label: "Undo session";''')
    change(panel,'settings.page = index;', 'finder.clear(); settings.page = index;')
    change(panel,'model: settings.pages[settings.page].controls','''model: {
                                        let term = finder.text.trim().toLowerCase()
                                        if (!term) return settings.pages[settings.page].controls
                                        let hits = []
                                        for (let group of settings.pages) {
                                            for (let item of group.controls) {
                                                let words = group.title+" "+item.label+" "+(item.desc || "")
                                                if (words.toLowerCase().includes(term)) hits.push(item)
                                            }
                                        }
                                        return hits
                                    }''')

    change(panel,'Repeater {\n                                    model: {','''Pixel {
                                    visible: finder.text.length > 0 && searchResults.count === 0
                                    text: "No matching toggles or sliders. Try another word."
                                    Layout.fillWidth: true; wrapMode: Text.WordWrap
                                }
                                Repeater {
                                    id: searchResults
                                    model: {''')
    change(panel,'text: settings.pages[settings.page].title;', 'text: finder.text.length ? "Search results" : settings.pages[settings.page].title;')
    change(panel,'text: settings.pages[settings.page].subtitle;', 'text: finder.text.length ? "Toggles and sliders from all categories" : settings.pages[settings.page].subtitle;')
    out[panel]=out[panel].replace("visible: settings.page ===", "visible: !finder.text.length && settings.page ===").replace("visible: settings.pages[settings.page].title", "visible: !finder.text.length && settings.pages[settings.page].title").replace("visible: settings.page !== 6", "visible: finder.text.length > 0 || settings.page !== 6").replace("!finder.text.length && settings.page === 11 || settings.page === 10","!finder.text.length && (settings.page === 11 || settings.page === 10)")
    change(bottom,"implicitHeight: 64","implicitHeight: ui.options.cornerMenu && ui.options.worldsVisible ? 64 : (ui.options.worldsVisible ? 32 : 28)")
    return out

LOGIC="""
    property string before: ""
    property string feedback: ""
    property string overwrite: ""
    function snapshot() {
        let data = {}
        for (let key of setupKeys) data[key] = options[key]
        return JSON.stringify(data)
    }
    function restore(raw) {
        try {
            let data = JSON.parse(raw)
            for (let key of setupKeys)
                if (typeof data[key] === typeof options[key]) options[key] = data[key]
            feedback = "Layout restored"
            overwrite = ""
        } catch(e) { feedback = "Could not read layout" }
    }
    onOpenedChanged: {
        if (opened) { finder.clear(); before = snapshot(); feedback = ""; overwrite = "" }
    }
    function saveSlot(key) {
        if (options[key] && overwrite !== key) {
            overwrite = key
            feedback = "Press Save " + key.slice(-1) + " again to replace that slot"
            return
        }
        options[key] = snapshot()
        overwrite = ""
        feedback = "Saved layout " + key.slice(-1)
    }
    function preset(i) {
        let o = options
        o.darkTheme = i === 1 || i === 3
        o.menuMaterial = [0,2,1,5][i]
        o.accentIndex = [0,2,1,5][i]
        o.hotbarEnabled = true
        o.hudEnabled = i !== 1
        o.desktopRain = i === 0 || i === 2
        o.widgetsEnabled = i !== 1
        o.desktopStats = i === 0
        o.worldsVisible = i !== 1
        o.cornerMenu = true
        o.showHudClock = i !== 1
        o.topMenu = i !== 1
        o.barTexture = i !== 1
        o.hotbarOpacity = i === 1 ? 85 : 100
        o.iconSize = [34,30,36,38][i]
        feedback = "Preset applied"
        overwrite = ""
    }
"""
PAGES="""{title:"Appearance",subtitle:"Choose a material and a highlight colour.",controls:[]},
        {title:"Setup",subtitle:"Choose a starting look or build your own. Changes save immediately.",controls:[
            {key:"topMenu",label:"Top game menu"},
            {key:"topCloseDelay",label:"Top menu closing delay",min:100,max:1500,step:50,unit:" ms"},
            {key:"cornerMenu",label:"Bottom-left shortcuts"},
            {key:"inventoryButton",label:"Inventory shortcut"},
            {key:"powerButton",label:"Power shortcut"},
            {key:"worldsVisible",label:"Workspace row"},
            {key:"worldDots",label:"Occupied workspace markers"},
            
            {key:"edgeInset",label:"Corner spacing",min:0,max:50,step:2,unit:" px"},
            {key:"restoreWallpaper",label:"Restore wallpaper at startup"}]}"""
PREVIEW="""
ColumnLayout {
    visible: settings.page === 11 || settings.page === 10
    Layout.fillWidth: true
    spacing: 8
    Rectangle {
        id: scene
        Layout.fillWidth: true
        implicitHeight: 144
        clip: true
        color: settings.options.darkTheme ? "#18243e" : "#7ab1dc"
        Rectangle { x: 28; y: 17; width: 23; height: 23; color: settings.options.darkTheme ? "#d6e4ff" : "#fff3b7" }
        Repeater {
            model: 36
            delegate: Rectangle {
                required property int index
                width: Math.ceil(scene.width/36)
                x: index * scene.width/36
                height: 40 + Math.round(2*Math.cos(index/3)+Math.sin(index*1.6))*6
                anchors.bottom: parent.bottom
                color: settings.options.darkTheme ? "#302934" : "#755039"
                Rectangle { width: parent.width; height: 9; color: settings.options.darkTheme ? "#355842" : "#63913e" }
            }
        }
        Repeater {
            model: settings.options.desktopRain ? 53 : 0
            delegate: Rectangle {
                required property int index
                x: ((index*79)%101)/101*scene.width
                y: (index*43)%138
                width: 2; height: 8; color: "#708fcfff"
            }
        }
        Pixel {
            visible: settings.options.widgetsEnabled && settings.options.desktopClock
            anchors.right: parent.right; anchors.rightMargin: 18; y: 12
            text: settings.options.clock24h ? "16:20" : "4:20 PM"
            font.pixelSize: settings.options.clockSize/2
            color: "white"; style: Text.Outline; styleColor: "#252525"
        }
        Rectangle {
            visible: settings.options.topMenu
            anchors.horizontalCenter: parent.horizontalCenter
            width: 124; height: 19; color: MinecraftTheme.panel
            border.width: 2
            Pixel { anchors.centerIn: parent; text: "Game Menu"; font.pixelSize: 11 }
        }
        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom; anchors.bottomMargin: 6 + settings.options.dockGap/2
            visible: settings.options.hotbarEnabled
            opacity: settings.options.hotbarOpacity/100
            spacing: 3
            Pixel {
                visible: settings.options.hudEnabled && settings.options.showHearts
                text: "♥ ♥ ♥ ♥ ♥"; color: "#ff5148"; font.family: "sans-serif"; style: Text.Outline; styleColor: "#341516"
            }
            Row {
                Repeater {
                    model: 9
                    delegate: Rectangle {
                        required property int index
                        width: 24; height: 24
                        color: settings.options.barTexture ? "#ba333333" : "transparent"
                        border.width: index===2 && settings.options.selectionFrame ? 3 : (settings.options.barTexture ? 1 : 0)
                        border.color: index===2 && settings.options.selectionFrame ? "white" : "#999999"
                        Rectangle {
                            anchors.centerIn: parent; width: settings.options.iconSize/3; height: width
                            color: ["#6bc6c8","#c38550",MinecraftTheme.oreColor,"#f7d367","#78ab57"][index%5]
                            border.color: "#402c21"
                        }
                    }
                }
            }
        }
        Pixel { visible: settings.options.worldsVisible; x: 12; y: 113; text: "1  2  3"; color: "white" }
        Rectangle { anchors.fill: parent; color: "transparent"; border.width: 3; border.color: MinecraftTheme.edge }
    }
    RowLayout {
        Layout.fillWidth: true
        Repeater {
            model: ["Survival","Minimal","Forest","End"]
            delegate: BlockButton {
                required property string modelData
                required property int index
                Layout.fillWidth: true; label: modelData
                onClicked: settings.preset(index)
            }
        }
    }
    RowLayout {
        Layout.fillWidth: true
        Repeater {
            model: ["Stone","Moss","Ice","Cherry","Oak","Amethyst"]
            delegate: BlockButton {
                required property string modelData
                required property int index
                Layout.fillWidth: true; implicitWidth: 70; label: modelData
                selected: settings.options.menuMaterial === index
                onClicked: settings.options.menuMaterial = index
            }
        }
    }
    RowLayout {
        Layout.fillWidth: true
        Pixel { text: "Accent" }
        Repeater {
            model: ["#557c39","#17745b","#196e91","#963f38","#906216","#734699"]
            delegate: Rectangle {
                required property string modelData
                required property int index
                implicitWidth: 32; implicitHeight: 32; color: modelData
                border.width: settings.options.accentIndex===index ? 4 : 2
                border.color: settings.options.accentIndex===index ? "white" : "#262626"
                MouseArea { anchors.fill: parent; onClicked: settings.options.accentIndex = parent.index }
            }
        }
        TextField {
            id: hexInput
            Layout.fillWidth: true; Layout.minimumWidth: 88
            placeholderText: settings.options.customAccent
            maximumLength: 7
            validator: RegularExpressionValidator { regularExpression: /#[0-9a-fA-F]{6}/ }
            onAccepted: if (acceptableInput) { settings.options.customAccent = text; settings.options.accentIndex = 6; clear() }
        }
        BlockButton {
            label: "Custom"; selected: settings.options.accentIndex===6
            enabled: !hexInput.text || hexInput.acceptableInput
            onClicked: {
                if (hexInput.text) settings.options.customAccent = hexInput.text
                settings.options.accentIndex = 6
                hexInput.clear()
            }
        }
    }
    Pixel { text: "Saved layouts"; color: MinecraftTheme.heading; font.pixelSize: 16 }
    RowLayout {
        Layout.fillWidth: true
        Repeater {
            model: ["A","B","C"]
            delegate: RowLayout {
                id: slot
                required property string modelData
                readonly property string slotKey: "layout"+modelData
                Layout.fillWidth: true
                BlockButton { implicitWidth: 76; Layout.fillWidth: true; label: "Save "+slot.modelData; onClicked: settings.saveSlot(slot.slotKey) }
                BlockButton {
                    implicitWidth: 76; Layout.fillWidth: true
                    label: "Load "+slot.modelData
                    enabled: !!settings.options[slot.slotKey]; opacity: enabled ? 1 : 0.45
                    onClicked: settings.restore(settings.options[slot.slotKey])
                }
            }
        }
    }
    Pixel { text: settings.feedback || "Layouts include shell preferences. Pins, wallpaper files and display settings stay separate."; Layout.fillWidth: true; wrapMode: Text.WordWrap; font.pixelSize: 12 }
}
"""
names=["shell.qml","MinecraftSettingsPanel.qml","MinecraftTheme.qml","MinecraftBottomUi.qml","MinecraftTopTools.qml"]
def apply(folder, mode):
    state=folder/".craft-setup-v1"
    files={n:(folder/n).read_text() for n in names}
    if mode=="remove":
        if not state.is_dir(): raise SystemExit("No backup found.")
        for n in names:
            if files[n]!=(state/("installed-"+n)).read_text():
                raise SystemExit(f"{n} changed since setup. Merge manually from {state}.")
        result={n:(state/n).read_text() for n in names}
    else:
        if state.exists(): raise SystemExit("Setup is already installed. Open Options > Setup.")
        result=patch(files)
        if mode=="check":
            print("Compatible file layout. Nothing changed.")
            return
        state.mkdir(mode=0o700)
        for n in names:
            shutil.copy2(folder/n,state/n)
            (state/("installed-"+n)).write_text(result[n])
        if (folder/"options.ini").is_file(): shutil.copy2(folder/"options.ini",state/"options.ini")
    def write(n, text):
        with tempfile.NamedTemporaryFile(mode="w",dir=folder,delete=False) as t:
            t.write(text)
        shutil.copymode(folder/n,t.name)
        os.replace(t.name,folder/n)
    try:
        for n in names[1:]+names[:1]: write(n,result[n])
    except BaseException:
        for n in names: write(n,files[n])
        raise
    if mode=="remove":
        state.rename(folder/(".craft-previous-"+str(os.getpid())))
    print("Done. Start Minecraft Shell.")
if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("check","install","remove"):
        raise SystemExit(__doc__)
    apply(Path.home()/".config/quickshell/minecraft-native",sys.argv[1])
