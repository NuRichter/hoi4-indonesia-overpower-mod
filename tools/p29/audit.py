"""Forensic audit of the Perang2029 runtime mod (Milestone A).

Read-only. Produces reports/baseline/audit.json and prints a summary.
Checks: file inventory, vanilla-filename overrides, country tags, state ownership/cores,
population per owner, unit-history references, localisation coverage of tags,
sprite references, recurring on_actions/scripted triggers that may cost performance.

Usage: tools/.venv/Scripts/python.exe tools/p29/audit.py
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import pdx  # noqa: E402  (legacy minimal Clausewitz parser)
from p29.paths import GAME, MOD, ROOT, REPORTS  # noqa: E402

OUT = os.path.join(REPORTS, "baseline")


def walk(base, exts=None):
    for r, _, fs in os.walk(base):
        for f in fs:
            if exts is None or f.lower().endswith(exts):
                yield os.path.join(r, f)


def rel(p, base):
    return os.path.relpath(p, base).replace("\\", "/")


def read(p):
    return open(p, encoding="utf-8-sig", errors="replace").read()


def main():
    rep = {}
    # ---------------- inventory + overrides ----------------
    inv = collections.Counter()
    overrides = []
    for p in walk(MOD):
        r = rel(p, MOD)
        inv[os.path.dirname(r)] += 1
        if os.path.exists(os.path.join(GAME, r)):
            overrides.append(r)
    rep["inventory"] = dict(sorted(inv.items()))
    by_dir = collections.Counter(os.path.dirname(o) for o in overrides)
    rep["vanilla_overrides"] = {"count": len(overrides), "by_dir": dict(by_dir.most_common())}

    # ---------------- descriptor ----------------
    desc = read(os.path.join(MOD, "descriptor.mod"))
    rep["descriptor"] = {"replace_path": re.findall(r'replace_path\s*=\s*"([^"]+)"', desc),
                         "supported_version": re.findall(r'supported_version\s*=\s*"([^"]+)"', desc)}

    # ---------------- tags ----------------
    def tags_in(folder):
        t = {}
        for p in walk(folder, (".txt",)):
            for m in re.finditer(r'^\s*([A-Z][A-Z0-9]{2})\s*=\s*"([^"]+)"', read(p), re.M):
                t[m.group(1)] = m.group(2)
        return t
    vt = tags_in(os.path.join(GAME, "common", "country_tags"))
    mt = tags_in(os.path.join(MOD, "common", "country_tags"))
    all_tags = {**vt, **mt}
    rep["tags"] = {"vanilla": len(vt), "mod_new": sorted(set(mt) - set(vt)),
                   "mod_redefined": sorted(set(mt) & set(vt))}

    # ---------------- states ----------------
    sdir = os.path.join(MOD, "history", "states")
    vdir = os.path.join(GAME, "history", "states")
    owners = collections.Counter()
    pop = collections.Counter()
    state_ids = {}
    bad_owner, prov_changed, dup_ids = [], [], []
    vanilla_prov = {}
    for p in walk(vdir, (".txt",)):
        s = read(p)
        m = re.search(r"\bid\s*=\s*(\d+)", s)
        pm = re.search(r"provinces\s*=\s*\{([^}]*)\}", s)
        if m and pm:
            vanilla_prov[int(m.group(1))] = sorted(map(int, pm.group(1).split()))
    owner_of = {}
    for p in walk(sdir, (".txt",)):
        s = read(p)
        m = re.search(r"\bid\s*=\s*(\d+)", s)
        if not m:
            continue
        sid = int(m.group(1))
        if sid in state_ids:
            dup_ids.append(sid)
        state_ids[sid] = rel(p, MOD)
        om = re.search(r"\bowner\s*=\s*([A-Z][A-Z0-9]{2})", s)
        own = om.group(1) if om else None
        owner_of[sid] = own
        if own not in all_tags:
            bad_owner.append((sid, own))
        owners[own] += 1
        mp = re.search(r"\bmanpower\s*=\s*(\d+)", s)
        pop[own] += int(mp.group(1)) if mp else 0
        pm = re.search(r"provinces\s*=\s*\{([^}]*)\}", s)
        if pm and sid in vanilla_prov and sorted(map(int, pm.group(1).split())) != vanilla_prov[sid]:
            prov_changed.append(sid)
    rep["states"] = {"count": len(state_ids), "vanilla_count": len(vanilla_prov),
                     "duplicate_ids": dup_ids, "missing_vs_vanilla": sorted(set(vanilla_prov) - set(state_ids)),
                     "invalid_owner": bad_owner, "province_sets_changed": prov_changed,
                     "owners": len(owners)}
    rep["population_by_owner_top"] = [(k, v) for k, v in pop.most_common(25)]

    # ---------------- country histories ----------------
    cdir = os.path.join(MOD, "history", "countries")
    hist_tags = {}
    for p in walk(cdir, (".txt",)):
        t = os.path.basename(p)[:3]
        hist_tags.setdefault(t, []).append(rel(p, MOD))
    rep["country_histories"] = {
        "files": sum(len(v) for v in hist_tags.values()),
        "owners_without_history": sorted(t for t in owners if t and t not in hist_tags
                                         and not os.path.exists(os.path.join(GAME, "history", "countries"))),
        "duplicate_tag_files": {t: v for t, v in hist_tags.items() if len(v) > 1},
        "tags_with_states": sorted(t for t in owners if t),
    }
    # unit files referenced from histories
    udir = os.path.join(MOD, "history", "units")
    units = {os.path.splitext(f)[0] for f in os.listdir(udir)} if os.path.isdir(udir) else set()
    vunits = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(GAME, "history", "units"))}
    missing_oob = []
    for t, fl in hist_tags.items():
        for f in fl:
            for m in re.finditer(r'(?:oob|set_naval_oob|set_air_oob|load_oob)\s*=\s*"?([\w\-]+)"?', read(os.path.join(MOD, f))):
                if m.group(1) not in units and m.group(1) not in vunits:
                    missing_oob.append((f, m.group(1)))
    rep["missing_oob_files"] = missing_oob[:50]
    rep["unit_files"] = len(units)

    # ---------------- localisation ----------------
    loc = {}
    rx = re.compile(r'^\s*([\w\.\-]+):\d*\s*"(.*)"\s*$')
    for base in (os.path.join(GAME, "localisation", "english"), os.path.join(MOD, "localisation")):
        for p in walk(base, (".yml",)):
            for line in open(p, encoding="utf-8-sig", errors="replace"):
                m = rx.match(line)
                if m:
                    loc[m.group(1)] = m.group(2)
    rep["tags_missing_name_loc"] = sorted(t for t in owners if t and t not in loc and f"{t}_neutrality" not in loc)
    # state names that are still 1939 (vanilla key unchanged)
    rep["state_names_overridden"] = sum(1 for k in loc if k.startswith("STATE_"))  # info only

    # ---------------- sprites ----------------
    sprites = set()
    for base in (os.path.join(GAME, "interface"), os.path.join(MOD, "interface")):
        for p in walk(base, (".gfx",)):
            sprites |= set(re.findall(r'name\s*=\s*"?(GFX_[A-Za-z0-9_\-]+)"?', read(p)))
    missing_sprites = collections.Counter()
    for p in walk(MOD, (".txt", ".gui")):
        if "/history/" in rel(p, MOD):
            continue
        for m in re.finditer(r'\b(GFX_[A-Za-z0-9_\-]+)', read(p)):
            if m.group(1) not in sprites:
                missing_sprites[m.group(1)] += 1
    rep["missing_sprites"] = dict(missing_sprites.most_common(40))
    # texture files referenced by mod .gfx
    missing_tex = []
    for p in walk(os.path.join(MOD, "interface"), (".gfx",)):
        for m in re.finditer(r'texturefile\s*=\s*"([^"]+)"', read(p)):
            f = m.group(1)
            if not (os.path.exists(os.path.join(MOD, f)) or os.path.exists(os.path.join(GAME, f))):
                missing_tex.append((rel(p, MOD), f))
    rep["missing_textures"] = missing_tex

    # ---------------- on_actions / performance ----------------
    perf = []
    for p in walk(os.path.join(MOD, "common", "on_actions"), (".txt",)):
        s = read(p)
        for hook in ("on_daily", "on_weekly", "on_monthly", "on_startup"):
            for m in re.finditer(rf"\b{hook}(_[A-Z]{{3}})?\s*=", s):
                perf.append((rel(p, MOD), m.group(0).strip(" =")))
    rep["recurring_on_actions"] = perf
    loops = []
    for p in walk(os.path.join(MOD, "common"), (".txt",)):
        s = read(p)
        n = len(re.findall(r"\b(every_country|every_state|all_country|any_country|every_other_country|all_state|any_state)\b", s))
        if n:
            loops.append((rel(p, MOD), n))
    rep["global_scope_iterations"] = sorted(loops, key=lambda x: -x[1])[:25]

    # ---------------- events ----------------
    ev_ns = collections.Counter()
    ev_ids = collections.Counter()
    for p in walk(os.path.join(MOD, "events"), (".txt",)):
        s = read(p)
        for m in re.finditer(r"^\s*add_namespace\s*=\s*([\w\.]+)", s, re.M):
            ev_ns[m.group(1)] += 1
        for m in re.finditer(r"^\s*id\s*=\s*([\w]+\.\d+)", s, re.M):
            ev_ids[m.group(1)] += 1
    rep["events"] = {"files": len(list(walk(os.path.join(MOD, "events"), (".txt",)))),
                     "ids": len(ev_ids), "duplicate_ids": [k for k, v in ev_ids.items() if v > 1][:30]}

    os.makedirs(OUT, exist_ok=True)
    json.dump(rep, open(os.path.join(OUT, "audit.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for k, v in rep.items():
        s = json.dumps(v, ensure_ascii=False)
        print(f"{k}: {s[:400]}")


if __name__ == "__main__":
    main()
