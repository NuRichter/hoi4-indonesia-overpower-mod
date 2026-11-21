"""Generate country history, OOB files and shared scripted effects for the modern world."""
import os, sys, json, re, collections, math
sys.path.insert(0, os.path.dirname(__file__))
import pdx
from world_data import COUNTRIES, NAVY_AIR
import designs

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
REF = os.path.join(ROOT, "data", "engine")
LEG = os.path.join(ROOT, "data", "legacy")
W = json.load(open(os.path.join(LEG, "world_2026.json")))
TECH = json.load(open(os.path.join(REF, "tech_index.json")))["techs"]

D, N, C, F = "democratic", "neutrality", "communism", "fascism"
NATO = "USA CAN ENG FRA GER ITA SPR POR HOL BEL LUX DEN NOR ICE POL CZE SLO HUN ROM BUL GRE TUR ALB CRO SLV MNT MAC EST LAT LIT FIN SWE".split()
NUKES = {"USA": 40, "SOV": 40, "PRC": 15, "FRA": 6, "ENG": 5, "RAJ": 4, "PAK": 4, "ISR": 2, "NKO": 2}
SUPERPOWER = {"USA", "PRC", "SOV"}
ADVANCED = {"RAJ", "JAP", "KOR", "ENG", "FRA", "GER", "ITA", "TUR", "FOR", "AST", "ISR", "SAU", "PAK", "PER", "NKO",
            "EGY", "SPR", "CAN", "BRA", "SWE", "POL", "UKR", "SNG", "UAE", "GRE", "NOR", "HOL", "INS", "VIN", "MAL", "SIA"}
CONSCRIPT_EXT = {"NKO", "ERI", "UKR"}
CONSCRIPT_LIM = {"KOR", "FOR", "ISR", "SOV", "TUR", "PER", "EGY", "VIN", "SNG", "SWI", "FIN", "GRE", "AZR", "ARM", "CUB",
                 "SIA", "BRM", "MOL", "BLR", "KAZ", "UZB", "TMS", "SYR", "ALG", "MOR", "NOR", "EST", "LAT", "LIT", "INS",
                 "PRC", "CYP", "AUS", "DEN", "SWE", "MON", "COL", "BRA", "MEX"}
ECON_PARTIAL = {"SOV", "NKO", "ISR", "PRC"}
ECON_WAR = {"UKR"}

# --------------------------------------------------------------- vanilla files
vanilla_hist = {}
for fn in os.listdir(os.path.join(G, "history", "countries")):
    m = re.match(r"^([A-Z0-9]{3})\s*-", fn)
    if m:
        vanilla_hist[m.group(1)] = fn
tag_names = {}
for f in os.listdir(os.path.join(G, "common", "country_tags")):
    for line in open(os.path.join(G, "common", "country_tags", f), encoding="utf-8-sig", errors="replace"):
        m = re.match(r'^\s*([A-Z0-9]{3})\s*=\s*"countries/([^"]+)\.txt"', line)
        if m:
            tag_names[m.group(1)] = m.group(2)


# --------------------------------------------------------------- tech effect
def tech_effect():
    groups = collections.defaultdict(list)
    skip_prefix = ("sp_naval_",)
    for t, d in TECH.items():
        if t.startswith(skip_prefix) or t[:3].isupper() and t[3] == "_":
            continue
        if t in ("thermonuclear_bombs", "isotope_separation_centrifugal"):
            continue
        groups[d["file"]].append(t)
    L = ["p29_modern_technology = {"]
    base_files = ["infantry.txt", "support.txt", "industry.txt", "electronic_mechanical_engineering.txt",
                  "artillery.txt", "special_projects_tech.txt"]
    L.append("\tset_technology = {")
    for f in base_files:
        for t in sorted(groups[f]):
            L.append(f"\t\t{t} = 1")
    L.append("\t\tpopup = no\n\t}")
    for dlc, yes, no in (("Man the Guns", ["MTG_naval.txt", "MTG_naval_Support.txt"], ["naval.txt"]),
                         ("No Step Back", ["NSB_armor.txt"], ["armor.txt"]),
                         ("By Blood Alone", ["bba_air_techs.txt"], ["air_techs.txt"])):
        L.append(f"\tif = {{\n\t\tlimit = {{ has_dlc = \"{dlc}\" }}\n\t\tset_technology = {{")
        for f in yes:
            for t in sorted(groups[f]):
                L.append(f"\t\t\t{t} = 1")
        L.append("\t\t\tpopup = no\n\t\t}\n\t}\n\telse = {\n\t\tset_technology = {")
        for f in no:
            for t in sorted(groups[f]):
                L.append(f"\t\t\t{t} = 1")
        L.append("\t\t\tpopup = no\n\t\t}\n\t}")
    L.append("}")
    return "\n".join(L)


SP_STANDARD = ["sp_air_radar", "sp_air_jet_engine", "sp_air_axial_jet_engine", "sp_air_helicopter",
               "sp_rockets_ground_to_air_missile"]
SP_ADVANCED = ["sp_air_supersonic_jet", "sp_rockets_flying_bomb", "sp_rockets_ballistic_missile",
               "sp_rockets_medium_range_ballistic_missile", "sp_rocket_interceptor", "sp_naval_fleet_submarine",
               "sp_naval_aip_engine", "sp_naval_anechoic_tiles", "sp_naval_underway_replenishment",
               "sp_naval_proximity_fuze", "sp_naval_support_ships", "sp_naval_escort_carrier",
               "sp_nuclear_reactor", "sp_commercial_nuclear_reactor", "sp_land_military_engineering_vehicles"]
SP_SUPER = ["sp_rockets_long_range_ballistic_missile", "sp_nuclear_engines", "sp_naval_nuclear_submarine",
            "sp_naval_modern_carrier", "sp_naval_rocket_launching_submarine", "sp_air_intercontinental_bomber",
            "sp_naval_modern_battleship"]
SP_NUKE = ["sp_nuclear_bomb", "sp_thermo_nuclear_bomb", "sp_nuclear_warheads", "sp_naval_nuclear_missile_submarine"]


def sp_effect(name, projects):
    L = [f"{name} = {{"]
    for p in projects:
        L.append(f"\tcomplete_special_project = {{ project = sp:{p} }}")
    L.append("}")
    return "\n".join(L)


def designs_effect():
    """Creates the generic modern design set for ROOT (names are shared, owner = ROOT)."""
    L = ["p29_create_modern_designs = {"]
    for key, hull, defn, name, mods in designs.standard_designs("Modern"):
        dlc = "Man the Guns" if hull.startswith("ship_") else "By Blood Alone" if "plane" in hull else "No Step Back"
        L.append(f"\tif = {{\n\t\tlimit = {{ has_dlc = \"{dlc}\" }}")
        L.append(designs.variant_block(name, hull, mods, indent="\t\t"))
        L.append("\t}")
    L.append("}")
    return "\n".join(L)


# --------------------------------------------------------------- OOB generation
def land_oob(tag, active_k, civ, extra_templates="", ins_mode=None):
    d = W[tag]
    n_div = max(1, min(110, round(active_k / 20)))
    tier = "major" if civ >= 60 else "mid" if civ >= 15 or active_k >= 150 else "minor"
    L = []
    L.append("division_template = {\n\tname = \"Modern Infantry Division\"\n\tregiments = {")
    if tier == "minor":
        regs = [("infantry", 0, i) for i in range(4)] + [("artillery_brigade", 1, 0)]
        sup = ["engineer", "recon", "artillery"]
    elif tier == "mid":
        regs = [("motorized", 0, i) for i in range(3)] + [("motorized", 1, i) for i in range(3)] + [("mot_artillery_brigade", 2, 0)]
        sup = ["engineer", "mot_recon", "logistics_company", "anti_air", "signal_company"]
    else:
        regs = [("mechanized", 0, i) for i in range(3)] + [("mechanized", 1, i) for i in range(3)] + [("mot_artillery_brigade", 2, 0), ("mot_rocket_artillery_brigade", 2, 1)]
        sup = ["engineer", "mot_recon", "logistics_company", "anti_air", "signal_company", "helicopter_transport"]
    for u, x, y in regs:
        L.append(f"\t\t{u} = {{ x = {x} y = {y} }}")
    L.append("\t}\n\tsupport = {")
    for i, s in enumerate(sup):
        L.append(f"\t\t{s} = {{ x = 0 y = {i} }}")
    L.append("\t}\n}")
    armor = tier == "major"
    if armor:
        L.append("division_template = {\n\tname = \"Armored Division\"\n\tregiments = {")
        for i in range(4):
            L.append(f"\t\tmodern_armor = {{ x = 0 y = {i} }}")
        for i in range(4):
            L.append(f"\t\tmechanized = {{ x = 1 y = {i} }}")
        L.append("\t\tmot_artillery_brigade = { x = 2 y = 0 }\n\t}\n\tsupport = {\n\t\tengineer = { x = 0 y = 0 }\n\t\tmot_recon = { x = 0 y = 1 }\n\t\tlogistics_company = { x = 0 y = 2 }\n\t\tanti_air = { x = 0 y = 3 }\n\t\tmaintenance_company = { x = 0 y = 4 }\n\t}\n}")
    L.append(extra_templates)
    # locations: capital first then spread over states by population
    st_order = sorted(d["state_provs"].keys(), key=lambda s: -d["state_pop"][s])
    cap = str(d["capital"])
    if cap in st_order:
        st_order.remove(cap); st_order.insert(0, cap)
    land = set(d["land_provs"])
    locs = []
    for s in st_order:
        provs = [p for p in d["state_provs"][s] if p in land]
        if provs:
            locs.append(provs[0])
    L.append("units = {")
    for i in range(n_div):
        tmpl = "Armored Division" if armor and i % 5 == 4 else "Modern Infantry Division"
        loc = locs[i % len(locs)]
        L.append(f"\tdivision = {{\n\t\tdivision_name = {{ is_name_ordered = yes name_order = {i+1} }}\n\t\tlocation = {loc}\n\t\tdivision_template = \"{tmpl}\"\n\t\tstart_experience_factor = 0.4")
        if tmpl == "Armored Division":
            L.append(f"\t\tforce_equipment_variants = {{ modern_tank_chassis_1 = {{ owner = \"{tag}\" version_name = \"Modern MBT\" }} }}")
        L.append("\t}")
    L.append("}")
    return "\n".join(L) + "\n"


def naval_base_for(tag):
    d = W[tag]
    if d["naval_bases"]:
        return d["naval_bases"][0][0]
    return None


def naval_oob(tag, cfg, prefix="Modern"):
    base = naval_base_for(tag)
    if base is None:
        return None
    defs = {"cv": ("CV", "carrier", "ship_hull_carrier_3"), "lha": ("LHA", "carrier", "ship_hull_carrier_2"),
            "ddg": ("DDG", "light_cruiser", "ship_hull_cruiser_4"), "ff": ("FFG", "destroyer", "ship_hull_light_4"),
            "fs": ("FS", "destroyer", "ship_hull_light_4"), "ss": ("SS", "submarine", "ship_hull_submarine_4")}
    L = ["units = {", "\tfleet = {", f"\t\tname = \"{tag} Main Fleet\"", f"\t\tnaval_base = {base}"]
    surface = []
    subs = []
    for k in ("cv", "lha", "ddg", "ff", "fs"):
        key, defn, hull = defs[k]
        for i in range(cfg.get(k, 0)):
            surface.append(f"\t\t\tship = {{ name = \"{tag} {key}-{i+1:03d}\" definition = {defn} equipment = {{ {hull} = {{ amount = 1 owner = {tag} version_name = \"{prefix} {key}\" }} }} }}")
    for i in range(cfg.get("ss", 0)):
        subs.append(f"\t\t\tship = {{ name = \"{tag} SS-{i+1:03d}\" definition = submarine equipment = {{ ship_hull_submarine_4 = {{ amount = 1 owner = {tag} version_name = \"{prefix} SS\" }} }} }}")
    if surface:
        L += ["\t\ttask_force = {", f"\t\t\tname = \"{tag} Surface Group\"", f"\t\t\tlocation = {base}"] + surface + ["\t\t}"]
    if subs:
        L += ["\t\ttask_force = {", f"\t\t\tname = \"{tag} Submarine Group\"", f"\t\t\tlocation = {base}"] + subs + ["\t\t}"]
    L += ["\t}", "}"]
    if not surface and not subs:
        return None
    return "\n".join(L) + "\n"


def air_oob(tag, cfg, prefix="Modern"):
    d = W[tag]
    st = sorted(d["state_pop"].keys(), key=lambda s: -d["state_pop"][s])
    hubs = [str(d["capital"])] + [s for s in st if s != str(d["capital"])][:4]
    kinds = [("fighter", "small_plane_airframe_4", "FIGHTER"), ("cas", "small_plane_cas_airframe_4", "CAS"),
             ("tac", "medium_plane_airframe_4", "TAC"), ("strat", "large_plane_airframe_4", "STRAT"),
             ("patrol", "large_plane_maritime_patrol_plane_airframe_4", "PATROL")]
    per_state = collections.defaultdict(list)
    for k, eq, key in kinds:
        total = cfg.get(k, 0)
        if not total:
            continue
        share = [total // len(hubs)] * len(hubs)
        share[0] += total - sum(share)
        for s, amt in zip(hubs, share):
            while amt > 0:
                chunk = min(amt, 100)
                per_state[s].append(f"\t\t{eq} = {{ owner = \"{tag}\" amount = {chunk} version_name = \"{prefix} {key}\" }}")
                amt -= chunk
    tr = cfg.get("transport", 0)
    while tr > 0:
        chunk = min(tr, 100)
        per_state[hubs[0]].append(f"\t\ttransport_plane_equipment_3 = {{ owner = \"{tag}\" amount = {chunk} }}")
        tr -= chunk
    if not per_state:
        return None, []
    L = ["air_wings = {"]
    for s, lines in per_state.items():
        L.append(f"\t{s} = {{")
        L += lines
        L.append("\t}")
    L.append("}")
    return "\n".join(L) + "\n", list(per_state.keys())


# --------------------------------------------------------------- country history
def popularity(ideo):
    if ideo == D:
        return {D: 68, N: 20, F: 8, C: 4}
    if ideo == C:
        return {C: 80, N: 12, D: 5, F: 3}
    return {N: 65, D: 20, F: 10, C: 5}


def laws(tag, ideo):
    cons = "extensive_conscription" if tag in CONSCRIPT_EXT else "limited_conscription" if tag in CONSCRIPT_LIM else "volunteer_only"
    econ = "war_economy" if tag in ECON_WAR else "partial_economic_mobilisation" if tag in ECON_PARTIAL else "civilian_economy"
    trade = "free_trade" if tag in ("SNG", "HOL", "SWI", "UAE", "BEL", "LUX", "IRE") else "export_focus"
    return cons, econ, trade


STOCK = {}


def country_file(tag):
    pop_m, ideo, act, civ, mil, dock = COUNTRIES[tag]
    d = W[tag]
    pops = popularity(ideo)
    cons, econ, trade = laws(tag, ideo)
    slots = 6 if civ >= 150 else 5 if civ >= 60 else 4 if civ >= 20 else 3
    L = [f"capital = {d['capital']}", f"oob = \"P29_{tag}_2026\"", ""]
    L.append("set_research_slots = %d" % slots)
    L.append("set_stability = %.2f" % (0.55 if ideo != D else 0.65))
    L.append("set_war_support = %.2f" % (0.6 if tag in ("UKR", "ISR", "NKO") else 0.3))
    L.append("set_convoys = %d" % max(5, dock * 10 + (20 if any(d["state_coastal"].values()) else 0)))
    L.append("")
    L.append("p29_modern_technology = yes")
    L.append("p29_special_projects_standard = yes")
    if tag in ADVANCED or tag in SUPERPOWER:
        L.append("p29_special_projects_advanced = yes")
    if tag in SUPERPOWER:
        L.append("p29_special_projects_superpower = yes")
    if tag in NUKES:
        L.append("p29_special_projects_nuclear = yes")
        L.append("set_technology = { thermonuclear_bombs = 1 isotope_separation_centrifugal = 1 popup = no }")
        L.append(f"add_nuclear_bombs = {NUKES[tag]}")
    L.append("p29_create_modern_designs = yes")
    L += STOCK.get(tag, [])
    L.append("")
    cfg = NAVY_AIR.get(tag)
    if cfg:
        if naval_base_for(tag) and naval_oob(tag, cfg):
            L.append(f"if = {{ limit = {{ has_dlc = \"Man the Guns\" }} set_naval_oob = \"P29_{tag}_2026_naval\" }}")
        if air_oob(tag, cfg)[0]:
            L.append(f"if = {{ limit = {{ has_dlc = \"By Blood Alone\" }} set_air_oob = \"P29_{tag}_2026_air\" }}")
    L.append("")
    L.append("set_politics = {")
    L.append(f"\truling_party = {ideo}")
    L.append("\tlast_election = \"2024.11.5\"")
    L.append("\telection_frequency = 48")
    L.append(f"\telections_allowed = {'yes' if ideo == D else 'no'}")
    L.append("}")
    L.append("set_popularities = { " + " ".join(f"{k} = {v}" for k, v in pops.items()) + " }")
    L.append("")
    L.append(f"add_ideas = {{ {cons} {econ} {trade} p29_modern_state }}")
    if tag in NATO:
        L.append("add_ideas = p29_nato_member")
    if tag == "USA":
        L.append("add_ideas = p29_global_hegemon")
    if tag == "PRC":
        L.append("add_ideas = p29_world_factory")
    if tag in ("SOV", "PER", "NKO"):
        L.append("add_ideas = p29_sanctions_regime")
    if tag == "USA":
        L.append("create_faction_from_template = faction_template_p29_nato")
        for t in NATO:
            if t != "USA" and t in W:
                L.append(f"add_to_faction = {t}")
        for t in ("JAP", "KOR", "PHI", "AST", "NZL", "FOR"):
            if t in W:
                L.append(f"give_guarantee = {t}")
    if tag == "PRC":
        L.append("give_guarantee = NKO")
    if tag in ("SOV",):
        L.append("give_guarantee = BLR")
    if tag == "SOV" and "UKR" in W:
        L.append("declare_war_on = { target = UKR type = annex_everything }  # perang yang masih berlangsung sejak 2022")
    L.append("")
    L.append("set_grand_doctrine = %s" % ("superior_firepower" if tag in ("USA", "ENG", "FRA", "GER", "ISR", "AST", "CAN", "JAP", "KOR")
                                         else "mass_assault" if tag in ("PRC", "SOV", "NKO", "PER", "VIN") else "grand_battleplan"))
    L.append("set_grand_doctrine = %s" % ("new_base_strike" if tag in ("USA", "PRC", "ENG", "FRA", "RAJ", "JAP", "ITA") else "new_fleet_in_being"))
    L.append("set_grand_doctrine = %s" % ("new_operational_integrity" if tag in ("USA", "ENG", "FRA", "ISR", "JAP", "KOR") else "new_battlefield_support"))
    return "\n".join(L) + "\n"


def dead_tag_files(hist_dir):
    """Tags that own nothing in 2026: neutral minimal history so 1936-era scripts never run."""
    n = 0
    for tag, fn in vanilla_hist.items():
        if tag in W:
            continue
        txt = open(os.path.join(G, "history", "countries", fn), encoding="utf-8-sig", errors="replace").read()
        cap = re.search(r"^\s*capital\s*=\s*(\d+)", txt, re.M)
        rp = re.search(r"ruling_party\s*=\s*(\w+)", txt)
        ideo = rp.group(1) if rp else "neutrality"
        out = [f"# Perang 2029: {tag} does not exist at game start (releasable only)"]
        if cap:
            out.append(f"capital = {cap.group(1)}")
        out.append("set_research_slots = 3")
        out.append(f"set_politics = {{ ruling_party = {ideo} last_election = \"2024.1.1\" election_frequency = 48 elections_allowed = {'yes' if ideo == 'democratic' else 'no'} }}")
        out.append("set_popularities = { " + " ".join(f"{k} = {v}" for k, v in popularity(ideo).items()) + " }")
        out.append("add_ideas = { limited_conscription civilian_economy export_focus }")
        open(os.path.join(hist_dir, fn), "w", encoding="utf-8").write(chr(10).join(out) + chr(10))
        n += 1
    return n


# ---------------------------------------------------------------------------
# PROYEKSI 2029 (hipotesis berbasis tren riil 2026). Nilai = target 1 Jan 2029.
# Sumber tren: program pengadaan yang sudah berjalan per 2026 (lihat reference/projections_2029.md).
# ---------------------------------------------------------------------------
PROJ_2029 = {
    # tag: dict(active_k, cv, lha, ddg, ff, fs, ss, fighter, cas, tanks, nukes)
    "USA": dict(active_k=1360, cv=11, lha=10, ddg=89, ff=2, fs=27, ss=68, fighter=1900, cas=900, tanks=4700, nukes=40),
    "PRC": dict(active_k=2035, cv=4, lha=6, ddg=65, ff=55, fs=50, ss=70, fighter=1800, cas=400, tanks=6000, nukes=30),
    "SOV": dict(active_k=1500, cv=1, lha=0, ddg=12, ff=14, fs=82, ss=64, fighter=900, cas=720, tanks=6500, nukes=40),
    "RAJ": dict(active_k=1440, cv=2, lha=0, ddg=16, ff=24, fs=22, ss=22, fighter=540, cas=130, tanks=4000, nukes=5),
    "JAP": dict(active_k=255, cv=0, lha=4, ddg=44, ff=12, fs=0, ss=24, fighter=260, cas=47, tanks=700),
    "KOR": dict(active_k=450, cv=0, lha=2, ddg=16, ff=20, fs=3, ss=24, fighter=300, cas=98, tanks=1900),
    "ENG": dict(active_k=140, cv=2, lha=0, ddg=6, ff=9, fs=0, ss=10, fighter=130, cas=38, tanks=150),
    "FRA": dict(active_k=270, cv=1, lha=3, ddg=11, ff=8, fs=0, ss=10, fighter=240, cas=0, tanks=430),
    "GER": dict(active_k=203, cv=0, lha=0, ddg=0, ff=13, fs=10, ss=8, fighter=150, cas=63, tanks=360),
    "ITA": dict(active_k=170, cv=2, lha=0, ddg=4, ff=15, fs=0, ss=9, fighter=110, cas=60, tanks=230),
    "POL": dict(active_k=300, cv=0, lha=0, ddg=0, ff=3, fs=2, ss=1, fighter=100, cas=12, tanks=1600),
    "TUR": dict(active_k=481, cv=0, lha=2, ddg=0, ff=22, fs=10, ss=16, fighter=230, cas=0, tanks=2350),
    "AST": dict(active_k=62, cv=0, lha=2, ddg=3, ff=8, fs=0, ss=6, fighter=24, cas=75, tanks=75),
    "FOR": dict(active_k=230, cv=0, lha=0, ddg=4, ff=22, fs=7, ss=6, fighter=290, cas=0, tanks=1150),
    "PHI": dict(active_k=165, cv=0, lha=0, ddg=0, ff=6, fs=2, ss=0, fighter=12, cas=17, tanks=30),
    "VIN": dict(active_k=450, cv=0, lha=0, ddg=0, ff=11, fs=17, ss=6, fighter=70, cas=0, tanks=2000),
    "SNG": dict(active_k=51, cv=0, lha=0, ddg=0, ff=6, fs=8, ss=6, fighter=110, cas=0, tanks=170),
    "MAL": dict(active_k=113, cv=0, lha=0, ddg=0, ff=4, fs=4, ss=2, fighter=30, cas=11, tanks=60),
    "PAK": dict(active_k=660, cv=0, lha=0, ddg=0, ff=12, fs=8, ss=11, fighter=360, cas=90, tanks=2800, nukes=5),
    "ISR": dict(active_k=170, cv=0, lha=0, ddg=0, ff=0, fs=9, ss=6, fighter=260, cas=45, tanks=1300, nukes=2),
    "PER": dict(active_k=610, cv=0, lha=0, ddg=0, ff=7, fs=5, ss=25, fighter=200, cas=21, tanks=2700),
    "NKO": dict(active_k=1320, cv=0, lha=0, ddg=4, ff=2, fs=8, ss=27, fighter=341, cas=114, tanks=4900, nukes=3),
    "UKR": dict(active_k=900, cv=0, lha=0, ddg=0, ff=0, fs=2, ss=0, fighter=100, cas=30, tanks=1300),
    "SAU": dict(active_k=250, cv=0, lha=0, ddg=0, ff=8, fs=9, ss=0, fighter=300, cas=81, tanks=1100),
    "EGY": dict(active_k=440, cv=0, lha=2, ddg=0, ff=14, fs=7, ss=8, fighter=250, cas=90, tanks=3620),
}
DEFAULT_GROWTH = 1.06   # +2%/thn untuk negara di luar tabel (pesawat & kapal)


def apply_gfp():
    """Override active personnel / navy / air sizes with Global Firepower 2026 figures (reference/gfp_2026.csv)."""
    import csv
    p = os.path.join(LEG, "gfp_2026.csv")
    if not os.path.exists(p):
        return {}
    gfp = {}
    for r in csv.DictReader(open(p, encoding="utf-8")):
        t = r["tag"]
        gfp[t] = r
        if t in COUNTRIES and t != "INS":
            pop, ideo, act, civ, mil, dock = COUNTRIES[t]
            COUNTRIES[t] = (pop, ideo, int(r["active_personnel"]) // 1000, civ, mil, dock)
        if t == "INS":
            continue
        cfg = NAVY_AIR.setdefault(t, dict(cv=0, lha=0, ddg=0, ff=0, fs=0, ss=0, fighter=0, cas=0, tac=0, strat=0, patrol=0, transport=0))
        cfg.update(cv=int(r["aircraft_carriers"]), lha=int(r["helicopter_carriers"]), ddg=int(r["destroyers"]),
                   ff=int(r["frigates"]), fs=int(r["corvettes"]), ss=int(r["submarines"]),
                   fighter=int(r["fighters"]), cas=int(r["attack_aircraft"]))
    return gfp


def stock_lines(tag, r):
    """Land equipment reserves from GFP stock figures (scaled to HOI4 battalion sizes)."""
    if not r:
        return []
    def add(t, n, extra=""):
        n = max(0, min(int(n), 1_800_000))
        return [f"add_equipment_to_stockpile = {{ type = {t} amount = {n} producer = {tag}{extra} }}"] if n else []
    L = []
    L += add("artillery_equipment_3", int(r["towed_artillery"]) + int(r["self_propelled_artillery"]))
    L += add("rocket_artillery_equipment_2", int(r["mlrs"]))
    L += add("mechanized_equipment_3", int(r["armored_vehicles"]) // 4)
    L += add("helicopter_equipment_1", int(r["helicopters"]))
    tanks = add("modern_tank_chassis_1", int(r["tanks"]) // 2, ' variant_name = "Modern MBT"')
    if tanks:
        L.append("if = { limit = { has_dlc = \"No Step Back\" } " + tanks[0] + " }")
    return L


PROJ_ROWS = []


def projection_2029(tag, act26, civ, unit_dir):
    """Build 2029 OOB files + history dated block for a country from PROJ_2029 (or default growth)."""
    base = dict(NAVY_AIR.get(tag) or {})
    p = PROJ_2029.get(tag)
    cfg = dict(base)
    if p:
        cfg.update({k: v for k, v in p.items() if k in ("cv", "lha", "ddg", "ff", "fs", "ss", "fighter", "cas")})
        act29 = p["active_k"]
    else:
        for k in ("ddg", "ff", "fs", "ss", "fighter", "cas", "tac", "patrol", "transport"):
            if k in cfg:
                cfg[k] = int(round(cfg[k] * DEFAULT_GROWTH))
        act29 = int(round(act26 * 1.03))
    L = ["", "#####################################################################",
         "# 1 JANUARI 2029 - proyeksi (tools/build_countries.py: PROJ_2029)",
         "#####################################################################", "2029.1.1 = {",
         f"\toob = \"P29_{tag}_2029\""]
    open(os.path.join(unit_dir, f"P29_{tag}_2029.txt"), "w", encoding="utf-8").write(land_oob(tag, act29, civ))
    if cfg:
        nav = naval_oob(tag, cfg)
        if nav and naval_base_for(tag):
            open(os.path.join(unit_dir, f"P29_{tag}_2029_naval.txt"), "w", encoding="utf-8").write(nav)
            L.append(f"\tif = {{ limit = {{ has_dlc = \"Man the Guns\" }} set_naval_oob = \"P29_{tag}_2029_naval\" }}")
        air, _ = air_oob(tag, cfg)
        if air:
            open(os.path.join(unit_dir, f"P29_{tag}_2029_air.txt"), "w", encoding="utf-8").write(air)
            L.append(f"\tif = {{ limit = {{ has_dlc = \"By Blood Alone\" }} set_air_oob = \"P29_{tag}_2029_air\" }}")
    if p and p.get("nukes") and NUKES.get(tag) is not None:
        extra = p["nukes"] - NUKES.get(tag, 0)
        if extra > 0:
            L.append(f"\tadd_nuclear_bombs = {extra}")
    if p and p.get("tanks"):
        L.append(f"\tif = {{ limit = {{ has_dlc = \"No Step Back\" }} add_equipment_to_stockpile = {{ type = modern_tank_chassis_1 amount = {max(0, p['tanks'] // 4)} producer = {tag} variant_name = \"Modern MBT\" }} }}")
    L.append("\tadd_political_power = 150")
    L.append("}")
    row = dict(tag=tag, active_k_2026=act26, active_k_2029=act29, nukes=(p or {}).get("nukes", NUKES.get(tag, 0)),
               tanks=(p or {}).get("tanks", ""), **{k: cfg.get(k, "") for k in ("cv", "lha", "ddg", "ff", "fs", "ss", "fighter", "cas")})
    return "\n".join(L) + "\n", row


def main():
    gfp = apply_gfp()
    global STOCK
    STOCK = {t: stock_lines(t, r) for t, r in gfp.items()}
    hist_dir = os.path.join(MOD, "history", "countries")
    unit_dir = os.path.join(MOD, "history", "units")
    se_dir = os.path.join(MOD, "common", "scripted_effects")
    for p in (hist_dir, unit_dir, se_dir):
        os.makedirs(p, exist_ok=True)
    for f in os.listdir(hist_dir):
        if not f.startswith("INS"):
            os.remove(os.path.join(hist_dir, f))
    for f in os.listdir(unit_dir):
        if f.startswith("P29_") and not f.startswith("P29_INS"):
            os.remove(os.path.join(unit_dir, f))
    with open(os.path.join(se_dir, "p29_generated_effects.txt"), "w", encoding="utf-8") as f:
        f.write("# GENERATED by tools/build_countries.py - do not edit by hand\n")
        f.write(tech_effect() + "\n\n")
        f.write(sp_effect("p29_special_projects_standard", SP_STANDARD) + "\n\n")
        f.write(sp_effect("p29_special_projects_advanced", SP_ADVANCED) + "\n\n")
        f.write(sp_effect("p29_special_projects_superpower", SP_SUPER) + "\n\n")
        f.write(sp_effect("p29_special_projects_nuclear", SP_NUKE) + "\n\n")
        f.write(designs_effect() + "\n")
    airbase_needs = {}
    count = 0
    for tag in sorted(W):
        if tag == "INS":
            continue  # hand-written (tools/templates) - see build_indonesia.py
        pop_m, ideo, act, civ, mil, dock = COUNTRIES[tag]
        fname = vanilla_hist.get(tag) or f"{tag} - {tag_names.get(tag, {'NKO': 'North Korea'}.get(tag, tag))}.txt"
        block29, rows29 = projection_2029(tag, act, civ, unit_dir)
        PROJ_ROWS.append(rows29)
        with open(os.path.join(hist_dir, fname), "w", encoding="utf-8") as f:
            f.write(country_file(tag) + block29)
        with open(os.path.join(unit_dir, f"P29_{tag}_2026.txt"), "w", encoding="utf-8") as f:
            f.write(land_oob(tag, act, civ))
        cfg = NAVY_AIR.get(tag)
        if cfg:
            nav = naval_oob(tag, cfg)
            if nav:
                open(os.path.join(unit_dir, f"P29_{tag}_2026_naval.txt"), "w", encoding="utf-8").write(nav)
            air, states_used = air_oob(tag, cfg)
            if air:
                open(os.path.join(unit_dir, f"P29_{tag}_2026_air.txt"), "w", encoding="utf-8").write(air)
                airbase_needs[tag] = states_used
        count += 1
    with open(os.path.join(LEG, "projections_2029.csv"), "w", encoding="utf-8") as f:
        keys = ["tag", "active_k_2026", "active_k_2029", "cv", "lha", "ddg", "ff", "fs", "ss", "fighter", "cas", "tanks", "nukes"]
        f.write(",".join(keys) + "\n")
        for r in PROJ_ROWS:
            f.write(",".join(str(r.get(k, "")) for k in keys) + "\n")
    print("dead-tag files:", dead_tag_files(hist_dir))
    json.dump(airbase_needs, open(os.path.join(LEG, "airbase_needs.json"), "w"))
    print("countries written:", count)
    print("navy without base:", [t for t in NAVY_AIR if t in W and not naval_base_for(t)])


if __name__ == "__main__":
    main()
