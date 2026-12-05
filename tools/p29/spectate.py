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

def spectator_ui_files():
    """Overlay-only interface overrides for watching the AI (user request 2026-11-22: 'notifikasi biarin AI'):
    the host country is AI-controlled (-hands_off + NGame.HANDS_OFF_START_TAG = INS), so the top-bar alert icons
    (research slot free, decision available, officer corps, ...) are moved off-screen. Built from the installed
    vanilla alerts.gui so it always matches the game version; the playable mod keeps the normal alerts."""
    import re
    src = open(os.path.join(GAME, "interface", "alerts.gui"), encoding="utf-8-sig", errors="replace").read()
    for name in ("alerticon_startposition", "alerticon_startposition_extended"):
        src = re.sub(r'(name\s*=\s*"%s"\s*position\s*=\s*\{)[^}]*\}' % name, r"\1 x = -6000 y = -6000 }", src)
    # USER DECISION 2026-11-22 (ADR-025): the spectator hosts INDONESIA (top bar = Indonesia). Automated tests keep the
    # vanilla host HAI (ADR-017 measurements). The host's own raids would wait for a human click, so the raid block
    # covers INS here as well.
    files = {"interface/alerts.gui": "# P29 spectator overlay: alert icons hidden (AI handles them)\n" + src,
             "common/defines/zzz_p29_spectator_host.lua": 'NDefines.NGame.HANDS_OFF_START_TAG = "INS"   -- spectator host (ADR-025)\n'}
    from p29.paths import MOD
    rdir = os.path.join(MOD, "common", "raids")
    for fn in (os.listdir(rdir) if os.path.isdir(rdir) else []):
        txt = open(os.path.join(rdir, fn), encoding="utf-8").read()
        files[f"common/raids/{fn}"] = txt   # main mod already blocks INS and HAI raids (gen_engine_rules.gen_raids)
    return files


SPECTATOR_HOOK = """
				INS = { every_other_country = { INS = { add_intel = { target = PREV civilian_intel = 1 army_intel = 1 navy_intel = 1 airforce_intel = 1 } } } }   # QA4: ROOT is empty in on_startup
				set_global_flag = p29_spectator
"""
TOTAL_WAR_HOOK = """
				USA = { declare_war_on = { target = INS type = topple_government } }
				set_global_flag = p29_total_war
"""


def hoi4_is_foreground():
    """True only if the foreground window belongs to hoi4.exe."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    hwnd = u.GetForegroundWindow()
    if not hwnd:
        return False
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        import psutil
        return psutil.Process(pid.value).name().lower() == "hoi4.exe"
    except Exception:
        return False


def _ps(lines):
    subprocess.run(["powershell", "-NoProfile", "-Command", "; ".join(lines)], capture_output=True)


def send_console(cmds):
    """Type console commands into HOI4 (WScript.Shell SendKeys). Safety (2026-11-22): keys are sent only after
    verifying that the foreground window is hoi4.exe, re-checked before every key group - keystrokes must never
    land in another application the user is working in. Returns the list of commands actually sent."""
    sent = []
    _ps(["$w = New-Object -ComObject WScript.Shell", "$null = $w.AppActivate('Hearts of Iron IV')"])
    time.sleep(0.8)
    for c in cmds:
        # the HOI4 console toggles with the grave/tilde key; a single backtick inside a single-quoted PS string is literal
        for keys in ("'`'", f"'{c}'", "'{ENTER}'", "'`'"):
            if not hoi4_is_foreground():
                print(f"console command '{c}' NOT sent: the HOI4 window is not in the foreground")
                return sent
            _ps(["$w = New-Object -ComObject WScript.Shell", f"$w.SendKeys({keys})"])
            time.sleep(0.5)
        sent.append(c)
    return sent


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
                  hook=SPECTATOR_HOOK + (TOTAL_WAR_HOOK if a.scenario == "total2029" else ""), monthly_probe=True,
                  extra_files=spectator_ui_files())
    H.kill()
    for f in os.listdir(LOGS) if os.path.exists(LOGS) else []:
        try:
            os.remove(os.path.join(LOGS, f))
        except OSError:
            pass
    dlc_backup = open(H.DLC_LOAD, encoding="utf-8").read()
    rec = mon = None
    mp4 = rec_start = None
    try:
        H.write_overlay(case)
        dl = json.loads(dlc_backup)
        dl["enabled_mods"] = [H.MAIN_MOD, "mod/p29_test_overlay.mod"]
        json.dump(dl, open(H.DLC_LOAD, "w", encoding="utf-8"))
        H.backend_begin(vsync_off=False)   # high-performance GPU preference (vsync stays as the viewer set it)
        proc = subprocess.Popen([os.path.join(GAME, "hoi4.exe"), "-gdpr-compliant", "-start_tag=INS", "-hands_off", "-nofilewatcher"], cwd=GAME)
        H.backend_boost(proc.pid)          # HIGH priority for the simulation
        # automatic session notes (user 2026-11-27): read-only log/process monitor, reports/sessions/<stamp>_<scenario>/
        from p29.session_monitor import SessionMonitor
        mon = SessionMonitor(a.scenario, pid=proc.pid)
        mon.start()
        print("Monitor sesi otomatis:", mon.notes)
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
        if mon is not None:
            mon.finish()
            print("Catatan sesi tersimpan:", mon.notes)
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
