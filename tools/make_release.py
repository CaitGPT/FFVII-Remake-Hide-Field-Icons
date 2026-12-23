"""Makes build/release/HideFieldIcons-Remake-VERSION.zip, laid out to extract into the game folder: python -I tools/make_release.py VERSION"""
import hashlib, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; v = sys.argv[1]; MOD = "End/Binaries/Win64/ue4ss/Mods/"
if f'VERSION = "{v}"' not in (ROOT / "HideFieldIcons/Scripts/main.lua").read_text(encoding="utf-8"): sys.exit("main.lua has another version")
files = [(MOD + p.relative_to(ROOT).as_posix(), p) for p in sorted((ROOT / "HideFieldIcons").rglob("*")) if p.is_file()]
files += [("Hide Field Icons - README.txt", ROOT / f"build/zip-readme-{v}.txt"), ("Hide Field Icons - LICENSE.txt", ROOT / "LICENSE")]
out = ROOT / f"build/release/HideFieldIcons-Remake-{v}.zip"; out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for name, p in files:
        b = p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"); z.writestr(name, b); print(hashlib.sha256(b).hexdigest()[:12], len(b), name)
print(out, hashlib.sha256(out.read_bytes()).hexdigest())
