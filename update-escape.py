#!/usr/bin/env python3
"""Add Escape dismissal to Minecraft Native Shell without replacing local settings."""
import argparse, pathlib, shutil, time, os, re, tempfile, subprocess
P=pathlib.Path

def once(text, old, new, label):
    if new in text: return text
    if text.count(old)!=1: raise ValueError(f'{label}: expected one match for {old!r}; found {text.count(old)}')
    return text.replace(old,new,1)

def patch(base, config=None):
    changes={}
    def load(name):
        p=base/name
        if not p.is_file() or p.is_symlink(): raise ValueError(f'Expected regular file: {p}')
        return p,changes.get(p,p.read_text(encoding='utf-8'))
    def edit(name,old,new):
        p,s=load(name); changes[p]=once(s,old,new,name)
    p,s=load('shell.qml')
    # Keep all local options, including features not yet on GitHub.
    if 'function dismissAllShellUi()' not in s:
        lines=['    property int escapeEpoch: 0','    function dismissAllShellUi() {','        inventoryOpen = false','        settingsOpen = false','        essentials.opened = false']
        if re.search(r'\bMinecraftEmojiPicker\s*\{',s):
            if not re.search(r'\bMinecraftEmojiPicker\s*\{\s*id:\s*emojiPicker\b',s): raise ValueError('Unexpected emoji picker ID; cannot safely patch shell.')
            lines.append('        emojiPicker.close()')
        lines += ['        escapeEpoch += 1','    }','    IpcHandler {','        target: "minecraft-escape"','        function dismiss(): void { root.dismissAllShellUi() }','    }']
        s=once(s,'ShellRoot {','ShellRoot {\n'+'\n'.join(lines),'shell.qml')
    for typ in ('MinecraftControlCenter','MinecraftTopTools','MinecraftSystemTray'):
        # Inject the shared dismiss signal into each instance, including per-monitor delegates.
        pattern=r'(\b'+typ+r'\s*\{)(?!\s*escapeEpoch:)'
        if not re.search(r'\b'+typ+r'\s*\{\s*escapeEpoch:',s):
            s,n=re.subn(pattern,r'\1 escapeEpoch: root.escapeEpoch;',s)
            if n!=1: raise ValueError(f'Expected exactly one {typ} instance; got {n}')
    changes[p]=s
    for name,rootid in [('MinecraftControlCenter.qml','cc'),('MinecraftSystemTray.qml','tray')]:
        edit(name,'    property bool opened: false','    property int escapeEpoch: 0\n    onEscapeEpochChanged: '+rootid+'.opened = false\n    property bool opened: false')
    edit('MinecraftTopTools.qml','    required property var options','    required property var options\n    property int escapeEpoch: 0')
    edit('MinecraftTopTools.qml','                property bool opened: false','                property bool opened: false\n                Connections {\n                    target: tools\n                    function onEscapeEpochChanged() { win.opened = false }\n                }')
    # Escape in Notes should also work when its text editor has keyboard focus.
    p,s=load('MinecraftEssentials.qml')
    if 'Shortcut { sequence: "Escape"; onActivated: tools.opened = false }' not in s:
        s=once(s,'            Keys.onEscapePressed: tools.opened = false','            Keys.onEscapePressed: tools.opened = false\n            Shortcut { sequence: "Escape"; onActivated: tools.opened = false }',p.name)
    changes[p]=s
    # Closing a picker while its initial async window capture runs must not reopen it.
    p=base/'MinecraftEmojiPicker.qml'
    if p.exists():
        edit(p.name,'    function close() {','    function close() {\n        capturePending = false;')
        edit(p.name,'    function showCaptured(address) {','    function showCaptured(address) {\n        if (!capturePending) return;')
    if config is not None:
        if not config.is_file() or config.is_symlink(): raise ValueError(f'Expected regular Hyprland config: {config}')
        s=config.read_text(encoding='utf-8')
        mark='MINECRAFT SHELL ESCAPE V1'
        if mark not in s:
            if config.suffix=='.lua':
                s+='\n-- '+mark+'\n-- Do not consume Escape: applications and games retain normal Escape behavior.\nhl.bind("Escape", hl.dsp.exec_cmd(\'qs -p "$HOME/.config/quickshell/minecraft-native/shell.qml" ipc call minecraft-escape dismiss >/dev/null 2>&1\'), { non_consuming = true })\n'
            else:
                s+='\n# '+mark+'\nbindn = , Escape, exec, qs -p "$HOME/.config/quickshell/minecraft-native/shell.qml" ipc call minecraft-escape dismiss >/dev/null 2>&1\n'
        changes[config]=s
    return {p:s for p,s in changes.items() if p.read_text(encoding='utf-8')!=s}

def apply(changes,backup):
    if not changes: print('Already up to date.'); return
    backup.mkdir(parents=True,exist_ok=False)
    for p in changes: shutil.copy2(p,backup/p.name)
    written=[]
    try:
        for p,s in sorted(changes.items(),key=lambda x:(x[0].name in ('shell.qml','hyprland.lua','hyprland.conf'), x[0].name)):
            fd,tmp=tempfile.mkstemp(prefix='.minecraft-escape-',dir=p.parent)
            try:
                with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(s)
                os.chmod(tmp,p.stat().st_mode & 0o777)
                os.replace(tmp,p); written.append(p)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
    except Exception:
        for p in reversed(written): shutil.copy2(backup/p.name,p)
        raise
    print('Updated:',', '.join(p.name for p in changes))
    print('Backups:',backup)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--source-only',type=P,help='Patch a repository source directory without changing Hyprland config')
    args=a.parse_args()
    home=P.home(); base=args.source_only or home/'.config/quickshell/minecraft-native'
    config=None
    if not args.source_only:
        config=home/'.config/hypr/hyprland.lua'
        if not config.is_file(): config=home/'.config/hypr/hyprland.conf'
    try: changes=patch(base,config)
    except ValueError as e: raise SystemExit(str(e)+'\nNothing changed.')
    apply(changes,home/'.local/state/minecraft-native/backups'/('escape-'+str(time.time_ns())))
    print('Restart Minecraft Shell and reload Hyprland. Escape dismisses menus; regular apps still receive Escape.')
if __name__=='__main__': main()
