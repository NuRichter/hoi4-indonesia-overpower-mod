"""Visual verification of the spectator experience (Milestone H): launches the 2029 spectator setup, waits for the
map, sends the console command, lets the simulation run, and saves full-screen screenshots to reports/spectator/.
Usage: tools/.venv/Scripts/python.exe tools/p29/verify_spectator.py [seconds_after_load] [shots]"""
import json
import os
import subprocess
import sys
import time

from PIL import ImageGrab

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29 import harness as H  # noqa: E402
from p29 import spectate as S  # noqa: E402
from p29.paths import GAME, LOGS, REPORTS  # noqa: E402


def game_window_box():
    """Screen rectangle of the HOI4 window, only if it is the foreground window (else None).
    Full-screen grabs captured the user's own applications on 2026-11-22 - only the game window may be captured."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    hwnd = u.GetForegroundWindow()
    if not hwnd:
        return None
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        import psutil
        if psutil.Process(pid.value).name().lower() != "hoi4.exe":
            return None
    except Exception:
        return None
    r = wintypes.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(r))
    return (r.left, r.top, r.right, r.bottom)


def main():
    wait = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    shots = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    out = os.path.join(REPORTS, "spectator")
    os.makedirs(out, exist_ok=True)
    case = H.Case(name="verify_spectator", bookmark="PERANG", hook=S.SPECTATOR_HOOK, monthly_probe=True,
                  extra_files=S.spectator_ui_files())
    H.kill()
    for f in os.listdir(LOGS) if os.path.exists(LOGS) else []:
        try:
            os.remove(os.path.join(LOGS, f))
        except OSError:
            pass
    backup = open(H.DLC_LOAD, encoding="utf-8").read()
    try:
        H.write_overlay(case)
        dl = json.loads(backup)
        dl["enabled_mods"] = [H.MAIN_MOD, "mod/p29_test_overlay.mod"]
        json.dump(dl, open(H.DLC_LOAD, "w", encoding="utf-8"))
        subprocess.Popen([os.path.join(GAME, "hoi4.exe"), "-gdpr-compliant", "-start_tag=INS", "-hands_off", "-nofilewatcher"], cwd=GAME)
        if not S.wait_for_session(300):
            print("map did not load")
            return
        time.sleep(10)
        # phase 1: host INS (hands-off, AI-controlled) with fog of war off; phase 2: observer mode
        for phase, cmds in (("fow", ["fow"]), ("observe", ["observe"])):
            S.send_console(cmds)
            for i in range(shots):
                time.sleep(wait)
                box = game_window_box()
                if box is None:   # privacy: never capture the desktop or other applications
                    print("screenshot skipped: the HOI4 window is not in the foreground")
                    continue
                p = os.path.join(out, f"spectator_{phase}_{time.strftime('%H%M%S')}_{i}.png")
                ImageGrab.grab(bbox=box).save(p)
                print("screenshot", p)
    finally:
        H.kill()
        open(H.DLC_LOAD, "w", encoding="utf-8").write(backup)


if __name__ == "__main__":
    main()
