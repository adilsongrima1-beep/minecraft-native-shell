#!/usr/bin/env python3
"""Original Minecraft-inspired XCursor theme; Python standard library only."""
import argparse, os, re, shutil, struct, subprocess, tempfile, time
from pathlib import Path

NAME='Minecraft-Pixel'; N=24
INK='#17262b'; WHITE='#b2fff3'; SHADE='#239b98'; GREEN='#76b84b'; DARK='#376733'; GOLD='#f4c554'; RED='#d95345'; BLUE='#49e4d7'; BROWN='#79513a'

def rgba(c):
    return tuple(bytes.fromhex(c.lstrip('#'))) + (255,)
class Art:
    def __init__(self): self.p=[(0,0,0,0)]*(N*N)
    def dot(self,x,y,c):
        if 0<=x<N and 0<=y<N: self.p[y*N+x]=rgba(c)
    def rect(self,x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w): self.dot(i,j,c)
    def polygon(self,pts,c):
        for y in range(N):
            for x in range(N):
                inside=False
                for (ax,ay),(bx,by) in zip(pts,pts[1:]+pts[:1]):
                    if (ay>y+.5)!=(by>y+.5) and x+.5 < (bx-ax)*(y+.5-ay)/(by-ay)+ax: inside=not inside
                if inside: self.dot(x,y,c)
    def outline(self):
        old=self.p[:]
        for y in range(N):
            for x in range(N):
                if old[y*N+x][3]:
                    for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                        xx,yy=x+dx,y+dy
                        if 0<=xx<N and 0<=yy<N and not old[yy*N+xx][3]: self.dot(xx,yy,INK)
        for i,p in enumerate(old):
            if p[3]: self.p[i]=p
    def line(self,x,y,xx,yy,c,w=1):
        steps=max(abs(xx-x),abs(yy-y),1)
        for i in range(steps+1): self.rect(round(x+(xx-x)*i/steps),round(y+(yy-y)*i/steps),w,w,c)
    def badge(self,kind):
        self.rect(13,13,10,10,INK);self.rect(14,14,8,8,RED if kind in ('no','minus') else DARK)
        if kind in ('plus','minus'): self.rect(15,17,6,2,WHITE)
        if kind=='plus': self.rect(17,15,2,6,WHITE)
        if kind=='no': self.line(15,15,20,20,WHITE,1);self.line(20,15,15,20,WHITE,1)
        if kind=='link': self.line(15,20,20,15,WHITE);self.rect(17,15,4,1,WHITE);self.rect(20,15,1,4,WHITE)
        if kind=='help': self.rect(16,15,4,1,WHITE);self.rect(19,16,1,2,WHITE);self.rect(17,18,3,1,WHITE);self.dot(17,20,WHITE)
        if kind=='menu':
            for y in (15,17,19): self.rect(15,y,6,1,WHITE)

def sprite(rows, colors):
    a=Art()
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c in colors: a.dot(x,y,colors[c])
    return a

def pointer(flip=False):
    # A diamond sword pointed at the exact click pixel (2,1).
    a=Art()
    a.polygon([(2,1),(8,2),(17,11),(13,15),(3,6)], '#166267')
    a.polygon([(3,2),(7,3),(15,11),(12,13),(4,5)], '#42d8cc')
    a.line(3,3,12,12,'#b3fff0',2)
    a.line(6,5,14,13,'#1da29e')
    a.line(10,16,16,10,'#153e43',3)
    a.line(11,16,17,10,'#47ded0',2)
    a.line(15,15,20,20,'#38291f',4)
    a.line(15,15,20,20,'#8e6239',2)
    a.dot(17,17,'#d1a063');a.dot(19,19,'#d1a063')
    a.rect(19,19,4,4,'#16494c');a.rect(20,20,2,2,'#60e9d8')
    a.outline()
    if flip: a.p=[a.p[y*N+N-1-x] for y in range(N) for x in range(N)]
    return a

def hand(closed=False,grab=False):
    # Steve's blocky hand and cyan sleeve, with the index tip as the hotspot.
    a=Art();skin='#bd875d';light='#e3b18a';shadow='#8b563a'
    if closed:
        a.rect(5,9,15,11,skin);a.rect(7,6,4,5,light);a.rect(12,5,4,6,light);a.rect(17,7,3,6,skin)
        a.rect(6,12,4,4,light);a.rect(11,10,1,6,shadow);a.rect(16,10,1,6,shadow)
    elif grab:
        for x,y,h in [(5,7,10),(9,3,14),(13,2,15),(17,5,13)]:a.rect(x,y,3,h,light);a.rect(x+2,y,1,h,skin)
        a.rect(3,12,4,5,skin);a.rect(7,12,13,8,skin);a.rect(8,17,11,3,shadow)
    else:
        a.rect(8,2,4,13,light);a.rect(11,2,1,12,shadow);a.rect(12,8,3,9,skin);a.rect(15,10,3,7,skin);a.rect(18,12,3,7,skin);a.rect(7,13,13,7,skin);a.rect(4,11,4,5,light);a.rect(8,18,12,2,shadow);a.rect(9,3,1,8,'#f1cc9e')
    a.rect(8,19,12,4,'#087f8d');a.rect(8,19,11,2,'#36c1c5');a.rect(8,21,3,2,'#209fae');a.outline();return a

def cross(text=False,vertical=False):
    a=Art()
    if text:
        a.rect(8,2,8,2,GOLD);a.rect(11,3,2,18,WHITE);a.rect(8,20,8,2,GOLD)
    else:
        a.rect(11,2,2,7,WHITE);a.rect(11,15,2,7,WHITE);a.rect(2,11,7,2,WHITE);a.rect(15,11,7,2,WHITE);a.rect(11,11,2,2,GREEN)
    a.outline()
    if vertical:a.p=[a.p[(N-1-x)*N+y] for y in range(N) for x in range(N)]
    return a

def arrows(direction):
    a=Art()
    if direction=='move':
        a.rect(10,4,4,16,GREEN);a.rect(4,10,16,4,GREEN)
        for pts in [[(12,1),(7,7),(17,7)],[(12,23),(7,17),(17,17)],[(1,12),(7,7),(7,17)],[(23,12),(17,7),(17,17)]]:a.polygon(pts,WHITE)
    else:
        a.rect(4,10,16,4,GREEN);a.polygon([(1,12),(8,5),(8,19)],WHITE);a.polygon([(23,12),(16,5),(16,19)],WHITE)
        if direction=='ns':a.p=[a.p[(N-1-x)*N+y] for y in range(N) for x in range(N)]
        elif direction in ('nwse','nesw'):
            # Rasterized diagonal, with distinct arrowheads.
            a=Art();a.line(5,5,17,17,GREEN,3);a.polygon([(2,2),(11,2),(2,11)],WHITE);a.polygon([(22,22),(13,22),(22,13)],WHITE)
            if direction=='nesw':a.p=[a.p[y*N+N-1-x] for y in range(N) for x in range(N)]
    a.outline();return a

def grass(a,x,y,size,frame=0):
    # Pixel-textured isometric grass block, scaled from a 16px sprite.
    def poly(pts,c): a.polygon([(x+u*size/16,y+v*size/16) for u,v in pts],c)
    poly([(0,4),(8,0),(16,4),(16,12),(8,16),(0,12)],'#243b22')
    poly([(1,5),(8,8),(8,15),(1,11)],'#94633b')
    poly([(8,8),(15,5),(15,11),(8,15)],'#65432b')
    poly([(1,4),(8,1),(15,4),(8,8)],'#71b447')
    poly([(1,5),(8,8),(8,10),(5,8),(4,9),(3,7),(1,7)],'#538b30')
    poly([(8,8),(15,5),(15,7),(12,8),(11,10),(10,9),(8,10)],'#386e2b')
    for u,v,c in [(4,4,'#a5cf5c'),(8,3,'#488b32'),(10,5,'#8ac84b'),(6,5,'#5b9435'),(3,10,'#bd8a55'),(6,12,'#68472e'),(11,11,'#aa7548'),(13,9,'#432f23')]:
        a.rect(round(x+u*size/16),round(y+v*size/16),max(1,size//8),max(1,size//12),c)
    if frame:
        for i in range(frame):
            u,v=[(8,6),(9,7),(8,8),(7,9),(10,9),(11,10),(7,11)][i%7]
            a.dot(round(x+u*size/16),round(y+v*size/16),'#302820')

def spinner(frame,progress=False):
    a=pointer() if progress else Art()
    if progress:
        # A tiny animated mining block next to the sword, away from the hotspot.
        grass(a,13,0,10,frame)
    else:
        grass(a,2,1,20,frame)
        a.rect(3,22,18,2,'#233127');a.rect(3,22,2+frame*2,2,'#9bdb51')
    return a

def magnify(minus=False):
    a=Art();a.rect(4,2,10,2,BLUE);a.rect(2,4,2,10,BLUE);a.rect(14,4,2,10,BLUE);a.rect(4,14,10,2,BLUE);a.line(14,14,20,20,BROWN,3);a.rect(5,8,8,2,WHITE)
    if not minus:a.rect(8,5,2,8,WHITE)
    a.outline();return a

def cell():
    a=Art();grass(a,2,2,20);a.rect(11,5,2,14,'#f1ffec');a.rect(5,11,14,2,'#f1ffec');a.outline();return a

def forbidden():
    a=Art();a.rect(4,2,16,3,RED);a.rect(2,5,3,14,RED);a.rect(19,5,3,14,RED);a.rect(4,19,16,3,RED);a.line(5,5,17,17,RED,3);a.outline();return a

def directional(d):
    a=Art();a.rect(10,8,4,13,GREEN);a.polygon([(12,1),(4,10),(20,10)],WHITE);a.outline()
    # clockwise quarter turns and diagonals use standard double-arrow for clarity
    if d in ('e','s','w'):
        for _ in range({'e':1,'s':2,'w':3}[d]):a.p=[a.p[(N-1-x)*N+y] for y in range(N) for x in range(N)]
    return a

def design():
    data={}
    def add(name,a,hot=(12,12),aliases='',delay=0): data[name]=([a] if isinstance(a,Art) else a,hot,aliases.split(),delay)
    add('left_ptr',pointer(),(2,1),'default arrow top_left_arrow left-arrow 08e8e1c95fe2fc01f976f1e063a24ccd')
    add('right_ptr',pointer(True),(21,1),'right-arrow')
    add('hand2',hand(),(9,2),'pointer hand hand1 link pointing_hand e29285e634086352946a0e7090d73106 9d800788f1b08800ae810202380a0822')
    add('openhand',hand(grab=True),aliases='grab 9141b49c8149039304290b508d208c40')
    add('closedhand',hand(closed=True),aliases='grabbing 05e88622050804100c20044008402080')
    add('xterm',cross(True),aliases='text ibeam I-beam')
    add('vertical-text',cross(True,True),aliases='vertical_text')
    add('crosshair',cross(),aliases='cross cross_reverse diamond_cross tcross precision')
    add('cell',cell(),aliases='plus')
    add('fleur',arrows('move'),aliases='move all-scroll all_scroll size_all 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f')
    add('sb_h_double_arrow',arrows('ew'),aliases='ew-resize col-resize size_hor h_double_arrow split_h 028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230')
    add('sb_v_double_arrow',arrows('ns'),aliases='ns-resize row-resize size_ver v_double_arrow split_v 00008160000006810000408080010102 2870a09082c103050810ffdffffe0204')
    add('size_fdiag',arrows('nwse'),aliases='nwse-resize bd_double_arrow top_left_corner bottom_right_corner c7088f0f3e6c8088236ef8e1e3e70000')
    add('size_bdiag',arrows('nesw'),aliases='nesw-resize fd_double_arrow top_right_corner bottom_left_corner fcf1c3c7cd4491d801f1e1c78f100000')
    for d,aliases in [('n','top_side sb_up_arrow center_ptr up_arrow'),('e','right_side sb_right_arrow'),('s','bottom_side sb_down_arrow'),('w','left_side sb_left_arrow')]:add(d+'-resize',directional(d),aliases=aliases)
    for d in ('nw','se','ne','sw'):add(d+'-resize',arrows('nwse' if d in ('nw','se') else 'nesw'))
    add('watch',[spinner(i) for i in range(8)],aliases='wait busy clock 0426c94ea35c87780ff01dc239897213',delay=110)
    add('left_ptr_watch',[spinner(i,True) for i in range(8)],(2,1),'progress half-busy 3ecb610c1bf2410f44200f48c40d3599',110)
    add('not-allowed',forbidden(),aliases='forbidden crossed_circle no-drop dnd-no-drop X_cursor pirate 03b6e0fcb3499374a867c041f52298f0')
    for name,b,aliases in [('copy','plus','dnd-copy 1081e37283d90000800003c07f3ef6bf'),('alias','link','dnd-link 3085a0e285430894940527032f8b26df'),('help','help','question_arrow whats_this d9ce0ab605698f320427677b458ad60b'),('context-menu','menu','context_menu'),('dnd-move','link','dnd_move'),('dnd-none','no','dnd_none')]:
        a=pointer();a.badge(b);add(name,a,(2,1),aliases)
    add('zoom-in',magnify(),(9,9),'zoom_in')
    add('zoom-out',magnify(True),(9,9),'zoom_out')
    a=Art();a.line(2,1,19,18,'#462d1f',4);a.line(3,2,18,17,'#c38b4e',2);a.line(2,1,6,5,'#6ccdc8',3);a.rect(19,18,3,3,'#d9b866');a.outline();add('pencil',a,(2,1),'draft_large draft_small')
    return data

def write_cursor(path,frames,hot,delay):
    sizes=(16,24,32,40,48,64); chunks=[]
    for s in sizes:
        for a in frames:
            pixels=bytearray()
            for y in range(s):
                for x in range(s):
                    r,g,b,alpha=a.p[(y*N//s)*N+x*N//s]
                    pixels.extend((b*alpha//255,g*alpha//255,r*alpha//255,alpha))
            chunks.append((s,struct.pack('<9I',36,0xfffd0002,s,1,s,s,hot[0]*s//N,hot[1]*s//N,delay)+pixels))
    off=16+12*len(chunks); toc=[]
    for s,b in chunks:toc.append(struct.pack('<3I',0xfffd0002,s,off));off+=len(b)
    path.write_bytes(b'Xcur'+struct.pack('<3I',16,0x10000,len(chunks))+b''.join(toc)+b''.join(b for _,b in chunks))

def build(dest):
    dest.mkdir(parents=True,exist_ok=True);cur=dest/'cursors';cur.mkdir(exist_ok=True)
    (dest/'index.theme').write_text('[Icon Theme]\nName=Minecraft Pixel\nComment=Diamond sword, Steve hands, grass blocks and diamond-style utility cursors\nInherits=Adwaita\n')
    names=set()
    for name,(frames,hot,aliases,delay) in design().items():
        write_cursor(cur/name,frames,hot,delay);names.add(name)
        for alias in aliases:
            if alias in names:raise ValueError(alias)
            names.add(alias);p=cur/alias
            if p.exists() or p.is_symlink():p.unlink()
            p.symlink_to(name)
    return len(names)

# Session integration: only this project's marked Hyprland block is managed.
import json, ast
SIZES=(16,24,32,40,48)
KEYS=('XCURSOR_THEME','XCURSOR_SIZE')
SCHEMA='org.gnome.desktop.interface'

def cmd(*args):
    if not shutil.which(args[0]): return None
    try:
        p=subprocess.run(args,text=True,capture_output=True,timeout=12)
        if p.returncode==0:return p.stdout.strip()
        print('Cursor:',args[0],p.stderr.strip() or p.stdout.strip(),file=__import__('sys').stderr)
    except (OSError,subprocess.TimeoutExpired):pass
    return None

def atomic(path,text):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        f.write(text);tmp=Path(f.name)
    if path.exists():shutil.copymode(path,tmp)
    tmp.replace(path)

def config_parts(home):
    for name,prefix in [('hyprland.lua','--'),('hyprland.conf','#')]:
        path=home/'.config/hypr'/name
        if path.is_file() and not path.is_symlink():
            begin=prefix+' BEGIN MINECRAFT PIXEL CURSOR'; end=prefix+' END MINECRAFT PIXEL CURSOR'
            text=path.read_text(); clean=re.sub(r'(?m)^'+re.escape(begin)+r'\s*\n.*?^'+re.escape(end)+r'[^\n]*\n?', '',text,flags=re.S)
            if begin in clean or end in clean:raise RuntimeError('Malformed Minecraft cursor block; refusing to edit.')
            return path,text,clean,begin,end
    raise RuntimeError('No regular Hyprland main configuration found.')

def configured(text,key):
    patterns=[r'hl\.env\s*\(\s*["\']'+key+r'["\']\s*,\s*["\']([^"\']+)["\']',r'(?m)^\s*env\s*=\s*'+key+r'\s*,\s*([^#\n]+)']
    values=[v.strip() for pat in patterns for v in re.findall(pat,text)]
    return values[-1] if values else None

def gtk_value(key):
    value=cmd('gsettings','get',SCHEMA,key)
    if value is None:return None
    try:return ast.literal_eval(value)
    except (ValueError,SyntaxError):return None

def environment():
    return dict(line.split('=',1) for line in (cmd('systemctl','--user','show-environment') or '').splitlines() if '=' in line)

def valid_size(value, fallback=24):
    try:return max(1,min(256,int(value)))
    except (ValueError,TypeError):return fallback

def snapshot(clean,already_managed):
    env=environment()
    gt=gtk_value('cursor-theme');gs=gtk_value('cursor-size')
    # The older standalone installer did not record GTK or systemd preferences.
    # Recover literal Hyprland values where possible; otherwise reset GTK to its default.
    migrated=already_managed or gt==NAME or env.get('XCURSOR_THEME')==NAME
    original={k:configured(clean,k) for k in (*KEYS,'HYPRCURSOR_THEME','HYPRCURSOR_SIZE')}
    return {'migrated':migrated,'gtk_theme':None if migrated else gt,'gtk_size':None if migrated else gs,
            'env':{k: (None if migrated else env.get(k)) for k in KEYS},
            'original':original,'session':{k:(None if migrated else os.environ.get(k)) for k in (*KEYS,'HYPRCURSOR_THEME','HYPRCURSOR_SIZE')}}

def apply(enabled,size):
    home=Path.home();state=home/'.local/state/minecraft-native/cursor-control';state.mkdir(parents=True,exist_ok=True)
    import fcntl
    with (state/'lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path,text,clean,begin,end=config_parts(home)
        previous=state/'previous.json'
        if enabled:
            if not previous.exists():atomic(previous,json.dumps(snapshot(clean,text!=clean)))
            dest=home/'.local/share/icons'/NAME
            if dest.is_symlink():raise RuntimeError('Cursor theme path is a symlink.')
            marker=dest/'.minecraft-cursor-settings-v1'
            if not marker.is_file():
                dest.parent.mkdir(parents=True,exist_ok=True)
                with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                    stage=Path(tmp)/NAME;build(stage);(stage/marker.name).write_text('1')
                    old=state/('theme-'+str(time.time_ns()))
                    if dest.exists():shutil.move(str(dest),str(old))
                    try:stage.rename(dest)
                    except Exception:
                        if old.exists():shutil.move(str(old),str(dest))
                        raise
            if path.suffix=='.lua':block=f'hl.env("XCURSOR_THEME", "{NAME}")\nhl.env("XCURSOR_SIZE", "{size}")\nhl.config({{ cursor = {{ enable_hyprcursor = false }} }})'
            else:block=f'env = XCURSOR_THEME,{NAME}\nenv = XCURSOR_SIZE,{size}\ncursor {{\n    enable_hyprcursor = false\n}}'
            desired=clean.rstrip()+'\n\n'+begin+'\n'+block+'\n'+end+'\n'
            if desired!=text:
                shutil.copy2(path,state/(path.name+'.'+str(time.time_ns())+'.bak'));atomic(path,desired)
                cmd('hyprctl','reload')
            cmd('gsettings','set',SCHEMA,'cursor-theme',NAME);cmd('gsettings','set',SCHEMA,'cursor-size',str(size))
            cmd('systemctl','--user','set-environment','XCURSOR_THEME='+NAME,'XCURSOR_SIZE='+str(size))
            if cmd('hyprctl','setcursor',NAME,str(size)) is None:raise RuntimeError('Hyprland could not apply the cursor. See shell logs.')
            print('Minecraft cursor enabled:',size)
        else:
            if not previous.exists() and text==clean:return
            old=json.loads(previous.read_text()) if previous.exists() else snapshot(clean,True)
            if text!=clean:
                shutil.copy2(path,state/(path.name+'.'+str(time.time_ns())+'.bak'));atomic(path,clean);cmd('hyprctl','reload')
            original=old['original'];session=old['session'];env=old['env']
            for key,stored,configkey in [('cursor-theme','gtk_theme','XCURSOR_THEME'),('cursor-size','gtk_size','XCURSOR_SIZE')]:
                value=old[stored]
                if value is None and old['migrated']:value=original.get(configkey)
                if value is None:cmd('gsettings','reset',SCHEMA,key)
                else:cmd('gsettings','set',SCHEMA,key,str(value))
            for key in KEYS:
                value=env.get(key) if not old['migrated'] else original.get(key)
                if value is None:cmd('systemctl','--user','unset-environment',key)
                else:cmd('systemctl','--user','set-environment',key+'='+str(value))
            theme=original.get('HYPRCURSOR_THEME') or session.get('HYPRCURSOR_THEME') or original.get('XCURSOR_THEME') or session.get('XCURSOR_THEME') or old['gtk_theme'] or gtk_value('cursor-theme') or 'default'
            if theme==NAME:theme='default'
            n=valid_size(original.get('HYPRCURSOR_SIZE') or session.get('HYPRCURSOR_SIZE') or original.get('XCURSOR_SIZE') or session.get('XCURSOR_SIZE') or old['gtk_size'] or gtk_value('cursor-size'))
            if cmd('hyprctl','setcursor',theme,str(n)) is None:raise RuntimeError('Previous settings restored, but live cursor change failed; log out and back in.')
            previous.unlink(missing_ok=True)
            print('Restored cursor:',theme,n, '(system default if earlier theme was not recorded)')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['on','off']);p.add_argument('size',type=int,choices=SIZES);a=p.parse_args()
    if os.geteuid()==0:raise SystemExit('Run without sudo.')
    apply(a.mode=='on',a.size)
