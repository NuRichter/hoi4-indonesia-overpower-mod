"""PC acceleration profile for HOI4 (user 2026-11-22: "akselerasi GPU, CPU, RAM agar lancar").

Measured on this PC (2026-11-22): monitor 2560x1440 @ 179 Hz while HOI4 ran 2048x1152 @ 60 Hz; two GPUs (RTX 5060 Ti +
Radeon iGPU of the 9600X); HAGS already on; 32 GB DDR5-6400 (HOI4 uses ~5 GB - RAM is not a bottleneck); the
simulation is bound by one serial thread (~97 % on one core), so the CPU lever is priority, not more threads.

--apply (default) / --revert. Everything is user-level and reversible; a backup is written first.
  * settings.txt: resolution = monitor resolution, refresh = monitor refresh, anisotropic filtering 16x,
    vsync kept as the user had it (smooth frame pacing at 179 Hz)
  * Windows per-app GPU preference: hoi4.exe -> high performance (the RTX, not the iGPU)   [HKCU]
  * Windows Game Mode on                                                                  [HKCU]
  * CPU: the launchers start hoi4.exe with HIGH priority (spectate.py / harness backend profile)
Not changed (need administrator rights or vendor tools): NVIDIA control panel profile, IFEO priority, power plan
(already "High performance").
"""
import json
import os
import re
import subprocess
import sys
import winreg

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import GAME, REPORTS, USER  # noqa: E402

SETTINGS = os.path.join(USER, "settings.txt")
BACKUP = os.path.join(REPORTS, "pc_tune_backup.json")
GPU_KEY = r"Software\Microsoft\DirectX\UserGpuPreferences"
GAMEBAR_KEY = r"Software\Microsoft\GameBar"


def monitor():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_VideoController | Where-Object { $_.CurrentRefreshRate } | "
                          "Select-Object -First 1 CurrentHorizontalResolution,CurrentVerticalResolution,CurrentRefreshRate | ConvertTo-Json"],
                         capture_output=True, text=True).stdout
    d = json.loads(out)
    return int(d["CurrentHorizontalResolution"]), int(d["CurrentVerticalResolution"]), int(d["CurrentRefreshRate"])


def reg_get(key, name):
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key)
        v = winreg.QueryValueEx(k, name)[0]
        winreg.CloseKey(k)
        return v
    except OSError:
        return None


def reg_set(key, name, value, kind):
    k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, key)
    if value is None:
        try:
            winreg.DeleteValue(k, name)
        except OSError:
            pass
    else:
        winreg.SetValueEx(k, name, 0, kind, value)
    winreg.CloseKey(k)


def apply():
    w, h, hz = monitor()
    exe = os.path.join(GAME, "hoi4.exe")
    s = open(SETTINGS, encoding="utf-8", errors="replace").read()
    if not os.path.exists(BACKUP):   # keep the very first backup (the user's original state)
        json.dump(dict(settings=s, gpu=reg_get(GPU_KEY, exe), gamemode=reg_get(GAMEBAR_KEY, "AutoGameModeEnabled")),
                  open(BACKUP, "w", encoding="utf-8"))
    s = re.sub(r"(graphics=\{\s*size=\{\s*x=)\d+(\s*y=)\d+", rf"\g<1>{w}\g<2>{h}", s, count=1)
    s = re.sub(r"refreshRate=\d+", f"refreshRate={hz}", s, count=1)
    # borderless in HOI4 is a window: the game reset it to 80 % of the screen (2048x1152) and 60 Hz at start-up.
    # Exclusive fullscreen keeps the native resolution and refresh rate (automated tests force a window, harness.py).
    s = re.sub(r"fullScreen=\w+", "fullScreen=yes", s, count=1)
    s = re.sub(r"borderless=\w+", "borderless=no", s, count=1)
    s = re.sub(r"max_refresh_rate=\d+", f"max_refresh_rate={hz}", s, count=1)
    s = re.sub(r"maxanisotropy=\d+", "maxanisotropy=16", s, count=1)
    # GPU: the RTX 5060 Ti idled at ~5 % - spend it on rendering quality (the simulation itself cannot run on the GPU)
    for k, v in (("shadows", "yes"), ("multi_sampling", "8"), ("shadowSize", "4096"), ("draw_hires_terrain", "yes"),
                 ("draw_postfx", "yes"), ("texture_quality", "0")):
        s = re.sub(rf"\b{k}=\S+", f"{k}={v}", s, count=1)
    open(SETTINGS, "w", encoding="utf-8").write(s)
    reg_set(GPU_KEY, exe, "GpuPreference=2;", winreg.REG_SZ)
    reg_set(GAMEBAR_KEY, "AutoGameModeEnabled", 1, winreg.REG_DWORD)
    print(f"applied: {w}x{h} @ {hz} Hz, AF 16x, MSAA 8x, shadows 4096, hi-res terrain, post-FX; hoi4.exe -> high-performance GPU; "
          f"Game Mode on; CPU HIGH priority at launch (backup: {BACKUP})")


def revert():
    if not os.path.exists(BACKUP):
        print("no backup - nothing to revert")
        return
    b = json.load(open(BACKUP, encoding="utf-8"))
    open(SETTINGS, "w", encoding="utf-8").write(b["settings"])
    reg_set(GPU_KEY, os.path.join(GAME, "hoi4.exe"), b["gpu"], winreg.REG_SZ)
    reg_set(GAMEBAR_KEY, "AutoGameModeEnabled", b["gamemode"], winreg.REG_DWORD)
    os.remove(BACKUP)
    print("reverted to the original settings")


if __name__ == "__main__":
    revert() if "--revert" in sys.argv else apply()
