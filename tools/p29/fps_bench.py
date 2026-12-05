"""FPS measurement for hoi4.exe with Intel PresentMon (MIT licence; ETW tracing from outside the process - no
injection, no memory access). User 2026-11-29: "Bisakah jadi 30-60 fps?".

PresentMon is not shipped with the repo. Download PresentMon-2.6.0-x64.exe from
https://github.com/GameTechDev/PresentMon/releases and put it in tools/third_party/presentmon/.

Waits until hoi4.exe runs and the game date in game.log has advanced `--after_days` past the first logged date, then
records `--seconds` of presents and writes a summary line (average FPS, 1 % low, median frame time) to
reports/fps/<label>.txt plus the raw CSV.

usage: python fps_bench.py --label A_full --after_days 30 --seconds 60
"""
import argparse
import csv
import os
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import REPORTS, ROOT  # noqa: E402

PM = os.path.join(ROOT, "tools", "third_party", "presentmon", "PresentMon-2.6.0-x64.exe")
LOG = os.path.join(os.path.expanduser("~"), "Documents", "Paradox Interactive", "Hearts of Iron IV", "logs", "game.log")
DATE = re.compile(r"\]\[(\d+)\.(\d+)\.(\d+)\.\d+\]")


def game_running():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq hoi4.exe"], capture_output=True, text=True).stdout
    return "hoi4.exe" in out


def last_date():
    try:
        with open(LOG, encoding="utf-8", errors="replace") as f:
            f.seek(max(0, os.path.getsize(LOG) - 20000))
            m = DATE.findall(f.read())
        if m:
            y, mo, d = map(int, m[-1])
            return y * 365 + mo * 30 + d
    except OSError:
        pass
    return None


def summarise(path):
    ft = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            v = row.get("MsBetweenPresents") or row.get("FrameTime") or row.get("MsBetweenDisplayChange")
            try:
                if v and float(v) > 0:
                    ft.append(float(v))
            except ValueError:
                pass
    if len(ft) < 10:
        return None
    ft.sort()
    avg_fps = 1000.0 / statistics.mean(ft)
    low1 = 1000.0 / ft[int(len(ft) * 0.99) - 1]
    return dict(frames=len(ft), avg_fps=round(avg_fps, 1), low1_fps=round(low1, 1), median_ms=round(statistics.median(ft), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--after_days", type=int, default=30)
    ap.add_argument("--seconds", type=int, default=60)
    ap.add_argument("--wait_timeout", type=int, default=1800)
    a = ap.parse_args()
    out_dir = os.path.join(REPORTS, "fps")
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    while not game_running():
        if time.time() - t0 > a.wait_timeout:
            raise SystemExit("hoi4.exe never started")
        time.sleep(3)
    start = None
    while True:
        d = last_date()
        if d is not None:
            start = d if start is None else start
            if d - start >= a.after_days:
                break
        if time.time() - t0 > a.wait_timeout or not game_running():
            raise SystemExit("game did not advance far enough")
        time.sleep(3)
    csv_path = os.path.join(out_dir, f"{a.label}.csv")
    subprocess.run([PM, "--process_name", "hoi4.exe", "--output_file", csv_path, "--timed", str(a.seconds),
                    "--terminate_after_timed", "--no_console_stats", "--v1_metrics", "--stop_existing_session",
                    "--session_name", "p29_fps"], capture_output=True, text=True, timeout=a.seconds + 60)
    s = summarise(csv_path) if os.path.exists(csv_path) else None
    line = (f"[{a.label}] avg {s['avg_fps']} FPS | 1% low {s['low1_fps']} FPS | median {s['median_ms']} ms | frames {s['frames']}"
            if s else f"[{a.label}] no frames captured")
    open(os.path.join(out_dir, f"{a.label}.txt"), "w", encoding="utf-8").write(line + "\n")
    print(line)


if __name__ == "__main__":
    main()
