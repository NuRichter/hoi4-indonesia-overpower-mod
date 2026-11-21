"""Timelapse post-production in the style of the user's reference videos: the raw screen recording (spectate.py
--record, 2 fps) is sped up and overlaid with live charts (casualties and factories per power) drawn from the
P29_PROBE lines of the same session's game.log. Video time is synchronised with the wall-clock timestamps of
game.log; nothing is interpolated beyond the monthly probes.

Usage: tools/.venv/Scripts/python.exe tools/p29/timelapse_compose.py <raw.mp4> <session_game.log> <rec_start_hhmmss> [speed]
"""
import os
import re
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TAGS = {"INS": "#d62728", "USA": "#1f77b4", "PRC": "#ffbf00", "SOV": "#8c564b", "RAJ": "#2ca02c", "JAP": "#e377c2"}
LINE = re.compile(r"^\[(\d\d):(\d\d):(\d\d)\].*P29_PROBE\s+\d+:\d+, (\d+ \w+, \d{4}) ([A-Z]{3}) (.*)$")


def secs(h, m, s):
    return int(h) * 3600 + int(m) * 60 + int(s)


def load(game_log, rec0):
    pts = []
    for line in open(game_log, encoding="utf-8", errors="replace"):
        m = LINE.match(line)
        if not m:
            continue
        t = secs(*m.groups()[:3]) - rec0
        kv = dict(re.findall(r"(\w+)=([-\d.]+)", m.group(6)))
        if t >= 0 and m.group(5) in TAGS:
            pts.append((t, m.group(4), m.group(5), float(kv.get("cas_k", 0)), float(kv.get("mil", 0)) + float(kv.get("civ", 0))))
    return pts


def chart(pts, upto, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 2.4), dpi=100)
    fig.patch.set_alpha(0.0)
    for ax, idx, title in ((axes[0], 3, "Korban (ribu)"), (axes[1], 4, "Pabrik (mil+sipil)")):
        ax.set_facecolor((0.05, 0.07, 0.12, 0.78))
        for tag, col in TAGS.items():
            xs = [i for i, p in enumerate([q for q in pts if q[2] == tag and q[0] <= upto])]
            ys = [p[idx] for p in pts if p[2] == tag and p[0] <= upto]
            if ys:
                ax.plot(xs, ys, color=col, lw=1.6, label=f"{tag} {ys[-1]:,.0f}")
        ax.set_title(title, color="white", fontsize=9)
        ax.tick_params(colors="white", labelsize=7)
        for s in ax.spines.values():
            s.set_color("#888")
        ax.legend(fontsize=6, loc="upper left", facecolor=(0, 0, 0, 0.4), labelcolor="white", framealpha=0.4)
    fig.tight_layout()
    fig.savefig(path, transparent=True)
    plt.close(fig)


def main():
    raw, game_log, rec0 = sys.argv[1], sys.argv[2], sys.argv[3]
    speed = float(sys.argv[4]) if len(sys.argv) > 4 else 15.0
    h, m, s = rec0.split(":")
    pts = load(game_log, secs(h, m, s))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw],
                               capture_output=True, text=True).stdout.strip() or 0)
    tmp = tempfile.mkdtemp(prefix="p29_tl_")
    step = 5                                   # one overlay per 5 s of recording
    n = int(dur // step) + 1
    for i in range(n):
        chart(pts, i * step, os.path.join(tmp, f"o_{i:05d}.png"))
    out = raw.replace(".mp4", "_timelapse.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-framerate", f"{1 / step}", "-i", os.path.join(tmp, "o_%05d.png"),
                    "-filter_complex", f"[0:v]setpts=PTS/{speed}[v];[1:v]setpts=PTS/{speed},scale=960:-1[o];"
                    "[v][o]overlay=x=(W-w)/2:y=H-h-10:eof_action=repeat",
                    "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", out], check=True)
    print("timelapse:", out, "overlays:", n, "probes:", len(pts))


if __name__ == "__main__":
    main()
