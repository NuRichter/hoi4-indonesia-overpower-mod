"""In-game test harness (Milestone I).

Design (replaces the old in-place patching in tools/test_scenarios.py):
  * The runtime mod (Perang2029/) is NEVER modified by tests.
  * Scenario selection and test hooks live in a separate overlay mod generated under build/test_overlay/
    that depends on the main mod, so its common/bookmarks/p29_bookmarks.txt overrides the main one.
  * dlc_load.json in the user directory is backed up and always restored (try/finally).
  * Logs, error categories, simulation speed, CPU/RAM samples and P29 log lines are saved as a JSON report.

Usage (library):  from p29.harness import run_case; run_case(Case(...))
"""
import collections
import dataclasses
import datetime
import json
import os
import re
import shutil
import subprocess
import time

import psutil

from p29.paths import GAME, LOGS, MOD, REPORTS, ROOT, USER

OVERLAY = os.path.join(ROOT, "build", "test_overlay")
OVERLAY_MOD_FILE = os.path.join(USER, "mod", "p29_test_overlay.mod")
DLC_LOAD = os.path.join(USER, "dlc_load.json")
CRASHES = os.path.join(USER, "crashes")
MAIN_MOD = "mod/perang2029.mod"
DATE_RX = re.compile(r"^\[(\d\d):(\d\d):(\d\d)\]\[(\d{4})\.(\d{2})\.(\d{2})")


@dataclasses.dataclass
class Case:
    name: str
    bookmark: str | None = "PERANG"      # PERANG / REVOLUSI / None (vanilla run)
    days: int = 60                       # in-game days to simulate after start
    timeout: int = 1200                  # wall seconds
    hook: str = ""                       # extra on_startup effect (country scope blocks)
    monthly_probe: bool = True           # log P29_PROBE lines every month (see probe effect)
    mods: tuple = (MAIN_MOD,)            # () = vanilla
    start_tag: str = "INS"
    out_dir: str = os.path.join(REPORTS, "simulation")
    extra_files: dict = dataclasses.field(default_factory=dict)   # overlay-only file overrides {relative path: content}


# ----------------------------------------------------------------------------------------------
def _bookmark_block(text, which):
    i = text.index(f'name = "P29_BOOKMARK_{which}_NAME"')
    start = text.rindex("bookmark = {", 0, i)
    depth = 0
    for j in range(start, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j + 1]
    raise ValueError(which)


PROBE_TAGS = ("INS", "USA", "PRC", "SOV", "RAJ", "JAP", "AST", "ENG", "FRA", "GER", "PAK", "KOR", "TUR", "MAL", "PHI")
PROBE = "".join(
    "	on_monthly_%s = { effect = { if = { limit = { has_global_flag = p29_probe_on } "
    "log = \"P29_PROBE [GetDateText] %s states=[?num_owned_controlled_states] div=[?num_divisions] "
    "mil=[?num_of_military_factories] civ=[?num_of_civilian_factories] nav=[?num_of_naval_factories] "
    "mp_k=[?manpower_k] fuel_k=[?fuel_k] ships=[?num_ships] planes=[?num_deployed_planes] nukes=[?num_of_nukes] "
    "cas_k=[?casualties_k] surr=[?surrender_progress]\" } } }\n" % (t, t) for t in PROBE_TAGS)


def write_overlay(case: Case):
    if os.path.exists(OVERLAY):
        shutil.rmtree(OVERLAY)
    os.makedirs(os.path.join(OVERLAY, "common", "bookmarks"))
    os.makedirs(os.path.join(OVERLAY, "common", "on_actions"))
    desc = ('version="1.0.0"\nname="P29 Test Overlay"\nsupported_version="1.20.*"\n'
            'dependencies={ "Perang 2029: Bangkitnya Nusantara" }\n')
    open(os.path.join(OVERLAY, "descriptor.mod"), "w", encoding="utf-8").write(desc)
    open(OVERLAY_MOD_FILE, "w", encoding="utf-8").write(desc + f'path="{OVERLAY.replace(os.sep, "/")}"\n')
    src = open(os.path.join(MOD, "common", "bookmarks", "p29_bookmarks.txt"), encoding="utf-8").read()
    block = _bookmark_block(src, case.bookmark)
    if "default = yes" not in block:
        block = block.replace(f'name = "P29_BOOKMARK_{case.bookmark}_NAME"',
                              f'name = "P29_BOOKMARK_{case.bookmark}_NAME"\n\t\tdefault = yes', 1)
    else:
        pass
    open(os.path.join(OVERLAY, "common", "bookmarks", "p29_bookmarks.txt"), "w", encoding="utf-8").write(
        "bookmarks = {\n\t" + block + "\n}\n")
    hook = ("on_actions = {\n\ton_startup = {\n\t\teffect = {\n\t\t\tlog = \"P29_TEST startup [GetDateText]\"\n"
            + ("\t\t\tset_global_flag = p29_probe_on\n" if case.monthly_probe else "")
            + case.hook + "\n\t\t}\n\t}\n" + (PROBE if case.monthly_probe else "") + "}\n")
    open(os.path.join(OVERLAY, "common", "on_actions", "zz_p29_test_overlay.txt"), "w", encoding="utf-8").write(hook)
    for rel, content in (case.extra_files or {}).items():
        dst = os.path.join(OVERLAY, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8").write(content)


def kill():
    for p in psutil.process_iter(["name"]):
        if (p.info["name"] or "").lower() in ("hoi4.exe", "crashreporter.exe"):
            try:
                p.kill()
            except psutil.Error:
                pass
    time.sleep(3)


def _game_dates():
    p = os.path.join(LOGS, "game.log")
    out = []
    if os.path.exists(p):
        started = False
        for line in open(p, encoding="utf-8", errors="replace"):
            # history execution lines carry dates too; only count dates once the session is launched
            if "Launching SINGLEPLAYER-game" in line or "Launching MULTIPLAYER-game" in line:
                started = True
                continue
            if not started:
                continue
            m = DATE_RX.match(line)
            if m:
                h, mi, s, y, mo, d = map(int, m.groups())
                out.append((h * 3600 + mi * 60 + s, datetime.date(y, mo, d)))
    return out


def _classify_errors():
    err = os.path.join(LOGS, "error.log")
    cats = collections.Counter()
    mod = []
    if os.path.exists(err):
        for line in open(err, encoding="utf-8", errors="replace"):
            body = re.sub(r"^\[[^\]]*\]\[[^\]]*\]", "", line).strip()
            key = re.sub(r"\d+", "N", re.sub(r"\[[a-z_]+\.cpp:\d+\]: ", "", body))[:160]
            cats[key] += 1
            if re.search(r"p29|P29_|Perang2029", body, re.I):
                mod.append(body[:300])
    return cats, sorted(set(mod))


def run_case(case: Case):
    os.makedirs(case.out_dir, exist_ok=True)
    # archive previous evidence of the same case instead of overwriting it
    prev = os.path.join(case.out_dir, f"{case.name}.json")
    if os.path.exists(prev):
        arch = os.path.join(case.out_dir, "history")
        os.makedirs(arch, exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime(os.path.getmtime(prev)))
        for suffix in (".json", "_error.log", "_game.log", "_setup.log"):
            src = os.path.join(case.out_dir, case.name + suffix)
            if os.path.exists(src):
                shutil.move(src, os.path.join(arch, f"{case.name}_{stamp}{suffix}"))
    kill()
    for f in os.listdir(LOGS) if os.path.exists(LOGS) else []:
        try:
            os.remove(os.path.join(LOGS, f))
        except OSError:
            pass
    dlc_backup = open(DLC_LOAD, encoding="utf-8").read()
    crashes_before = set(os.listdir(CRASHES)) if os.path.exists(CRASHES) else set()
    mods = list(case.mods)
    if case.bookmark and mods:
        write_overlay(case)
        mods.append("mod/p29_test_overlay.mod")
    rep = dict(case=case.name, bookmark=case.bookmark, mods=mods, target_days=case.days)
    samples = []
    t0 = time.time()
    result = "timeout"
    try:
        dl = json.loads(dlc_backup)
        dl["enabled_mods"] = mods
        json.dump(dl, open(DLC_LOAD, "w", encoding="utf-8"))
        args = [os.path.join(GAME, "hoi4.exe"), "-gdpr-compliant", f"-start_tag={case.start_tag}",
                "-hands_off", "-nofilewatcher"]
        proc = subprocess.Popen(args, cwd=GAME)
        ps = psutil.Process(proc.pid)
        first_date_wall = None
        while time.time() - t0 < case.timeout:
            time.sleep(5)
            if os.path.exists(CRASHES) and set(os.listdir(CRASHES)) - crashes_before:
                result = "CRASH"
                break
            if proc.poll() is not None:
                result = f"exited({proc.returncode})"
                break
            try:
                samples.append((round(time.time() - t0), round(ps.cpu_percent() / psutil.cpu_count(), 1),
                                round(ps.memory_info().rss / 2**20)))
            except psutil.Error:
                pass
            ds = _game_dates()
            if ds:
                if first_date_wall is None:
                    first_date_wall = time.time() - t0
                if (ds[-1][1] - ds[0][1]).days >= case.days:
                    result = "reached_target_date"
                    break
        rep["startup_to_first_date_s"] = round(first_date_wall or -1)
    finally:
        kill()
        open(DLC_LOAD, "w", encoding="utf-8").write(dlc_backup)
    ds = _game_dates()
    cats, mod_errs = _classify_errors()
    rep.update(result=result, wall_seconds=round(time.time() - t0),
               start=str(ds[0][1]) if ds else None, end=str(ds[-1][1]) if ds else None)
    if len(ds) > 2:
        span_days = (ds[-1][1] - ds[0][1]).days
        span_wall = (ds[-1][0] - ds[0][0]) % 86400
        rep["sim_days"] = span_days
        rep["sim_days_per_minute"] = round(span_days / max(span_wall, 1) * 60, 1)
    rep["cpu_ram_samples"] = samples[::max(1, len(samples) // 40)]
    rep["peak_ram_mb"] = max((s[2] for s in samples), default=None)
    rep["error_lines"] = sum(cats.values())
    rep["error_categories"] = cats.most_common(40)
    rep["mod_error_lines"] = mod_errs[:80]
    gl = os.path.join(LOGS, "game.log")
    lines = open(gl, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(gl) else []
    rep["p29_log"] = [l[:400] for l in lines if "P29_" in l][-400:]
    for f in ("error.log", "game.log", "setup.log"):
        src = os.path.join(LOGS, f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(case.out_dir, f"{case.name}_{f}"))
    json.dump(rep, open(os.path.join(case.out_dir, f"{case.name}.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False, default=str)
    print(f"[{case.name}] {result} {rep.get('start')}->{rep.get('end')} wall={rep['wall_seconds']}s "
          f"speed={rep.get('sim_days_per_minute')} d/min errors={rep['error_lines']} mod_errors={len(mod_errs)} "
          f"peakRAM={rep['peak_ram_mb']}MB")
    return rep
