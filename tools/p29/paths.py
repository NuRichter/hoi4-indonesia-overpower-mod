"""Central path registry for all Perang2029 tooling. Every script imports paths from here.

Where is Hearts of Iron IV installed? We look, in this order:
  1. the P29_GAME_DIR environment variable
  2. tools/game-folder.txt, a one-line local file (gitignored, so your own path never gets committed)
  3. every Steam library listed in Steam's libraryfolders.vdf
  4. the usual Steam folders on drives C to F
The Paradox user folder (saves, logs, mod descriptors) can be moved with P29_USER_DIR.
"""
import os
import re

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
PRESIDENT = os.path.join(ROOT, "president")
GAME_FOLDER_FILE = os.path.join(TOOLS, "game-folder.txt")

STEAM_SUBPATH = os.path.join("steamapps", "common", "Hearts of Iron IV")


def _has_game(folder):
    return bool(folder) and os.path.exists(os.path.join(folder, "hoi4.exe"))


def _from_local_file():
    if not os.path.exists(GAME_FOLDER_FILE):
        return None
    with open(GAME_FOLDER_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip().strip('"')
            if line and not line.startswith("#"):
                return line
    return None


def _steam_libraries():
    roots = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            roots.append(winreg.QueryValueEx(key, "SteamPath")[0])
    except (ImportError, OSError):
        pass
    libs = []
    for steam in roots:
        vdf = os.path.join(steam, "steamapps", "libraryfolders.vdf")
        libs.append(steam)
        if os.path.exists(vdf):
            with open(vdf, encoding="utf-8", errors="replace") as f:
                libs += [p.replace("\\\\", "\\") for p in re.findall(r'"path"\s+"([^"]+)"', f.read())]
    return libs


def _discover_game():
    env = os.environ.get("P29_GAME_DIR")
    if env:
        return env
    local = _from_local_file()
    if local:
        return local
    cands = [os.path.join(lib, STEAM_SUBPATH) for lib in _steam_libraries()]
    for drive in "CDEF":
        cands += [rf"{drive}:\Program Files (x86)\Steam\{STEAM_SUBPATH}",
                  rf"{drive}:\SteamLibrary\{STEAM_SUBPATH}",
                  rf"{drive}:\Steam\{STEAM_SUBPATH}"]
    for c in cands:
        if _has_game(c):
            return c
    return rf"C:\Program Files (x86)\Steam\{STEAM_SUBPATH}"


GAME = _discover_game()
USER = os.environ.get("P29_USER_DIR") or os.path.join(
    os.path.expanduser("~"), "Documents", "Paradox Interactive", "Hearts of Iron IV")
LOGS = os.path.join(USER, "logs")
