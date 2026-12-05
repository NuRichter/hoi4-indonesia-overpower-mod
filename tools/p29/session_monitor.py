"""Automatic session monitor for the final launchers (user 2026-11-27: "ketika aku menjalankan bat, monitoring full
secara auto untuk catatan").

Runs as a background thread inside spectate.py while HOI4 runs (or standalone: python session_monitor.py --attach).
Read-only: it reads the game logs and process statistics. No screenshots, no keystrokes (privacy rule ADR-018).

Writes reports/sessions/<YYYYmmdd_HHMMSS>_<scenario>/:
  catatan_sesi.md   live notes: timeline of key events, monthly forces, war production, combat, new error kinds,
                    performance samples, hang / crash detection; final summary when the game closes
  p29_log.txt       every P29_* line of the session (the raw record behind the notes)
  crash/            copy of exception.txt + meta.yml when a new crash dump appears
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import threading
import time

import psutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import LOGS, REPORTS, USER  # noqa: E402

CRASHES = os.path.join(USER, "crashes")
SAVES = os.path.join(USER, "save games")
DATE = re.compile(r"^\[(\d\d:\d\d:\d\d)\]\[(\d+)\.(\d+)\.(\d+)")
KEY = [("OPERASI", "Operasi"), ("ULTIMATUM", "Ultimatum ASEAN"), ("P29_FRONT", "Front"), ("P29_ALLIANCE", "Aliansi"),
       ("BERGABUNG dengan Pakta", "Pakta"), ("MITRA STRATEGIS", "Protektorat"), ("BERGABUNG KE REPUBLIK", "Republik"),
       ("P29_NEO", "Neo Nusantara"), ("P29_ENDING", "Ending"), ("P29_USMOB", "Mobilisasi lawan (AS/Tiongkok/Rusia)"), ("P29_DEPLOY", "Gelombang armada"), ("P29_PPGOV", "Poin politik"), ("P29_AIRDROP", "Pendaratan udara/orbital"), ("P29_ANNEX", "Aneksasi"), ("P29_TRANSFER", "Wilayah dikuasai penuh"), ("P29_EMP", "EMP DIA"),
       ("P29_BASE", "Pangkalan depan"), ("P29_ALLY", "Bela sekutu"), ("P29_NUKEGUARD", "Pengaman nuklir"),
       ("KRISIS DIPLOMATIK", "Krisis")]
ERR = re.compile(r"p29_|P29|Perang2029|assertion|EXCEPTION|Malformed|Not a valid|invalid", re.I)
NOISE = re.compile(r"script_enum_equipment_bonus_type|merge_navies|order_set_invasion_source_command")


def _strip(line):
    return re.sub(r"^\[[^\]]*\]\[[^\]]*\]:\s*", "", line.strip())


def _gpu():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[0]
        u, m = [x.strip() for x in out.split(",")]
        return f"GPU {u}% VRAM {m} MB"
    except Exception:
        return "GPU n/a"


class SessionMonitor(threading.Thread):
    def __init__(self, scenario, pid=None, poll=5.0):
        super().__init__(daemon=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        self.dir = os.path.join(REPORTS, "sessions", f"{stamp}_{scenario}")
        os.makedirs(self.dir, exist_ok=True)
        self.notes = os.path.join(self.dir, "catatan_sesi.md")
        self.raw = open(os.path.join(self.dir, "p29_log.txt"), "a", encoding="utf-8")
        self.scenario, self.pid, self.poll = scenario, pid, poll
        self.stop_evt = threading.Event()
        self.pos = {"game.log": 0, "error.log": 0}
        self.crashes0 = set(os.listdir(CRASHES)) if os.path.isdir(CRASHES) else set()
        self.err_seen, self.err_counts = set(), {}
        self.first_date = self.last_date = None
        self.last_progress = time.time()
        self.hang_noted = False
        self.t0 = time.time()
        self.speed_marks = []          # (wall, in-game date) once per in-game month
        self.peak_ram = 0
        self.counts = {}
        self._write(f"# Catatan Sesi PERANG2029 - skenario {scenario}\n\nMulai {time.strftime('%Y-%m-%d %H:%M:%S')}. "
                    "Monitor otomatis (baca log + statistik proses; tanpa screenshot/keyboard).\n\n## Timeline\n")

    # ------------------------------------------------------------------ output
    def _write(self, text):
        with open(self.notes, "a", encoding="utf-8") as f:
            f.write(text)

    def note(self, kind, text):
        d = f"{self.last_date[0]}-{self.last_date[1]:02d}-{self.last_date[2]:02d}" if self.last_date else "----"
        self._write(f"- `{d}` **{kind}** - {text}\n")

    # ------------------------------------------------------------------ helpers
    def _proc(self):
        if self.pid and psutil.pid_exists(self.pid):
            try:
                return psutil.Process(self.pid)
            except psutil.Error:
                return None
        for p in psutil.process_iter(["name"]):
            if (p.info["name"] or "").lower() == "hoi4.exe":
                self.pid = p.pid
                return p
        return None

    def _read_new(self, name):
        p = os.path.join(LOGS, name)
        if not os.path.exists(p):
            return []
        if os.path.getsize(p) < self.pos[name]:
            self.pos[name] = 0
        with open(p, encoding="utf-8", errors="replace") as f:
            f.seek(self.pos[name])
            lines = f.readlines()
            self.pos[name] = f.tell()
        return lines

    # ------------------------------------------------------------------ one pass
    def step(self):
        for line in self._read_new("game.log"):
            m = DATE.match(line)
            if m:
                d = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
                if d != self.last_date:
                    if self.last_date is None or d[:2] != self.last_date[:2]:
                        self.speed_marks.append((time.time(), d))
                    self.last_date, self.last_progress, self.hang_noted = d, time.time(), False
                    self.first_date = self.first_date or d
            if "P29_" not in line:
                continue
            self.raw.write(line)
            body = _strip(line)
            if "P29_FORCE" in body:
                fm = re.search(r"divisi=(\d+) tanah_air=(\d+) luar_tanah_air_termasuk_laut=(\d+) front_aktif=(\d+)", body)
                if fm:
                    self.note("Kekuatan", f"{fm.group(1)} divisi, tanah air {fm.group(2)}, luar negeri {fm.group(3)}, "
                                          f"front aktif {fm.group(4)}")
                continue
            if "P29_WARPROD" in body or "P29_COMBAT" in body:
                self.note("Produksi perang" if "WARPROD" in body else "Tempur", body.split(" ", 4)[-1][:220])
                continue
            for key, kind in KEY:
                if key in body:
                    self.counts[kind] = self.counts.get(kind, 0) + 1
                    self.note(kind, body[:220])
                    break
        for line in self._read_new("error.log"):
            if not ERR.search(line) or NOISE.search(line):
                if NOISE.search(line):
                    k = NOISE.search(line).group(0)
                    self.err_counts[k] = self.err_counts.get(k, 0) + 1
                continue
            k = re.sub(r"\d+", "N", _strip(line))[:140]
            self.err_counts[k] = self.err_counts.get(k, 0) + 1
            if k not in self.err_seen:
                self.err_seen.add(k)
                self.note("Error jenis baru", _strip(line)[:220])
        # crash dumps
        if os.path.isdir(CRASHES):
            for c in sorted(set(os.listdir(CRASHES)) - self.crashes0):
                self.crashes0.add(c)
                dst = os.path.join(self.dir, "crash", c)
                os.makedirs(dst, exist_ok=True)
                for fn in ("exception.txt", "meta.yml"):
                    src = os.path.join(CRASHES, c, fn)
                    if os.path.exists(src):
                        shutil.copy(src, dst)
                exc = open(os.path.join(dst, "exception.txt"), encoding="utf-8", errors="replace").read()[:400] \
                    if os.path.exists(os.path.join(dst, "exception.txt")) else ""
                self.note("CRASH", f"dump {c}: {exc.splitlines()[3] if len(exc.splitlines()) > 3 else exc[:120]} "
                                   f"(salinan di crash/{c})")
        # hang / pause (no in-game date progress while the process lives)
        p = self._proc()
        if p and self.last_date and not self.hang_noted and time.time() - self.last_progress > 300:
            self.hang_noted = True
            self.note("Tanggal tidak maju", "5 menit tanpa hari baru (game dijeda, atau hang bila tidak dijeda)")
        if p:
            try:
                self.peak_ram = max(self.peak_ram, p.memory_info().rss // 2 ** 20)
            except psutil.Error:
                pass

    def perf_sample(self):
        p = self._proc()
        if not p:
            return
        try:
            cpu = p.cpu_percent(interval=1.0)
            ram = p.memory_info().rss // 2 ** 20
        except psutil.Error:
            return
        speed = ""
        if len(self.speed_marks) >= 2:
            (w0, d0), (w1, d1) = self.speed_marks[-2], self.speed_marks[-1]
            days = (datetime.date(*d1) - datetime.date(*d0)).days
            if w1 > w0:
                speed = f", {days / ((w1 - w0) / 60):.1f} hari/menit"
        self.note("Performa", f"CPU proses {cpu:.0f}% (1 inti = 100%), RAM {ram} MB, {_gpu()}{speed}")

    def run(self):
        last_perf = 0
        while not self.stop_evt.is_set():
            try:
                self.step()
                if time.time() - last_perf > 600:      # every 10 minutes
                    last_perf = time.time()
                    self.perf_sample()
            except Exception as e:                       # the monitor must never take the session down
                self._write(f"- monitor: {e!r}\n")
            self.stop_evt.wait(self.poll)

    def finish(self):
        self.stop_evt.set()
        try:
            self.step()
        except Exception:
            pass
        self.raw.close()
        wall = time.time() - self.t0
        span = ""
        if self.first_date and self.last_date:
            days = (datetime.date(*self.last_date) - datetime.date(*self.first_date)).days
            span = (f"{self.first_date[0]}-{self.first_date[1]:02d}-{self.first_date[2]:02d} → "
                    f"{self.last_date[0]}-{self.last_date[1]:02d}-{self.last_date[2]:02d} ({days} hari game, "
                    f"{days / max(wall / 60, 1e-6):.1f} hari/menit rata-rata)")
        saves = sorted((f for f in os.listdir(SAVES) if f.lower().startswith("autosave")), key=lambda f: os.path.getmtime(
            os.path.join(SAVES, f)))[-1:] if os.path.isdir(SAVES) else []
        crashed = any(os.path.isdir(os.path.join(self.dir, "crash", c)) for c in (os.listdir(os.path.join(self.dir, "crash"))
                      if os.path.isdir(os.path.join(self.dir, "crash")) else []))
        top = sorted(self.err_counts.items(), key=lambda kv: -kv[1])[:8]
        self._write("\n## Ringkasan\n\n"
                    f"- Durasi nyata: {wall / 60:.1f} menit\n- Rentang game: {span or 'tidak tercatat'}\n"
                    f"- RAM puncak: {self.peak_ram} MB\n- Crash: {'YA (lihat folder crash/)' if crashed else 'tidak'}\n"
                    f"- Autosave terakhir (untuk melanjutkan): {saves[0] if saves else 'tidak ada'}\n"
                    f"- Peristiwa: {self.counts}\n- Jenis error baru: {len(self.err_seen)}\n"
                    "- Error terbanyak:\n" + "".join(f"  - {n}x {k}\n" for k, n in top))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attach", action="store_true", help="monitor an already running HOI4 until it closes")
    ap.add_argument("--scenario", default="manual")
    a = ap.parse_args()
    mon = SessionMonitor(a.scenario)
    mon.start()
    print("Monitor sesi:", mon.notes)
    try:
        while mon._proc() is not None or time.time() - mon.t0 < 120:
            time.sleep(5)
    finally:
        mon.finish()
        print("Catatan selesai:", mon.notes)


if __name__ == "__main__":
    main()
