"""Deep static QA of the built mod (user 2026-11-22: "QA mendalam seluruh development end to end").

Checks (errors fail the build, warnings are reported):
  E1 brace balance of every script file (common, events, history, interface .gui/.gfx)
  E2 p29 scripted effects / triggers used (`name = yes`) but not defined (mod + vanilla)
  E3 event ids fired (`id = ns.N` in country_event / news_event / state_event) but not defined
  E4 GFX sprites referenced by p29 content (picture / icon / texturefile owners) but not defined
  E5 ideas added by p29 content (add_ideas / remove_ideas) but not defined
  E6 opinion modifiers used but not defined
  E7 localisation: duplicate keys inside the mod; p29 event / decision / idea / tech keys without text
  E8 localisation files must be UTF-8 with BOM
  E9 every tool script compiles (py_compile)
Output: reports/validation/qa_deep.md
"""
import collections
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import GAME, MOD, REPORTS, ROOT  # noqa: E402

SCRIPT_DIRS = ("common", "events", "history")


def read(f):
    return open(f, encoding="utf-8-sig", errors="replace").read()


def strip_comments(s):
    return re.sub(r"#[^\n]*", "", re.sub(r'"[^"\n]*"', '""', s))


def files(root, sub, pattern="*.txt"):
    return glob.glob(os.path.join(root, sub, "**", pattern), recursive=True)


def top_level_names(paths):
    out = set()
    for f in paths:
        s = strip_comments(read(f))
        depth = 0
        for m in re.finditer(r"([A-Za-z0-9_\.@]+)\s*=\s*\{|\{|\}", s):
            t = m.group(0)
            if t.endswith("{"):
                if depth == 0 and m.group(1):
                    out.add(m.group(1))
                depth += 1
            else:
                depth = max(0, depth - 1)
    return out


def main():
    E, W = collections.defaultdict(list), collections.defaultdict(list)
    mod_scripts = [f for d in SCRIPT_DIRS for f in files(MOD, d)] + files(MOD, "interface", "*.gui") + files(MOD, "interface", "*.gfx")
    # E1 braces
    for f in mod_scripts:
        s = strip_comments(read(f))
        b = s.count("{") - s.count("}")
        if b:
            E["E1 unbalanced braces"].append(f"{os.path.relpath(f, MOD)} ({b:+d})")
    p29_text = {f: read(f) for f in mod_scripts if os.path.basename(f).startswith(("p29", "P29", "zz_p29")) or "p29" in os.path.basename(f).lower()}
    # E2 scripted effects / triggers
    defined = set()
    for sub in ("common/scripted_effects", "common/scripted_triggers"):
        defined |= top_level_names(files(MOD, sub) + files(GAME, sub))
    for f, s in p29_text.items():
        for m in re.finditer(r"\b(p29_[a-z0-9_]+)\s*=\s*yes\b", strip_comments(s)):
            if m.group(1) not in defined:
                E["E2 undefined scripted effect/trigger"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
    # E3 events
    ev_def = set()
    for f in files(MOD, "events") + files(GAME, "events"):
        ev_def |= set(re.findall(r"\bid\s*=\s*([A-Za-z0-9_]+\.\d+)", read(f)))
    for f, s in p29_text.items():
        for m in re.finditer(r"(?:country_event|news_event|state_event|unit_leader_event)\s*=\s*\{[^}]*?\bid\s*=\s*([A-Za-z0-9_]+\.\d+)", s):
            if m.group(1) not in ev_def:
                E["E3 undefined event id"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
        for m in re.finditer(r"(?:country_event|news_event)\s*=\s*([A-Za-z0-9_]+\.\d+)", s):
            if m.group(1) not in ev_def:
                E["E3 undefined event id"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
    # E4 GFX
    gfx = set()
    for f in files(MOD, "interface", "*.gfx") + files(GAME, "interface", "*.gfx"):
        gfx |= set(re.findall(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)', read(f)))
    for f, s in p29_text.items():
        for m in re.finditer(r"\b(?:picture|icon)\s*=\s*\"?(GFX_[A-Za-z0-9_]+)", s):
            if m.group(1) not in gfx:
                E["E4 undefined GFX sprite"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
    # E5 ideas
    ideas = set()
    for f in files(MOD, "common/ideas") + files(GAME, "common/ideas"):
        s = strip_comments(read(f))
        ideas |= set(re.findall(r"^\t\t([A-Za-z0-9_]+)\s*=\s*\{", s, re.M))
    for f, s in p29_text.items():
        for m in re.finditer(r"\b(?:add_ideas|remove_ideas|has_idea)\s*=\s*([A-Za-z0-9_]+)", strip_comments(s)):
            if m.group(1) not in ideas:
                E["E5 undefined idea"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
    # E6 opinion modifiers
    om = top_level_names([])
    for f in files(MOD, "common/opinion_modifiers") + files(GAME, "common/opinion_modifiers"):
        om |= set(re.findall(r"^\t([A-Za-z0-9_]+)\s*=\s*\{", strip_comments(read(f)), re.M))
    for f, s in p29_text.items():
        for m in re.finditer(r"add_opinion_modifier\s*=\s*\{[^}]*\bmodifier\s*=\s*([A-Za-z0-9_]+)", s):
            if m.group(1) not in om:
                E["E6 undefined opinion modifier"].append(f"{m.group(1)} in {os.path.relpath(f, MOD)}")
    # E7/E8 localisation
    loc, dup = {}, []
    van_loc = set()
    for f in files(GAME, "localisation/english", "*.yml"):
        van_loc |= set(re.findall(r"^\s*([A-Za-z0-9_\.\-]+):\d*\s", read(f), re.M))
    for f in files(MOD, "localisation", "*.yml"):
        raw = open(f, "rb").read()
        if not raw.startswith(b"\xef\xbb\xbf"):
            E["E8 localisation without UTF-8 BOM"].append(os.path.relpath(f, MOD))
        replace = os.sep + "replace" + os.sep in f
        for k in re.findall(r"^\s*([A-Za-z0-9_\.\-]+):\d*\s", raw.decode("utf-8-sig", "replace"), re.M):
            if k == "l_english":
                continue
            if k in loc and not replace and os.sep + "replace" + os.sep not in loc[k]:
                dup.append(f"{k}: {os.path.relpath(loc[k], MOD)} / {os.path.relpath(f, MOD)}")
            loc.setdefault(k, f)
    if dup:
        W["W7 duplicate localisation keys (last loaded wins)"] += dup
    keys_needed = set()
    for f, s in p29_text.items():
        if os.sep + "events" + os.sep in f:
            keys_needed |= set(re.findall(r"\b(?:title|desc|name)\s*=\s*(p29_[A-Za-z0-9_\.]+)", s))
        if os.sep + "decisions" + os.sep in f and "categories" not in f:
            keys_needed |= set(re.findall(r"^\t(p29_[A-Za-z0-9_]+)\s*=\s*\{", s, re.M))
    for k in sorted(keys_needed):
        if k not in loc and k not in van_loc:
            E["E7 missing localisation"].append(k)
    # E9 tools compile
    for f in glob.glob(os.path.join(ROOT, "tools", "**", "*.py"), recursive=True):
        if ".venv" in f or "__pycache__" in f:
            continue
        try:
            compile(open(f, encoding="utf-8").read(), f, "exec")   # syntax check without writing .pyc files
        except (SyntaxError, ValueError, UnicodeDecodeError) as e:
            E["E9 tool does not compile"].append(f"{os.path.relpath(f, ROOT)}: {str(e)[:120]}")
    # E11 add_building_construction ADDS levels: adding a capped building at (or above) its cap overflows it on any
    # state that already has the building ("Attempting to set the level of a building above max level!")
    caps = {}
    for d in (os.path.join(GAME, "common", "buildings"), os.path.join(MOD, "common", "buildings")):
        for fp in sorted(glob.glob(os.path.join(d, "*.txt"))):
            for m in re.finditer(r"^\t(\w+)\s*=\s*\{(.*?)^\t\}", open(fp, encoding="utf-8-sig", errors="replace").read(), re.M | re.S):
                c = re.search(r"(?:state|province)_max\s*=\s*(\d+)", m.group(2))
                if c:   # mod definitions override vanilla (e.g. synthetic_refinery 3 -> 40)
                    caps[m.group(1)] = int(c.group(1))
    for f, raw in p29_text.items():   # mod-owned scripts only (vanilla copies keep vanilla behaviour)
        rel, txt = os.path.relpath(f, MOD), strip_comments(raw)
        for m in re.finditer(r"add_building_construction\s*=\s*\{[^}]*?type\s*=\s*(\w+)[^}]*?level\s*=\s*(\d+)", txt):
            if caps.get(m.group(1), 99) <= 12 and int(m.group(2)) >= caps[m.group(1)]:
                E["E11 capped building added at its cap"].append(f"{rel}: {m.group(1)} +{m.group(2)} (cap {caps[m.group(1)]})")
    # E12 a dynamic VARIABLE used as a TRIGGER (R2 2026-11-27: "Unknown trigger-type: num_ships"): names documented
    # only in dynamic_variables_documentation.md must be read with check_variable / [?...], not as "<name> < N"
    docs = os.path.join(GAME, "documentation")
    trig = set(re.findall(r"^## ([a-z_0-9]+)", read(os.path.join(docs, "triggers_documentation.md")), re.M))
    dvar = set(re.findall(r"^### ([a-z_0-9]+)", read(os.path.join(docs, "dynamic_variables_documentation.md")), re.M))
    var_only = dvar - trig - {"size", "value", "level", "amount", "ratio", "thousands", "days", "count"}   # block sub-keys
    for f, raw in p29_text.items():
        txt = re.sub(r"check_variable\s*=\s*\{[^}]*\}|\[\?[^\]]*\]|set_(temp_)?variable\s*=\s*\{[^}]*\}|add_to_(temp_)?variable\s*=\s*\{[^}]*\}", "",
                     strip_comments(raw))
        for m in re.finditer(r"(?<![\w.@])([a-z_0-9]+)\s*[<>]\s*-?\d", txt):
            if m.group(1) in var_only:
                E["E12 variable used as trigger"].append(f"{os.path.relpath(f, MOD)}: {m.group(1)}")
    # E13 add_equipment_to_stockpile with naval / railway-gun equipment (R4 2026-11-27: "navies and railway guns are not
    # supported for add_equipment_to_stockpile effect" - floating harbors); convoys are allowed (vanilla ETH/GER/MEX)
    for f, raw in p29_text.items():
        for m in re.finditer(r"add_equipment_to_stockpile\s*=\s*\{[^}]*?type\s*=\s*([a-z_0-9]+)", strip_comments(raw)):
            if re.match(r"(ship_hull|floating_harbor|railway_gun|super_heavy_railway_gun)", m.group(1)):
                E["E13 naval equipment added to stockpile"].append(f"{os.path.relpath(f, MOD)}: {m.group(1)}")
    # E10 spectator overlay (files injected at launch by spectate.py: host define, raid block, hidden alerts)
    try:
        from p29 import spectate as S
        for rel, content in S.spectator_ui_files().items():
            b = strip_comments(content).count("{") - strip_comments(content).count("}")
            if b:
                E["E10 spectator overlay file broken"].append(f"{rel} ({b:+d})")
            if rel.endswith(".txt") and "raids" in rel and "tag = INS" not in content:
                E["E10 spectator overlay file broken"].append(f"{rel}: raid block for the INS host missing")
    except Exception as e:   # the overlay must always be buildable
        E["E10 spectator overlay file broken"].append(f"spectator_ui_files() failed: {e}")
    # ---- cross-file connections (user 2026-11-29: "QA Mendalam setiap file, setiap kemungkinan, setiap Keterhubungan
    # antar files") ----
    gui_names = set()
    for f in glob.glob(os.path.join(MOD, "interface", "*.gui")) + glob.glob(os.path.join(GAME, "interface", "*.gui")):
        gui_names |= set(re.findall(r'\bname\s*=\s*"([^"]+)"', read(f)))
    sg_files = glob.glob(os.path.join(MOD, "common", "scripted_guis", "p29_*.txt"))
    written_arrays = set()
    written_vars = set()
    for f, raw in p29_text.items():
        t = strip_comments(raw)
        written_arrays |= set(re.findall(r"add_to_array\s*=\s*\{\s*array\s*=\s*([\w.]+)", t))
        for m in re.finditer(r"(?:set|add_to|subtract_from|multiply|divide|clamp)_(?:temp_)?variable\s*=\s*\{\s*(?:var\s*=\s*)?([\w.@:^]+)", t):
            written_vars.add(m.group(1).split(".")[-1].split("^")[0])
    for f in sg_files:   # E14 scripted GUI <-> interface binding, E18 arrays the GUI reads are written somewhere
        t, rel = strip_comments(read(f)), os.path.relpath(f, MOD)
        need = set(re.findall(r'window_name\s*=\s*"([^"]+)"', t)) | set(re.findall(r"entry_container\s*=\s*(\w+)", t))
        for blk in ("dynamic_lists", "properties", "triggers", "effects"):
            m = re.search(blk + r"\s*=\s*\{", t)
            if not m:
                continue
            depth, i = 1, m.end()
            while depth and i < len(t):
                depth += {"{": 1, "}": -1}.get(t[i], 0)
                i += 1
            for k in re.findall(r"^\s*(\w+)\s*=\s*\{", t[m.end():i], re.M):
                need.add(re.sub(r"(_visible|_click_enabled|_click|_right_click|_enabled)$", "", k))
        for n in sorted(need):
            if n not in gui_names:
                E["E14 scripted GUI element missing in .gui"].append(f"{rel}: {n}")
        for a in re.findall(r"array\s*=\s*([\w.]+)", t):
            if a not in written_arrays:
                E["E18 GUI array never written"].append(f"{rel}: {a}")
    # E20 a gridbox does not follow a scripted GUI *_visible trigger (user video 2026-11-29: two rankings drawn on top of
    # each other) - switch content by refilling one array instead
    grids = set()
    for f in glob.glob(os.path.join(MOD, "interface", "p29_*.gui")):
        grids |= set(re.findall(r'gridboxtype\s*=\s*\{\s*name\s*=\s*"([^"]+)"', read(f), re.I))
    for f in sg_files:
        for g_ in re.findall(r"^\s*(\w+)_visible\s*=", strip_comments(read(f)), re.M):
            if g_ in grids:
                E["E20 gridbox toggled by _visible (unsupported)"].append(f"{os.path.relpath(f, MOD)}: {g_}")
    # E21 every mod scripted localisation call ([GetP29..] / [THIS.GetP29..]) in loc or GUI text is defined, and E22 every
    # defined_text localization_key exists (rankings v3 exact-number formatter, 2026-11-29)
    st_names, st_keys = set(), []
    for f in glob.glob(os.path.join(MOD, "common", "scripted_localisation", "*.txt")):
        t = strip_comments(read(f))
        st_names |= set(re.findall(r"^\s*name\s*=\s*(\w+)", t, re.M))
        st_keys += [(os.path.relpath(f, MOD), k) for k in re.findall(r"localization_key\s*=\s*(\w+)", t)]
    users = glob.glob(os.path.join(MOD, "localisation", "english", "p29_*.yml")) + glob.glob(os.path.join(MOD, "interface", "p29_*.gui"))
    for f in users:
        for n in re.findall(r"\[(?:\??[\w.]*\.)?(GetP29\w+)\]", read(f)):
            if n not in st_names:
                E["E21 scripted localisation call undefined"].append(f"{os.path.relpath(f, MOD)}: {n}")
    for rel, k in st_keys:
        if k not in loc and k not in van_loc:
            E["E22 defined_text key without localisation"].append(f"{rel}: {k}")
    for f in glob.glob(os.path.join(MOD, "interface", "p29_*.gui")):   # E15 plain text keys in p29 GUIs need localisation
        for k in re.findall(r'(?:\btext|buttonText|pdx_tooltip)\s*=\s*"([A-Za-z0-9_]+)"', read(f)):
            if k not in loc and k not in van_loc:
                E["E15 GUI text key without localisation"].append(f"{os.path.relpath(f, MOD)}: {k}")
    engine_vars = dvar | trig
    for f in glob.glob(os.path.join(MOD, "localisation", "english", "p29_*.yml")):   # E16 displayed variables are set somewhere
        for m in re.finditer(r"\[\?(?:global\.|THIS\.|ROOT\.|FROM\.|[A-Z]{3}\.)?(?:global\.)?([a-z][a-z0-9_]*)(?=[|\]])", read(f)):
            v = m.group(1)
            if v not in written_vars and v not in engine_vars:
                E["E16 displayed variable never set"].append(f"{os.path.relpath(f, MOD)}: {v}")
    oob_templates = {}
    for f in glob.glob(os.path.join(MOD, "history", "units", "*.txt")):
        tagm = re.match(r"P29_([A-Z0-9]{3})_", os.path.basename(f))
        if tagm:
            oob_templates.setdefault(tagm.group(1), set()).update(
                re.findall(r'division_template\s*=\s*\{\s*name\s*=\s*"([^"]+)"', read(f)))
    for f, raw in p29_text.items():   # E17 create_unit templates exist in the owner's OOB (literal owners only)
        for m in re.finditer(r'create_unit\s*=\s*\{\s*division\s*=\s*"[^"]*?division_template\s*=\s*\\"([^\\]+)\\"[^"]*"\s*owner\s*=\s*([A-Z]{3})\b',
                             strip_comments(raw)):
            tmpl, tag = m.group(1), m.group(2)
            if tag in oob_templates and tmpl not in oob_templates[tag]:
                E["E17 create_unit template missing in owner OOB"].append(f"{os.path.relpath(f, MOD)}: {tag} {tmpl}")
    tags = set()
    for f in glob.glob(os.path.join(GAME, "common", "country_tags", "*.txt")) + glob.glob(os.path.join(MOD, "common", "country_tags", "*.txt")):
        tags |= set(re.findall(r"^\s*([A-Z][A-Z0-9]{2})\s*=", read(f), re.M))
    for f in glob.glob(os.path.join(MOD, "common", "on_actions", "p29_*.txt")):   # E19 on_monthly_<TAG> names a real country
        for t in re.findall(r"on_(?:monthly|weekly|daily)_([A-Z][A-Z0-9]{2})\b", read(f)):
            if t not in tags:
                E["E19 on_action for unknown tag"].append(f"{os.path.relpath(f, MOD)}: {t}")
    # report
    L = ["# Deep QA (generated by tools/p29/qa_deep.py)", "", f"Script files checked: {len(mod_scripts)}; p29 files cross-checked: {len(p29_text)};"
         f" localisation keys: {len(loc)}", "", "| Check | Problems |", "|---|---|"]
    names = ["E1 unbalanced braces", "E2 undefined scripted effect/trigger", "E3 undefined event id", "E4 undefined GFX sprite",
             "E5 undefined idea", "E6 undefined opinion modifier", "E7 missing localisation", "E8 localisation without UTF-8 BOM",
             "E9 tool does not compile", "E10 spectator overlay file broken", "E11 capped building added at its cap", "E12 variable used as trigger", "E13 naval equipment added to stockpile",
             "E14 scripted GUI element missing in .gui", "E15 GUI text key without localisation", "E16 displayed variable never set",
             "E17 create_unit template missing in owner OOB", "E18 GUI array never written", "E19 on_action for unknown tag",
             "E20 gridbox toggled by _visible (unsupported)", "E21 scripted localisation call undefined",
             "E22 defined_text key without localisation"]
    for n in names:
        L.append(f"| {n} | {len(set(E[n]))} |")
    for n, v in W.items():
        L.append(f"| {n} | {len(v)} (warning) |")
    for n in names + list(W):
        v = sorted(set(E.get(n, []) or W.get(n, [])))
        if v:
            L += ["", f"## {n}", ""] + [f"* {x}" for x in v[:60]]
    os.makedirs(os.path.join(REPORTS, "validation"), exist_ok=True)
    open(os.path.join(REPORTS, "validation", "qa_deep.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    total = sum(len(set(E[n])) for n in names)
    for n in names:
        print(f"{n:42s} {len(set(E[n]))}")
    for n, v in W.items():
        print(f"{n:42s} {len(v)} (warning)")
    print("QA", "PASS" if total == 0 else f"FAIL ({total} problems)")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
