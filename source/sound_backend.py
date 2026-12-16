#!/usr/bin/env python3
"""Read AC state and play short, bounded-volume local sound files."""
import json, os, shutil, sys
from pathlib import Path
EVENTS = ('notification', 'charge', 'unplug', 'lowBattery', 'click', 'open', 'close', 'launch', 'equip', 'world', 'emoji', 'volume', 'brightness', 'success', 'capture')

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
