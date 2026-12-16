#!/usr/bin/env python3
"""Snapshots and targeted actions for Hyprland windows and SNI tray owners."""
import json, os, re, signal, subprocess, sys
from pathlib import Path

def run(*args):
    p=subprocess.run(args,capture_output=True,text=True,timeout=3)
    if p.returncode: raise RuntimeError(p.stderr.strip() or p.stdout.strip() or 'Command failed')
    return p.stdout.strip()

def bus(*args):
    return json.loads(run('busctl','--user','--json=short',*args))['data']

def scalar(v):
    return v[0] if isinstance(v,list) and len(v)==1 else v

def identity(pid):
    p=Path('/proc')/str(pid)
    if pid<=1 or p.stat().st_uid!=os.getuid(): raise RuntimeError('Not a user-owned process')
    stat=(p/'stat').read_text(); start=stat[stat.rfind(')')+2:].split()[19]
    exe=Path(os.readlink(p/'exe')).name
    comm=(p/'comm').read_text().strip()
    protected={'hyprland','quickshell','qs','systemd','dbus-daemon','dbus-broker','dbus-broker-launch','pipewire','pipewire-pulse','wireplumber','xwayland','xembedsniproxy','snixembed','sni-qt','xdg-desktop-portal','xdg-desktop-portal-hyprland','xdg-desktop-portal-gtk','python','python3','bash','fish','sh','zsh','swaybg','hyprpaper','waybar','polkit-kde-authentication-agent-1'}
    allowed=not any(n.lower() in protected or n.lower().startswith(('python3.','xdg-desktop-portal','quickshell','xembedsniproxy','snixembed','dbus-','hyprland','systemd-')) for n in (exe,comm))
    return {'pid':pid,'start':start,'exe':exe,'canEnd':allowed}

def windows():
    result=[]
    for w in json.loads(run('hyprctl','-j','clients')):
        addr=w.get('address',''); pid=w.get('pid',0)
        if not re.fullmatch(r'0x[0-9a-fA-F]+',addr) or not w.get('mapped',True):continue
        try: proc=identity(int(pid))
        except (OSError,ValueError,RuntimeError,IndexError):proc={'pid':pid,'start':'','exe':'','canEnd':False}
        result.append(dict(proc,address=addr,name=w.get('class') or w.get('initialClass') or 'Window',title=w.get('title') or '',workspace=str(w.get('workspace',{}).get('name','?'))))
    return result

def tray_owners():
    try: items=bus('get-property','org.kde.StatusNotifierWatcher','/StatusNotifierWatcher','org.kde.StatusNotifierWatcher','RegisteredStatusNotifierItems')
    except (OSError,ValueError,RuntimeError,subprocess.TimeoutExpired):return []
    if len(items)==1 and isinstance(items[0],list):items=items[0]
    out={}
    for item in items[:64]:
        if not isinstance(item,str):continue
        service,sep,path=item.partition('/')
        path='/'+path if sep else '/StatusNotifierItem'
        if not service or not re.fullmatch(r'[A-Za-z0-9_.:-]+',service) or not re.fullmatch(r'/[A-Za-z0-9_/]*',path):continue
        try:
            pid=int(scalar(bus('call','org.freedesktop.DBus','/org/freedesktop/DBus','org.freedesktop.DBus','GetConnectionUnixProcessID','s',service)))
            info=identity(pid)
            try:name=str(scalar(bus('get-property',service,path,'org.kde.StatusNotifierItem','Title'))) or info['exe']
            except Exception:name=info['exe']
            try:item_id=str(scalar(bus('get-property',service,path,'org.kde.StatusNotifierItem','Id')))
            except Exception:item_id=''
            out[(service,path)]=dict(info,name=name,title=info['exe'],service=service,itemId=item_id)
        except (OSError,ValueError,RuntimeError,TypeError,IndexError,subprocess.TimeoutExpired):continue
    return list(out.values())

def window_action(action,addr,pid,start):
    if not re.fullmatch(r'0x[0-9a-fA-F]+',addr):raise RuntimeError('Invalid window address')
    current=next((w for w in windows() if w['address']==addr and str(w['pid'])==pid and w['start']==start),None)
    if not current:raise RuntimeError('Window changed; refresh and try again.')
    selector='address:'+addr
    expr='hl.dsp.focus({ window = "'+selector+'" })' if action=='focus' else 'hl.dsp.window.close({ window = "'+selector+'" })'
    # Lua dispatch is supported on modern Hyprland; legacy dispatcher is the fallback.
    try:
        result=run('hyprctl','dispatch',expr)
        if result.lower()!='ok':raise RuntimeError(result)
    except RuntimeError:
        result=run('hyprctl','dispatch','focuswindow' if action=='focus' else 'closewindow',selector)
        if result.lower()!='ok':raise RuntimeError(result)
    return 'Window focused.' if action=='focus' else 'Close requested; the app may ask you to save.'

def process_action(action,kind,key,pid,start):
    pid=int(pid)
    # pidfd binds the signal to the exact Linux process, even if its PID is recycled.
    if not hasattr(os,'pidfd_open') or not hasattr(signal,'pidfd_send_signal'):raise RuntimeError('Safe process signalling requires pidfd support.')
    fd=os.pidfd_open(pid)
    try:
        rows=windows() if kind=='window' else tray_owners()
        prop='address' if kind=='window' else 'service'
        found=next((w for w in rows if w.get(prop)==key and w['pid']==pid and w['start']==start and w['canEnd']),None)
        now=identity(pid)
        if not found or now['start']!=start or not now['canEnd']:raise RuntimeError('Process changed or is protected; no signal sent.')
        signal.pidfd_send_signal(fd,signal.SIGKILL if action=='force' else signal.SIGTERM)
    finally:os.close(fd)
    return 'Force-close signal sent.' if action=='force' else 'Termination requested. Unsaved data may be lost.'

def main(args):
    if os.getuid()==0:raise RuntimeError('Do not run as root.')
    if args==['snapshot']:
        ws=windows(); pids={w['pid'] for w in ws}
        owners=tray_owners()
        return {'windows':ws,'owners':owners,'background':[t for t in owners if t['canEnd'] and t['pid'] not in pids]}
    if len(args)==4 and args[0] in ('focus','close'):return {'message':window_action(*args)}
    if len(args)==5 and args[0] in ('terminate','force') and args[1] in ('window','tray'):return {'message':process_action(*args)}
    raise RuntimeError('Invalid action')

if __name__=='__main__':
    try: print(json.dumps(main(sys.argv[1:])))
    except Exception as e: print(json.dumps({'error':str(e),'message':str(e)}));sys.exit(1)
