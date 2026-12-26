-- Reads HideFieldIcons.ini, beside this file. The mod makes that file at its first start and the zip has none, so copying an
-- update over the mod keeps the player's. Version 1.0.0 had a settings.lua: its values go into the INI once, and it stays as it is.
-- Whatever the INI already says counts; a setting that is missing there comes from settings.lua if there is one, or is the default.
local FILE, SECTION = "HideFieldIcons.ini", "HideFieldIcons"
local NAMES = { "Key", "Button", "StartHidden" }
local DEFAULTS = { Key = "O", Button = "Gamepad_DPad_Right", StartHidden = "true" }
local NEW = [[
; Settings for Hide Field Icons. Change a value, save the file and start the game again.
; (A settings.lua beside this file is from version 1.0.0. Its values were taken over; it is not used any more.)

[HideFieldIcons]
; Keyboard key that shows and hides the icons: a letter such as O, or a name such as F6, HOME or NUM_FIVE. off = none
Key=<Key>

; Controller button that does the same. off = none
; Others: Gamepad_DPad_Left, Gamepad_DPad_Up, Gamepad_DPad_Down, Gamepad_RightThumbstick (press the right stick)
; The game sees the keyboard's arrow keys as the D-pad, so the right arrow works too.
Button=<Button>

; Icons hidden when the game starts: true or false
StartHidden=<StartHidden>
]]

local function trim(s) return s:match("^%s*(.-)%s*$") end

-- The values in the text, and the place right after the section's line (nil without a section). As reLink reads it: ; and # start a comment
local function parse(text)
    local values, after, active, pos = {}, nil, false, 1
    if text:sub(1, 3) == "\239\187\191" then pos = 4 end        -- a byte order mark
    while pos <= #text do
        local stop = text:find("\n", pos, true) or #text
        local line = trim(text:sub(pos, stop))
        pos = stop + 1
        local section = line:match("^%[(.-)%]")
        if section then
            active = trim(section):lower() == SECTION:lower()
            if active and not after then after = pos end
        elseif active and not line:find("^[;#]") then
            local key, value = line:match("^(.-)=(.*)$")
            for _, name in ipairs(NAMES) do
                if key and trim(key):lower() == name:lower() and not values[name] then values[name] = trim(value:match("^[^;#]*")) end
            end
        end
    end
    return values, after
end

-- What 1.0.0's settings.lua says, as INI values; nil without that file; false when it has a mistake in it
local function old(folder, log)
    local f, _, code = io.open(folder .. "settings.lua", "rb")
    if f then f:close() elseif code == 2 then return nil end
    local ok, t = pcall(dofile, folder .. "settings.lua")
    if not ok or type(t) ~= "table" then
        log("settings.lua has a mistake in it, so its values can't be taken over yet: " .. tostring(t))
        return false
    end
    local function name(v) return (not v or v == "") and "off" or (tostring(v):gsub("[\r\n]", " ")) end
    return { Key = name(t.Key), Button = name(t.Button), StartHidden = tostring(t.StartHidden ~= false) }
end

local function write(path, text, log)
    local f, why = io.open(path, "wb")
    local ok = f and f:write(text)
    if f then ok = f:close() and ok end
    if not ok then log(FILE .. " can't be written: " .. tostring(why)) end
    return ok
end

return function(folder, log)
    local path = folder .. FILE
    local values, after, text = {}, nil, nil
    local f, why, code = io.open(path, "rb")
    if f then
        text = f:read("a") or ""
        f:close()
        if text:find("\0", 1, true) then log(FILE .. " must be saved as UTF-8: it is not used"); code = -1
        else values, after = parse(text) end
    elseif code ~= 2 then log(FILE .. " can't be read: " .. tostring(why)) end     -- 2: there is none yet
    local usable = f and code ~= -1 or code == 2

    local missing = {}
    for _, name in ipairs(NAMES) do if not values[name] then missing[#missing + 1] = name end end
    if #missing > 0 then
        local from = old(folder, log)
        for _, name in ipairs(missing) do values[name] = (from or DEFAULTS)[name] end
        if usable and from ~= false then
            local wrote
            if not text then
                wrote = write(path, (NEW:gsub("<(%w+)>", values):gsub("\r?\n", "\r\n")), log)
            elseif from then        -- reLink can have made the file, with only the setting that was changed there
                local eol = text:find("\n", 1, true) and not text:find("\r\n", 1, true) and "\n" or "\r\n"
                local add = ""
                for _, name in ipairs(missing) do add = add .. name .. "=" .. values[name] .. eol end
                if not after then after = #text + 1; add = "[" .. SECTION .. "]" .. eol .. add end
                if after > 1 and text:sub(after - 1, after - 1) ~= "\n" then add = eol .. add end
                wrote = write(path, text:sub(1, after - 1) .. add .. text:sub(after), log)
            end
            if wrote then log(from and "the values of settings.lua are in " .. FILE .. " now" or FILE .. " made") end
        end
    end

    local function off(v) local l = v:lower(); return (l == "off" or l == "none") and "" or v end
    local hidden = values.StartHidden:lower()
    return { Key = off(values.Key), Button = off(values.Button),
             StartHidden = not (hidden == "false" or hidden == "0" or hidden == "off" or hidden == "no") }
end
