#!/usr/bin/env python3
"""Minecraft Native Shell sound effects. Run as the desktop user, not root."""
import argparse, math, os, random, re, shutil, struct, subprocess, sys, tempfile, time, wave
from pathlib import Path

REPO = 'https://github.com/adilsongrima1-beep/minecraft-native-shell.git'
EVENTS = [
 ('notification','Achievement notification', 'Play a chime when a new notification appears.'),
 ('charge','Charger connected','Play when AC power is connected.'),
 ('unplug','Charger disconnected','Play when switching to battery power.'),
 ('lowBattery','Low battery','Warn once when battery falls to 15% while unplugged.'),
 ('click','Classic UI clicks','Short clicks on shell buttons.'),
 ('open','Open menus','Opening the inventory, settings, tools, tray or emoji picker.'),
 ('close','Close menus','Closing a shell menu, including Escape.'),
 ('launch','Launch apps','When launching an application from the inventory or hotbar.'),
 ('equip','Equip items','When pinning or clearing a hotbar slot.'),
 ('world','Switch worlds','When selecting a workspace button.'),
 ('emoji','Emoji and GIF selection','When selecting an emoji or GIF.'),
 ('volume','Volume changes','A quiet tick after a volume change.'),
 ('brightness','Brightness changes','A soft tick when display brightness changes.'),
 ('success','Saved / copied','When notes, clipboard or wallpaper actions succeed.'),
 ('capture','Screenshot','When requesting a screenshot from the Game Menu.'),
]
KEYS = {name:'sound'+name[0].upper()+name[1:] for name,_,_ in EVENTS}
# Keep the numeric master volume distinct from the volume-change toggle.
KEYS['volume'] = 'soundVolumeFeedback'
assert 'soundVolume' not in KEYS.values() and len(set(KEYS.values())) == len(KEYS)
HUB = r'''pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

Singleton {
    id: hub
    property var options: null
    readonly property var keys: (__KEYS__)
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
'''
import json
HUB = HUB.replace('__KEYS__',json.dumps(KEYS,separators=(',',':')))
BACKEND = r'''#!/usr/bin/env python3
"""Read AC state and play short, bounded-volume local sound files."""
import json, os, shutil, sys
from pathlib import Path
EVENTS = __EVENTS__

def power(root=Path('/sys/class/power_supply')):
    def read(p):
        try: return p.read_text().strip()
        except OSError: return ''
    online=[]; batteries=[]; states=[]
    for p in root.glob('*'):
        kind=read(p/'type')
        if kind=='Battery' and read(p/'scope')!='Device' and read(p/'present')!='0':
            try: batteries.append(max(0,min(100,int(read(p/'capacity')))))
            except ValueError: pass
            states.append(read(p/'status'))
        elif kind in ('Mains','USB','USB_C','USB_PD','USB_PD_DRP','Wireless') and read(p/'scope')!='Device':
            value=read(p/'online')
            if value in ('0','1'): online.append(value=='1')
    ac=any(online) if online else (True if 'Charging' in states else False if 'Discharging' in states else None)
    # A machine without a system battery should not produce charger events.
    if not states: ac=None
    return {'ac':ac,'percent':min(batteries) if batteries else None}

def play(event,volume):
    if event not in EVENTS: return 2
    try: vol=max(0,min(100,int(volume)))
    except ValueError: return 2
    if not vol: return 0
    sample='click' if event in ('click','open','close','launch','equip','world','emoji','volume','brightness','capture') else event
    p=Path(__file__).resolve().parent/'assets/sounds'/ (sample+'.wav')
    override=Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))/'minecraft-native/sounds'/ (sample+'.ogg')
    if override.is_file(): p=override
    if not p.is_file(): return 1
    exe=shutil.which('paplay')
    if not exe: return 0
    os.execv(exe,[exe,'--client-name=Minecraft Shell','--volume='+str(round(vol*65536/100)),str(p)])

if __name__=='__main__':
    if sys.argv[1:]==['power']: print(json.dumps(power()))
    elif len(sys.argv)==4 and sys.argv[1]=='play': sys.exit(play(sys.argv[2],sys.argv[3]))
    else: sys.exit(2)
'''.replace('__EVENTS__',repr(tuple(KEYS)))

# Original synthesis, not sampled from Minecraft or other copyrighted recordings.
RATE=24000
NOTES={
 'notification':[(0,523.25,.22,.50),(.11,659.25,.24,.45),(.23,783.99,.32,.46),(.37,1046.50,.45,.39),(.37,659.25,.36,.22)],
 'charge':[(0,392,.15,.44),(.10,587.33,.19,.48),(.23,783.99,.26,.42)],
 'unplug':[(0,659.25,.16,.41),(.12,440,.18,.41),(.24,293.66,.24,.35)],
 'lowBattery':[(0,293.66,.18,.43),(.25,220,.28,.43)],
 'click':[(0,820,.065,.40)],
 'open':[(0,196,.12,.34),(.065,293.66,.12,.28)],
 'close':[(0,293.66,.09,.30),(.065,196,.12,.28)],
 'launch':[(0,392,.11,.35),(.07,523.25,.15,.35)],
 'equip':[(0,310,.09,.36),(.06,622,.12,.37)],
 'world':[(0,180,.11,.34),(.07,270,.12,.24)],
 'emoji':[(0,660,.10,.36),(.055,880,.13,.30)],
 'volume':[(0,540,.065,.24)],
 'brightness':[(0,880,.085,.21)],
 'success':[(0,523.25,.13,.35),(.10,783.99,.21,.32)],
 'capture':[(0,1200,.045,.28),(.048,620,.07,.28)],
}
def sound_bytes(event):
    import io
    notes=NOTES[event]; count=int((max(start+dur for start,_,dur,_ in notes)+.02)*RATE)
    samples=[0.0]*count; rng=random.Random(526+list(NOTES).index(event))
    for start,f,dur,amp in notes:
        starti=int(start*RATE); length=int(dur*RATE)
        for i in range(length):
            t=i/RATE; q=t/dur; env=min(1,t/.003)*min(1,(dur-t)/.012)*math.exp(-3.8*q)
            phase=2*math.pi*f*t
            if event in ('click','capture','world','volume'):
                value=.48*math.sin(phase*(1-.18*q))+.22*math.sin(phase*2.07)+.30*rng.uniform(-1,1)*math.exp(-7*q)
            else:
                value=.68*math.sin(phase)+.20*math.sin(phase*2.01)+.12*math.sin(phase*3.02)
            samples[starti+i]+=amp*env*value
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h',round(max(-.85,min(.85,v))*32767)) for v in samples))
    return out.getvalue()

# Targeted modifications to the published v1.1 QML. Every required anchor must be found before writing.
def plan(base):
    changes={}
    def read(name):
        p=base/name
        if name not in changes:
            if not p.is_file() or p.is_symlink(): raise ValueError('Missing regular file: '+str(p))
            changes[name]=p.read_text(encoding='utf-8')
        return changes[name]
    def edit(name,old,new,optional=False):
        s=read(name)
        if new in s: return
        n=s.count(old)
        if n!=1:
            if optional and not n: return
            raise ValueError(f'{name}: expected one match for {old!r}; found {n}')
        changes[name]=s.replace(old,new,1)
    def all_edit(name,old,new):
        s=read(name)
        if new in s and old not in s: return
        if old not in s: raise ValueError(f'{name}: missing {old!r}')
        changes[name]=s.replace(old,new)
    def click(name, expression):
        edit(name,expression,expression.split(':',1)[0]+': { MinecraftSoundHub.play("click"); '+expression.split(':',1)[1].strip()+' }')
    root='shell.qml'; settings='MinecraftSettingsPanel.qml'
    # Migrate the first installer, which accidentally declared soundVolume twice.
    old_root=read(root)
    old_settings=read(settings)
    if 'property bool soundVolume: true' in old_root:
        edit(root,'property bool soundVolume: true','property bool soundVolumeFeedback: true')
        edit(root,'mcOptions.soundVolume = true;', 'mcOptions.soundVolumeFeedback = true;')
        edit(settings,'"key":"soundVolume","label":"Volume changes"','"key":"soundVolumeFeedback","label":"Volume changes"')
    old_preview='onClicked: { let k = entry.opt.key.slice(5); MinecraftSoundHub.play(k.charAt(0).toLowerCase() + k.slice(1)) }'
    new_preview='onClicked: { let event = Object.keys(MinecraftSoundHub.keys).find(k => MinecraftSoundHub.keys[k] === entry.opt.key); if (event) MinecraftSoundHub.play(event) }'
    if old_preview in read(settings):
        edit(settings,old_preview,new_preview)
    props='        property bool soundMuted: false\n        property int soundVolume: 35\n'+''.join(f'        property bool {key}: true\n' for key in KEYS.values())
    edit(root,'        property bool hotbarEnabled: true',props+'        property bool hotbarEnabled: true')
    edit(root,'    id: root\n','    id: root\n    Binding { target: MinecraftSoundHub; property: "options"; value: mcOptions }\n    onInventoryOpenChanged: MinecraftSoundHub.play(inventoryOpen ? "open" : "close")\n    onSettingsOpenChanged: MinecraftSoundHub.play(settingsOpen ? "open" : "close")\n')
    reset='mcOptions.soundMuted = false; mcOptions.soundVolume = 35; '+''.join(f'mcOptions.{key} = true; ' for key in KEYS.values())
    edit(root,'function resetOptions() { ','function resetOptions() { '+reset)
    click(root,'onClicked: b.clicked()')
    click(root,'onClicked: root.toggleInventory(dock.screen)')
    edit(root,'    function launch(a) {\n        if (!a) return;','    function launch(a) {\n        if (!a) return;\n        MinecraftSoundHub.play("launch");')
    edit(root,'    function setPin(i, appId) {','    function setPin(i, appId) {\n        MinecraftSoundHub.play("equip");')
    # Hotbar pin selection and clearing; semantic launch/equip sounds cover other item clicks.
    edit(root,'onClicked: mouse => { root.selectedSlot = bottomSlot.index;', 'onClicked: mouse => { MinecraftSoundHub.play("click"); root.selectedSlot = bottomSlot.index;')
    # Settings model uses existing toggle/slider widgets. Keep page indices unchanged.
    page='        {title:"Sound Effects",subtitle:"Minecraft desktop audio. Mute all temporarily without losing your choices.",controls:[\n            {key:"soundMuted",label:"Mute all sounds",desc:"Master mute. Your individual sound choices are preserved."},\n            {key:"soundVolume",label:"Sound volume",min:0,max:100,step:5,unit:"%"},\n'+',\n'.join('            '+json.dumps({'key':KEYS[name],'label':label,'desc':desc},ensure_ascii=False,separators=(',',':')) for name,label,desc in EVENTS)+'\n        ]}'
    edit(settings,'\n    ]\n    component Pixel:',',\n'+page+'\n    ]\n    component Pixel:')
    edit(settings,'onClicked: b.clicked()','onClicked: { if (b.enabled) { MinecraftSoundHub.play("click"); b.clicked() } }')
    # Dedicated master buttons and individual previews, with the existing controls underneath.
    edit(settings,'                                Repeater {\n                                    model: settings.pages[settings.page].controls','''                                RowLayout {
                                    visible: settings.pages[settings.page].title === "Sound Effects"
                                    Layout.fillWidth: true
                                    BlockButton { label: "Mute All"; selected: settings.options.soundMuted; Layout.fillWidth: true; onClicked: settings.options.soundMuted = true }
                                    BlockButton { label: "Unmute All"; selected: !settings.options.soundMuted; Layout.fillWidth: true; onClicked: settings.options.soundMuted = false }
                                }
                                Repeater {
                                    model: settings.pages[settings.page].controls''')
    edit(settings,'                                                Pixel { visible: !entry.isToggle; text: String(settings.options[entry.opt.key])', '''                                                BlockButton {
                                                    visible: settings.pages[settings.page].title === "Sound Effects" && entry.isToggle && entry.opt.key !== "soundMuted"
                                                    Layout.preferredWidth: 75; Layout.preferredHeight: 30
                                                    label: "Test"; enabled: !settings.options.soundMuted && !!settings.options[entry.opt.key]
                                                    onClicked: { let event = Object.keys(MinecraftSoundHub.keys).find(k => MinecraftSoundHub.keys[k] === entry.opt.key); if (event) MinecraftSoundHub.play(event) }
                                                }
                                                Pixel { visible: !entry.isToggle; text: String(settings.options[entry.opt.key])''')
    n='MinecraftNotifications.qml'
    edit(n,'onNotification: n => { service.remember(n); n.tracked = service.options.notificationsEnabled }','onNotification: n => { service.remember(n); n.tracked = service.options.notificationsEnabled; if (service.options.notificationsEnabled) MinecraftSoundHub.play("notification"); }')
    click(n,'onClicked: toast.note.dismiss()')
    n='MinecraftBottomUi.qml'; click(n,'onClicked: stone.clicked()'); edit(n,'function switchWorld(n) {','function switchWorld(n) {\n                    MinecraftSoundHub.play("world");')
    n='MinecraftTopTools.qml'; click(n,'onTapped: stone.clicked()'); edit(n,'onOpenedChanged: if (opened) refresh()','onOpenedChanged: { if (opened) refresh(); MinecraftSoundHub.play(opened ? "open" : "close"); }')
    edit(n,'if (win.pending === "capture") win.action(', 'if (win.pending === "capture") { MinecraftSoundHub.play("capture"); win.action(')
    # Close the extra JS block around the capture action.
    edit(n,'"/.config/quickshell/minecraft-native/top_tools_backend.py", "capture"])','"/.config/quickshell/minecraft-native/top_tools_backend.py", "capture"]) }')
    n='MinecraftControlCenter.qml'; click(n,'onTapped: button.clicked()'); edit(n,'onOpenedChanged: if (opened) refresh()','onOpenedChanged: { if (opened) refresh(); MinecraftSoundHub.play(opened ? "open" : "close"); }')
    n='MinecraftEssentials.qml'; click(n,'onClicked: b.clicked()'); edit(n,'    property bool opened: false','    property bool opened: false\n    onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")')
    edit(n,'let r=JSON.parse(text); tools.status=r.message || "Done"','let r=JSON.parse(text); tools.status=r.message || "Done"; if (r.ok && ["notes-save","clipboard-write","clipboard-read","wallpaper-original","wallpaper-choose","power-set"].includes(r.op)) MinecraftSoundHub.play("success")')
    n='MinecraftSystemTray.qml'; click(n,'onClicked: stone.clicked()'); edit(n,'onOpenedChanged: { if (opened) refresh(); else pending = null }','onOpenedChanged: { if (opened) refresh(); else pending = null; MinecraftSoundHub.play(opened ? "open" : "close"); }')
    n='MinecraftEmojiPicker.qml'; click(n,'onClicked: b.clicked()'); edit(n,'    property bool opened: false','    property bool opened: false\n    onOpenedChanged: MinecraftSoundHub.play(opened ? "open" : "close")')
    edit(n,'    function copy(value) {','    function copy(value) {\n        MinecraftSoundHub.play("emoji");')
    n='MinecraftDisplaySettings.qml'; click(n,'onClicked: b.clicked()')
    n='MinecraftOsd.qml'; edit(n,'onTriggered: osd.popup("Volume", osd.volumeValue, osd.volumeMuted)','onTriggered: { MinecraftSoundHub.play("volume"); osd.popup("Volume", osd.volumeValue, osd.volumeMuted); }')
    edit(n,'if (previous >= 0 && previous !== value) osd.popup("Brightness", value, false);','if (previous >= 0 && previous !== value) { MinecraftSoundHub.play("brightness"); osd.popup("Brightness", value, false); }')
    result={name:s.encode() for name,s in changes.items() if (base/name).read_text(encoding='utf-8')!=s}
    result['MinecraftSoundHub.qml']=HUB.encode(); result['sound_backend.py']=BACKEND.encode()
    for event in KEYS: result['assets/sounds/'+event+'.wav']=sound_bytes(event)
    return {name:data for name,data in result.items() if not (base/name).is_file() or (base/name).read_bytes()!=data}

def apply(base,changes,backup=None):
    # Reject symlink targets before touching anything. Only named source and generated assets are written.
    for name in changes:
        p=base/name
        if p.is_symlink() or any(x.is_symlink() for x in p.parents if x!=base.parent and x.is_relative_to(base)):
            raise ValueError('Refusing symlink: '+str(p))
    if not changes: print('Already up to date.'); return
    old={}
    for name in changes:
        p=base/name; old[name]=p.read_bytes() if p.is_file() else None
        if backup and old[name] is not None:
            dest=backup/name; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,dest)
    done=[]
    try:
        for name in sorted(changes,key=lambda x:(x=='shell.qml', x.endswith('.qml'),x)):
            p=base/name; p.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp=tempfile.mkstemp(prefix='.mc-sound-',dir=p.parent)
            try:
                with os.fdopen(fd,'wb') as f: f.write(changes[name])
                os.chmod(tmp,0o644); os.replace(tmp,p); done.append(name)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
    except Exception:
        for name in reversed(done):
            p=base/name
            if old[name] is None: p.unlink(missing_ok=True)
            else: p.write_bytes(old[name])
        raise
    print('Updated',len(changes),'files.');
    if backup: print('Backups:',backup)

def import_game_assets(assets):
    import hashlib
    target=Path(os.environ.get('XDG_DATA_HOME',str(Path.home()/'.local/share')))/'minecraft-native/sounds'
    choices={
        'click':['minecraft/sounds/random/click.ogg','minecraft/sounds/random/click_stereo.ogg','minecraft/sounds/ui/button/click.ogg'],
        'notification':['minecraft/sounds/ui/toast/challenge_complete.ogg'],
        'charge':['minecraft/sounds/random/orb.ogg','minecraft/sounds/note/pling.ogg'],
        'unplug':['minecraft/sounds/random/chestclosed.ogg','minecraft/sounds/block/chest/close.ogg','minecraft/sounds/random/pop.ogg'],
        'lowBattery':['minecraft/sounds/note/bass.ogg','minecraft/sounds/note/bassattack.ogg','minecraft/sounds/random/break.ogg'],
        'success':['minecraft/sounds/random/levelup.ogg','minecraft/sounds/random/orb.ogg'],
    }
    found={}
    indexes=sorted((assets/'indexes').glob('*.json'),key=lambda p:p.stat().st_mtime,reverse=True)
    for event,names in choices.items():
        for name in names:
            for index in indexes:
                try: digest=json.loads(index.read_text())['objects'][name]['hash']
                except (OSError,ValueError,KeyError,TypeError): continue
                if not re.fullmatch(r'[0-9a-f]{40}',digest): continue
                p=assets/'objects'/digest[:2]/digest
                if not p.is_file(): continue
                data=p.read_bytes()
                if not data.startswith(b'OggS') or hashlib.sha1(data).hexdigest()!=digest: continue
                target.mkdir(parents=True,exist_ok=True)
                dest=target/(event+'.ogg'); dest.write_bytes(data); found[event]=name; break
            if event in found: break
    for event in choices: print(event+': '+found.get(event,'existing local override retained' if (target/(event+'.ogg')).is_file() else 'original generated fallback (game asset not found)'))
    print('All menu and UI action categories share the classic click sample; individual toggles remain independent.')
    print('Game sounds are local overrides only; never uploaded.')

def run(*args,cwd=None,capture=False):
    return subprocess.run(args,cwd=cwd,check=True,text=True,stdout=subprocess.PIPE if capture else None).stdout

def publish(dry=False):
    with tempfile.TemporaryDirectory(prefix='minecraft-sound-publish-') as d:
        repo=Path(d)/'repo'; run('git','clone','--single-branch','--branch','main',REPO,str(repo))
        changes=plan(repo/'source'); apply(repo/'source',changes)
        readme=repo/'README.md'; s=readme.read_text(); feature='- Configurable Minecraft-style sound effects (Options → Sound Effects): notification chimes, AC connect/disconnect, low battery, UI clicks, menu open/close, app launch, hotbar equip, workspace buttons, emoji/GIF selection, volume/brightness, successful utility actions and Game Menu screenshots. Master volume, Mute All / Unmute All and individual toggles. Original generated audio is bundled; optional local game audio overrides are not redistributed. Requires `paplay` (PulseAudio-compatible PipeWire works).\n'
        if feature not in s: s=s.replace('## Features\n','## Features\n\n'+feature,1)
        section='''### Sound effects

New installations include the original generated sound pack. Existing users can run `python3 update-sounds.py` from the repository and restart the shell. Install `paplay` (Arch/CachyOS: `libpulse`; Debian/Ubuntu: `pulseaudio-utils`; Fedora: `pulseaudio-utils`; other distributions: your PulseAudio client utilities). Options → Sound Effects includes master mute, per-event switches, test buttons and volume. Sound playback is local, with at most four short concurrent players and a single four-second AC-state poll when power sounds are enabled. The first power sample is silent. Do Not Disturb suppresses notification sounds.

For authentic Minecraft sounds, run `python3 update-sounds.py --minecraft-assets ~/.minecraft/assets` (or use `~/.fastclient/assets` for FastClient). All UI actions share the classic button click; notifications, charger, low battery and successful saves use distinct game effects when available. Individual toggles remain independent. Locally imported audio stays in the user data directory and is never committed. Missing game assets retain the original generated fallback.

'''
        if '### Sound effects\n' not in s: s=s.replace('### Start and shortcuts',section+'### Start and shortcuts',1)
        else: s=re.sub(r'(?ms)^### Sound effects\n.*?(?=^### |^## |\Z)',lambda _:section,s,count=1)
        readme.write_text(s)
        # Ensure a fresh install has paplay where available; optional at runtime.
        install=repo/'install.sh'; sh=install.read_text()
        anchor='need wl-copy wl-clipboard'
        deps='''case $family in
 arch) need paplay libpulse;;
 fedora|apt) need paplay pulseaudio-utils;;
 suse) need paplay pulseaudio-utils;;
 *) need paplay '';;
esac
'''
        if 'need paplay libpulse' not in sh:
            if sh.count(anchor)!=1: raise ValueError('Unexpected installer anchor')
            sh=sh.replace(anchor,deps+anchor,1); install.write_text(sh)
        (repo/'update-sounds.py').write_bytes(Path(__file__).read_bytes())
        compile((repo/'source/sound_backend.py').read_text(),'sound_backend.py','exec');run('bash','-n','install.sh',cwd=repo)
        allow=['source/'+n for n in changes]+['README.md','install.sh','update-sounds.py']
        run('git','add','--',*allow,cwd=repo);run('git','diff','--cached','--check',cwd=repo)
        staged=run('git','diff','--cached','--name-only',cwd=repo,capture=True).splitlines()
        if not set(staged)<=set(allow): raise RuntimeError('Unexpected staged paths')
        if not staged: print('Already published.'); return
        run('git','diff','--cached','--stat',cwd=repo)
        if dry: print('Dry run; no push.'); return
        run('git','commit','-m','Add configurable Minecraft desktop sound effects',cwd=repo)
        run('git','push','origin','HEAD:main',cwd=repo)
        print('Published:',run('git','rev-parse','HEAD',cwd=repo,capture=True).strip())

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--publish',action='store_true');p.add_argument('--dry-run',action='store_true');p.add_argument('--minecraft-assets',type=Path);p.add_argument('--source-only',type=Path)
    a=p.parse_args()
    if a.publish:
        publish(a.dry_run);return
    base=a.source_only or Path.home()/'.config/quickshell/minecraft-native'
    if not base.is_dir(): raise SystemExit('Shell source directory missing: '+str(base))
    if a.minecraft_assets:
        # An already-installed user can add the optional local audio without modifying the shell.
        if not a.dry_run: import_game_assets(a.minecraft_assets)
    try: changes=plan(base)
    except ValueError as e: raise SystemExit(str(e)+'\nNo shell source files changed.')
    if a.dry_run: print('Would change:',*changes,sep='\n');return
    if not a.source_only and not shutil.which('paplay'): print('Warning: install paplay (CachyOS: sudo pacman -S --needed libpulse). Sounds stay silent until it is installed.')
    backup=None if a.source_only else Path.home()/'.local/state/minecraft-native/backups'/('sound-'+str(time.time_ns()))
    apply(base,changes,backup)
    print('Restart Minecraft Shell; Options > Sound Effects. Default volume: 35%.')
if __name__=='__main__': main()
