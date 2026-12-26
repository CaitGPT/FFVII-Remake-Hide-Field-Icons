-- Hide Field Icons for FINAL FANTASY VII REMAKE INTERGRADE (UE4SS 4 Lua).
--
-- The game marks ladders, crawl spaces and other field actions with particle effects that its own code spawns by name
-- (the names are strings in ff7remake_.exe). Remake draws them with Unreal's ParticleSystemComponent (UE 4.18), where
-- Rebirth uses Niagara. The mod keeps the components that draw one of these effects and hides them with SetHiddenInGame.
-- O on the keyboard, or Right on the D-pad, shows them and hides them again (HideFieldIcons.ini).
--
-- Remake reads its input before Unreal does: PlayerController:IsInputKeyDown is false for every key. The game's own
-- EndSystemAPI:IsInputKeyDown knows only controller buttons, and turns the keyboard's keys into them (the right arrow is
-- D-pad Right). O is no controller button, so UE4SS reports it.
local HERE = debug.getinfo(1, "S").source:gsub("^@", ""):match("^(.*[\\/])") or ""
local VERSION = "1.1.0"
local ICONS = {
    FX_Menu_FieldActionMarker_01 = true, FX_Menu_FieldActionMarker_02 = true, FX_Menu_FieldActionMarker_03 = true,
    FX_Menu_FieldActionMarker_04 = true, FX_Menu_FieldActionRedXIII_01 = true, FX_Menu_FieldActionJuke_01 = true,
}
local DEBUG = false         -- true: log every icon, every press and a count now and then

local function log(s) print("[HideFieldIcons] " .. s .. "\n") end
local function debug(s) if DEBUG then log(s) end end
log("start " .. VERSION)
local settings = require("read_settings")(HERE, log)
local hidden = settings.StartHidden
local made, waiting, icons = {}, {}, {}     -- new components; those with no effect yet; the icons' components
local seen, counts = {}, { made = 0, icons = 0, byGame = 0 }
local frame = 0

local function valid(o) return o ~= nil and o:IsValid() end
local function default(path) local o = StaticFindObject(path); if valid(o) then return o end end

-- The effect a component draws: its asset's name, or nil while it has none
local function effectOf(c)
    local t = c.Template
    if not valid(t) then return nil end
    return t:GetFName():ToString()
end
local function setHidden(c, on) c:SetHiddenInGame(on, false) end

local function look(entry)
    local c = entry.c
    if not valid(c) then return true end
    local name = effectOf(c)
    if not name then return false end
    if DEBUG and not seen[name] and (ICONS[name] or name:find("Menu") or name:find("Field")) then
        seen[name] = true
        log("effect seen: " .. name .. " in " .. c:GetFullName())
    end
    if ICONS[name] then
        counts.icons = counts.icons + 1
        icons[#icons + 1] = { c = c, name = name }
        if hidden then setHidden(c, true) end
        debug(("icon %d: %s, %s, %d frame(s) after it was made"):format(counts.icons, name, hidden and "hidden" or "shown", frame - entry.frame))
    end
    return true
end

local statics, fieldApi, battleApi, systemApi, noName
local controller, commands          -- kept when the game makes them: searching for one costs up to 50 ms here

-- The Commands menu is open: its panel with the characters' names is faded in. Nothing else tells, and Right moves its cursor
local function commandsOpen()
    if not valid(commands) then return false end
    return commands.Command_Switching.WidgetTree.RootWidget.ContentColorAndOpacity.A > 0.5
end

-- Why a press does not count now, or nil
local function blocked()
    if valid(statics) and valid(controller) and statics:IsGamePaused(controller) then return "the game is paused" end
    if valid(fieldApi) and not fieldApi:IsEnableFieldControler(false) then return "the field controls are off" end
    -- Enemies counted: a fight. Enemies that have not noticed the player do not count
    if valid(battleApi) then
        local n = #battleApi:GetEnemyMembers(noName, false)
        if n > 0 then return "in a battle (" .. n .. " enemies)" end
    end
    if commandsOpen() then return "the Commands menu is open" end
end

local function toggle(by)
    local why = blocked()
    if why then debug(by .. " pressed, not now: " .. why); return end
    hidden = not hidden
    local n = 0
    for _, i in ipairs(icons) do if valid(i.c) then setHidden(i.c, hidden); n = n + 1 end end
    debug(("%s: icons %s (%d)"):format(by, hidden and "hidden" or "shown", n))
end

local keyPressed, button, buttonWasDown = false, nil, true
local function keys()
    if keyPressed then keyPressed = false; toggle(settings.Key) end
    if not button then return end
    local down = systemApi:IsInputKeyDown(button)
    if down and not buttonWasDown then toggle(settings.Button) end
    buttonWasDown = down
end

local function everyFrame()
    frame = frame + 1
    if #made > 0 then local m = made; made = {}; for _, e in ipairs(m) do if not look(e) then waiting[#waiting + 1] = e end end end
    for i = #waiting, 1, -1 do
        local e = waiting[i]
        if frame - e.frame > 120 or look(e) then waiting[i] = waiting[#waiting]; waiting[#waiting] = nil end
    end
    if frame % 10 == 0 then
        for i = #icons, 1, -1 do
            local e = icons[i]
            if not valid(e.c) then icons[i] = icons[#icons]; icons[#icons] = nil
            elseif hidden and not e.c.bHiddenInGame then counts.byGame = counts.byGame + 1; setHidden(e.c, true); debug("shown again by the game, hidden again: " .. e.name) end
        end
    end
    keys()
    if DEBUG and frame % 1800 == 0 then log(("status: %d effect components made, %d icons found, %d tracked, %d waiting, %d shown again by the game"):format(counts.made, counts.icons, #icons, #waiting, counts.byGame)) end
end

statics, fieldApi = default("/Script/Engine.Default__GameplayStatics"), default("/Script/EndGame.Default__EndFieldAPI")
battleApi, systemApi = default("/Script/EndGame.Default__EndBattleAPI"), default("/Script/EndGame.Default__EndSystemAPI")
noName = FName("None")
if systemApi and settings.Button ~= "" then button = { KeyName = FName(settings.Button) } end
for name, o in pairs({ GameplayStatics = statics or false, EndFieldAPI = fieldApi or false, EndBattleAPI = battleApi or false, EndSystemAPI = systemApi or false }) do
    if not o then log(name .. " is missing: this game version may need an update of the mod") end
end
NotifyOnNewObject("/Script/Engine.ParticleSystemComponent", function(c)
    counts.made = counts.made + 1
    made[#made + 1] = { c = c, frame = frame }
end)
NotifyOnNewObject("/Script/Engine.PlayerController", function(c)
    if c:GetFName():ToString():find("^Default__") then return end      -- a class's own default object, not a player
    controller = c
    debug("player controller: " .. c:GetFName():ToString())
end)
NotifyOnNewObject("/Script/EndGame.EndFieldCommandMenu", function(w)
    if w:GetFName():ToString():find("^Default__") then return end
    commands = w
end)
if settings.Key ~= "" then
    local key = Key[settings.Key:upper()]
    if key then RegisterKeyBind(key, function() keyPressed = true end)      -- another thread: only leave a note for the next frame
    else log("HideFieldIcons.ini: there is no key called " .. settings.Key) end
end
local failed = 0
local function guarded()
    local ok, err = pcall(everyFrame)
    if not ok then failed = failed + 1; if failed <= 10 then log("error: " .. tostring(err)) end end
    return failed > 200          -- true stops the loop: never keep failing every frame
end
LoopInGameThreadAfterFrames(1, guarded)
