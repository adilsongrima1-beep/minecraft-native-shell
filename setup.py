#!/usr/bin/env python3
"""User-local installer; no root access or third-party assets downloaded."""
import argparse, os, shutil, struct, subprocess, tempfile, time, zlib, re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--integrate', choices=['lua','legacy','none'], help='Opt in to startup and keybindings; default manual')
p.add_argument('--assets', type=Path, default=Path(os.environ.get('MC_ASSET_DIR', str(Path.home()/'MinecraftHotbar/app/assets'))))
p.add_argument("--defaults",action="store_true",help="Skip graphical setup and keep original preferences")
p.add_argument("--preview",action="store_true",help="Preview the wizard without installing or changing files")
a=p.parse_args(); home=Path.home(); repo=Path(__file__).resolve().parent
base=home/'.config/quickshell/minecraft-native'; bin_dir=home/'.local/bin'; apps=home/'.local/share/applications'
# First-install wizard. Nothing is written until the final confirmation.
import json, sys

# These choices are applied only to the new, staged copy of the stock shell.
EXTRA=[
    ("topMenu","Top game menu",True),
    ("worlds","Workspace buttons",True),
    ("markers","Occupied workspace markers",True),
    ("cornerKeys","Inventory / Options / Power row",True),
    ("texture","Hotbar texture",True),
    ("selection","Selected slot border",True),
    ("motion","Animate selection",True),
    ("icons","App icon size",34,22,40,1," px"),
    ("zoom","Icon hover zoom",12,0,25,1,"%"),
    ("opacity","Hotbar and HUD opacity",100,25,100,5,"%"),
    ("inset","Corner spacing",16,0,40,2," px"),
    ("playerSize","Player name size",13,10,19,1," px"),
    ("menuDelay","Top menu closing delay",400,100,1500,50," ms"),
]
def style_stage(stage,data):
    if all(data[key]==initial for key,_,initial,*_ in EXTRA):return
    def patch(name, edits):
        path=stage/name
        text=path.read_text()
        for old,new in edits:
            if text.count(old)!=1:
                raise SystemExit("Unexpected source layout in "+name+". Installation cancelled.")
            text=text.replace(old,new)
        path.write_text(text)
    boolean=lambda key:json.dumps(data[key])
    patch('MinecraftTopTools.qml',[
        ('id: win\n','id: win\n                visible: '+boolean("topMenu")+'\n'),
        ('id: hide; interval: 400','id: hide; interval: '+str(data['menuDelay']))])
    patch('MinecraftBottomUi.qml',[
        ('width: parent.width; height: 28; spacing: 4','visible: '+boolean('cornerKeys')+'; width: parent.width; height: 28; spacing: 4'),
        ('id: worlds;', 'id: worlds; visible: '+boolean('worlds')+';'),
        ('visible: worldButton.occupied','visible: '+boolean('markers')+' && worldButton.occupied'),
        ('dockGap; left: 16','dockGap; left: '+str(data['inset'])),
        ('dockGap; right: 16','dockGap; right: '+str(data['inset'])),
        ('implicitHeight: 64','implicitHeight: '+str(64 if data['worlds'] and data['cornerKeys'] else 32)),
        ('ui.options.hotbarEnabled && availableWidth','ui.options.hotbarEnabled && '+json.dumps(data['worlds'] or data['cornerKeys'])+' && availableWidth')])
    patch('shell.qml',[
        ('id: dockContent\n','id: dockContent\n                    opacity: '+str(data['opacity']/100)+'\n'),
        ('id: bar\n','id: bar\n                        visible: '+boolean('texture')+'\n'),
        ('source: Qt.resolvedUrl("assets/hotbar_selection.png"); smooth: false\n                        width: 60',
         'visible: '+boolean('selection')+'; source: Qt.resolvedUrl("assets/hotbar_selection.png"); smooth: false\n                        width: 60'),
        ('duration: 110; easing.type: Easing.OutCubic','duration: '+('110' if data['motion'] else '0')+'; easing.type: Easing.OutCubic'),
        ('width: 34; height: 34; source: dockSlot.',f'width: {data["icons"]}; height: width; source: dockSlot.'),
        ('dockMouse.containsMouse ? 1.12 : 1','dockMouse.containsMouse ? '+str(1+data['zoom']/100)+' : 1'),
        ('text: mcOptions.showPlayer ? (Quickshell.env("USER") || "Player") : ""\n                            font.family: mcFont.name; font.pixelSize: 13',
         'text: mcOptions.showPlayer ? (Quickshell.env("USER") || "Player") : ""\n                            font.family: mcFont.name; font.pixelSize: '+str(data['playerSize']))])

def integration_block(block,mode,choices):
    lines=block.splitlines()
    start='hl.on("hyprland.start"' if mode=="lua" else "exec-once"
    i=next(i for i,line in enumerate(lines) if line.startswith(start))
    return "\n".join(lines[:i]+([lines[i]] if choices['startup'] else [])+
                     (lines[i+1:] if choices['bindings'] else []))+"\n"

def preferences():
    raw=(repo/'source/shell.qml').read_text()
    block=raw.split('id: mcOptions',1)[1].split('function openSettings',1)[0]
    values={k:json.loads(v) for k,v in re.findall(r'property (?:bool|int|string) (\w+): ([^\n]+)',block)}
    pins=json.loads(re.search(r'return (\["Firefox[^\n]+\])', raw).group(1))
    panel=(repo/'source/MinecraftSettingsPanel.qml').read_text()
    schema=panel.split('property var pages: ',1)[1].split('component Pixel',1)[0].strip()
    pages=json.loads(re.sub(r'([{,]\s*)(\w+)\s*:',r'\1"\2":',schema))
    groups={page['title']:page['controls'] for page in pages if page['controls']}
    groups["Panel details"]=[]
    for key,label,initial,*limits in EXTRA:
        values[key]=initial
        item=dict(key=key,label=label)
        if limits:item.update(zip(["min","max","step","unit"],limits))
        groups["Panel details"].append(item)
    return values, pins, groups

def customize():
    try:
        from PyQt6.QtWidgets import (QApplication,QWidget,QLabel,QPushButton,QVBoxLayout,
            QHBoxLayout,QStackedWidget,QScrollArea,QSlider,QComboBox,QLineEdit,QFileDialog,
            QProgressBar,QMessageBox,QFrame,QButtonGroup)
        from PyQt6.QtCore import Qt,QSettings
        from PyQt6.QtGui import QFontDatabase,QPainter,QColor,QPixmap,QFont
    except ImportError:
        raise SystemExit("Install PyQt6 for the wizard (CachyOS: sudo pacman -S python-pyqt6) or use --defaults.")
    app=QApplication(sys.argv[:1])
    defaults, pins, groups=preferences()
    values=dict(defaults)
    font="monospace"
    file=a.assets/'font/Minecraft.otf'
    if file.is_file():
        families=QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(file)))
        if families: font=families[0]
    app.setFont(QFont(font,11))
    class Window(QWidget):
        def paintEvent(self,event):
            painter=QPainter(self)
            for x in range(0,self.width(),16):
                for y in range(0,self.height(),16):
                    tone=("#33251d","#39291f","#30231c","#413026")[(x//16*17+y//16*7+x*y//256)%4]
                    painter.fillRect(x,y,16,16,QColor(tone))
            painter.end()
    w=Window()
    w.setWindowTitle("Minecraft Native Shell   /   Create your desktop")
    bounds=app.primaryScreen().availableGeometry()
    w.resize(min(1080,bounds.width()-32),min(745,bounds.height()-50))
    w.setStyleSheet("""
    QWidget {background:#30241d;color:#fff4db}
    QLabel {background:transparent}
    QFrame#stone, QFrame#stone QLabel, QFrame#stone QWidget#row {background:#c6c6c6;color:#242424}
    QFrame#stone {border:4px outset #eee}
    QFrame#stone QScrollArea, QFrame#stone QScrollArea QWidget#sheet {background:#c6c6c6;border:none}
    QPushButton,QComboBox,QLineEdit {color:white;background:#616161;padding:7px;border:3px outset #999}
    QPushButton:hover {background:#75759b;border-color:#b5b5e5}
    QPushButton:checked,QPushButton#go {background:#41652d;border-color:#83ad54}
    QPushButton:pressed {border-style:inset}
    QPushButton:disabled {color:#b4aca4;background:#49443e}
    QLineEdit {background:#282828;border-style:inset}
    QSlider {background:#c6c6c6}
    QSlider::groove:horizontal {height:10px;background:#282828}
    QSlider::sub-page:horizontal {background:#5a8833}
    QSlider::handle:horizontal {background:#999;border:3px outset #eee;width:13px;margin:-8px 0}
    QProgressBar {background:#141414;border:2px solid #070707;max-height:12px}
    QProgressBar::chunk {background:#87d637;width:12px;margin-right:2px}
    QScrollBar:vertical {width:13px;background:#484848}
    QScrollBar::handle:vertical {background:#929292;min-height:26px}
    """)
    result={}
    wall=[None,QPixmap()]
    def button(text,action):
        b=QPushButton(text)
        b.clicked.connect(lambda checked=False:action())
        return b
    def label(text):
        obj=QLabel(text); obj.setWordWrap(True); obj.setTextFormat(Qt.TextFormat.PlainText)
        return obj
    class Landscape(QWidget):
        def paintEvent(self,event):
            p=QPainter(self)
            p.scale(self.width()/360,self.height()/210)
            def rect(x,y,width,height,color):
                p.fillRect(int(x),int(y),int(width),int(height),QColor(color))
            dark=values['darkTheme']
            if wall[1].isNull():
                rect(0,0,360,210,'#202647' if dark else '#80bced')
                rect(260,30,34,34,'#fff7ce')
                for i in range(30):
                    y=105+(i*11%5)*4
                    rect(i*12,y,12,210-y,'#453126' if dark else '#835a37')
                    rect(i*12,y,12,9,'#354f30' if dark else '#659345')
                    rect(i*12+3,y+15,6,6,'#60412f')
                for x,y in [(38,64),(295,77),(78,87)]:
                    rect(x,y,10,57,'#503622')
                    rect(x-18,y,46,24,'#245438')
                    rect(x-9,y-14,28,16,'#3b7840')
            else: p.drawPixmap(0,0,360,210,wall[1])
            if values['desktopRain']:
                for i in range(90):rect(i*71%360,i*37%195,2,9,'#909ccaff')
            if values['widgetsEnabled'] and values['desktopClock']:
                p.setPen(QColor('white')); p.setFont(QFont(font,values['clockSize']//3))
                p.drawText(14,38,'16:20' if values['clock24h'] else '4:20 PM')
            if values['topMenu']:rect(125,0,110,9,'#929292')
            if values['hotbarEnabled']:
                if values['worlds']:
                    for n in range(5):rect(6+10*n,194,9,10,'#b3b3b3')
                p.setOpacity(values['opacity']/100)
                y=177-values['dockGap']//2
                if values['hudEnabled']:
                    for i in range(10):
                        if values['showHearts']:rect(83+i*8,y-10,6,6,'#ec4744')
                        if values['showHunger']:rect(198+i*8,y-10,6,6,'#ca883a')
                for i in range(9):
                    x=81+22*i
                    if values['texture'] or (i==2 and values['selection']):rect(x,y,22,22,'#eeeeee' if i==2 and values['selection'] else '#999999')
                    if values['texture']:rect(x+2,y+2,18,18,'#3d3d3d')
                    size=values['icons']//3
                    if pins[i]:rect(x+11-size//2,y+11-size//2,size,size,['#64d6d4','#e4ac49','#64a946'][i%3])
            p.end()
    main=QVBoxLayout(w);main.setContentsMargins(18,15,18,15)
    title=label("CRAFT YOUR DESKTOP"); title.setFont(QFont(font,20,QFont.Weight.Bold))
    main.addWidget(title)
    xp=QProgressBar();xp.setTextVisible(False);main.addWidget(xp)
    body=QHBoxLayout();main.addLayout(body,1)
    left=QVBoxLayout();body.addLayout(left,2)
    preview=Landscape();preview.setMinimumHeight(132);preview.setMaximumHeight(215)
    left.addWidget(preview)
    nav=QScrollArea();nav.setWidgetResizable(True)
    navpanel=QWidget();nav.setWidget(navpanel);links=QVBoxLayout(navpanel)
    links.setContentsMargins(3,3,3,3);links.setSpacing(3);left.addWidget(nav,1)
    stone=QFrame();stone.setObjectName("stone");body.addWidget(stone,3)
    inside=QVBoxLayout(stone)
    heading=label("");heading.setFont(QFont(font,17,QFont.Weight.Bold));inside.addWidget(heading)
    stack=QStackedWidget();inside.addWidget(stack)
    tabs=[];names=[];actions=[]
    def page(name):
        index=len(tabs)
        tab=button(name,lambda:go(index));tab.setCheckable(True)
        tabs.append(tab);names.append(name);links.addWidget(tab)
        area=QScrollArea();area.setWidgetResizable(True)
        sheet=QWidget();sheet.setObjectName("sheet");area.setWidget(sheet);stack.addWidget(area)
        layout=QVBoxLayout(sheet);layout.setAlignment(Qt.AlignmentFlag.AlignTop);layout.setSpacing(10)
        return layout
    def row(layout,name):
        container=QWidget();container.setObjectName("row")
        line=QHBoxLayout(container);line.setContentsMargins(0,3,0,3)
        line.addWidget(label(name),1);layout.addWidget(container)
        return line
    def control(layout,item):
        key=item['key'];line=row(layout,item['label'])
        def changed(val):
            values[key]=val
            if type(val)==bool:widget.setText("ON" if val else "OFF")
            else:readout.setText(str(val)+item.get('unit',''))
            preview.update()
        if type(defaults[key])==bool:
            widget=QPushButton();widget.setCheckable(True);widget.setMinimumWidth(85)
            widget.toggled.connect(changed);line.addWidget(widget)
            setval=widget.setChecked
        else:
            widget=QSlider(Qt.Orientation.Horizontal);widget.setMinimumWidth(118)
            lo=item['min'];step=item['step'];widget.setRange(0,(item['max']-lo)//step)
            readout=label("");readout.setMinimumWidth(71)
            widget.valueChanged.connect(lambda i:changed(lo+i*step))
            line.addWidget(widget,1);line.addWidget(readout)
            setval=lambda n:widget.setValue((n-lo)//step)
        def apply(data):
            if key in data: setval(data[key]);changed(data[key])
        actions.append(apply);apply(defaults)
        if item.get('desc'): layout.addWidget(label(item['desc']))
    welcome=page("Welcome")
    welcome.addWidget(label("Pick a starting look. Fine-tune any page before installing. The preview illustrates the desktop layout."))
    def preset(data):
        for fn in actions:fn({**defaults,**data})
        go(1)
    for name,data in [
        ("Survival  /  Classic",{}),
        ("Creative  /  Quiet desktop",dict(desktopRain=False,desktopStats=False,soundMuted=True,showPlayer=False)),
        ("End  /  Dark mode",dict(darkTheme=True,desktopRain=False,clock24h=True,soundVolume=18)),
        ("Minimal  /  Hotbar only",dict(hudEnabled=False,widgetsEnabled=False,systemTrayEnabled=False,desktopRain=False,soundMuted=True))]:
        welcome.addWidget(button(name,lambda data=data:preset(data)))
    welcome.addWidget(label("Back and Next keep your choices. Close the window to cancel. Skip uses the original defaults."))
    look=page("Appearance")
    control(look,dict(key='darkTheme',label='Dark menus'))
    material=QComboBox()
    for name,color in [('Stone','#c6c6c6'),('Moss','#aebf98'),('Ice','#b7d5e0'),('Sand','#d6c6a0'),('Cherry','#e5bdc8'),('Amethyst','#cbc0e6')]:
        material.addItem(name,color)
    row(look,"Light inventory material").addWidget(material)
    status=label("Keep current wallpaper")
    def wallpaper(path):
        if not path:return
        image=QPixmap(str(path))
        if image.isNull():
            QMessageBox.warning(w,"Wallpaper","Choose a readable image.");return
        wall[:]=[Path(path),image];status.setText(Path(path).name);preview.update()
    def clearwall():
        wall[:]=[None,QPixmap()];status.setText("Keep current wallpaper");preview.update()
    look.addWidget(label("Wallpaper • requires swaybg and replaces its current background when the shell starts."))
    look.addWidget(status)
    look.addWidget(button("Keep existing background",clearwall))
    if (repo/'wallpapers/voxel-sunset.png').exists():
        look.addWidget(button("Voxel Sunset",lambda:wallpaper(repo/'wallpapers/voxel-sunset.png')))
    look.addWidget(button("Choose image...",lambda:wallpaper(QFileDialog.getOpenFileName(w,"Wallpaper",str(home),"Images (*.png *.jpg *.jpeg *.webp *.bmp)")[0])))
    for name,items in groups.items():
        section=page(name)
        if name=="Panel details":section.addWidget(label("Installation-only styling. Corner controls require the hotbar."))
        for item in items:control(section,item)
        if name=='Hotbar & HUD':
            bar=page("Pinned apps")
            bar.addWidget(label("Enter app names or desktop IDs. Separate fallback names with | or clear a slot to leave it empty."))
            def edit(i,text):
                pins[i]=text.strip();preview.update()
            for i,text in enumerate(pins):
                field=QLineEdit(text);field.textChanged.connect(lambda text,i=i:edit(i,text))
                row(bar,"Slot "+str(i+1)).addWidget(field,3)
    system=page("Integration")
    mode=QComboBox()
    for title_,mode_ in [("Manual","none"),("Hyprland Lua","lua"),("Legacy .conf","legacy")]:mode.addItem(title_,mode_)
    mode.setCurrentIndex(max(0,mode.findData(a.integrate or 'none')))
    mode.setEnabled(a.integrate is None)
    row(system,"Hyprland configuration").addWidget(mode)
    def switch(name,checked=False):
        b=QPushButton();b.setCheckable(True);b.setMinimumWidth(85)
        b.toggled.connect(lambda yes:b.setText("ON" if yes else "OFF"))
        b.setText("OFF");b.setChecked(checked);row(system,name).addWidget(b)
        return b
    startup=switch("Start when signing in",bool(a.integrate and a.integrate!='none'))
    bindings=switch("Install shell shortcuts",startup.isChecked())
    def update_mode():
        for b in (startup,bindings):b.setEnabled(mode.currentData()!='none')
    mode.currentIndexChanged.connect(update_mode);update_mode()
    system.addWidget(label("Shortcuts replace conflicting Super, Super+I, Super+V, Super+Shift+N and Super+period bindings. Escape dismisses panels. A backup is saved first."))
    launch=switch("Launch after installing")
    system.addWidget(label("Stop your previous desktop shell and notification daemon before launching. Vault5 and lock-screen tools remain separate."))
    end=page("Finish")
    summary=label("");end.addWidget(summary)
    footer=QHBoxLayout();main.addLayout(footer)
    back=button("Back",lambda:go(stack.currentIndex()-1));footer.addWidget(back)
    def finish(skip=False):
        if a.preview and skip: w.close();return
        if skip:
            if QMessageBox.question(w,"Use defaults?","Discard wizard choices and install the original defaults?")!=QMessageBox.StandardButton.Yes:return
            result.update(mode=a.integrate or 'none',startup=True,bindings=True,launch=False)
        else:
            values['inventoryColor']=material.currentData()
            result.update(mode=mode.currentData(),startup=startup.isChecked(),bindings=bindings.isChecked(),
                launch=launch.isChecked(),wall=wall[0],values=values,pins=pins,settings=QSettings)
        w.close()
    footer.addWidget(button("Skip • use defaults",lambda:finish(True)))
    footer.addStretch()
    forward=button("Next",lambda:finish() if stack.currentIndex()==len(tabs)-1 else go(stack.currentIndex()+1))
    forward.setObjectName("go");forward.setMinimumWidth(155);footer.addWidget(forward)
    def go(index):
        stack.setCurrentIndex(index)
        for j,t in enumerate(tabs):t.setChecked(j==index)
        nav.ensureWidgetVisible(tabs[index],0,5)
        heading.setText(names[index]);xp.setRange(0,len(tabs));xp.setValue(index+1)
        title.setText(f"CRAFT YOUR DESKTOP    {index+1} / {len(tabs)}")
        back.setEnabled(index>0)
        forward.setText(("End preview" if a.preview else "Install shell") if index==len(tabs)-1 else "Next")
        if index==len(tabs)-1:
            enabled=sum(v is True for v in values.values())
            integration=mode.currentData()!='none'
            summary.setText("\n\n".join(["Preview only. No files will change." if a.preview else "Ready to install in "+str(base),
                ("Dark" if values["darkTheme"] else "Classic / "+material.currentText())+" • "+status.text(),
                f"{enabled} toggles enabled • {sum(bool(p) for p in pins)} hotbar slots assigned",
                "Sound: "+("Muted" if values["soundMuted"] else str(values["soundVolume"])+"%"),
                "Integration: "+mode.currentText(),
                "Autostart: "+("Yes" if integration and startup.isChecked() else "No"),
                "Shortcuts: "+("Yes" if integration and bindings.isChecked() else "No"),
                "Launch now: "+("Yes" if launch.isChecked() else "No")]))
    go(0);w.show();app.exec()
    if not result or a.preview: raise SystemExit(0)
    return result

def write_choices(stage, choices):
    if 'values' not in choices:return
    style_stage(stage,choices['values'])
    settings=choices['settings']
    for name,data in [('options',{k:v for k,v in choices['values'].items() if k not in {x[0] for x in EXTRA}}),('pins',{'pinsJson':json.dumps(choices['pins'])})]:
        store=settings(str(stage/(name+'.ini')),settings.Format.IniFormat)
        for key,value in data.items():store.setValue(key,value)
        store.sync()
        if store.status()!=settings.Status.NoError:raise SystemExit("Could not save "+name)
    if choices['wall']:
        src=choices['wall'];target=Path("essentials-data")/("wallpaper"+src.suffix.lower())
        (stage/target.parent).mkdir(exist_ok=True,mode=0o700)
        shutil.copyfile(src,stage/target)
        (stage/target.parent/'wallpaper-path').write_text(str(base/target))

if a.preview: customize()
if os.geteuid()==0: raise SystemExit('Run as your regular user.')
if base.exists() or base.is_symlink(): raise SystemExit('Existing shell configuration: nothing overwritten.')
if not (repo/'source/shell.qml').is_file(): raise SystemExit('Exported source missing.')
qs=shutil.which('qs') or shutil.which('quickshell')
if not qs: raise SystemExit('Quickshell missing.')
choices=dict(mode=a.integrate or "none",startup=True,bindings=True,launch=False) if a.defaults else customize()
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
    write_choices(stage,choices)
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
mode=choices["mode"] if choices["startup"] or choices["bindings"] else "none"
if mode!='none':
    target=lua if mode=='lua' else legacy
    if not target.is_file() or target.is_symlink():print('No regular matching main config; use the integration example manually.')
    else:
        original=target.read_text(); mark='MINECRAFT NATIVE SHELL INTEGRATION'
        if mark in original:print('Integration already present; skipping.')
        else:
            block=(repo/('hyprland-example.lua' if mode=='lua' else 'hyprland-example.conf')).read_text()
            block=integration_block(block,mode,choices)
            backup=target.with_name(target.name+'.minecraft-'+str(time.time_ns())+'.bak');shutil.copy2(target,backup)
            with target.open('a') as f:f.write('\n'+block+'\n')
            print('Integration added; backup:',backup,'\nReview conflicts and run hyprctl reload. Startup occurs at next login.')
print('Installed:',base)
print('After stopping your previous desktop shell/notification daemon, start with:\n  ~/.local/bin/minecraft-shell start')
print('To use the included AI wallpaper, run the Wallpaper > Restore option after starting, or use swaybg manually.')
print('Display editor requires Lua-compatible Hyprland; update checker requires Arch checkupdates. Network and audio require their existing services.')


if choices["launch"]:
    subprocess.run([qs,"-p",str(base/"shell.qml"),"--no-duplicate","-d"],check=True)
