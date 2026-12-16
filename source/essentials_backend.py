import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
base=Path.home()/'.config/quickshell/minecraft-native'
state=base/'essentials-data'; state.mkdir(mode=0o700,exist_ok=True)
def run(*args,timeout=10,input=None,ok=(0,)):
    p=subprocess.run(args,input=input,capture_output=True,text=True,timeout=timeout)
    if p.returncode not in ok: raise RuntimeError((p.stderr or p.stdout or 'Command failed').strip()[:400])
    return p

def write_private(path,text):
    tmp=path.with_suffix('.tmp'); fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:f.write(text)
    os.replace(tmp,path)
def profiles():
    raw=run('powerprofilesctl','list').stdout
    return dict(profiles=re.findall(r'^\s*\*?\s*(performance|balanced|power-saver):',raw,re.M),current=run('powerprofilesctl','get').stdout.strip())
def wallpaper(path=None):
    chosen=state/'wallpaper-path'
    if path:
        if not path.is_file():raise RuntimeError('Wallpaper image not found')
        dest=state/('wallpaper'+path.suffix.lower()); shutil.copy2(path,dest);write_private(chosen,str(dest));path=dest
    elif chosen.is_file():path=Path(chosen.read_text())
    else:return
    if not path.is_file():raise RuntimeError('Saved wallpaper missing')
    if not shutil.which('swaybg'):raise RuntimeError('Install swaybg first')
    subprocess.run(['pkill','-x','swaybg'],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    subprocess.Popen(['swaybg','-i',str(path),'-m','fill'],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
def notify(title,body):
    if shutil.which('notify-send'):subprocess.run(['notify-send','-a','Minecraft Shell',title,body],check=False)
def main(op,args):
    if op=='notes-read':return dict(value=(state/'notes.txt').read_text() if (state/'notes.txt').exists() else '',message='Notes loaded')
    if op=='notes-save':write_private(state/'notes.txt',args[0]);return dict(message='Notes saved',saved=args[0])
    if op=='clipboard-read':
        v=run('wl-paste','--no-newline','--type','text',timeout=3).stdout
        if len(v)>12000:raise RuntimeError('Text is too large for the shelf (12,000 characters maximum)')
        return dict(value=v,message='Text saved to shelf' if v else 'Clipboard is empty')
    if op=='clipboard-write':
        # wl-copy forks to serve clipboard ownership; redirect rather than wait on inherited pipes.
        p=subprocess.run(['wl-copy','--type','text/plain'],input=args[0],text=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
        if p.returncode:raise RuntimeError('Could not copy text')
        return dict(message='Copied')
    if op=='power-read':return profiles()
    if op=='power-set':
        if args[0] not in profiles()['profiles']:raise RuntimeError('Unsupported profile')
        run('powerprofilesctl','set',args[0]);return dict(message='Power profile changed',**profiles())
    if op=='wallpaper-choose':
        p=run('zenity','--file-selection','--title=Choose wallpaper','--file-filter=Images | *.png *.jpg *.jpeg *.webp *.bmp',timeout=180,ok=(0,1))
        if p.returncode:return dict(message='Cancelled')
        wallpaper(Path(p.stdout.strip()));return dict(message='Wallpaper changed')
    if op=='wallpaper-original':wallpaper(Path.home()/'Downloads/Voxel Sunset Valley with Waterfall and Mountains.png');return dict(message='Wallpaper restored')
    if op=='wallpaper-restore':wallpaper();return dict(message='Wallpaper restored')
    if op=='updates':
        p=run('checkupdates',timeout=120,ok=(0,2));return dict(value=p.stdout.strip(),message='Update check complete')
    if op in ('region','full'):
        cmd=['grim'];
        if op=='region':
            p=run('slurp',timeout=180,ok=(0,1))
            if p.returncode or not p.stdout.strip():return dict(message='Cancelled')
            cmd+=['-g',p.stdout.strip()]
        folder=Path.home()/'Pictures/Screenshots';folder.mkdir(parents=True,exist_ok=True)
        path=folder/('Minecraft-'+time.strftime('%Y%m%d-%H%M%S')+'-'+str(time.time_ns()%1000000)+'.png');run(*cmd,str(path));notify('Screenshot saved',str(path));return dict(message=str(path))
    if op in ('light-up','light-down'):
        raw=run('brightnessctl','-c','backlight','-m').stdout.split(',');level=int(raw[3].rstrip('%'))
        run('brightnessctl','-c','backlight','set',str(max(5,min(100,level+(5 if op=='light-up' else -5))))+'%');return {}
    raise RuntimeError('Unknown action')
if __name__=='__main__':
    op=sys.argv[1] if len(sys.argv)>1 else ''
    try:print(json.dumps(dict(ok=True,op=op,**main(op,sys.argv[2:]))))
    except Exception as e:print(json.dumps(dict(ok=False,op=op,message=str(e))))
