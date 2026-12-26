"""Vault5: optional shortcut guard for Minecraft Native Shell and custom Hyprland Lua.
Requires PyQt6, python-pam and PAM login. Run python3 vault5.py check, then
python3 vault5.py install with the same permanent Python environment.
Restart Quickshell and reload Hyprland. Undo with python3 vault5.py remove.
Disables vertical workspace swipe and changes move shortcuts targeting 5.
Only guards patched shortcuts. Direct commands, other monitors, previews and
notifications can still expose windows. Use a session lock for security.
"""
from pathlib import Path
import json, shutil, sys, subprocess, os, pwd, fcntl, shlex

def unlock():
    import pam
    from PyQt6.QtWidgets import QApplication,QInputDialog,QLineEdit
    with open(Path(os.environ["XDG_RUNTIME_DIR"])/"minecraft-vault5.lock","w") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return
        app=QApplication([])
        dialog=QInputDialog()
        dialog.setWindowTitle("Private Vault")
        dialog.setLabelText("▣  WORKSPACE 5  •  LOCKED")
        dialog.setTextEchoMode(QLineEdit.EchoMode.Password)
        dialog.setOkButtonText("Unlock")
        dialog.setMinimumWidth(390)
        dialog.setStyleSheet("""
            QWidget {background:#c6c6c6;color:#242424;font:bold 17px monospace}
            QDialog {border:5px outset #eee}
            QLineEdit {background:#161616;color:white;border:4px inset #888;padding:10px}
            QPushButton {background:#777;color:white;border:4px outset #aaa;padding:8px}
            QPushButton:hover {background:#537d39}
        """)
        def current():
            return json.loads(subprocess.check_output(["hyprctl","-j","activeworkspace"]))["id"]
        start=current()
        while dialog.exec():
            if dialog.textValue() and pam.pam().authenticate(
                    pwd.getpwuid(os.getuid()).pw_name,dialog.textValue(),service="login"):
                dialog.setTextValue("")
                if current()==start:
                    subprocess.run(["hyprctl","eval","hl.dispatch(hl.dsp.focus({ workspace = 5 }))"],check=True)
                return
            dialog.setTextValue("")
            dialog.setLabelText("Access denied • Try again")

if __name__=="__main__" and sys.argv[1:]==["--open"]:
    unlock()
    sys.exit()

h=Path.home()
v=h/".local/share/minecraft-vault5"
d=h/".config/hypr/hyprland"
p=v/"gate.py"
q=h/".config/quickshell/minecraft-native/MinecraftBottomUi.qml"
f=d/"functions.lua"
k=d/"keybinds.lua"
g=d/"gestures.lua"
main=d.parent/"hyprland.lua"
b=v/"original"
paths=[q,f,k,g,main]
if sys.argv[1:]==["remove"]:
    for x in paths:
        if x.read_bytes()!=(v/x.name).read_bytes():
            sys.exit(f"Changed since installation: {x}. Merge backups manually from {b}")
    for x in paths:
        shutil.copy2(b/x.name,x)
    v.rename(v.with_name(v.name+"-removed-"+str(os.getpid())))
    print("Restored. Restart Quickshell and reload Hyprland.")
    sys.exit(0)
if sys.argv[1:] not in (["install"],["check"]):
    sys.exit("Usage: python3 vault5.py check | install | remove")
if v.exists() or "BEGIN PRIVATE VAULT" in main.read_text():
    sys.exit("Existing vault detected. No changes.")
args=[sys.executable,str(p),"--open"]
def edit(file,old,new):
    t=file.read_text()
    if t.count(old)!=1 or "Vault5Patch" in t: sys.exit(f"Unsupported layout: {file}")
    return t.replace(old,new)
a="function switchWorld(n) {"
ui=edit(q,a,a+"""
                    // Vault5Patch
                    if (Number(n) === 5) {
                        Quickshell.execDetached(%s);
                        return;
                    }"""%json.dumps(args))
ui=ui.replace("visible: worldButton.occupied","visible: worldButton.modelData !== 5 && worldButton.occupied")
a="local z  = (range == "+chr(34)+"group"+chr(34)+") and s or t"
fn=edit(f,a,a+"""
            if z == 5 then
                return hl.dispatch(hl.dsp.exec_cmd(%s))
            end"""%json.dumps(shlex.join(args)))
key=k.read_text()
for i in ["+1","-1","+10","-10"]:
    for op in ["focus","window.move"]:
        old="hl.dsp."+op+"({ workspace = "+json.dumps(i)+" })"
        key=key.replace(old,"vaultStep("+str(int(i))+", hl.dsp."+op+")")
if "vaultStep(" not in key: sys.exit("Unsupported keybindings")
key="""local function vaultStep(step, action)
    return function()
        local ws = hl.get_active_workspace()
        if not ws then return end
        local n = ws.id + step
        if n == 5 then n = step > 0 and 6 or 4 end
        if n > 0 then hl.dispatch(action({ workspace = tostring(n) })) end
    end
end
"""+key
a="hl.gesture({ fingers = vars.workspaceSwipeFingers,"
gest=edit(g,a,"-- "+a)
config=main.read_text()+"""
-- Minecraft Vault5
hl.unbind("SUPER + 5")
hl.bind("SUPER + 5", hl.dsp.exec_cmd(%s))
"""%json.dumps(shlex.join(args))
files={q:ui,f:fn,k:key,g:gest,main:config}
if sys.argv[1:]==["check"]:
    sys.exit(0)
import pam, PyQt6.QtWidgets
if not Path("/etc/pam.d/login").exists():
    sys.exit("Missing login PAM service")
b.mkdir(parents=True)
for x,t in files.items():
    shutil.copy2(x,b/x.name)
    (v/x.name).write_text(t)
shutil.copy2(__file__,p)
try:
    for x,t in files.items():
        x.write_text(t)
except BaseException:
    for x in files:
        shutil.copy2(b/x.name,x)
    raise
print("Installed. Restart Quickshell and reload Hyprland. Backups:",b)
