-- MINECRAFT NATIVE SHELL INTEGRATION (Lua Hyprland)
-- Review any conflicting shortcuts and disable old shell startup separately.
local mcHome = os.getenv("HOME")
local mc = "\"" .. mcHome .. "/.local/bin/minecraft-shell\" "
hl.on("hyprland.start", function() hl.exec_cmd(mc .. "start") end)
hl.unbind("SUPER + SUPER_L")
hl.unbind("Super_L")
hl.bind("Super_L", hl.dsp.exec_cmd(mc .. "inventory"), {release = true})
for _, pair in ipairs({{"SUPER + I", "settings"}, {"SUPER + V", "clipboard"}, {"SUPER + SHIFT + N", "notes"}, {"SUPER + period", "emoji"}}) do
    hl.unbind(pair[1])
    hl.bind(pair[1], hl.dsp.exec_cmd(mc .. pair[2]))
end
-- MINECRAFT SHELL ESCAPE V1
-- Escape is non-consuming so normal applications still receive it.
hl.bind("Escape", hl.dsp.exec_cmd(mc .. "dismiss"), { non_consuming = true })
-- MINECRAFT EMOJI PICKER
-- Optional Qylock: install and test it separately before binding SUPER + L.
