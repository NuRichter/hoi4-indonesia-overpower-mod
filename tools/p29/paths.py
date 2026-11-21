"""Central path registry for all Perang2029 tooling. Every script imports paths from here.

Game/user paths are discovered from the environment (see docs/development/COMPATIBILITY.md)
and can be overridden with environment variables P29_GAME_DIR / P29_USER_DIR.
"""
import os

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(TOOLS)
MOD = os.path.join(ROOT, "Perang2029")
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(DATA, "raw")
NORMALIZED = os.path.join(DATA, "normalized")
SCENARIOS = os.path.join(DATA, "scenarios")
ENGINE_REF = os.path.join(DATA, "engine")
DOCS = os.path.join(ROOT, "docs")
REPORTS = os.path.join(ROOT, "reports")
ASSETS = os.path.join(ROOT, "assets")


def _discover_game():
    env = os.environ.get("P29_GAME_DIR")
    if env:
        return env
    cands = [r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV",
             r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV",
             r"D:\SteamLibrary\steamapps\common\Hearts of Iron IV"]
    for c in cands:
        if os.path.exists(os.path.join(c, "hoi4.exe")):
            return c
    return cands[0]


GAME = _discover_game()
USER = os.environ.get("P29_USER_DIR") or os.path.join(
    os.path.expanduser("~"), "Documents", "Paradox Interactive", "Hearts of Iron IV")
LOGS = os.path.join(USER, "logs")
