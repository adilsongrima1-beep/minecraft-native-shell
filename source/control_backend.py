#!/usr/bin/env python3
import concurrent.futures as cf
import json, os, re, shutil, subprocess, sys

def run(*args, timeout=5):
    p=subprocess.run(args, text=True, capture_output=True, timeout=timeout, env={**os.environ,'LC_ALL':'C'})
    if p.returncode: raise RuntimeError((p.stderr or p.stdout or 'Command failed').strip())
    return p.stdout.strip()
def safe(fn, fallback):
    try: return fn()
    except Exception: return fallback

def split_nm(s):
    result=[]; buf=''; escaped=False
    for c in s:
        if escaped: buf+=c; escaped=False
        elif c=='\\': escaped=True
        elif c==':': result.append(buf); buf=''
        else: buf+=c
    return result+[buf]
def nmrows(fields,*args):
    return [split_nm(x) for x in run('nmcli','-t','--escape','yes','-f',fields,*args).splitlines()]
# MINECRAFT_ETHERNET_V1
def ethernet():
    result=[]
    for r in safe(lambda:nmrows('DEVICE,TYPE,STATE,CONNECTION','device','status'),[]):
        if len(r)!=4 or r[1]!='ethernet': continue
        dev,_,state,connection=r
        def sysread(field):
            with open('/sys/class/net/'+dev+'/'+field) as f: return f.read().strip()
        carrier=safe(lambda:sysread('carrier'),'unknown')
        speed=safe(lambda:int(sysread('speed')),0)
        ip=safe(lambda:run('nmcli','-g','IP4.ADDRESS','device','show',dev),'').splitlines()
        result.append(dict(id=dev,name=dev,state=state,connection=connection,active=state in ('connected','connected (externally)'),managed=state not in ('unmanaged','connected (externally)'),carrier=carrier,speed=max(0,speed),ip=ip[0] if ip else ''))
    return result

def network():
    enabled=run('nmcli','radio','wifi')=='enabled'
    active={x[0] for x in nmrows('UUID','connection','show','--active') if x}
    profiles=nmrows('NAME,UUID,TYPE','connection','show')
    saved=[]; vpn=[]
    for r in profiles:
        if len(r)!=3: continue
        name,uid,typ=r
        if typ in ('vpn','wireguard'): vpn.append(dict(name=name,id=uid,active=uid in active))
        elif typ in ('802-11-wireless','wifi'): saved.append(dict(name=name,id=uid,active=uid in active))
    wifi=[]; seen=set()
    if enabled:
        for r in safe(lambda:nmrows('IN-USE,SSID,SIGNAL,SECURITY','device','wifi','list','--rescan','no'),[]):
            if len(r)!=4 or not r[1] or r[1] in seen: continue
            seen.add(r[1]); wifi.append(dict(name=r[1],active=r[0]=='*',signal=r[2],security=r[3]))
    return dict(available=True,wifi=enabled,networks=wifi[:25],saved=saved,vpn=vpn,ethernet=ethernet())
def bluetooth():
    raw=run('bluetoothctl','show'); enabled='Powered: yes' in raw
    devices=[]
    for line in safe(lambda:run('bluetoothctl','devices','Paired'), '').splitlines():
        m=re.match(r'Device ([0-9A-Fa-f:]{17}) (.*)',line)
        if m: devices.append(dict(id=m[1],name=m[2],active=False))
    connected=set(re.findall(r'Device ([0-9A-Fa-f:]{17})',safe(lambda:run('bluetoothctl','devices','Connected'),'')))
    for d in devices:d['active']=d['id'] in connected
    return dict(available=True,enabled=enabled,devices=devices)
def audio():
    result={'available':True}
    for typ,kind in [('sink','output'),('source','input')]:
        default=run('pactl','get-default-'+typ)
        entries=json.loads(run('pactl','-f','json','list',typ+'s'))
        devices=[]; current=None
        for x in entries:
            if typ=='source' and x.get('name','').endswith('.monitor'): continue
            d=dict(id=x['name'],name=x.get('description',x['name']),active=x['name']==default)
            devices.append(d)
            if d['active']:current=x
        volume=0; mute=False
        if current:
            v=[y.get('value',0) for y in current.get('volume',{}).values() if isinstance(y,dict)]
            volume=round(sum(v)/len(v)/65536*100) if v else 0;mute=bool(current.get('mute'))
        result[kind]=dict(devices=devices,volume=volume,mute=mute,valid=current is not None)
    return result
def brightness():
    r=run('brightnessctl','-c','backlight','-m').split(',')
    return dict(available=True,level=int(r[3].rstrip('%')))
def snapshot():
    tasks={'network':network,'bluetooth':bluetooth,'audio':audio,'brightness':brightness}
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        futures={k:ex.submit(safe,v,{'available':False}) for k,v in tasks.items()}
        return {k:f.result() for k,f in futures.items()}
def action(a):
    op,*args=a
    if op in ('ethernet-connect','ethernet-disconnect'):
        if not any(d['id']==args[0] and d['managed'] for d in ethernet()): raise RuntimeError('Managed Ethernet device not found.')
        return run('nmcli','--wait','20','device','connect' if op=='ethernet-connect' else 'disconnect',args[0],timeout=25)
    if op=='wifi-toggle': return run('nmcli','radio','wifi',args[0])
    if op=='wifi-scan': return run('nmcli','device','wifi','rescan',timeout=15)
    if op=='wifi-connect': return run('nmcli','--wait','20','connection','up','uuid',args[0],timeout=25)
    if op=='wifi-disconnect': return run('nmcli','connection','down','uuid',args[0])
    if op=='wifi-new':
        subprocess.Popen(['foot','nmcli','--ask','device','wifi','connect',args[0]],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return 'Enter the network password in the terminal if requested.'
    if op=='vpn-up': return run('nmcli','--wait','20','connection','up','uuid',args[0],timeout=25)
    if op=='vpn-down': return run('nmcli','connection','down','uuid',args[0])
    if op=='bt-power': return run('bluetoothctl','power',args[0])
    if op in ('bt-connect','bt-disconnect'): return run('bluetoothctl',op[3:],args[0],timeout=20)
    if op in ('output-device','input-device'):return run('pactl','set-default-'+('sink' if op=='output-device' else 'source'),args[0])
    if op in ('output-volume','input-volume'):
        sink=op=='output-volume'; return run('pactl','set-'+('sink' if sink else 'source')+'-volume','@DEFAULT_'+('SINK' if sink else 'SOURCE')+'@',str(max(0,min(100,int(args[0]))))+'%')
    if op in ('output-mute','input-mute'):
        sink=op=='output-mute';return run('pactl','set-'+('sink' if sink else 'source')+'-mute','@DEFAULT_'+('SINK' if sink else 'SOURCE')+'@','toggle')
    if op=='brightness':return run('brightnessctl','-c','backlight','set',str(max(5,min(100,int(args[0]))))+'%')
    if op in ('bluetooth-manager','network-manager','audio-manager'):
        app={'bluetooth-manager':'blueman-manager','network-manager':'nm-connection-editor','audio-manager':'pavucontrol'}[op]
        if not shutil.which(app):raise RuntimeError(app+' is not installed.')
        subprocess.Popen([app],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return ''
    raise ValueError('Unknown action')
if __name__=='__main__':
    if sys.argv[1:]==['snapshot']:print(json.dumps(snapshot()))
    else:
        try: print(json.dumps({'ok':True,'message':action(sys.argv[1:]) or 'Done'}))
        except Exception as e: print(json.dumps({'ok':False,'message':str(e)}))
