"""One-off migration: make tools/build_world.py apply data/scenarios/map_modern_fixes.yaml (Milestone E)."""
import os

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build_world.py")
s = open(P, encoding="utf-8").read()

HOOK_AFTER = '''# ---------------- modern owner ----------------
for sid, s in states.items():
    s["owner"] = OWN.get(sid, s["owner1939"])'''
assert HOOK_AFTER in s
NEW = '''# ---------------- modern owner ----------------
for sid, s in states.items():
    s["owner"] = OWN.get(sid, s["owner1939"])
    s["claims"] = set()

# ---------------- modern map fixes (data/scenarios/map_modern_fixes.yaml, ADR-004) ----------------
import yaml as _yaml
FIX = _yaml.safe_load(open(os.path.join(ROOT, "data", "scenarios", "map_modern_fixes.yaml"), encoding="utf-8"))
_GEO = {}
with open(os.path.join(ROOT, "data", "normalized", "geo", "province_geo.csv"), encoding="utf-8") as _f:
    for _r in csv.DictReader(_f):
        _GEO[int(_r["prov"])] = _r
for sid, fx in (FIX.get("owner_overrides") or {}).items():
    states[int(sid)]["owner"] = fx["owner"]
    states[int(sid)]["claims"] |= set(fx.get("claims", []))


def _move_province(p, src, dst):
    states[src]["provinces"].remove(p)
    states[dst]["provinces"].append(p)
    if p in states[src]["vps"]:
        states[dst]["vps"][p] = states[src]["vps"].pop(p)
    if p in states[src]["prov_buildings"]:
        states[dst]["prov_buildings"][p] = states[src]["prov_buildings"].pop(p)


for nid, fx in (FIX.get("new_states") or {}).items():
    nid = int(nid)
    parents = fx["from_state"] if isinstance(fx["from_state"], list) else [fx["from_state"]]
    iso = fx["provinces"].split("_", 1)[1] if str(fx["provinces"]).startswith("auto_") else None
    par = states[parents[0]]
    states[nid] = dict(id=nid, file=f"{nid}-{fx['name']}.txt", name=f"STATE_{nid}", manpower=1000, category=fx["category"],
                       owner1939=par["owner1939"], owner=fx["owner"], provinces=[], resources={}, local_supplies=None,
                       bmlf=None, impassable=None, vps={}, prov_buildings=collections.defaultdict(dict),
                       state_buildings={}, cores={fx["owner"]}, coastal=False, claims=set(fx.get("claims", [])), new=True,
                       parent=parents[0])
    for ps in parents:
        for p in list(states[ps]["provinces"]):
            if iso and _GEO.get(p, {}).get("ne_adm0") == iso:
                share = states[ps]["manpower"] / max(1, len(states[ps]["provinces"]))
                _move_province(p, ps, nid)
                states[nid]["manpower"] += int(share)
    states[nid]["coastal"] = any(p in coastal_prov for p in states[nid]["provinces"])
    if not states[nid]["provinces"]:
        raise SystemExit(f"new state {nid} got no provinces")

_owner_of_prov = {p: s["owner"] for s in states.values() for p in s["provinces"]}
for mv in FIX.get("province_moves_by_model") or []:
    for sid in list(states):
        st_ = states[sid]
        if st_["owner"] != mv["from_owner"]:
            continue
        for p in list(st_["provinces"]):
            if _GEO.get(p, {}).get("model_tag") == mv["modern"] and len(st_["provinces"]) > 1 and sid != mv["to_state"]:
                _move_province(p, sid, mv["to_state"])'''
s = s.replace(HOOK_AFTER, NEW, 1)

# claims output in state history
OLD_CORES = '''    for c in sorted(cores):
        L.append(f"\\t\\tadd_core_of = {c}")'''.replace("\\\\", "\\")
assert OLD_CORES in s, "cores block"
s = s.replace(OLD_CORES, OLD_CORES + '''
    for c in sorted(s.get("claims", set()) - cores):
        L.append(f"\\t\\tadd_claim_by = {c}")'''.replace("\\\\", "\\"), 1)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("build_world.py: map fixes hook installed")
