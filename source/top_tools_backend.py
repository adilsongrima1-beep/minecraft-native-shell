import json, shutil, subprocess, sys, time
from pathlib import Path

def get(*args):
    try: return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=3).strip()
    except (OSError, subprocess.SubprocessError): return ''
def notify(title, body):
    if shutil.which('notify-send'): subprocess.run(['notify-send','-a','Minecraft Shell',title,body],check=False)
if sys.argv[1:] == ['media']:
    status=get('playerctl','status')
    title=get('playerctl','metadata','--format','{{artist}} - {{title}}') if status else ''
    print(json.dumps(dict(available=bool(status),status=status,title=title or ('No media playing' if shutil.which('playerctl') else 'Install playerctl for media controls'))))
elif sys.argv[1:] == ['capture']:
    if not all(shutil.which(x) for x in ('grim','slurp')):
        notify('Screenshot unavailable','Install grim and slurp.'); sys.exit(1)
    geometry=subprocess.run(['slurp'],capture_output=True,text=True)
    if geometry.returncode or not geometry.stdout.strip(): sys.exit(0)
    folder=Path.home()/'Pictures'/'Screenshots'; folder.mkdir(parents=True,exist_ok=True)
    file=folder/time.strftime('Minecraft-%Y%m%d-%H%M%S.png')
    result=subprocess.run(['grim','-g',geometry.stdout.strip(),str(file)])
    notify('Screenshot saved' if result.returncode==0 else 'Screenshot failed',str(file) if result.returncode==0 else 'grim could not capture the region')
