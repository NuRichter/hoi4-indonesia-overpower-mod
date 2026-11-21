"""AI spectator launcher (Milestone H). Replaces tools/tonton_ai.py.

Usage:
  tools/.venv/Scripts/python.exe tools/p29/spectate.py [2026|2029|total2029] [--record] [--minutes N] [--no-observe]

What it does
  1. Writes the overlay mod (build/test_overlay) with the chosen bookmark and a spectator hook:
       - INS (the hands-off host country) receives full intel on every country -> the map shows everything;
       - Total War 2029 additionally makes the USA declare war on Indonesia at start.
     The runtime mod Perang2029/ is never modified; dlc_load.json is restored when the launcher exits.
  2. Launches HOI4 with -hands_off (AI controls every country, including Indonesia).
  3. After the map is loaded, sends the console commands `observe` (observer mode) via keyboard automation,
     unless --no-observe is given.
  4. Optional --record: captures the game window with ffmpeg (gdigrab, 2 fps) into reports/timelapse/*.mp4.
The session log (P29_* lines) is turned into a readable timeline by tools/p29/final_report.py afterwards.
"""
import argparse
import ctypes
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29 import harness as H  # noqa: E402
from p29.paths import GAME, LOGS, REPORTS  # noqa: E402

SPECTATOR_HOOK = """
				INS = { every_other_country = { ROOT = { add_intel = { target = PREV civilian_intel = 1 army_intel = 1 navy_intel = 1 airforce_intel = 1 } } } }
				set_global_flag = p29_spectator
"""
TOTAL_WAR_HOOK = """
				USA = { declare_war_on = { target = INS type = topple_government } }
				set_global_flag = p29_total_war
"""


def send_console(cmds):
    """Type console commands into the focused HOI4 window using WScript.Shell SendKeys (no extra packages)."""
    script = ["$w = New-Object -ComObject WScript.Shell", "$null = $w.AppActivate('Hearts of Iron IV')", "Start-Sleep -Milliseconds 800"]
    for c in cmds:
        # the HOI4 console toggles with the grave/tilde key; a single backtick inside a single-quoted PS string is literal
        script += ["$w.SendKeys('`')", "Start-Sleep -Milliseconds 600",
                   f"$w.SendKeys('{c}')", "$w.SendKeys('{ENTER}')", "Start-Sleep -Milliseconds 600",
                   "$w.SendKeys('`')", "Start-Sleep -Milliseconds 400"]
    subprocess.run(["powershell", "-NoProfile", "-Command", "; ".join(script)], capture_output=True)


def wait_for_session(timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        p = os.path.join(LOGS, "game.log")
        if os.path.exists(p) and "Launching SINGLEPLAYER-game" in open(p, encoding="utf-8", errors="replace").read():
            return True
        time.sleep(3)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenario", nargs="?", default="2029", choices=["2026", "2029", "total2029"])
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--minutes", type=int, default=0, help="stop recording/session after N minutes (0 = until the game is closed)")
    ap.add_argument("--observe", action="store_true", help="observer mode (hides the Indonesian statistics panel); default: fog of war off via console fow")
    a = ap.parse_args()
    case = H.Case(name=f"spectate_{a.scenario}", bookmark="REVOLUSI" if a.scenario == "2026" else "PERANG",
                  hook=SPECTATOR_HOOK + (TOTAL_WAR_HOOK if a.scenario == "total2029" else ""), monthly_probe=True)
    H.kill()
    for f in os.listdir(LOGS) if os.path.exists(LOGS) else []:
        try:
            os.remove(os.path.join(LOGS, f))
        except OSError:
            pass
    dlc_backup = open(H.DLC_LOAD, encoding="utf-8").read()
    rec = None
    mp4 = rec_start = None
    try:
        H.write_overlay(case)
        dl = json.loads(dlc_backup)
        dl["enabled_mods"] = [H.MAIN_MOD, "mod/p29_test_overlay.mod"]
        json.dump(dl, open(H.DLC_LOAD, "w", encoding="utf-8"))
        proc = subprocess.Popen([os.path.join(GAME, "hoi4.exe"), "-gdpr-compliant", "-start_tag=INS", "-hands_off", "-nofilewatcher"], cwd=GAME)
        print(f"HOI4 dimulai (skenario {a.scenario}). Menunggu peta dimuat...")
        if wait_for_session():
            time.sleep(8)
            send_console(["observe"] if a.observe else ["fow"])
            print("Console:", "observe" if a.observe else "fow (kabut perang dimatikan, panel statistik Indonesia tetap tampil)")
            if a.record:
                out = os.path.join(REPORTS, "timelapse")
                os.makedirs(out, exist_ok=True)
                mp4 = os.path.join(out, f"{case.name}_{time.strftime('%Y%m%d_%H%M%S')}.mp4")
                rec = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "gdigrab", "-framerate", "2",
                                        "-i", "title=Hearts of Iron IV", "-vf", "scale=1280:-2", "-c:v", "libx264",
                                        "-preset", "veryfast", "-pix_fmt", "yuv420p", mp4], stdin=subprocess.PIPE)
                rec_start = time.strftime("%H:%M:%S")
                print("Merekam timelapse ke", mp4)
        t0 = time.time()
        while proc.poll() is None:
            time.sleep(5)
            if a.minutes and time.time() - t0 > a.minutes * 60:
                break
    finally:
        if rec:
            try:
                rec.communicate(b"q", timeout=30)
            except Exception:
                rec.kill()
            # post-production: charts from this session's probes (timelapse_compose.py)
            gl = os.path.join(LOGS, "game.log")
            if os.path.exists(gl):
                keep = mp4.replace(".mp4", "_game.log")
                import shutil
                shutil.copy(gl, keep)
                subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "timelapse_compose.py"),
                                mp4, keep, rec_start])
        if a.minutes:
            H.kill()
        open(H.DLC_LOAD, "w", encoding="utf-8").write(dlc_backup)
        print("dlc_load.json dipulihkan.")


if __name__ == "__main__":
    main()
