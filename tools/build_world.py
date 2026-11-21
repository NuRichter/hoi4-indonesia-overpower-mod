"""Generate modern-world (2026/2029) state history files for the Perang 2029 mod.
Run: python build_world.py  (writes into ../Perang2029/history/states)"""
import os, sys, re, csv, json, math, collections
sys.path.insert(0, os.path.dirname(__file__))
import pdx
from world_data import OWN, EXTRA_CORES, COUNTRIES, DEAD_TAGS, CAPITALS

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
REF = os.path.join(ROOT, "data", "engine")
LEG = os.path.join(ROOT, "data", "legacy")

# ---------------- province info ----------------
coastal_prov = set(); land_prov = set(); sea_prov = set()
with open(os.path.join(G, "map", "definition.csv"), encoding="utf-8", errors="replace") as f:
    for line in f:
        p = line.strip().split(";")
        if len(p) >= 6 and p[0].isdigit():
            pid = int(p[0])
            if p[4] == "land":
                land_prov.add(pid)
                if p[5] == "true":
                    coastal_prov.add(pid)
            elif p[4] == "sea":
                sea_prov.add(pid)

CAT_SLOTS = [(0, "enclave"), (1, "pastoral"), (2, "rural"), (4, "town"), (5, "large_town"), (6, "city"),
             (8, "large_city"), (10, "metropolis"), (12, "megalopolis")]
CAT_VALUE = {"wasteland": 0, "enclave": 0, "tiny_island": 0, "pastoral": 1, "small_island": 1, "rural": 2,
             "large_island": 3, "town": 4, "large_town": 5, "city": 6, "large_city": 8, "metropolis": 10,
             "megalopolis": 12}

HIGH = set("USA CAN ENG FRA GER ITA SPR POR HOL BEL LUX SWI AUS IRE DEN NOR SWE FIN ICE EST LAT LIT POL CZE SLO HUN "
           "SLV CRO JAP KOR FOR SNG AST NZL ISR UAE QAT KUW BHR SAU BRN MLT CYP GRE".split())
MID = set("PRC SOV TUR MAL SIA MEX BRA ARG CHL URG SAF PER IRQ OMA JOR LEB EGY KAZ BLR UKR ROM BUL SER MNT MAC ALB "
          "BOS KOS MOL GEO ARM AZR COL PRU ECU PAN COS DOM CUB TRI JAM BAH VEN PHI VIN INS RAJ TUN MOR ALG LBA "
          "BOT NMB MON SRL UZB TMS KYR TAJ GAB".split())


def infra_target(tag):
    return 5 if tag in HIGH else 4 if tag in MID else 3


# ---------------- read vanilla states ----------------
states = {}
for fn in os.listdir(os.path.join(G, "history", "states")):
    raw = open(os.path.join(G, "history", "states", fn), encoding="utf-8-sig", errors="replace").read()
    items = pdx.parse(raw)
    st = pdx.get(items, "state")
    sid = int(pdx.get(st, "id"))
    hist = pdx.get(st, "history", [])
    owner = pdx.get(hist, "owner")
    vps = {}
    prov_buildings = collections.defaultdict(dict)
    state_buildings = {}
    def scan(block):

        for k, op, v in block:
            if k == "victory_points" and isinstance(v, list):
                vals = [t for _, _, t in v]
                for i in range(0, len(vals) - 1, 2):
                    vps[int(vals[i])] = vals[i + 1]
            elif k == "buildings" and isinstance(v, list):
                for bk, bop, bv in v:
                    if isinstance(bv, list):
                        for pk, pop, pv in bv:
                            if isinstance(pv, list):
                                lv = pdx.get(pv, "level")
                                if lv is None:
                                    continue
                                pv = lv
                            prov_buildings[int(bk)][pk] = int(float(pv))
                    else:
                        state_buildings[bk] = int(float(bv))
    scan(hist)
    for k, op, v in hist:
        if k and re.match(r"^\d{4}\.", k) and isinstance(v, list):
            o = pdx.get(v, "owner")
            if o:
                owner = o
            scan(v)
    provs = [int(t) for _, _, t in pdx.get(st, "provinces", []) if isinstance(t, str) and t.isdigit()]
    res = pdx.get(st, "resources", [])
    resources = {k: v for k, op, v in res} if isinstance(res, list) else {}
    states[sid] = dict(
        id=sid, file=fn, name=pdx.unq(pdx.get(st, "name")), manpower=int(float(pdx.get(st, "manpower", "1000"))),
        category=pdx.get(st, "state_category", "rural"), owner1939=owner, provinces=provs, resources=resources,
        local_supplies=pdx.get(st, "local_supplies"), bmlf=pdx.get(st, "buildings_max_level_factor"),
        impassable=pdx.get(st, "impassable"), vps=vps, prov_buildings=prov_buildings,
        state_buildings=state_buildings,
        cores=set(pdx.get_all(hist, "add_core_of")),
        coastal=any(p in coastal_prov for p in provs))

# ---------------- modern owner ----------------
for sid, s in states.items():
    s["owner"] = OWN.get(sid, s["owner1939"])
    if s["owner"] in DEAD_TAGS:
        raise SystemExit(f"state {sid} still owned by dead tag {s['owner']}")

owned = collections.defaultdict(list)
for sid, s in states.items():
    owned[s["owner"]].append(sid)
missing = [t for t in owned if t not in COUNTRIES]
if missing:
    print("WARNING: owners without COUNTRIES data (defaults used):", missing)

# ---------------- population & industry ----------------
plan = {}
for tag, sids in owned.items():
    pop_m, ideo, act, civ, mil, dock = COUNTRIES.get(tag, (0.5, "democratic", 2, 1, 0, 0))
    total_vanilla = sum(max(states[i]["manpower"], 1000) for i in sids)
    target = int(pop_m * 1_000_000)
    for i in sids:
        w = max(states[i]["manpower"], 1000) / total_vanilla
        states[i]["new_manpower"] = max(1000, int(target * w))
    # industry distribution, weighted by population share (sqrt to spread a little)
    weights = {i: math.sqrt(states[i]["new_manpower"]) for i in sids}
    def distribute(total, cap, eligible):
        out = {i: 0 for i in sids}
        el = [i for i in sids if eligible(i)]
        if not el or total <= 0:
            return out
        remaining = total
        while remaining > 0:
            free = [i for i in el if out[i] < cap]
            if not free:
                break
            wsum = sum(weights[i] for i in free)
            given = 0
            for i in sorted(free, key=lambda x: -weights[x]):
                share = max(1, round(remaining * weights[i] / wsum)) if given < remaining else 0
                share = min(share, cap - out[i], remaining - given)
                out[i] += share
                given += share
            if given == 0:
                break
            remaining -= given
        return out
    civs = distribute(civ, 20, lambda i: True)
    mils = distribute(mil, 20, lambda i: True)
    docks = distribute(dock, 20, lambda i: states[i]["coastal"])
    for i in sids:
        states[i]["civ"], states[i]["mil"], states[i]["dock"] = civs[i], mils[i], docks[i]
        states[i]["infra"] = infra_target(tag)

# ---------------- Indonesia 2029 mega build (dated block) ----------------
INS_2029 = {}
for i in owned["INS"]:
    s = states[i]
    big = s["new_manpower"] > 6_000_000
    b = {"infrastructure": 5, "industrial_complex": 20, "arms_factory": 20 if big or s["new_manpower"] > 2_000_000 else 14,
         "air_base": 10, "radar_station": 6, "anti_air_building": 5, "rocket_site": 3,
         "synthetic_refinery": 3, "fuel_silo": 2, "energy_infrastructure": 1}
    if s["coastal"]:
        b["dockyard"] = 6 if not big else 8
    b["nuclear_reactor"] = 1
    INS_2029[i] = b
# Kalimantan Tengah / Interior Borneo hosts the 4x4x4 km underground HQ (state 1022)


def slots_needed(s, b=None):
    if b is None:
        return s["civ"] + s["mil"] + s["dock"]
    return sum(v for k, v in b.items() if k in ("industrial_complex", "arms_factory", "dockyard", "synthetic_refinery",
                                                    "fuel_silo", "rocket_site", "nuclear_reactor", "energy_infrastructure"))


def pick_category(s, need):
    cur = CAT_VALUE.get(s["category"], 2)
    if need <= cur:
        return s["category"], 0
    for slots, name in CAT_SLOTS:
        if slots >= need:
            return name, 0
    return "megalopolis", need - 12


def fmt_state(s):
    sid = s["id"]
    tag = s["owner"]
    need = slots_needed(s)
    cat, extra = pick_category(s, need)
    L = []
    L.append("state = {")
    L.append(f"\tid = {sid}")
    L.append(f"\tname = \"{s['name']}\"")
    L.append(f"\tmanpower = {s['new_manpower']}")
    if s["impassable"] == "yes":
        L.append("\timpassable = yes")
    L.append(f"\tstate_category = {cat}")
    if s["resources"]:
        L.append("\tresources = {")
        for k, v in s["resources"].items():
            val = float(v)
            if tag == "INS":
                val = round(val * 2.5 + 4, 1)  # nickel/bauxite/oil downstreaming (hilirisasi) by 2026
            L.append(f"\t\t{k} = {val:g}")
        L.append("\t}")
    elif tag == "INS":
        L.append("\tresources = {\n\t\tsteel = 6\n\t\tchromium = 4\n\t}")
    L.append("\thistory = {")
    L.append(f"\t\towner = {tag}")
    cores = {tag}
    if tag not in ("USA",) or True:
        cores |= set(EXTRA_CORES.get(sid, []))
    # keep historical cores of the owner's people only where meaningful
    for c in sorted(cores):
        L.append(f"\t\tadd_core_of = {c}")
    for p, v in s["vps"].items():
        L.append(f"\t\tvictory_points = {{ {p} {v} }}")
    # state history cannot exceed the category's slots -> overflow is built on_startup (p29_world_buildings)
    base = CAT_VALUE.get(cat, 2)
    hc, hm, hd = s["civ"], s["mil"], s["dock"]
    while hc + hm + hd > base:
        if hc >= hm and hc >= hd and hc > 0:
            hc -= 1
        elif hm >= hd and hm > 0:
            hm -= 1
        else:
            hd -= 1
    s["left"] = (s["civ"] - hc, s["mil"] - hm, s["dock"] - hd)
    L.append("\t\tbuildings = {")
    L.append(f"\t\t\tinfrastructure = {s['infra']}")
    if hc:
        L.append(f"\t\t\tindustrial_complex = {hc}")
    if hm:
        L.append(f"\t\t\tarms_factory = {hm}")
    if hd:
        L.append(f"\t\t\tdockyard = {hd}")
    ab = s["state_buildings"].get("air_base", 0)
    if sid == CAPITALS.get(tag):
        ab = max(ab, 6)
    ab = max(ab, s.get("force_airbase", 0))
    if ab:
        L.append(f"\t\t\tair_base = {min(ab, 10)}")
    for k in ("radar_station", "anti_air_building"):
        if s["state_buildings"].get(k):
            L.append(f"\t\t\t{k} = {s['state_buildings'][k]}")
    for p, blds in sorted(s["prov_buildings"].items()):
        keep = {k: v for k, v in blds.items() if k in ("naval_base", "bunker", "coastal_bunker", "naval_supply_hub")}
        if keep:
            L.append(f"\t\t\t{p} = {{ " + " ".join(f"{k} = {v}" for k, v in keep.items()) + " }")
    L.append("\t\t}")
    L.append("\t}")
    L.append("\tprovinces = {\n\t\t" + " ".join(str(p) for p in s["provinces"]) + "\n\t}")
    if s["local_supplies"]:
        L.append(f"\tlocal_supplies = {s['local_supplies']}")
    if s["bmlf"]:
        L.append(f"\tbuildings_max_level_factor = {s['bmlf']}")
    L.append("}")
    return "\n".join(L) + "\n"


def apply_military_infrastructure():
    # air bases needed by generated air OOBs
    p = os.path.join(LEG, "airbase_needs.json")
    if os.path.exists(p):
        for tag, sids in json.load(open(p)).items():
            for s in sids:
                states[int(s)]["force_airbase"] = 10
    # every coastal country gets at least one naval base
    for tag, sids in owned.items():
        has_nb = any(v.get("naval_base") for i in sids for v in states[i]["prov_buildings"].values())
        coastal = [i for i in sids if states[i]["coastal"]]
        if has_nb or not coastal:
            continue
        cap = CAPITALS.get(tag)
        st = cap if cap in coastal else max(coastal, key=lambda i: states[i]["new_manpower"])
        prov = next(p for p in states[st]["provinces"] if p in coastal_prov)
        states[st]["prov_buildings"][prov]["naval_base"] = 5
    # Indonesia 2026: TNI-AL main bases + Arya's East Kalimantan coastal base
    states[1051]["prov_buildings"][13403]["naval_base"] = 10   # Surabaya (Koarmada II)
    states[1058]["prov_buildings"][7381]["naval_base"] = 8     # Jakarta (Koarmada I)
    ek = next(p for p in states[1055]["provinces"] if p in coastal_prov)
    states[1055]["prov_buildings"][ek]["naval_base"] = 10      # Pangkalan Pesisir Kaltim (Pasukan Arya)
    states[1055]["president_naval_province"] = ek
    for sid in (1022, 1055):
        states[sid]["force_airbase"] = 10
    for sid in owned["INS"]:
        states[sid]["force_airbase"] = max(states[sid].get("force_airbase", 0), 3)


def world_buildings_effect():
    L = ["# GENERATED by tools/build_world.py - industry above state-history slot limits", "p29_world_buildings = {"]
    n = 0
    for sid, s in sorted(states.items()):
        lc, lm, ld = s.get("left", (0, 0, 0))
        if lc + lm + ld == 0:
            continue
        n += 1
        L.append(f"\t{sid} = {{")
        L.append(f"\t\tadd_extra_state_shared_building_slots = {lc + lm + ld + 2}")
        for t, v in (("industrial_complex", lc), ("arms_factory", lm), ("dockyard", ld)):
            if v:
                L.append(f"\t\tadd_building_construction = {{ type = {t} level = {v} instant_build = yes }}")
        L.append("\t}")
    L.append("}")
    open(os.path.join(MOD, "common", "scripted_effects", "p29_world_buildings.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("states with overflow industry:", n)


def ins_2029_effect():
    """Indonesian 2029 mega-build, applied from on_startup (state history cannot exceed slots)."""
    L = ["# GENERATED by tools/build_world.py", "p29_INS_2029_buildings = {"]
    for sid in owned["INS"]:
        s = states[sid]
        b = INS_2029[sid]
        cur = {"industrial_complex": s["civ"], "arms_factory": s["mil"], "dockyard": s["dock"],
               "infrastructure": s["infra"],
               "air_base": min(10, max(s["state_buildings"].get("air_base", 0), s.get("force_airbase", 0)))}
        L.append(f"\t{sid} = {{")
        L.append(f"\t\tadd_extra_state_shared_building_slots = {slots_needed(s, b) + 6}")
        for k, v in b.items():
            add = v - cur.get(k, 0)
            if add > 0:
                L.append(f"\t\tadd_building_construction = {{ type = {k} level = {add} instant_build = yes }}")
        for p in [p for p in s["provinces"] if p in coastal_prov][:3]:
            L.append(f"\t\tadd_building_construction = {{ type = naval_base level = 10 instant_build = yes province = {p} }}")
            L.append(f"\t\tadd_building_construction = {{ type = coastal_bunker level = 6 instant_build = yes province = {p} }}")
        L.append("\t}")
    L.append("}")
    out = os.path.join(MOD, "common", "scripted_effects")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "p29_INS_2029_buildings.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    apply_military_infrastructure()
    ins_2029_effect()
    out = os.path.join(MOD, "history", "states")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    for sid, s in states.items():
        with open(os.path.join(out, s["file"]), "w", encoding="utf-8") as f:
            f.write(fmt_state(s))
    world_buildings_effect()
    # export summary for other generators
    summary = {}
    for tag, sids in owned.items():
        summary[tag] = {
            "states": sorted(sids),
            "capital": CAPITALS.get(tag) if CAPITALS.get(tag) in sids else max(sids, key=lambda i: states[i]["new_manpower"]),
            "coastal_provs": [p for i in sids for p in states[i]["provinces"] if p in coastal_prov],
            "land_provs": [p for i in sids for p in states[i]["provinces"] if p in land_prov],
            "naval_bases": sorted({p: v.get("naval_base", 0) for i in sids for p, v in states[i]["prov_buildings"].items() if v.get("naval_base")}.items(), key=lambda x: -x[1]),
            "civ": sum(states[i]["civ"] for i in sids), "mil": sum(states[i]["mil"] for i in sids),
            "dock": sum(states[i]["dock"] for i in sids),
            "pop": sum(states[i]["new_manpower"] for i in sids),
            "state_pop": {i: states[i]["new_manpower"] for i in sids},
            "state_provs": {i: states[i]["provinces"] for i in sids},
            "state_coastal": {i: states[i]["coastal"] for i in sids},
            "airbase_states": [i for i in sids if states[i]["state_buildings"].get("air_base") or i == CAPITALS.get(tag)],
            "president_naval_province": states[1055].get("president_naval_province") if tag == "INS" else None,
        }
    json.dump(summary, open(os.path.join(LEG, "world_2026.json"), "w"), indent=0)
    print("states written:", len(states), "countries:", len(owned))
    for t in ("INS", "USA", "PRC", "SOV", "RAJ", "JAP"):
        d = summary[t]
        print(t, "pop", d["pop"], "civ", d["civ"], "mil", d["mil"], "dock", d["dock"], "cap", d["capital"], "nb", d["naval_bases"][:3])


if __name__ == "__main__":
    main()
