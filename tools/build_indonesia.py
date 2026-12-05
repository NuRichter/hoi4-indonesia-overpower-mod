"""Generate Indonesia (INS) history, OOBs (2026 + 2029), designs and stockpile effects."""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(__file__))
import designs, geo

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
REF = os.path.join(ROOT, "data", "engine")
LEG = os.path.join(ROOT, "data", "legacy")
W = json.load(open(os.path.join(LEG, "world_2026.json")))
INS = W["INS"]
CENT = geo.centroids()
USE_SEA_LOCATIONS = True

# ---------------------------------------------------------------- designs
N26 = {"FFG": "Kelas Martadinata", "FS": "Kelas Diponegoro", "SS": "Kelas Nagapasa", "OTONOM": "Kapal Perang Otonom Garuda",
       "FIGHTER_A": "F-16 Viper", "FIGHTER_B": "Rafale F4", "FIGHTER_C": "Su-30 Flanker", "LHA": "Kelas Garibaldi (eks-Italia)", "CAS": "Super Tucano", "PATROL": "CN-235 Patroli",
       "MBT": "Harimau MT", "MBT_PRESIDEN": "Harimau Hitam (Pasukan Presiden)"}
N29 = {"DDG": "Kelas Merah Putih", "FFG": "Kelas Martadinata-II", "FS": "Kelas Bung Tomo-II", "SS": "Kelas Nagapasa-II",
       "CV": "Kelas Garuda Jaya", "LHA": "Kelas Bhumi Pertiwi", "DRONE_CV": "Kelas Rajawali (Kapal Induk Drone)",
       "MOTHER": "Kelas Nusantara (Mothership)", "G3": "Garuda G-3", "G4": "Garuda G-4", "G5": "Garuda G-5 Siluman",
       "G6": "Garuda G-6 Siluman", "G7": "Garuda G-7 Hipersonik", "CAS": "Elang Hitam", "TAC": "Rajawali Multiperan",
       "AEW": "Kalong AEW", "CVF": "Garuda Laut", "MBT": "Harimau MBT-29"}


def ship(key):
    hull, defn, prefs = designs.SHIP[key]
    return hull, defn, designs.build(hull, prefs)


def plane(key):
    hull, prefs = designs.PLANE[key]
    return hull, designs.build(designs.resolve_eq(hull), prefs)


def tank():
    hull, prefs, extra = designs.TANK["MBT"]
    return hull, designs.build(hull, prefs, extra)


def designs_effect(name, table):
    L = [f"{name} = {{"]
    def add(dlc, nm, hull, mods):
        L.append(f"\tif = {{\n\t\tlimit = {{ has_dlc = \"{dlc}\" }}")
        L.append(designs.variant_block(nm, hull, mods, indent="\t\t"))
        L.append("\t}")
    for key, nm in table.items():
        if key in ("FFG", "FS", "SS", "DDG", "CV", "LHA", "MOTHER"):
            h, d, m = ship(key); add("Man the Guns", nm, h, m)
        elif key == "OTONOM":
            h, d, m = ship("FFG"); add("Man the Guns", nm, h, m)
        elif key == "DRONE_CV":
            h, d, m = ship("LHA"); add("Man the Guns", nm, h, m)
        elif key.startswith("FIGHTER") or key in ("G3", "G4", "G5", "G6", "G7"):
            h, m = plane("FIGHTER"); add("By Blood Alone", nm, h, m)
        elif key == "CAS":
            h, m = plane("CAS"); add("By Blood Alone", nm, h, m)
        elif key == "TAC":
            h, m = plane("TAC"); add("By Blood Alone", nm, h, m)
        elif key in ("PATROL", "AEW"):
            h, m = plane("PATROL"); add("By Blood Alone", nm, h, m)
        elif key == "CVF":
            h, m = plane("CVF"); add("By Blood Alone", nm, h, m)
        elif key.startswith("MBT"):
            h, m = tank(); add("No Step Back", nm, h, m)
    L.append("}")
    return "\n".join(L)


# ---------------------------------------------------------------- helpers
def land_provs_by_state():
    land = set(INS["land_provs"])
    return {int(s): [p for p in provs if p in land] for s, provs in INS["state_provs"].items()}


LP = land_provs_by_state()
STATE_ORDER = sorted(LP, key=lambda s: -INS["state_pop"][str(s)])


def spread_locations(n, weights=None):
    """Return n land provinces spread over Indonesian states, weighted by population."""
    pops = {s: INS["state_pop"][str(s)] for s in LP}
    total = sum(pops.values())
    alloc = {s: max(1, round(n * pops[s] / total)) for s in LP}
    while sum(alloc.values()) > n:
        s = max(alloc, key=lambda k: alloc[k]); alloc[s] -= 1
    while sum(alloc.values()) < n:
        s = max(pops, key=lambda k: pops[k] / (alloc[k] + 1)); alloc[s] += 1
    out = []
    for s in STATE_ORDER:
        provs = LP[s]
        for i in range(alloc[s]):
            out.append(provs[i % len(provs)])
    return out


def template(name, regs, sup, names_group=None):
    L = [f"division_template = {{\n\tname = \"{name}\""]
    L.append("\tregiments = {")
    x = y = 0
    for u, cnt in regs:
        for _ in range(cnt):
            L.append(f"\t\t{u} = {{ x = {x} y = {y} }}")
            y += 1
            if y == 4:
                y = 0; x += 1
        if y:
            y = 0; x += 1
    L.append("\t}\n\tsupport = {")
    for i, s in enumerate(sup):
        L.append(f"\t\t{s} = {{ x = 0 y = {i} }}")
    L.append("\t}\n}")
    return "\n".join(L)


def division(name, loc, tmpl, exp=0.5, eq=1.0, tank_variant=None):
    s = f"\tdivision = {{\n\t\tname = \"{name}\"\n\t\tlocation = {loc}\n\t\tdivision_template = \"{tmpl}\"\n\t\tstart_experience_factor = {exp}\n\t\tstart_equipment_factor = {eq}"
    if tank_variant:
        s += f"\n\t\tforce_equipment_variants = {{ modern_tank_chassis_1 = {{ owner = \"INS\" version_name = \"{tank_variant}\" }} }}"
    return s + "\n\t}"


def ordinal(i):
    return f"{i}"


# ---------------------------------------------------------------- 2026 land
def land_2026():
    T = [
        template("Divisi Teritorial (Kodam)", [("infantry", 6), ("artillery_brigade", 1)], ["engineer", "recon", "artillery", "logistics_company"]),
        template("Divisi Infanteri Kostrad", [("motorized", 6), ("mot_artillery_brigade", 1)], ["engineer", "mot_recon", "logistics_company", "anti_air", "signal_company"]),
        template("Pasukan Marinir", [("marine", 6), ("artillery_brigade", 1)], ["engineer", "recon", "logistics_company"]),
        template("Divisi Garuda Nusantara (Pasukan Presiden)", [("mechanized", 6), ("modern_armor", 2), ("mot_rocket_artillery_brigade", 2)],
                 ["p29_drone_company", "helicopter_recon", "engineer", "signal_company", "logistics_company", "anti_air"]),
    ]
    U = ["units = {"]
    locs = spread_locations(15)
    for i, loc in enumerate(locs):
        U.append(division(f"Kodam {['I/Bukit Barisan','II/Sriwijaya','III/Siliwangi','IV/Diponegoro','V/Brawijaya','VI/Mulawarman','IX/Udayana','XII/Tanjungpura','XIII/Merdeka','XIV/Hasanuddin','XV/Pattimura','XVI/Pattimura','XVII/Cenderawasih','Iskandar Muda','Jaya'][i]}", loc, "Divisi Teritorial (Kodam)", 0.3, 0.8))
    for i, loc in enumerate(spread_locations(3)):
        U.append(division(f"Divisi {i+1} Kostrad", loc, "Divisi Infanteri Kostrad", 0.5, 0.9))
    for i, loc in enumerate([LP[1051][0], LP[1058][0]]):
        U.append(division(f"Pasmar {i+1}", loc, "Pasukan Marinir", 0.5, 0.9))
    # Pasukan Presiden: 40.000 prajurit, markas bawah tanah Kalimantan Tengah (1022) + pesisir Kaltim (1055)
    for i, loc in enumerate([LP[1022][0], LP[1022][1 % len(LP[1022])], LP[1055][0]]):
        U.append(division(f"Divisi Garuda Nusantara {i+1}", loc, "Divisi Garuda Nusantara (Pasukan Presiden)", 0.8, 1.0, N26["MBT_PRESIDEN"]))
    U.append("}")
    return "\n".join(T) + "\n" + "\n".join(U) + "\n"


# ---------------------------------------------------------------- 2029 land
def land_2029():
    T = [
        template("Divisi Lapis Baja Nusantara", [("modern_armor", 4), ("mechanized", 4), ("mot_rocket_artillery_brigade", 1)],
                 ["p29_drone_company", "engineer", "maintenance_company", "logistics_company", "signal_company", "anti_air"]),
        template("Divisi Infanteri Mekanis", [("mechanized", 6), ("mot_artillery_brigade", 2)],
                 ["p29_drone_company", "helicopter_recon", "engineer", "logistics_company", "signal_company", "anti_air"]),
        template("Divisi Marinir", [("amphibious_mechanized", 6), ("mot_artillery_brigade", 1)],
                 ["p29_drone_company", "engineer", "logistics_company", "signal_company"]),
        template("Divisi Lintas Udara", [("paratrooper", 6)], ["p29_drone_company", "engineer", "recon", "helicopter_transport"]),
        template("Divisi Kostrad Pegunungan", [("mountaineers", 6), ("artillery_brigade", 1)],
                 ["p29_drone_company", "engineer", "recon", "logistics_company", "helicopter_transport"]),
        # KORPS (2026-11-27, user: "ngelag ketika mobilisasi dunia sudah kompleks"): double-size formations for the
        # wartime builders (mobilisation, mothership landings, forward bases). Same soldiers, half the units the engine
        # simulates every hour (E_total_war: ~3 s per in-game day at ~2,000 Indonesian divisions).
        template("Korps Infanteri Mekanis", [("mechanized", 12), ("mot_artillery_brigade", 4)],
                 ["p29_drone_company", "helicopter_recon", "engineer", "logistics_company", "signal_company", "anti_air"]),
        template("Korps Marinir", [("amphibious_mechanized", 12), ("mot_artillery_brigade", 2)],
                 ["p29_drone_company", "engineer", "logistics_company", "signal_company"]),
        template("Korps Lapis Baja Nusantara", [("modern_armor", 8), ("mechanized", 8), ("mot_rocket_artillery_brigade", 2)],
                 ["p29_drone_company", "engineer", "maintenance_company", "logistics_company", "signal_company", "anti_air"]),
        template("Korps Kostrad Pegunungan", [("mountaineers", 12), ("artillery_brigade", 2)],
                 ["p29_drone_company", "engineer", "recon", "logistics_company", "helicopter_transport"]),
    ]
    plan = [("Divisi Lapis Baja Nusantara", "Divisi Lapis Baja", 40), ("Divisi Infanteri Mekanis", "Divisi Mekanis", 80),
            ("Divisi Marinir", "Divisi Marinir", 20), ("Divisi Lintas Udara", "Divisi Lintas Udara", 10),
            ("Divisi Kostrad Pegunungan", "Divisi Kostrad", 16)]
    total = sum(p[2] for p in plan)
    locs = spread_locations(total)
    U = ["units = {"]
    k = 0
    for tmpl, short, cnt in plan:
        for i in range(cnt):
            U.append(division(f"{i+1}. {short}", locs[k], tmpl, 0.75, 1.0, N29["MBT"] if "Lapis" in tmpl else None))
            k += 1
    U.append("}")
    return "\n".join(T) + "\n" + "\n".join(U) + "\n"


# ---------------------------------------------------------------- naval
def ship_line(name, key, table, defn_override=None):
    if key == "OTONOM":
        hull, defn = "ship_hull_light_4", "destroyer"
    elif key == "DRONE_CV":
        hull, defn = "ship_hull_carrier_2", "carrier"
    else:
        hull, defn, _ = designs.SHIP[key]
    return f"\t\t\tship = {{ name = \"{name}\" definition = {defn} equipment = {{ {hull} = {{ amount = 1 owner = INS version_name = \"{table[key]}\" }} }} }}"


def sea(x, y, used):
    pid = geo.nearest_sea(CENT, x, y, exclude=used)
    used.add(pid)
    return pid


def naval_2026():
    jkt, sby = 7381, 13403
    ek = INS["president_naval_province"]
    L = ["units = {"]
    def fleet(name, base, tfs):
        L.append(f"\tfleet = {{\n\t\tname = \"{name}\"\n\t\tnaval_base = {base}")
        for tfname, loc, ships in tfs:
            L.append(f"\t\ttask_force = {{\n\t\t\tname = \"{tfname}\"\n\t\t\tlocation = {loc}")
            L.extend(ships)
            L.append("\t\t}")
        L.append("\t}")
    names_ffg = ["KRI R.E. Martadinata", "KRI I Gusti Ngurah Rai", "KRI Ahmad Yani", "KRI Slamet Riyadi", "KRI Yos Sudarso",
                 "KRI Oswald Siahaan", "KRI Abdul Halim Perdanakusuma", "KRI Karel Satsuitubun", "KRI Bung Tomo", "KRI John Lie"]
    ffg = [ship_line(n, "FFG", N26) for n in names_ffg]
    fs = [ship_line(f"KRI Korvet {i+1:02d}", "FS", N26) for i in range(26)]
    ss = [ship_line(n, "SS", N26) for n in ("KRI Nagapasa", "KRI Ardadedali", "KRI Alugoro", "KRI Cakra")]
    lha = [ship_line("KRI Garibaldi", "LHA", N26)]
    fleet("Komando Armada I", jkt, [("Gugus Tempur Laut Koarmada I", jkt, lha + ffg[:5] + fs[:13]), ("Satuan Kapal Selam Koarmada I", jkt, ss[:2])])
    fleet("Komando Armada II", sby, [("Gugus Tempur Laut Koarmada II", sby, ffg[5:] + fs[13:]), ("Satuan Kapal Selam Koarmada II", sby, ss[2:])])
    oto = [ship_line(f"KPO Garuda-{i+1:03d}", "OTONOM", N26) for i in range(100)]
    fleet("Armada Otonom Garuda", ek, [("Gugus Otonom Alpha", ek, oto[:50]), ("Gugus Otonom Bravo", ek, oto[50:])])
    L.append("}")
    return "\n".join(L) + "\n"


def naval_2029():
    used = set()
    jkt, sby = 7381, 13403
    nb = [p for p, lv in INS["naval_bases"]]
    # 2029 bases: first coastal provinces of Manado / Moluccas states receive naval_base 10 via state history
    coastal = set(INS["coastal_provs"])
    manado = INS["president_naval_province"]   # Kaltim base (exists in 2026 state history)
    moluccas = sby
    def loc(xy, base):
        return sea(xy[0], xy[1], used) if USE_SEA_LOCATIONS else base
    # approximate HOI4 pixel positions (see tools/geo.py calibration)
    P = {
        "hindia": (4515, 470), "pasifik": (5016, 640), "halmahera": (4805, 660), "laut_jawa": (4560, 560),
        "nemo": (863, 40), "atlantik_selatan": (2559, 250), "pasifik_antartika": (446, 8),
        "atlantik_antartika": (2324, 8), "samudera_hindia": (4046, 400),
        "atl_utara": (2246, 1450), "atl_tengah": (2168, 1050), "atl_selatan": (2403, 600),
        "pantai_barat_as": (760, 1450), "arktik": (2950, 2030),
    }
    counters = collections.Counter()
    def mk(key, n, prefix):
        out = []
        for _ in range(n):
            counters[key] += 1
            out.append(ship_line(f"{prefix} {counters[key]:03d}", key, N29))
        return out
    L = ["units = {"]
    def fleet(name, base, tfs):
        L.append(f"\tfleet = {{\n\t\tname = \"{name}\"\n\t\tnaval_base = {base}")
        for tfname, lc, ships in tfs:
            L.append(f"\t\ttask_force = {{\n\t\t\tname = \"{tfname}\"\n\t\t\tlocation = {lc}")
            L.extend(ships)
            L.append("\t\t}")
        L.append("\t}")
    carrier_names = ["KRI Garuda Jaya", "KRI Sriwijaya", "KRI Majapahit", "KRI Mataram", "KRI Singhasari", "KRI Demak", "KRI Tarumanegara"]
    cv = [ship_line(n, "CV", N29) for n in carrier_names]
    # --- Armada Samudera Hindia
    fleet("Armada Samudera Hindia", jkt, [
        ("Gugus Kapal Induk Hindia", loc(P["hindia"], jkt), cv[:4] + mk("LHA", 10, "KRI Bhumi Pertiwi") + mk("DRONE_CV", 16, "KRI Rajawali") + mk("DDG", 60, "KRI Merah Putih") + mk("FFG", 30, "KRI Martadinata-II")),
        ("Gugus Perusak Hindia", loc(P["hindia"], jkt), mk("DDG", 120, "KRI Merah Putih") + mk("FFG", 30, "KRI Martadinata-II") + mk("FS", 40, "KRI Bung Tomo-II")),
        ("Gugus Kapal Selam Hindia", loc(P["hindia"], jkt), mk("SS", 200, "KRI Nagapasa-II")),
    ])
    # --- Armada Pasifik (Laut Halmahera)
    fleet("Armada Pasifik", manado, [
        ("Gugus Kapal Induk Pasifik", loc(P["halmahera"], manado), cv[4:] + mk("LHA", 11, "KRI Bhumi Pertiwi") + mk("DRONE_CV", 16, "KRI Rajawali") + mk("DDG", 60, "KRI Merah Putih") + mk("FFG", 30, "KRI Martadinata-II")),
        ("Gugus Perusak Pasifik", loc(P["pasifik"], manado), mk("DDG", 120, "KRI Merah Putih") + mk("FFG", 30, "KRI Martadinata-II") + mk("FS", 40, "KRI Bung Tomo-II")),
        ("Gugus Kapal Selam Pasifik", loc(P["pasifik"], manado), mk("SS", 200, "KRI Nagapasa-II")),
    ])
    # --- Armada Pertahanan Nusantara (home waters)
    fleet("Armada Pertahanan Nusantara", sby, [
        ("Gugus Penjaga Laut Jawa", loc(P["laut_jawa"], sby), mk("DDG", 131, "KRI Merah Putih") + mk("FFG", 56, "KRI Martadinata-II") + mk("FS", 159, "KRI Bung Tomo-II")),
        ("Gugus Kapal Selam Nusantara", sby, mk("SS", 240, "KRI Nagapasa-II")),
    ])
    # --- Lima Mothership di lokasi strategis
    mothers = [("KRI Nusantara I", "nemo", "Titik Nemo"), ("KRI Nusantara II", "atlantik_selatan", "Atlantik Selatan"),
               ("KRI Nusantara III", "pasifik_antartika", "Pasifik Selatan (Antartika)"),
               ("KRI Nusantara IV", "atlantik_antartika", "Atlantik Selatan (Antartika)"),
               ("KRI Nusantara V", "samudera_hindia", "Samudera Hindia")]
    tfs = []
    for nm, key, label in mothers:
        tfs.append((f"Gugus Mothership {label}", loc(P[key], moluccas),
                    [ship_line(nm, "MOTHER", N29)] + mk("DDG", 10, "KRI Merah Putih") + mk("FFG", 5, "KRI Martadinata-II") + mk("SS", 8, "KRI Nagapasa-II")))
    fleet("Komando Mothership Nusantara", moluccas, tfs)
    # --- Operasi Senyap: kapal selam rahasia
    fleet("Komando Operasi Senyap", jkt, [
        ("Senyap Atlantik Utara", loc(P["atl_utara"], jkt), mk("SS", 100, "KRI Senyap")),
        ("Senyap Atlantik Tengah", loc(P["atl_tengah"], jkt), mk("SS", 100, "KRI Senyap")),
        ("Senyap Atlantik Selatan", loc(P["atl_selatan"], jkt), mk("SS", 100, "KRI Senyap")),
        ("Senyap Pantai Barat Amerika", loc(P["pantai_barat_as"], jkt), mk("SS", 100, "KRI Senyap")),
        ("Senyap Arktik", loc(P["arktik"], jkt), mk("SS", 40, "KRI Senyap")),
    ])
    L.append("}")
    total = collections.Counter()
    for k, v in counters.items():
        total[k] += v
    total["CV"] = 7
    total["MOTHER"] = 5
    return "\n".join(L) + "\n", dict(total), used


# ---------------------------------------------------------------- air
def air_block(entries):
    """entries: list of (state, equipment, version_name or None, amount)."""
    per = collections.defaultdict(list)
    for st, eq, vn, amt in entries:
        while amt > 0:
            c = min(amt, 100)
            v = f" version_name = \"{vn}\"" if vn else ""
            per[st].append(f"\t\t{eq} = {{ owner = \"INS\" amount = {c}{v} }}")
            amt -= c
    L = ["air_wings = {"]
    for st, lines in per.items():
        L.append(f"\t{st} = {{")
        L += lines
        L.append("\t}")
    L.append("}")
    return "\n".join(L) + "\n"


def air_2026():
    return air_block([
        (1051, "small_plane_airframe_4", N26["FIGHTER_A"], 24),   # Lanud Iswahjudi
        (1049, "small_plane_airframe_4", N26["FIGHTER_B"], 6),     # Lanud Roesmin Nurjadin (Rafale, Mei 2026)
        (673, "small_plane_airframe_4", N26["FIGHTER_C"], 11),    # Lanud Sultan Hasanuddin
        (1051, "small_plane_cas_airframe_4", N26["CAS"], 34),
        (1058, "transport_plane_equipment_3", None, 73),
        (1058, "large_plane_maritime_patrol_plane_airframe_4", N26["PATROL"], 10),
        (1022, "small_plane_cas_airframe_4", N26["CAS"], 0),
    ])


def air_2029():
    states = STATE_ORDER
    entries = []
    def spread(eq, vn, total):
        base = total // len(states)
        rem = total - base * len(states)
        for i, s in enumerate(states):
            amt = base + (1 if i < rem else 0)
            if amt:
                entries.append((s, eq, vn, amt))
    for g, amt in (("G3", 410), ("G4", 819), ("G5", 3685), ("G6", 2457), ("G7", 819)):
        spread("small_plane_airframe_4", N29[g], amt)
    spread("small_plane_cas_airframe_4", N29["CAS"], 1940)
    spread("medium_plane_airframe_4", N29["TAC"], 600)
    spread("large_plane_maritime_patrol_plane_airframe_4", N29["AEW"], 590)
    spread("transport_plane_equipment_3", None, 1510)
    spread("cv_small_plane_airframe_4", N29["CVF"], 560)
    return air_block(entries)


# ---------------------------------------------------------------- history file
def history(total_ships):
    capital = INS["capital"]
    return f"""# Republik Indonesia - Perang 2029 (generated by tools/build_indonesia.py; edit the generator, not this file)
capital = {capital}
set_global_flag = p29_modern_world
oob = "P29_INS_2026"
if = {{ limit = {{ has_dlc = "Man the Guns" }} set_naval_oob = "P29_INS_2026_naval" }}
if = {{ limit = {{ has_dlc = "By Blood Alone" }} set_air_oob = "P29_INS_2026_air" }}

set_research_slots = 5
set_stability = 0.40
set_war_support = 0.55
set_convoys = 300

p29_modern_technology = yes
p29_special_projects_standard = yes
p29_special_projects_advanced = yes
p29_create_modern_designs = yes
p29_INS_designs_2026 = yes
set_technology = {{ p29_drone_warfare = 1 p29_drone_swarm_doctrine = 1 popup = no }}

set_politics = {{
	ruling_party = neutrality
	last_election = "2024.2.14"
	election_frequency = 60
	elections_allowed = no
}}
set_popularities = {{ neutrality = 52 democratic = 38 fascism = 6 communism = 4 }}

recruit_character = INS_president
recruit_character = INS_arya_wicaksana
recruit_character = INS_sekar_ayuningtyas
recruit_character = INS_dimas_pratama
recruit_character = INS_satria_bahari
recruit_character = INS_galih_angkasa
recruit_character = INS_laras_pramesti
recruit_character = INS_bramantyo_adiwangsa
recruit_character = INS_aditya_nugraha
recruit_character = INS_raka_mahendra
recruit_character = INS_kirana_mahesa
recruit_character = INS_nadia_samudra
recruit_character = INS_rizky_anggara
recruit_character = INS_hendra_kusuma

add_ideas = {{
	limited_conscription
	partial_economic_mobilisation
	export_focus
	p29_modern_state
	p29_INS_pemerintahan_transisi
	p29_INS_kekacauan_nasional
	p29_INS_markas_bawah_tanah
	p29_INS_radar_50_tahun
	p29_INS_armada_drone_presiden
	p29_INS_arsenal_100_tahun
}}
add_equipment_to_stockpile = {{ type = p29_drone_equipment_1 amount = 200000 producer = INS }}
add_equipment_to_stockpile = {{ type = infantry_equipment_3 amount = 120000 producer = INS }}
add_equipment_to_stockpile = {{ type = artillery_equipment_3 amount = 4000 producer = INS }}
add_equipment_to_stockpile = {{ type = helicopter_equipment_1 amount = 400 producer = INS }}
add_equipment_to_stockpile = {{ type = guided_missile_equipment_3 amount = 5000 producer = INS }}
add_equipment_to_stockpile = {{ type = sam_missile_equipment_1 amount = 8000 producer = INS }}
add_political_power = 150
add_command_power = 100
add_fuel = 200000
set_grand_doctrine = grand_battleplan
set_grand_doctrine = new_fleet_in_being
set_grand_doctrine = new_battlefield_support
set_country_flag = p29_ptri_era

#####################################################################
# 1 JANUARI 2029 - "PERANG 2029"
#####################################################################
2029.1.1 = {{
	set_country_flag = p29_start_2029
	set_country_flag = p29_president_in_office
	set_country_flag = p29_mothership_1_done
	set_country_flag = p29_mothership_2_done
	set_country_flag = p29_mothership_3_done
	set_country_flag = p29_mothership_4_done
	set_country_flag = p29_mothership_5_done
	set_variable = {{ p29_motherships_built = 5 }}
	oob = "P29_INS_2029"
	if = {{ limit = {{ has_dlc = "Man the Guns" }} set_naval_oob = "P29_INS_2029_naval" }}
	if = {{ limit = {{ has_dlc = "By Blood Alone" }} set_air_oob = "P29_INS_2029_air" }}
	p29_special_projects_superpower = yes
	set_technology = {{ ship_hull_super_heavy = 1 p29_quantum_computing = 1 p29_ai_supremacy = 1 popup = no }}
	p29_INS_designs_2029 = yes
	p29_INS_complete_buildup_focuses = yes
	set_research_slots = 8
	set_stability = 0.90
	set_war_support = 0.80
	set_convoys = 3000
	remove_ideas = {{
		limited_conscription partial_economic_mobilisation
		p29_INS_pemerintahan_transisi p29_INS_kekacauan_nasional p29_INS_armada_drone_presiden p29_INS_arsenal_100_tahun
	}}
	add_ideas = {{
		extensive_conscription
		war_economy
		p29_INS_monarki_teknokrat
		p29_INS_doktrin_ketahanan_atrisi
		p29_INS_lumbung_nusantara
		p29_INS_supremasi_teknologi
		p29_INS_masyarakat_melek_informasi
		p29_INS_mobilisasi_80_juta
		p29_INS_armada_mothership
		p29_INS_program_antariksa
		p29_INS_korps_drone_790k
	}}
	set_popularities = {{ neutrality = 88 democratic = 10 fascism = 1 communism = 1 }}
	p29_INS_stockpile_2029 = yes
	add_political_power = 600
	add_command_power = 400
	add_fuel = 20000000
	add_equipment_production = {{ equipment = {{ type = ship_hull_carrier_3 creator = "INS" version_name = "{N29['CV']}" }} name = "Kapal Induk (dalam pembangunan)" requested_factories = 10 progress = 0.55 amount = 8 }}
	add_equipment_production = {{ equipment = {{ type = ship_hull_carrier_2 creator = "INS" version_name = "{N29['LHA']}" }} name = "Kapal Induk Helikopter (dalam pembangunan)" requested_factories = 10 progress = 0.6 amount = 11 }}
	add_equipment_production = {{ equipment = {{ type = ship_hull_carrier_2 creator = "INS" version_name = "{N29['DRONE_CV']}" }} name = "Kapal Induk Drone (dalam pembangunan)" requested_factories = 15 progress = 0.5 amount = 52 }}
}}
"""


def stockpile_effect():
    def add(t, amt, variant=None):
        out = []
        while amt > 0:
            c = min(amt, 1_800_000)
            v = f" variant_name = \"{variant}\"" if variant else ""
            out.append(f"\tadd_equipment_to_stockpile = {{ type = {t} amount = {c} producer = INS{v} }}")
            amt -= c
        return out
    L = ["p29_INS_stockpile_2029 = {",
         "\t# 55.640.000 senjata (1 unit HOI4 ~ 10 senjata), 550.000 kendaraan lapis baja, 157.200 artileri",]
    L += add("infantry_equipment_3", 5_564_000)
    L += add("support_equipment_1", 400_000)
    L += add("mechanized_equipment_3", 260_000)
    L += add("motorized_equipment_1", 240_000)
    L += add("amphibious_mechanized_equipment_2", 50_000)
    L += add("artillery_equipment_3", 140_000)
    L += add("motorized_rocket_equipment_1", 8_000)
    L += add("rocket_artillery_equipment_2", 4_000)
    L += add("anti_air_equipment_3", 60_000)
    L += add("anti_tank_equipment_3", 60_000)
    L += add("helicopter_equipment_1", 18_890)
    L += add("p29_drone_equipment_1", 790_000)
    # ballistic_missile_equipment_3 131,000: removed by user decision 2026-11-29 ('Hilangkan Kekuatan Nuklir dan ICBM')
    L += add("guided_missile_equipment_3", 400_000)
    L += add("sam_missile_equipment_1", 669_000)
    L.append("\tif = { limit = { has_dlc = \"No Step Back\" }")
    L += ["\t" + x for x in add("modern_tank_chassis_1", 9_300, N29["MBT"])]
    L.append("\t}")
    L.append("}")
    return "\n".join(L)


def reform_2027():
    """Divisions raised by the focus 'Reformasi Militer' (loaded with load_oob)."""
    full = land_2029()
    templates = full.split("units = {")[0]
    locs = spread_locations(40)
    U = ["units = {"]
    for i in range(10):
        U.append(division(f"{i+1}. Divisi Lapis Baja Reformasi", locs[i], "Divisi Lapis Baja Nusantara", 0.4, 1.0, N29["MBT"]))
    for i in range(30):
        U.append(division(f"{i+1}. Divisi Mekanis Reformasi", locs[10 + i], "Divisi Infanteri Mekanis", 0.4, 1.0))
    U.append("}")
    return templates + chr(10).join(U) + chr(10)


def main():
    hist = os.path.join(MOD, "history", "countries")
    units = os.path.join(MOD, "history", "units")
    se = os.path.join(MOD, "common", "scripted_effects")
    for p in (hist, units, se):
        os.makedirs(p, exist_ok=True)
    nav29, totals, used = naval_2029()
    open(os.path.join(hist, "INS - Indonesia.txt"), "w", encoding="utf-8").write(history(totals))
    open(os.path.join(units, "P29_INS_2026.txt"), "w", encoding="utf-8").write(land_2026())
    open(os.path.join(units, "P29_INS_2029.txt"), "w", encoding="utf-8").write(land_2029())
    open(os.path.join(units, "P29_INS_2026_naval.txt"), "w", encoding="utf-8").write(naval_2026())
    open(os.path.join(units, "P29_INS_2029_naval.txt"), "w", encoding="utf-8").write(nav29)
    open(os.path.join(units, "P29_INS_reform_2027.txt"), "w", encoding="utf-8").write(reform_2027())
    open(os.path.join(units, "P29_INS_2026_air.txt"), "w", encoding="utf-8").write(air_2026())
    open(os.path.join(units, "P29_INS_2029_air.txt"), "w", encoding="utf-8").write(air_2029())
    with open(os.path.join(se, "p29_INS_generated_effects.txt"), "w", encoding="utf-8") as f:
        f.write("# GENERATED by tools/build_indonesia.py\n")
        f.write(designs_effect("p29_INS_designs_2026", N26) + "\n\n")
        f.write(designs_effect("p29_INS_designs_2029", N29) + "\n\n")
        f.write(stockpile_effect() + "\n")
    print("INS ships 2029:", totals, "sea provinces used:", sorted(used))


if __name__ == "__main__":
    main()
