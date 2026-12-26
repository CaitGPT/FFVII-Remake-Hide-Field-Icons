"""Runs the mod's script against a small stand-in for the game and UE4SS 4 (needs lupa)."""
import json, shutil, tempfile
from pathlib import Path
import lupa.lua54 as lupa        # UE4SS has Lua 5.4
SCRIPTS = Path(__file__).resolve().parent.parent / "HideFieldIcons/Scripts"
checks = 0

# The settings, with files on disk
START = ("O", "Gamepad_DPad_Right", True)
def settings(d):
    """What the mod gets from folder d, and its log"""
    L = lupa.LuaRuntime(unpack_returned_tuples=True); log = []
    t = L.eval("dofile")(str(SCRIPTS / "read_settings.lua"))(str(d) + "\\", log.append)
    return (t.Key, t.Button, t.StartHidden), log
def case(what, want, ini=None, lua=None, after=None, logs=None):
    """after: the INI's bytes afterwards; None: only that a second start reads the same and writes nothing"""
    global checks; checks += 1
    with tempfile.TemporaryDirectory(prefix="hide field icons ") as t:
        d = Path(t); f = d / "HideFieldIcons.ini"; old = d / "settings.lua"
        if ini is not None: f.write_bytes(ini)
        if lua is not None: old.write_bytes(lua)
        got, log = settings(d)
        assert got == want, (what, got, log)
        if lua is not None: assert old.read_bytes() == lua, what + ": settings.lua was changed"
        now = f.read_bytes() if f.exists() else None
        if after is not None: assert now == (after or None), (what, now)
        if logs: assert any(logs in l for l in log), (what, log)
        again, log = settings(d)
        assert again == want and (f.read_bytes() if f.exists() else None) == now, (what, "second start", again)
        if now and lua is not None:             # once: what settings.lua says later doesn't count
            old.write_bytes(b'return { Key = "Z", Button = "Z", StartHidden = false }'); assert settings(d)[0] == want, what
        return now
def lua(key="O", button="Gamepad_DPad_Right", hidden="true"): return f'-- old\r\nreturn {{\r\n Key = "{key}", -- x\r\n Button = "{button}",\r\n StartHidden = {hidden},\r\n}}\r\n'.encode()
new = case("first start", START, logs="made")
assert new.count(b"\r\n") == new.count(b"\n") and new.isascii() and b"\r\nKey=O\r\n" in new and b"\r\nButton=Gamepad_DPad_Right\r\n" in new and b"\r\nStartHidden=true\r\n" in new and b"<" not in new, new
for k, b, h in (("F6", "Gamepad_DPad_Left", "false"), ("num_five", "Gamepad_RightThumbstick", "true"), ("", "", "false"), ("", "Gamepad_DPad_Up", "true"), ("O", "", "true")):
    now = case(f"1.0.0's {k} {b} {h}", (k, b, h == "true"), lua=lua(k, b, h), logs="settings.lua are in")
    assert f"\r\nKey={k or 'off'}\r\n".encode() in now and f"\r\nButton={b or 'off'}\r\n".encode() in now and f"\r\nStartHidden={h}\r\n".encode() in now
case("1.0.0 with lines deleted: that key was off", ("", "", True), lua=b"return {}")
case("a mistake in settings.lua: defaults, and no INI yet", START, lua=b"return { Key = ", after=b"", logs="mistake")
case("settings.lua without return", START, lua=b"Key = 'F6'", after=b"", logs="mistake")
own = b"; mine\n[Other]\nKey=X\n[hidefieldicons]\n key = F7 ; note\nButton=off\nStartHidden=0\n"
case("the player's INI is not touched", ("F7", "", False), ini=own, after=own)
case("the INI wins over settings.lua", ("F7", "", False), ini=own, lua=lua("F6"), after=own)
relink = b"[HideFieldIcons]\r\nStartHidden=false\r\n"
case("made by reLink, no settings.lua", ("O", "Gamepad_DPad_Right", False), ini=relink, after=relink)
case("made by reLink before settings.lua was read", ("F6", "", False), ini=relink, lua=lua("F6", ""), after=b"[HideFieldIcons]\r\nKey=F6\r\nButton=off\r\nStartHidden=false\r\n")
case("section line without a line end", ("F6", "", False), ini=b"[HideFieldIcons]", lua=lua("F6", "", "false"), after=b"[HideFieldIcons]\r\nKey=F6\r\nButton=off\r\nStartHidden=false\r\n")
case("no section", ("F6", "", False), ini=b"; x\n", lua=lua("F6", "", "false"), after=b"; x\n[HideFieldIcons]\nKey=F6\nButton=off\nStartHidden=false\n")
case("an empty file", START, ini=b"")
case("byte order mark", ("F6", "Gamepad_DPad_Right", True), ini=b"\xef\xbb\xbf[HideFieldIcons]\r\nKey=F6")
utf16 = "[HideFieldIcons]\r\nKey=F6\r\n".encode("utf-16")
with tempfile.TemporaryDirectory() as t:
    checks += 1; f = Path(t, "HideFieldIcons.ini"); f.write_bytes(utf16); Path(t, "settings.lua").write_bytes(lua("F8", ""))
    got, log = settings(Path(t)); assert got == ("F8", "", True) and f.read_bytes() == utf16 and "UTF-8" in log[0], (got, log)
    checks += 1; f.unlink(); f.mkdir()          # can't be opened or made: 1.0.0's values still count
    got, log = settings(Path(t)); assert got == ("F8", "", True) and f.is_dir() and "can't be read" in log[0], (got, log)
page = json.loads((SCRIPTS / "reFramework.json").read_text(encoding="utf-8")); checks += 1
assert page["config"] == {"file": "HideFieldIcons.ini", "section": "HideFieldIcons"} and {s["id"]: s["default"] for s in page["settings"]} == dict(zip(("Key", "Button", "StartHidden"), START))
print("settings:", checks, "checks passed"); checks = 0

# The mod
with tempfile.TemporaryDirectory(prefix="hide field icons ") as folder:
    shutil.copytree(SCRIPTS, folder, dirs_exist_ok=True)
    L = lupa.LuaRuntime(unpack_returned_tuples=True); g = L.globals()
    L.execute(('''
LOG, NOTIFY, LOOP, DOWN, PAUSED, FIELD, SEARCHES, ENEMIES = {}, {}, nil, {}, false, true, 0, {}
function print(s) LOG[#LOG + 1] = s end
local M = {}; M.__index = M
function M:IsValid() return self.alive end
function M:GetFName() local n = self.name; return { ToString = function() return n end } end
function M:GetFullName() return "Component " .. self.name end
function M:SetHiddenInGame(h, p) assert(p == false); self.bHiddenInGame = h end
function M:IsGamePaused(w) assert(w) return PAUSED end
function M:IsEnableFieldControler(b) return FIELD end
function M:GetEnemyMembers(n, f) assert(n == "None" and f == false) return ENEMIES end
function M:IsInputKeyDown(k) assert(self.name:find("EndSystemAPI") and k.KeyName ~= "O") return DOWN[k.KeyName] or false end
function obj(n) return setmetatable({ alive = true, name = n, bHiddenInGame = false }, M) end
function StaticFindObject(p) return obj(p) end
function FindFirstOf(c) SEARCHES = SEARCHES + 1; return obj(c) end
function FName(s) return s end
function NotifyOnNewObject(c, f) NOTIFY[c:match("%.(.+)$")] = f end
function LoopInGameThreadAfterFrames(n, f) LOOP = f end
Key = { O = 79 }
function RegisterKeyBind(k, f) assert(k == 79) PRESS_O = f end
function make(fx) local c = obj("c"); if fx then c.Template = obj(fx) end; NOTIFY.ParticleSystemComponent(c); return c end
function run(n) for _ = 1, n do assert(not LOOP()) end end
'''))
    g.package.path = folder + "\\?.lua"
    L.eval("dofile")(folder + "\\main.lua")
    assert Path(folder, "HideFieldIcons.ini").exists(), "the INI was not made beside main.lua"
    def ok(expr, what):
        global checks; checks += 1; assert L.eval(expr), what + "\n" + "".join(g.LOG[i] for i in range(1, len(g.LOG) + 1))
    L.execute('pc = obj("PC"); NOTIFY.PlayerController(pc); NOTIFY.PlayerController(obj("Default__PC")); run(31); a = make("FX_Menu_FieldActionMarker_01"); b = make("FX_Fire"); late = make(nil); run(1)')
    ok("a.bHiddenInGame and not b.bHiddenInGame", "an icon is hidden, another effect is not")
    L.execute('late.Template = obj("FX_Menu_FieldActionMarker_03"); run(1)'); ok("late.bHiddenInGame", "an effect given later")
    def press(k): L.execute("PRESS_O() run(3)" if k == "O" else f'DOWN["{k}"] = true; run(3); DOWN["{k}"] = false; run(1)')
    press("O"); ok("not a.bHiddenInGame and not late.bHiddenInGame", "O shows, once per press")
    L.execute('c = make("FX_Menu_FieldActionMarker_02"); run(1)'); ok("not c.bHiddenInGame", "made while shown")
    press("Gamepad_DPad_Right"); ok("a.bHiddenInGame and c.bHiddenInGame", "D-pad Right hides")
    L.execute("a.bHiddenInGame = false; run(10)"); ok("a.bHiddenInGame", "the game showed it again")
    L.execute("PAUSED = true"); press("O"); ok("a.bHiddenInGame", "ignored while paused")
    L.execute("PAUSED = false; FIELD = false"); press("O"); ok("a.bHiddenInGame", "ignored without field controls")
    L.execute("FIELD = true; ENEMIES = { 1, 2 }"); press("O"); ok("a.bHiddenInGame", "ignored in a battle")
    L.execute("ENEMIES = {}; a.alive = false; run(10)"); press("O"); ok("not c.bHiddenInGame", "a gone icon is no trouble")
    L.execute("menu = obj('Command_C_0'); menu.Command_Switching = obj('s'); panel = obj('p'); panel.ContentColorAndOpacity = { A = 1 }; menu.Command_Switching.WidgetTree = { RootWidget = panel }; NOTIFY.EndFieldCommandMenu(menu)")
    press("Gamepad_DPad_Right"); ok("not c.bHiddenInGame", "ignored in the Commands menu")
    L.execute("panel.ContentColorAndOpacity.A = 0"); press("Gamepad_DPad_Right"); ok("c.bHiddenInGame", "and not once it is closed"); press("O")
    L.execute("pc.alive = false; run(60)"); ok("SEARCHES == 0", "no searches")
    L.execute('NOTIFY.PlayerController(obj("PC2")); run(1)'); press("O"); ok("c.bHiddenInGame", "keys work with the new controller")
    errors = [g.LOG[i] for i in range(1, len(g.LOG) + 1) if "error" in g.LOG[i]]; assert not errors, errors
print("mock test:", checks, "checks passed")
