"""Analyze vanilla HOI4 technologies + equipment modules.
Outputs data/engine/tech_index.json and data/engine/modules_best.json used by generators."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(__file__))
import pdx

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "engine")

# ---- technologies ----
techs = {}
for fn in sorted(os.listdir(os.path.join(G, "common", "technologies"))):
    if not fn.endswith(".txt"):
        continue
    items = pdx.read(os.path.join(G, "common", "technologies", fn))
    root = pdx.get(items, "technologies", [])
    for k, op, v in root:
        if not k or not isinstance(v, list) or k.startswith("@"):
            continue
        year = pdx.get(v, "start_year")
        mods = []
        for blk in pdx.get_all(v, "enable_equipment_modules"):
            mods += [t for _, _, t in blk if isinstance(t, str)]
        eqs = []
        for blk in pdx.get_all(v, "enable_equipments"):
            eqs += [t for _, _, t in blk if isinstance(t, str)]
        units = []
        for blk in pdx.get_all(v, "enable_subunits"):
            units += [t for _, _, t in blk if isinstance(t, str)]
        allow = pdx.get(v, "allow")
        folder = pdx.get(v, "folder")
        fname = pdx.get(folder, "name") if isinstance(folder, list) else None
        techs[k] = {"file": fn, "year": int(year) if year and year.isdigit() else 0,
                    "modules": mods, "equipments": eqs, "subunits": units,
                    "folder": fname, "has_allow": allow is not None,
                    "is_doctrine": pdx.get(v, "doctrine") == "yes"}

mod_year = {}
for t, d in techs.items():
    for m in d["modules"]:
        mod_year[m] = max(mod_year.get(m, 0), d["year"] or 1)
eq_tech = {}
for t, d in techs.items():
    for e in d["equipments"]:
        eq_tech[e] = t

# ---- modules ----
modules = {}
mdir = os.path.join(G, "common", "units", "equipment", "modules")
for fn in os.listdir(mdir):
    p = os.path.join(mdir, fn)
    if not (fn.endswith(".txt") and os.path.isfile(p)):
        continue
    items = pdx.read(p)
    root = pdx.get(items, "equipment_modules", [])
    for k, op, v in root:
        if not k or not isinstance(v, list) or k in ("limit",):
            continue
        cat = pdx.get(v, "category")
        if not cat:
            continue
        aet = pdx.get(v, "allow_equipment_type")
        modules[k] = {"category": cat, "year": mod_year.get(k, 0), "file": fn,
                      "allow_equipment_type": [t for _, _, t in aet] if isinstance(aet, list) else None}

best = {}
for m, d in modules.items():
    c = d["category"]
    if d["year"] == 0 and m not in mod_year:
        score = -1  # not unlocked by any tech: probably default/always available
    else:
        score = d["year"]
    cur = best.get(c)
    if cur is None or score > cur[1] or (score == cur[1] and m > cur[0]):
        best[c] = (m, score)

# ---- equipment (hulls / chassis / airframes) ----
equip = {}
edir = os.path.join(G, "common", "units", "equipment")
for fn in os.listdir(edir):
    p = os.path.join(edir, fn)
    if not (fn.endswith(".txt") and os.path.isfile(p)):
        continue
    items = pdx.read(p)
    root = pdx.get(items, "equipments", [])
    for k, op, v in root:
        if not k or not isinstance(v, list):
            continue
        slots = pdx.get(v, "module_slots")
        slot_info = None
        if isinstance(slots, list):
            slot_info = {}
            for sk, sop, sv in slots:
                if isinstance(sv, list):
                    cats = pdx.get(sv, "allowed_module_categories", [])
                    slot_info[sk] = {"required": pdx.get(sv, "required") == "yes",
                                     "cats": [t for _, _, t in cats] if isinstance(cats, list) else []}
                else:
                    slot_info[sk] = sv  # 'inherit'
        elif slots == "inherit":
            slot_info = "inherit"
        equip[k] = {"file": fn, "archetype": pdx.get(v, "archetype"), "parent": pdx.get(v, "parent"),
                    "year": pdx.get(v, "year"), "is_archetype": pdx.get(v, "is_archetype") == "yes",
                    "slots": slot_info, "tech": eq_tech.get(k),
                    "type": pdx.get(v, "type") if isinstance(pdx.get(v, "type"), str) else None}

def resolve_slots(name, depth=0):
    e = equip.get(name)
    if not e or depth > 10:
        return {}
    s = e["slots"]
    base = {}
    up = e["parent"] or e["archetype"]
    if s == "inherit" or s is None:
        return resolve_slots(up, depth + 1) if up else {}
    parent_slots = resolve_slots(up, depth + 1) if up else {}
    for k, v in s.items():
        if v == "inherit":
            if k in parent_slots:
                base[k] = parent_slots[k]
        else:
            base[k] = v
    return base

for k in equip:
    equip[k]["resolved_slots"] = resolve_slots(k)

json.dump({"techs": techs}, open(os.path.join(OUT, "tech_index.json"), "w"), indent=1)
json.dump({"best_by_category": best, "modules": modules}, open(os.path.join(OUT, "modules_best.json"), "w"), indent=1)
json.dump(equip, open(os.path.join(OUT, "equipment_index.json"), "w"), indent=1)
print("techs", len(techs), "modules", len(modules), "equip", len(equip))
for c, (m, y) in sorted(best.items()):
    print(f"{c:40s} {m:40s} {y}")
