#!/usr/bin/env python3
import json, os, re, subprocess, sys, time, tempfile, shutil, fcntl
from pathlib import Path
runtime=Path(os.environ['XDG_RUNTIME_DIR'])
state=runtime/('minecraft-display-'+re.sub(r'[^A-Za-z0-9_-]','_',os.environ.get('HYPRLAND_INSTANCE_SIGNATURE','default'))+'.json')
config=Path.home()/'.config/hypr/hyprland.lua'
START='-- MINECRAFT DISPLAY SETTINGS START'; END='-- MINECRAFT DISPLAY SETTINGS END'
def run(*args):
    p=subprocess.run(args,text=True,capture_output=True,timeout=8)
    if p.returncode: raise RuntimeError((p.stderr or p.stdout).strip())
    return p.stdout.strip()
def read():
    result=[]
    for m in json.loads(run('hyprctl','-j','monitors')):
        mode=f"{m['width']}x{m['height']}@{m['refreshRate']:.2f}Hz"
        modes=[x for x in m.get('availableModes',[]) if re.fullmatch(r'\d+x\d+@[\d.]+(?:Hz)?',x)]
        # Prefer the exact advertised current rate when rounding differs.
        for x in modes:
            a=re.fullmatch(r'(\d+)x(\d+)@([\d.]+)(?:Hz)?',x)
            if int(a[1])==m['width'] and int(a[2])==m['height'] and abs(float(a[3])-m['refreshRate'])<0.08: mode=x;break
        if mode not in modes:modes.insert(0,mode)
        result.append(dict(name=m['name'],width=m['width'],height=m['height'],mode=mode,modes=modes,x=m['x'],y=m['y'],scale=m['scale'],transform=m.get('transform',0)))
    return result
def rule(m):
    return 'hl.monitor({ output = '+json.dumps(m['name'])+', mode = '+json.dumps(m['mode'].removesuffix('Hz'))+', position = '+json.dumps(f"{m['x']}x{m['y']}")+', scale = '+str(m['scale'])+', transform = '+str(m['transform'])+' })'
def apply(ms):
    # One eval keeps the whole monitor layout together.
    out=run('hyprctl','eval','; '.join(map(rule,ms)))
    if re.search(r'error|invalid|unknown request|failed',out,re.I):raise RuntimeError(out)
def validate(ms,old):
    if not isinstance(ms,list) or len(ms)!=len(old) or {m['name'] for m in ms}!={m['name'] for m in old}:raise ValueError('Connected screens changed. Reload first.')
    boxes=[]
    for m in ms:
        real=next(o for o in old if o['name']==m['name'])
        if m['mode'] not in real['modes']:raise ValueError('Unsupported display mode.')
        if not isinstance(m['scale'],(float,int)) or not 0.5<=m['scale']<=4:raise ValueError('Invalid scale.')
        if not isinstance(m['transform'],int) or not 0<=m['transform']<=7:raise ValueError('Invalid rotation.')
        if any(not isinstance(m[k],int) or abs(m[k])>30000 for k in ('x','y')):raise ValueError('Invalid screen position.')
        w,h=map(int,m['mode'].split('@')[0].split('x'))
        w,h=w/m['scale'],h/m['scale']
        if abs(w-round(w))>0.001 or abs(h-round(h))>0.001:raise ValueError('This resolution does not divide evenly by the selected scale.')
        if m['transform']%2:w,h=h,w
        boxes.append((m['x'],m['y'],round(w),round(h)))
    for i,(x,y,w,h) in enumerate(boxes):
        for X,Y,W,H in boxes[:i]:
            if x<X+W and X<x+w and y<Y+H and Y<y+h:raise ValueError('Screens overlap. Drag them next to each other.')
    # Require a connected arrangement so the pointer can reach every screen.
    reached={0}
    while True:
        prev=len(reached)
        for i,(x,y,w,h) in enumerate(boxes):
            for j in tuple(reached):
                X,Y,W,H=boxes[j]
                if ((x+w==X or X+W==x) and max(y,Y)<min(y+h,Y+H)) or ((y+h==Y or Y+H==y) and max(x,X)<min(x+w,X+W)):reached.add(i)
        if prev==len(reached):break
    if len(reached)!=len(boxes):raise ValueError('Screens must touch along an edge. Drag them together until they snap.')
def load():return json.loads(state.read_text()) if state.exists() else None
def revert(s):
    try:apply(s['old'])
    except Exception:run('hyprctl','reload')
    state.unlink(missing_ok=True)
def save(ms):
    if not config.is_file():raise RuntimeError('Main Hyprland Lua configuration not found.')
    text=config.read_text(); text=re.sub(re.escape(START)+r'.*?'+re.escape(END),'',text,flags=re.S)
    shutil.copy2(config,config.with_name(config.name+'.display-backup-'+str(time.time_ns())))
    with tempfile.NamedTemporaryFile('w',dir=config.parent,delete=False) as f:
        f.write(text.rstrip()+'\n\n'+START+'\n'+'\n'.join(map(rule,ms))+'\n'+END+'\n'); name=f.name
    os.chmod(name,config.stat().st_mode & 0o777);os.replace(name,config)
def main():
    op=sys.argv[1]
    if op=='watch':time.sleep(22)
    with open(str(state)+'.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        s=load()
        if op=='watch':
            if s and s['token']==sys.argv[2]:revert(s)
            return {}
        if op=='test':
            if s:raise RuntimeError('A display test is already running.')
            old=read(); ms=json.loads(sys.argv[2]);validate(ms,old)
            if not config.is_file():raise RuntimeError('Main Hyprland Lua configuration not found.')
            token=str(time.time_ns());s={'old':old,'new':ms,'token':token,'end':time.time()+22}
            state.write_text(json.dumps(s));
            try:
                subprocess.Popen([sys.executable,__file__,'watch',token],start_new_session=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                apply(ms)
            except Exception:revert(s);raise
            return dict(pending=True,seconds=22,message='Display test active.')
        if op=='keep':
            if not s: return dict(pending=False,monitors=read(),message='Test expired; settings reverted.')
            save(s['new']);state.unlink(missing_ok=True)
            return dict(pending=False,monitors=read(),message='Display configuration saved.')
        if op=='revert' and s:revert(s);s=None
        return dict(pending=bool(s),seconds=max(0,round(s['end']-time.time())) if s else 0,monitors=read(),message='Display settings loaded.')
if __name__=='__main__':
    try:print(json.dumps(main()))
    except Exception as e:print(json.dumps({'message':str(e)}))
