"""Runs the mod's script against a small stand-in for the game and UE4SS 4 (needs lupa)."""
from pathlib import Path
import lupa
checks = 0
if True:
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
function require(n) return SETTINGS end
function RegisterKeyBind(k, f) assert(k == 79) PRESS_O = f end
function make(fx) local c = obj("c"); if fx then c.Template = obj(fx) end; NOTIFY.ParticleSystemComponent(c); return c end
function run(n) for _ = 1, n do assert(not LOOP()) end end
'''))
    g.SETTINGS = L.execute(Path(__file__).resolve().parent.parent.joinpath("HideFieldIcons/Scripts/settings.lua").read_text(encoding="utf-8"))
    L.execute(Path(__file__).resolve().parent.parent.joinpath("HideFieldIcons/Scripts/main.lua").read_text(encoding="utf-8"))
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
