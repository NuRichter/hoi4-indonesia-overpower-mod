"""Automated in-game scenario tests for Perang 2029.
Each scenario: patch default bookmark + optional test hook -> launch HOI4 (-start_tag=INS -hands_off) ->
watch logs until target in-game date / crash / timeout -> collect report -> restore files.
Usage: python test_scenarios.py [scenario ...]   (default: all)"""
import os, re, sys, time, json, shutil, subprocess, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
LOGS = os.path.join(os.path.expanduser("~"), "Documents", "Paradox Interactive", "Hearts of Iron IV", "logs")
CRASHES = os.path.join(os.path.dirname(LOGS), "crashes")
BOOK = os.path.join(MOD, "common", "bookmarks", "p29_bookmarks.txt")
HOOK = os.path.join(MOD, "common", "on_actions", "zz_p29_test_hook.txt")
REPORTS = os.path.join(ROOT, "reference", "test_reports")

SCENARIOS = {
    "s1_revolusi_2026": dict(bookmark="REVOLUSI", hook="", days=60, timeout=900),
    "s2_perang_2029": dict(bookmark="PERANG", hook="", days=60, timeout=900),
    "s3_total_war_2029": dict(bookmark="PERANG", days=120, timeout=1500, hook="""
				USA = { declare_war_on = { target = INS type = topple_government } }
				set_global_flag = p29_total_war
				log = "P29_TEST hook: USA declared war on INS"
"""),
    "s4_regional_war_2026": dict(bookmark="REVOLUSI", days=90, timeout=1200, hook="""
				AST = { declare_war_on = { target = INS type = topple_government } }
				log = "P29_TEST hook: AST declared war on INS"
"""),
}

DATE_RX = re.compile(r"^\[[\d:]+\]\[(\d{4})\.(\d{2})\.(\d{2})")


ORIGINAL_BOOK = open(BOOK, encoding="utf-8").read()


def bookmark_block(text, which):
    i = text.index(f'name = "P29_BOOKMARK_{which}_NAME"')
    start = text.rindex("	bookmark = {", 0, i)
    depth = 0
    for j in range(start, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start:j + 1]
    raise ValueError(which)


def set_default_bookmark(which):
    """Leave only the wanted bookmark in the file (HOI4 -start_tag ignores 'default' after the first run)."""
    if which is None:
        open(BOOK, "w", encoding="utf-8").write(ORIGINAL_BOOK)
        return
    block = bookmark_block(ORIGINAL_BOOK, which)
    if "default = yes" not in block:
        block = block.replace(f'name = "P29_BOOKMARK_{which}_NAME"', f'name = "P29_BOOKMARK_{which}_NAME"\n\t\tdefault = yes', 1)
    open(BOOK, "w", encoding="utf-8").write("bookmarks = {\n" + block + "\n}\n")


def write_hook(body):
    if not body:
        if os.path.exists(HOOK):
            os.remove(HOOK)
        return
    open(HOOK, "w", encoding="utf-8").write("on_actions = {\n\ton_startup = {\n\t\teffect = {\n\t\t\tlog = \"P29_TEST startup\"\n"
                                            + body + "\t\t}\n\t}\n}\n")


def kill():
    for exe in ("hoi4.exe", "CrashReporter.exe"):
        subprocess.run(["taskkill", "/IM", exe, "/F"], capture_output=True)
    for _ in range(30):
        if not running("hoi4.exe"):
            break
        time.sleep(1)


def running(name):
    out = subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower()
    return name.lower() in out


def game_date():
    p = os.path.join(LOGS, "game.log")
    last = None
    if os.path.exists(p):
        for line in open(p, encoding="utf-8", errors="replace"):
            m = DATE_RX.match(line)
            if m:
                last = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return last


def days_between(a, b):
    import datetime
    return (datetime.date(*b) - datetime.date(*a)).days


def summarize():
    err = os.path.join(LOGS, "error.log")
    cats = collections.Counter()
    mod_errors = []
    if os.path.exists(err):
        for line in open(err, encoding="utf-8", errors="replace"):
            body = re.sub(r"^\[[^\]]*\]\[[^\]]*\]", "", line).strip()
            key = re.sub(r"\d+", "N", re.sub(r"\[[a-z_]+\.cpp:\d+\]: ", "", body))[:140]
            cats[key] += 1
            if re.search(r"p29|P29_|history/states|history/countries|history/units", body):
                mod_errors.append(body[:300])
    p29 = []
    gl = os.path.join(LOGS, "game.log")
    if os.path.exists(gl):
        p29 = [l.strip()[:300] for l in open(gl, encoding="utf-8", errors="replace") if "P29_" in l]
    return {"error_lines": sum(cats.values()), "top_errors": cats.most_common(15),
            "mod_errors": sorted(set(mod_errors))[:60], "p29_log": p29[-80:]}


def run(name, cfg):
    print(f"=== {name}")
    kill(); time.sleep(3)
    for f in os.listdir(LOGS) if os.path.exists(LOGS) else []:
        try:
            os.remove(os.path.join(LOGS, f))
        except OSError:
            pass
    crashes_before = set(os.listdir(CRASHES)) if os.path.exists(CRASHES) else set()
    set_default_bookmark(cfg["bookmark"])
    write_hook(cfg["hook"])
    subprocess.Popen([os.path.join(GAME, "hoi4.exe"), "-gdpr-compliant", "-start_tag=INS", "-hands_off", "-nofilewatcher"], cwd=GAME)
    t0 = time.time(); start = None; result = "timeout"; cur = None
    while time.time() - t0 < cfg["timeout"]:
        time.sleep(10)
        if running("CrashReporter.exe") or (os.path.exists(CRASHES) and set(os.listdir(CRASHES)) - crashes_before):
            result = "CRASH"; break
        if not running("hoi4.exe") and time.time() - t0 > 30:
            result = "exited"; break
        cur = game_date()
        if cur and not start:
            start = cur
        if start and cur and days_between(start, cur) >= cfg["days"]:
            result = "ok"; break
    rep = summarize()
    want = 2029 if cfg["bookmark"] == "PERANG" else 2026
    if start and start[0] != want:
        result = f"WRONG_BOOKMARK({start[0]})"
    rep.update(scenario=name, result=result, start=start, end=cur, wall_seconds=int(time.time() - t0))
    kill(); time.sleep(3)
    os.makedirs(REPORTS, exist_ok=True)
    json.dump(rep, open(os.path.join(REPORTS, f"{name}.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for f in ("error.log", "game.log"):
        src = os.path.join(LOGS, f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(REPORTS, f"{name}_{f}"))
    print(f"    result={result} start={start} end={cur} errors={rep['error_lines']} mod_errors={len(rep['mod_errors'])} p29_log={len(rep['p29_log'])}")
    return rep


def main():
    names = sys.argv[1:] or list(SCENARIOS)
    try:
        for n in names:
            run(n, SCENARIOS[n])
    finally:
        set_default_bookmark(None)
        write_hook("")
        kill()


if __name__ == "__main__":
    main()
