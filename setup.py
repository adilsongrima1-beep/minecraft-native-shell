#!/usr/bin/env python3
"""User-local installer; no root access or third-party assets downloaded."""
import argparse, os, shutil, struct, subprocess, tempfile, time, zlib, re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--integrate', choices=['lua','legacy','none'], help='Opt in to startup and keybindings; default prompts')
p.add_argument('--assets', type=Path, default=Path(os.environ.get('MC_ASSET_DIR', str(Path.home()/'MinecraftHotbar/app/assets'))))
a=p.parse_args(); home=Path.home(); repo=Path(__file__).resolve().parent
base=home/'.config/quickshell/minecraft-native'; bin_dir=home/'.local/bin'; apps=home/'.local/share/applications'
if os.geteuid()==0: raise SystemExit('Run as your regular user.')
if base.exists() or base.is_symlink(): raise SystemExit('Existing shell configuration: nothing overwritten.')
if not (repo/'source/shell.qml').is_file(): raise SystemExit('Exported source missing.')
qs=shutil.which('qs') or shutil.which('quickshell')
if not qs: raise SystemExit('Quickshell missing.')
# Original pixel-art fallback, generated at install time, not copied from the game.
def png(path,w,h,pixel):
    def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    raw=b''.join(b'\0'+bytes(c for x in range(w) for c in pixel(x,y)) for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
def bar(x,y):
    if x==0 or x==181 or y in (0,21): return (25,25,25,245)
    if y==1 or x%20==1:return (164,164,164,255)
    if y==20 or x%20==0:return (77,77,77,255)
    if y==2 or x%20==2:return (85,85,85,255)
    return (35,35,35,220)
def selection(x,y):
    d=min(x,y,23-x,23-y)
    if d==0:return (32,32,32,255)
    if d==1:return (220,230,212,255)
    if d==2:return (136,150,129,255)
    return (0,0,0,0)
# Build source in a sibling temporary dir before committing.
base.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='.minecraft-install-',dir=base.parent) as temp:
    stage=Path(temp)/'shell'; shutil.copytree(repo/'source',stage)
    assets=stage/'assets'; (assets/'font').mkdir(parents=True,exist_ok=True)
    for name,w,h,fn in [('hotbar.png',182,22,bar),('hotbar_selection.png',24,24,selection)]:
        if (a.assets/name).is_file():shutil.copy2(a.assets/name,assets/name)
        else:png(assets/name,w,h,fn)
    localfont=a.assets/'font/Minecraft.otf'
    if localfont.is_file():shutil.copy2(localfont,assets/'font/Minecraft.otf')
    else:
        match=subprocess.run(['fc-match','-f','%{file}','monospace'],capture_output=True,text=True) if shutil.which('fc-match') else None
        font=Path(match.stdout.strip()) if match and match.returncode==0 and match.stdout.strip() else None
        if font and font.is_file():
            target='LocalFont'+font.suffix
            shutil.copy2(font,assets/'font'/target)
            for f in stage.glob('*.qml'):
                s=f.read_text(); f.write_text(s.replace('assets/font/Minecraft.otf','assets/font/'+target))
        else:
            print('No local font found; Qt will use its default font.')
        print('Using a local/system font fallback. Supply --assets for the original pixel font.')
    if (repo/'wallpapers/voxel-sunset.png').is_file():
        shutil.copy2(repo/'wallpapers/voxel-sunset.png',assets/'voxel-sunset.png')
        backend=stage/'essentials_backend.py'
        if backend.exists():
            s=backend.read_text().replace("Path.home()/'Downloads/Voxel Sunset Valley with Waterfall and Mountains.png'", "Path(__file__).resolve().parent/'assets/voxel-sunset.png'")
            backend.write_text(s)
    for f in stage.glob('*.py'): compile(f.read_text(),str(f),'exec')
    # Never overwrite an existing installation.
    if base.exists():raise SystemExit('Installation appeared during setup; stopping.')
    stage.rename(base)
bin_dir.mkdir(parents=True,exist_ok=True);apps.mkdir(parents=True,exist_ok=True)
wrapper=r'''#!/usr/bin/env bash
set -euo pipefail
config="$HOME/.config/quickshell/minecraft-native/shell.qml"
qsbin=$(command -v qs || command -v quickshell)
case "${1:-start}" in
  start) exec "$qsbin" -p "$config" --no-duplicate -d ;;
  debug) exec "$qsbin" -p "$config" --no-duplicate ;;
  stop) exec "$qsbin" -p "$config" kill ;;
  inventory) exec "$qsbin" -p "$config" ipc call minecraft toggle ;;
  settings) exec "$qsbin" -p "$config" ipc call minecraft settings ;;
  clipboard) exec "$qsbin" -p "$config" ipc call essentials clipboard ;;
  notes) exec "$qsbin" -p "$config" ipc call essentials notes ;;
  emoji) exec "$qsbin" -p "$config" ipc call minecraft-emoji toggle ;;
  dismiss) exec "$qsbin" -p "$config" ipc call minecraft-escape dismiss ;;
  *) echo 'Usage: minecraft-shell start|stop|debug|inventory|settings|clipboard|notes|emoji|dismiss'; exit 2 ;;
esac
'''
for dest,content in [(bin_dir/'minecraft-shell',wrapper),(bin_dir/'minecraft-shell-settings','#!/usr/bin/env bash\nexec "$HOME/.local/bin/minecraft-shell" settings\n')]:
    if not dest.exists() and not dest.is_symlink():dest.write_text(content);dest.chmod(0o755)
    else:print('Preserved existing launcher:',dest)
entry=apps/'minecraft-shell-settings.desktop'
if not entry.exists() and not entry.is_symlink():
    # Desktop Exec uses its own quoting/percent escaping.
    e=str(bin_dir/'minecraft-shell-settings').replace('\\','\\\\').replace('"','\\"').replace('$','\\$').replace('`','\\`').replace('%','%%')
    entry.write_text('[Desktop Entry]\nType=Application\nName=Minecraft Shell Settings\nExec="'+e+'"\nIcon=preferences-system\nCategories=Settings;\nTerminal=false\n')
conf=home/'.config/hypr'; lua=conf/'hyprland.lua'; legacy=conf/'hyprland.conf'
mode=a.integrate
if mode is None:
    print('Optional: add startup and shortcuts. Stop/disable your old shell and notification daemon separately.')
    print('1 = Lua Hyprland (0.57+ compatible); 2 = legacy hyprland.conf; 3 = skip (recommended if unsure).')
    try: mode={'1':'lua','2':'legacy'}.get(input('Choose [3]: ').strip(),'none')
    except EOFError:mode='none'
if mode!='none':
    target=lua if mode=='lua' else legacy
    if not target.is_file() or target.is_symlink():print('No regular matching main config; use the integration example manually.')
    else:
        original=target.read_text(); mark='MINECRAFT NATIVE SHELL INTEGRATION'
        if mark in original:print('Integration already present; skipping.')
        else:
            block=(repo/('hyprland-example.lua' if mode=='lua' else 'hyprland-example.conf')).read_text()
            backup=target.with_name(target.name+'.minecraft-'+str(time.time_ns())+'.bak');shutil.copy2(target,backup)
            with target.open('a') as f:f.write('\n'+block+'\n')
            print('Integration added; backup:',backup,'\nReview conflicts and run hyprctl reload. Startup occurs at next login.')
print('Installed:',base)
print('After stopping your previous desktop shell/notification daemon, start with:\n  ~/.local/bin/minecraft-shell start')
print('To use the included AI wallpaper, run the Wallpaper > Restore option after starting, or use swaybg manually.')
print('Display editor requires Lua-compatible Hyprland; update checker requires Arch checkupdates. Network and audio require their existing services.')
