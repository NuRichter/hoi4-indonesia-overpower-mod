"""One-off migration: point legacy tools/build_world.py at the real-scale engine targets (Milestone D)."""
import os

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build_world.py")
s = open(P, encoding="utf-8").read()
BS = chr(92)


def rep(a, b):
    global s
    a = a.replace("<BS>", BS)
    b = b.replace("<BS>", BS)
    assert a in s, a[:100]
    s = s.replace(a, b, 1)


rep('''REF = os.path.join(ROOT, "data", "engine")
LEG = os.path.join(ROOT, "data", "legacy")''', '''REF = os.path.join(ROOT, "data", "engine")
LEG = os.path.join(ROOT, "data", "legacy")
# Real-scale engine targets (tools/p29/engine_map.py). Population, factories, resources, infrastructure come from here.
TG = json.load(open(os.path.join(ROOT, "data", "normalized", "engine_targets.json"), encoding="utf-8"))
TG26, TG29 = TG["2026"], TG["2029"]
RES_KEYS = ("oil", "steel", "aluminium", "chromium", "tungsten", "rubber", "coal")


def tgv(tag, k, year=None):
    t = (year or TG26).get(tag) or {}
    return (t.get(k) or {}).get("v")''')

rep('''    pop_m, ideo, act, civ, mil, dock = COUNTRIES.get(tag, (0.5, "democratic", 2, 1, 0, 0))
    total_vanilla = sum(max(states[i]["manpower"], 1000) for i in sids)''', '''    pop_m, ideo, act, civ, mil, dock = COUNTRIES.get(tag, (0.5, "democratic", 2, 1, 0, 0))
    if tag in TG26:   # real-scale targets (rules F1-F3, observed population)
        pop_m = (tgv(tag, "population") or pop_m * 1e6) / 1e6
        civ, mil, dock = tgv(tag, "civ_factories"), tgv(tag, "mil_factories"), tgv(tag, "dockyards")
        if tag == "INS":   # 2026 Indonesia + Arya's private industrial base (scenario): keep legacy floor
            civ, mil, dock = max(civ, 60), max(mil, 14), max(dock, 8)
    total_vanilla = sum(max(states[i]["manpower"], 1000) for i in sids)''')

rep('''    civs = distribute(civ, 20, lambda i: True)
    mils = distribute(mil, 20, lambda i: True)
    docks = distribute(dock, 20, lambda i: states[i]["coastal"])''', '''    civs = distribute(civ, 150, lambda i: True)
    mils = distribute(mil, 150, lambda i: True)
    docks = distribute(dock, 60, lambda i: states[i]["coastal"])''')

rep('''        states[i]["infra"] = infra_target(tag)''', '''        states[i]["infra"] = infra_target(tag)
    # I1: infrastructure from national road density, +1 for dense states, -1 for sparse states
    if tag in TG26:
        base_lv = tgv(tag, "infrastructure") or 2
        mean_pop = sum(states[i]["new_manpower"] for i in sids) / len(sids)
        for i in sids:
            r = states[i]["new_manpower"] / max(1, mean_pop)
            states[i]["infra"] = max(1, min(5, base_lv + (1 if r > 1.5 else -1 if r < 0.2 else 0)))
    # R1: resources in real units, distributed by vanilla resource weights (else population weights)
    for rk in RES_KEYS:
        total = tgv(tag, f"res_{rk}") or 0
        w = {i: float(states[i]["resources"].get(rk, 0)) for i in sids}
        if sum(w.values()) <= 0:
            w = {i: states[i]["new_manpower"] ** 0.5 for i in sids}
        ws = sum(w.values()) or 1
        raw = {i: total * w[i] / ws for i in sids}
        alloc = {i: int(raw[i]) for i in sids}
        rem = int(round(total)) - sum(alloc.values())
        for i in sorted(sids, key=lambda x: -(raw[x] - int(raw[x])))[:max(0, rem)]:
            alloc[i] += 1
        for i in sids:
            states[i].setdefault("real_res", {})[rk] = alloc[i]''')

rep('''    if s["resources"]:
        L.append("<BS>tresources = {")
        for k, v in s["resources"].items():
            val = float(v)
            if tag == "INS":
                val = round(val * 2.5 + 4, 1)  # nickel/bauxite/oil downstreaming (hilirisasi) by 2026
            L.append(f"<BS>t<BS>t{k} = {val:g}")
        L.append("<BS>t}")
    elif tag == "INS":
        L.append("<BS>tresources = {<BS>n<BS>t<BS>tsteel = 6<BS>n<BS>t<BS>tchromium = 4<BS>n<BS>t}")''', '''    rr = {k: v for k, v in (s.get("real_res") or {}).items() if v > 0}
    if rr:   # real units: oil 1=1,000 bbl/day; steel 50 kt/yr; aluminium 10 kt; chromium 50 kt ore; tungsten 500 t; rubber 10 kt; coal 1 Mt
        L.append("<BS>tresources = {")
        for k, v in rr.items():
            L.append(f"<BS>t<BS>t{k} = {v}")
        L.append("<BS>t}")''')

open(P, "w", encoding="utf-8", newline="\n").write(s)
print("build_world.py patched")
