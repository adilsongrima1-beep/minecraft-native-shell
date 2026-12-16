import json, sys, unicodedata, urllib.request, urllib.parse, urllib.error, subprocess, shutil, time, re
from pathlib import Path

CONFIG = Path.home() / '.config/minecraft-native'
GROUPS = {
'Faces': '😀 😃 😄 😁 😆 😅 😂 🤣 🥲 ☺️ 😊 😇 🙂 🙃 😉 😌 😍 🥰 😘 😗 😙 😚 😋 😛 😜 🤪 😝 🤑 🤗 🤭 🫢 🫣 🤫 🤔 🫡 🤐 🤨 😐 😑 😶 🫥 😏 😒 🙄 😬 😮‍💨 🤥 😔 😪 🤤 😴 😷 🤒 🤕 🤢 🤮 🤧 🥵 🥶 🥴 😵 🤯 🤠 🥳 🥸 😎 🤓 🧐 😕 🫤 😟 🙁 ☹️ 😮 😯 😲 😳 🥺 🥹 😦 😧 😨 😰 😥 😢 😭 😱 😖 😣 😞 😓 😩 😫 🥱 😤 😡 😠 🤬 😈 👿 💀 ☠️ 💩 🤡 👹 👺 👻 👽 👾 🤖 😺 😸 😹 😻 😼 😽 🙀 😿 😾',
'People': '👋 🤚 🖐️ ✋ 🖖 🫱 🫲 👌 🤌 🤏 ✌️ 🤞 🫰 🤟 🤘 🤙 👈 👉 👆 🖕 👇 ☝️ 🫵 👍 👎 ✊ 👊 🤛 🤜 👏 🙌 🫶 👐 🤲 🤝 🙏 ✍️ 💅 🤳 💪 🦾 🦿 🦵 🦶 👂 👃 🧠 🫀 🫁 🦷 🦴 👀 👁️ 👅 👄 🫦 👶 🧒 👦 👧 🧑 👨 👩 🧓 👴 👵 👮 🕵️ 💂 👷 🤴 👸 👰 🤵 👼 🎅 🧙 🧚 🧛 🧜 🧝 🧞 🧟 🙍 🙎 🙅 🙆 💁 🙋 🧏 🙇 🤦 🤷 🚶 🧍 🧎 🏃 💃 🕺 🕴️ 👫 👬 👭 💏 💑 👪 🗣️ 👤 👥 🫂',
'Nature': '🐶 🐱 🐭 🐹 🐰 🦊 🐻 🐼 🐨 🐯 🦁 🐮 🐷 🐸 🐵 🙈 🙉 🙊 🐒 🐔 🐧 🐦 🐤 🦆 🦅 🦉 🦇 🐺 🐗 🐴 🦄 🐝 🪲 🦋 🐌 🐞 🐜 🕷️ 🦂 🦟 🐢 🐍 🦎 🦖 🦕 🐙 🦑 🦐 🦞 🦀 🐡 🐠 🐟 🐬 🐳 🐋 🦈 🐊 🐅 🐆 🦓 🦍 🦧 🐘 🦛 🦏 🐪 🦒 🦘 🦬 🐃 🐂 🐄 🐎 🐖 🐏 🐑 🦙 🐐 🦌 🐕 🐈 🪶 🦃 🦚 🦜 🦢 🦩 🕊️ 🐇 🦝 🦨 🦡 🦦 🦥 🐁 🐀 🐿️ 🦔 🐾 🐉 🐲 🌵 🎄 🌲 🌳 🌴 🪵 🌱 🌿 ☘️ 🍀 🎍 🪴 🎋 🍃 🍂 🍁 🍄 🐚 🪨 🌾 💐 🌷 🌹 🥀 🌺 🌸 🌼 🌻 🌎 🌍 🌏 🌕 🌙 ⭐ 🌟 ✨ ⚡ ☄️ 💥 🔥 🌈 ☀️ 🌤️ ⛅ 🌥️ ☁️ 🌦️ 🌧️ ⛈️ 🌩️ ❄️ ☃️ ⛄ 🌬️ 💨 💧 💦 ☔ ☂️ 🌊',
'Food': '🍎 🍐 🍊 🍋 🍌 🍉 🍇 🍓 🫐 🍈 🍒 🍑 🥭 🍍 🥥 🥝 🍅 🍆 🥑 🥦 🥬 🥒 🌶️ 🫑 🌽 🥕 🫒 🧄 🧅 🥔 🍠 🥐 🥯 🍞 🥖 🧀 🥚 🍳 🧈 🥞 🧇 🥓 🥩 🍗 🍖 🌭 🍔 🍟 🍕 🥪 🥙 🧆 🌮 🌯 🫔 🥗 🥘 🫕 🍝 🍜 🍲 🍛 🍣 🍱 🥟 🦪 🍤 🍙 🍚 🍘 🍥 🥠 🍢 🍡 🍧 🍨 🍦 🥧 🧁 🍰 🎂 🍮 🍭 🍬 🍫 🍿 🍩 🍪 🌰 🥜 🍯 🥛 🍼 🫖 ☕ 🍵 🧃 🥤 🧋 🍽️ 🍴 🥄',
'Activities': '⚽ 🏀 🏈 ⚾ 🥎 🎾 🏐 🏉 🥏 🎱 🪀 🏓 🏸 🥅 🏒 🏑 🥍 🏏 🪃 🥊 🥋 🎯 🛹 🛼 🛷 ⛸️ 🥌 🎿 ⛷️ 🏂 🪂 🏋️ 🤼 🤸 ⛹️ 🤺 🤾 🏌️ 🏇 🧘 🏄 🏊 🤽 🚣 🧗 🚵 🚴 🏆 🥇 🥈 🥉 🏅 🎖️ 🏵️ 🎗️ 🎫 🎟️ 🎪 🤹 🎭 🩰 🎨 🎬 🎤 🎧 🎼 🎹 🥁 🎷 🎺 🎸 🪕 🎻 🎲 ♟️ 🎮 🕹️ 🧩',
'Objects': '🚗 🚕 🚙 🚌 🚎 🏎️ 🚓 🚑 🚒 🚐 🛻 🚚 🚛 🚜 🏍️ 🛵 🚲 🛴 🚨 🚔 🚍 🚘 🚖 🚡 🚠 🚟 🚃 🚋 🚞 🚝 🚄 🚅 🚈 🚂 🚆 🚇 🚊 🚉 ✈️ 🛫 🛬 🛩️ 💺 🛰️ 🚀 🛸 🚁 🛶 ⛵ 🚤 🛥️ 🛳️ ⛴️ 🚢 ⚓ 🏠 🏡 🏢 🏥 🏫 🏰 🏯 🏝️ 🏔️ 🏕️ ⛺ 🗻 🗼 🗽 🗿 ⌚ 📱 💻 ⌨️ 🖥️ 🖨️ 🖱️ 🖲️ 💽 💾 💿 📀 🕹️ 📷 📸 📹 🎥 📽️ 📞 ☎️ 📺 📻 🎙️ 🧭 ⏱️ ⏲️ ⏰ 🕰️ ⌛ ⏳ 📡 🔋 🔌 💡 🔦 🕯️ 🧯 🛢️ 💸 💵 💴 💶 💷 🪙 💰 💳 💎 ⚖️ 🪜 🧰 🪛 🔧 🔨 ⚒️ 🛠️ ⛏️ 🪓 🪚 🔩 ⚙️ 🧱 ⛓️ 🧲 🔫 💣 🧨 🪓 🔪 🗡️ ⚔️ 🛡️ 🚬 ⚰️ 🪦 ⚱️ 🏺 🔮 📿 🧿 💈 ⚗️ 🔭 🔬 🕳️ 🩹 🩺 💊 💉 🩸 🧬 🦠 🧪 🌡️ 🧹 🪠 🧺 🧻 🚽 🚰 🚿 🛁 🧼 🪥 🪒 🧽 🧴 🛎️ 🔑 🗝️ 🚪 🪑 🛋️ 🛏️ 🧸 🖼️ 🪞 🪟 🛍️ 🛒 🎁 🎈 🎏 🎀 🎊 🎉 🪅 🪩 📩 📨 ✉️ 💌 📧 📦 📫 📪 📮 📜 📃 📄 📑 🧾 📊 📈 📉 🗒️ 🗓️ 📆 📅 📇 🗃️ 🗳️ 🗄️ 📋 📁 📂 🗂️ 🗞️ 📰 📓 📔 📒 📕 📗 📘 📙 📚 📖 🔖 🧷 🔗 📎 🖇️ 📐 📏 🧮 📌 📍 ✂️ 🖊️ 🖋️ ✒️ 🖌️ 🖍️ 📝 ✏️ 🔍 🔎 🔏 🔐 🔒 🔓',
'Symbols': '❤️ 🧡 💛 💚 💙 💜 🖤 🤍 🤎 🩷 🩵 🩶 💔 ❤️‍🔥 ❤️‍🩹 ❣️ 💕 💞 💓 💗 💖 💘 💝 💟 ☮️ ✝️ ☪️ 🕉️ ☸️ ✡️ 🔯 🕎 ☯️ ☦️ 🛐 ⛎ ♈ ♉ ♊ ♋ ♌ ♍ ♎ ♏ ♐ ♑ ♒ ♓ 🆔 ⚛️ 🉑 ☢️ ☣️ 📴 📳 🈶 🈚 🈸 🈺 🈷️ ✴️ 🆚 💮 🉐 ㊙️ ㊗️ 🈴 🈵 🈹 🈲 🅰️ 🅱️ 🆎 🆑 🅾️ 🆘 ❌ ⭕ 🛑 ⛔ 📛 🚫 💯 💢 ♨️ 🚷 🚯 🚳 🚱 🔞 📵 🚭 ❗ ❕ ❓ ❔ ‼️ ⁉️ 🔅 🔆 〽️ ⚠️ 🚸 🔱 ⚜️ 🔰 ♻️ ✅ 🈯 💹 ❇️ ✳️ ❎ 🌐 💠 Ⓜ️ 🌀 💤 🏧 🚾 ♿ 🅿️ 🛗 🈳 🈂️ 🛂 🛃 🛄 🛅 🚹 🚺 🚼 ⚧️ 🚻 🚮 🎦 📶 🈁 🔣 ℹ️ 🔤 🔡 🔠 🆖 🆗 🆙 🆒 🆕 🆓 🔟 🔢 ⏏️ ▶️ ⏸️ ⏯️ ⏹️ ⏺️ ⏭️ ⏮️ ⏩ ⏪ ⏫ ⏬ ◀️ 🔼 🔽 ➡️ ⬅️ ⬆️ ⬇️ ↗️ ↘️ ↙️ ↖️ ↕️ ↔️ 🔄 ↪️ ↩️ ⤴️ ⤵️ 🔀 🔁 🔂 🔃 🎵 🎶 ➕ ➖ ➗ ✖️ ♾️ 💲 💱 ™️ ©️ ®️ 〰️ ➰ ➿ 🔚 🔙 🔛 🔝 🔜 ✔️ ☑️ 🔘 🔴 🟠 🟡 🟢 🔵 🟣 ⚫ ⚪ 🟤 🔺 🔻 🔸 🔹 🔶 🔷 🔳 🔲 ▪️ ▫️ ◾ ◽ ◼️ ◻️ 🟥 🟧 🟨 🟩 🟦 🟪 ⬛ ⬜ 🟫',
'Flags': '🏁 🚩 🎌 🏴 🏳️ 🏳️‍🌈 🏳️‍⚧️ 🏴‍☠️ 🇲🇹 🇬🇧 🇺🇸 🇮🇹 🇫🇷 🇩🇪 🇪🇸 🇵🇹 🇪🇺 🇨🇦 🇦🇺 🇯🇵 🇨🇳 🇮🇳 🇧🇷 🇲🇽 🇵🇸 🇺🇦 🇮🇪 🇳🇱 🇧🇪 🇨🇭 🇦🇹 🇵🇱 🇸🇪 🇳🇴 🇫🇮 🇩🇰 🇬🇷 🇹🇷 🇰🇷 🇿🇦 🇳🇿 🇦🇷 🇪🇬 🇸🇦 🇦🇪 🇵🇭 🇮🇩'
}
ALIASES={'😂':'laugh laughing lol tears joy','🤣':'rofl laugh rolling','😭':'cry sob sad tears','🥹':'holding back tears emotional','💀':'skull dead lol','❤️':'red heart love','👍':'thumbs up like yes','👎':'thumbs down dislike no','🔥':'fire lit hot','🙏':'pray thanks please','🎉':'party celebration','😎':'cool sunglasses','💯':'hundred perfect','🇲🇹':'Malta flag','🇬🇧':'UK United Kingdom Britain flag','🇺🇸':'USA United States America flag','🇪🇺':'European Union flag','🏳️‍🌈':'rainbow pride flag','🏳️‍⚧️':'transgender pride flag','❤️‍🔥':'heart on fire','🫶':'heart hands','🤦':'facepalm','🤷':'shrug','🥺':'pleading puppy eyes'}
def emoji_data():
    seen=set(); result=[]
    for category, chars in GROUPS.items():
        for char in chars.split():
            if char in seen: continue
            seen.add(char)
            names=' '.join(unicodedata.name(c,'').lower() for c in char if c not in '\ufe0f\u200d')
            result.append({'char':char,'name':(names+' '+ALIASES.get(char,'')).strip(),'category':category})
    return result

def search(query):
    try: key=(CONFIG/'giphy.key').read_text().strip()
    except OSError: return {'error':'No API key. Run the updater with --giphy-key.'}
    if not key: return {'error':'No API key. Run the updater with --giphy-key.'}
    if not (CONFIG/'giphy-logo.png').is_file(): return {'error':'Install the official Powered by GIPHY logo using --giphy-logo first.'}
    params={'api_key':key,'rating':'pg-13','limit':18}
    endpoint='trending'
    if query.strip(): endpoint='search'; params['q']=query[:50]
    try:
        url='https://api.giphy.com/v1/gifs/'+endpoint+'?'+urllib.parse.urlencode(params)
        with urllib.request.urlopen(url,timeout=15) as r: data=json.load(r)
        items=[]
        for gif in data.get('data',[]):
            im=gif.get('images',{}); small=im.get('fixed_width_small',{}); still=im.get('fixed_width_small_still',{})
            items.append({'title':gif.get('title','GIF'),'creator':gif.get('username',''),'preview':(still.get('url') or im.get('fixed_width_still',{}).get('url') or small.get('url') or im.get('fixed_width',{}).get('url','')),'animation':small.get('url') or im.get('fixed_width',{}).get('url',''),'link':(im.get('downsized',{}).get('url') or im.get('original',{}).get('url') or im.get('fixed_width',{}).get('url') or small.get('url',''))})
        return {'items':[item for item in items if item['link']]}
    except urllib.error.HTTPError as e: return {'error':f'GIPHY returned HTTP {e.code}. Check the key or hourly limit.'}
    except Exception as e: return {'error':'GIPHY request failed ('+type(e).__name__+'). Check network and try again.'}
def active_window():
    try:
        data = json.loads(subprocess.check_output(['hyprctl', '-j', 'activewindow'], timeout=2, stderr=subprocess.DEVNULL))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}

def normalized(address):
    address = str(address or '')
    return address.lower().removeprefix('0x').lstrip('0') if re.fullmatch(r'(?:0x)?[0-9a-fA-F]+', address) else ''

def paste(value, address):
    # Hyprland knows windows, not individual text widgets. Never claim to detect a text box.
    if not shutil.which('wl-copy'):
        return {'message':'Install wl-clipboard to insert items.'}
    try:
        subprocess.run(['wl-copy', '--', value], check=True, timeout=3)
    except (OSError, subprocess.SubprocessError):
        return {'message':'Clipboard unavailable.'}
    if not normalized(address):
        return {'message':'Copied. Open the picker while the target app is focused.'}
    if not shutil.which('wtype'):
        return {'message':'Copied. Install wtype for automatic insertion.'}
    # Allow the compositor to release the layer surface keyboard grab.
    time.sleep(0.18)
    active = {}
    for _ in range(8):
        active = active_window()
        if normalized(active.get('address')) == normalized(address):
            break
        time.sleep(0.09)
    else:
        return {'message':'Copied. Original app is not focused; paste manually.'}
    app = str(active.get('class', '')).lower()
    terminal = app in {'foot','footclient','kitty','alacritty','org.kde.konsole','konsole','wezterm','org.wezfurlong.wezterm','ghostty','com.mitchellh.ghostty','org.gnome.terminal','org.gnome.console'}
    cmd = ['wtype','-M','ctrl'] + (['-M','shift'] if terminal else []) + ['-k','v'] + (['-m','shift'] if terminal else []) + ['-m','ctrl']
    try:
        subprocess.run(cmd, check=True, timeout=3)
        # Allow the target to read the clipboard before handling another selection.
        time.sleep(0.15)
        return {'message':'Inserted into the focused app.'}
    except (OSError, subprocess.SubprocessError):
        return {'message':'Copied. Automatic paste unavailable.'}

if __name__=='__main__':
    action=sys.argv[1]
    if action=='paste':
        result=paste(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '')
    elif action=='capture':
        result={'address':str(active_window().get('address',''))}
    elif action=='emojis':
        result=emoji_data()
    else:
        result=search(sys.argv[2] if len(sys.argv)>2 else '')
    print(json.dumps(result))
