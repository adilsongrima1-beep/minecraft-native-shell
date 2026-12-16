-- Example only: merge into your existing compatible Lua-based Hyprland configuration.
-- Remove existing conflicting bindings and shell startup hooks first.
local home = os.getenv("HOME")
local mc = home .. "/.config/quickshell/minecraft-native/shell.qml"
hl.on("hyprland.start", function()
    hl.exec_cmd("qs -p " .. mc .. " -d")
end)
hl.unbind("SUPER + SUPER_L")
hl.unbind("Super_L")
hl.bind("Super_L", hl.dsp.exec_cmd(home .. "/.local/bin/minecraft-shell inventory"), {release = true})
-- Optional, only after installing and testing Qylock's Minecraft lock screen:
-- hl.unbind("SUPER + L")
-- hl.bind("SUPER + L", hl.dsp.exec_cmd(home .. "/.local/share/quickshell-lockscreen/lock.sh minecraft"))
