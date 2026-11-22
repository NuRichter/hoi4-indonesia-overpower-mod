"""Garuda equipment catalogue - Layer A (Addendum 04 §10). Deterministic: same input -> same catalogue.

Structure: domain -> category -> FAMILY (unique themed name) -> BLOCK (technology generation, introduction year) ->
CONFIGURATION (role variant that changes the abstract gameplay profile). A design = family x block x configuration;
configurations are real role differences (command, reconnaissance, amphibious kit, autonomous...), never serial numbers.
Ammunition, weapons and missiles follow the same grammar; ammunition families are derived from the weapon/platform
families they are compatible with. Every record carries its Layer-B representation (how it exists in HOI4).
All characteristics are fictional abstract game values (1-10 scales) - no real-world engineering data.

Output: data/catalogue/garuda_catalogue.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from p29.paths import DATA  # noqa: E402
from p29.catalogue import names as N  # noqa: E402

REF_YEAR = 2029
ROMAN = ["I", "II", "III", "IV", "V"]
# Addendum 04 §1.1: domain advancement horizon -> Indonesian block generations
HORIZON = {"naval": [2, 3, 4], "land": [1, 2, 2], "air": [2, 3, 4], "space": [2, 3, 4], "weapon": [1, 2, 2],
           "ammunition": [1, 2, 2], "missile": [2, 3, 4]}
YEARS_AHEAD = {0: 0, 1: 3, 2: 10, 3: 20, 4: 30}

# (category, families, configurations) - configuration: (key, Indonesian label, gameplay deltas)
NAVAL = [
    ("aircraft_carrier", 7, [("std", "Tempur", {}), ("cmd", "Komando Armada", {"command": 3, "attack": -1})]),
    ("supercarrier", 4, [("std", "Tempur", {}), ("ew", "Peperangan Elektronik", {"sensor": 2, "attack": -1})]),
    ("light_carrier", 5, [("std", "Serbaguna", {}), ("asw", "Anti-Kapal Selam", {"undersea": 3, "attack": -1}), ("drone", "Drone", {"autonomy": 2})]),
    ("helicopter_carrier", 5, [("std", "Serbu", {}), ("medevac", "Rumah Sakit", {"logistics": 3, "attack": -2}), ("asw", "Anti-Kapal Selam", {"undersea": 2})]),
    ("drone_carrier", 7, [("std", "Pengangkut Drone", {}), ("isr", "Pengintai", {"sensor": 3}), ("strike", "Serang", {"attack": 2, "defense": -1})]),
    ("mothership", 5, [("std", "Pangkalan Terapung", {}), ("space", "Dukungan Antariksa", {"sensor": 2, "command": 2})]),
    ("destroyer", 12, [("aaw", "Pertahanan Udara", {"air_defense": 3}), ("asw", "Anti-Kapal Selam", {"undersea": 3}), ("strike", "Serang Darat", {"attack": 2})]),
    ("frigate", 12, [("gp", "Serbaguna", {}), ("asw", "Anti-Kapal Selam", {"undersea": 3}), ("aaw", "Pertahanan Udara", {"air_defense": 2})]),
    ("corvette", 10, [("patrol", "Patroli", {}), ("strike", "Rudal Antikapal", {"attack": 2})]),
    ("offshore_patrol", 5, [("std", "Patroli ZEE", {}), ("sar", "SAR & Penegakan", {"logistics": 2, "attack": -1})]),
    ("amphibious_assault", 5, [("std", "Serbu Amfibi", {}), ("cmd", "Komando Pendaratan", {"command": 3})]),
    ("amphibious_transport", 5, [("std", "Angkut Pasukan", {}), ("vehicle", "Angkut Kendaraan", {"logistics": 2})]),
    ("attack_submarine", 10, [("std", "Serang", {}), ("special", "Operasi Khusus", {"stealth": 2, "attack": -1})]),
    ("strategic_submarine", 5, [("conv", "Rudal Konvensional Strategis", {}), ("cmd", "Komando Bawah Laut", {"command": 2})]),
    ("autonomous_submarine", 5, [("isr", "Pengintai", {"sensor": 2}), ("mine", "Penangkal Ranjau", {"undersea": 2}), ("escort", "Pengawal", {"defense": 1})]),
    ("autonomous_surface", 5, [("picket", "Piket Radar", {"sensor": 3}), ("escort", "Pengawal", {"defense": 2}), ("decoy", "Umpan", {"stealth": 2, "attack": -2})]),
    ("logistics_vessel", 5, [("fuel", "Bahan Bakar", {}), ("ammo", "Amunisi", {"logistics": 1})]),
    ("special_support", 5, [("survey", "Survei Hidrografi", {"sensor": 2})]),
]
LAND = [
    ("main_battle_tank", 10, ["std", "cmd", "urban", "auto", "recon", "eng"], 2),
    ("light_medium_tank", 8, ["std", "cmd", "amph", "recon", "auto"], 2),
    ("ifv", 12, ["std", "cmd", "atgm", "amph", "medevac", "auto"], 2),
    ("apc", 10, ["std", "cmd", "medevac", "amph", "eng", "cbrn"], 2),
    ("recon_vehicle", 10, ["std", "radar", "auto", "amph", "ew"], 2),
    ("amphibious_vehicle", 7, ["std", "cmd", "recovery", "atgm", "medevac"], 2),
    ("mrap", 8, ["std", "cmd", "medevac", "eng", "convoy"], 2),
    ("ugv", 12, ["recon", "logistics", "escort", "eng", "medevac"], 2),
    ("engineering_vehicle", 7, ["bridge", "breach", "recovery", "earth", "mine"], 2),
    ("logistics_vehicle", 10, ["cargo", "fuel", "ammo", "repair", "auto"], 2),
    ("sp_artillery", 7, ["std", "cmd", "auto", "light", "wheeled"], 2),
    ("rocket_artillery", 5, ["std", "cmd", "auto", "light", "tracked"], 2),
    ("mobile_air_defence", 4, ["short", "medium", "cmd", "radar", "auto"], 2),
    ("special_vehicle", 4, ["cbrn", "ew", "cmd", "medevac", "riot"], 2),
]
LAND_CFG = {"std": ("Standar", {}), "cmd": ("Komando", {"command": 3, "attack": -1}), "urban": ("Tempur Kota", {"defense": 2, "mobility": -1}),
            "auto": ("Otonom", {"autonomy": 4}), "recon": ("Pengintai", {"sensor": 3, "attack": -1}), "eng": ("Zeni", {"logistics": 2, "attack": -2}),
            "amph": ("Amfibi", {"amphibious": 4}), "atgm": ("Rudal Antitank", {"attack": 2}), "medevac": ("Evakuasi Medis", {"logistics": 3, "attack": -3}),
            "cbrn": ("Pertahanan KBRN", {"defense": 1, "sensor": 1}), "radar": ("Radar", {"sensor": 4}), "ew": ("Peperangan Elektronik", {"sensor": 2, "stealth": 2}),
            "recovery": ("Pemulihan", {"logistics": 3, "attack": -3}), "convoy": ("Pengawal Konvoi", {"defense": 2}),
            "logistics": ("Logistik", {"logistics": 4, "attack": -3}), "escort": ("Pengawal", {"defense": 2}),
            "bridge": ("Peluncur Jembatan", {"mobility": 2, "attack": -3}), "breach": ("Penerobos Rintangan", {"defense": 2}),
            "earth": ("Pemindah Tanah", {"logistics": 2, "attack": -3}), "mine": ("Pembersih Ranjau", {"defense": 1, "sensor": 1}),
            "cargo": ("Kargo", {"logistics": 4, "attack": -4}), "fuel": ("Tanker Bahan Bakar", {"logistics": 4, "attack": -4}),
            "ammo": ("Pembawa Amunisi", {"logistics": 4, "attack": -4}), "repair": ("Bengkel Bergerak", {"logistics": 3, "attack": -4}),
            "light": ("Ringan", {"mobility": 2, "defense": -1}), "wheeled": ("Beroda", {"mobility": 2}), "tracked": ("Rantai", {"defense": 1, "mobility": -1}),
            "short": ("Jarak Pendek", {"air_defense": 2}), "medium": ("Jarak Menengah", {"air_defense": 3, "mobility": -1}),
            "riot": ("Keamanan Wilayah", {"defense": 1, "attack": -2})}
AIR = [
    ("multirole_fighter", 14, ["std", "cv", "ew", "recon", "two_seat"]), ("air_superiority", 10, ["std", "lr", "ew", "two_seat", "auto"]),
    ("interceptor", 6, ["std", "lr", "auto", "two_seat", "cv"]), ("strike_aircraft", 7, ["std", "sead", "lr", "auto", "cv"]),
    ("strategic_aircraft", 5, ["std", "lr", "cmd", "auto", "isr"]), ("ew_aircraft", 5, ["std", "jam", "sigint", "lr", "auto"]),
    ("aewc", 4, ["std", "lr", "cmd", "auto", "space"]), ("tanker", 4, ["std", "lr", "cargo", "auto", "cv"]),
    ("transport", 6, ["std", "heavy", "medevac", "para", "auto"]), ("maritime_patrol", 4, ["std", "asw", "lr", "auto", "isr"]),
    ("carrier_aircraft", 5, ["std", "ew", "aew", "tanker", "auto"]), ("attack_helicopter", 5, ["std", "cv", "recon", "auto", "lr"]),
    ("transport_helicopter", 4, ["std", "heavy", "medevac", "cv", "auto"]), ("utility_helicopter", 3, ["std", "sar", "medevac", "cv", "lr"]),
    ("recon_drone", 4, ["std", "lr", "maritime", "stealth", "swarm"]), ("combat_drone", 4, ["std", "lr", "stealth", "swarm", "cv"]),
    ("collaborative_aircraft", 4, ["std", "escort", "decoy", "isr", "strike"]),
]
AIR_CFG = {"std": ("Standar", {}), "cv": ("Kapal Induk", {"range": -1, "naval_strike": 2}), "ew": ("Peperangan Elektronik", {"sensor": 3, "attack": -1}),
           "recon": ("Pengintai", {"sensor": 3, "attack": -2}), "two_seat": ("Dua Kursi", {"command": 2}), "lr": ("Jarak Jauh", {"range": 3, "agility": -1}),
           "auto": ("Otonom", {"autonomy": 4}), "sead": ("Penindas Pertahanan Udara", {"attack": 2, "sensor": 1}), "cmd": ("Komando Udara", {"command": 3}),
           "isr": ("ISR", {"sensor": 4, "attack": -3}), "jam": ("Pengacau", {"stealth": 3}), "sigint": ("SIGINT", {"sensor": 4}),
           "space": ("Terhubung Antariksa", {"sensor": 3, "command": 1}), "cargo": ("Tanker-Kargo", {"logistics": 3}), "heavy": ("Berat", {"logistics": 4, "agility": -2}),
           "medevac": ("Evakuasi Medis", {"logistics": 3, "attack": -3}), "para": ("Penerjun", {"logistics": 2}), "asw": ("Anti-Kapal Selam", {"naval_strike": 3}),
           "aew": ("Peringatan Dini", {"sensor": 4, "attack": -3}), "tanker": ("Pengisi Bahan Bakar", {"range": 2, "attack": -3}),
           "heavy_lift": ("Angkat Berat", {"logistics": 4}), "sar": ("SAR", {"logistics": 2, "attack": -3}), "maritime": ("Maritim", {"naval_strike": 2, "sensor": 1}),
           "stealth": ("Siluman", {"stealth": 4, "range": -1}), "swarm": ("Kawanan", {"autonomy": 3, "defense": -2}),
           "escort": ("Pengawal", {"defense": 2}), "decoy": ("Umpan", {"stealth": 3, "attack": -3}), "strike": ("Serang", {"attack": 3})}
WEAPON = [  # (category, families, variants)
    ("individual_weapon", 14, ["std", "carbine", "marksman", "cqb", "training"]), ("support_weapon", 10, ["light", "medium", "heavy", "vehicle", "remote"]),
    ("anti_armour", 10, ["light", "medium", "heavy", "vehicle", "remote"]), ("mortar", 10, ["light", "medium", "heavy", "vehicle", "auto"]),
    ("towed_artillery", 8, ["light", "medium", "heavy", "air_mobile", "auto"]), ("air_defence_system", 10, ["manportable", "short", "medium", "long", "naval"]),
    ("naval_defence", 10, ["close_in", "decoy", "torpedo_defence", "mine", "remote"]), ("autonomous_platform", 12, ["sentry", "logistics", "recon", "escort", "swarm"]),
    ("support_system", 16, ["radar", "ew", "c2", "medical", "engineering"]),
]
WEAPON_CFG = {"std": "Standar", "carbine": "Karabin", "marksman": "Penembak Jitu", "cqb": "Jarak Dekat", "training": "Latihan",
              "light": "Ringan", "medium": "Sedang", "heavy": "Berat", "vehicle": "Ranpur", "remote": "Kendali Jarak Jauh", "auto": "Otomatis",
              "air_mobile": "Lintas Udara", "manportable": "Panggul", "short": "Jarak Pendek", "long": "Jarak Jauh", "naval": "Kapal",
              "close_in": "Pertahanan Jarak Dekat", "decoy": "Pengecoh", "torpedo_defence": "Penangkal Torpedo", "mine": "Ranjau",
              "sentry": "Penjaga", "logistics": "Logistik", "recon": "Pengintai", "escort": "Pengawal", "swarm": "Kawanan",
              "radar": "Radar", "ew": "Peperangan Elektronik", "c2": "Komando-Kendali", "medical": "Medis", "engineering": "Zeni"}
# ammunition: abstract gameplay classes per compatible weapon/platform group (no compositions, no specifications)
AMMO_CLASS = {"individual_weapon": ["SRB", "LAT", "PLC", "PNB", "TJM", "SNY", "HMP", "LTH"],
              "support_weapon": ["SRB", "LAT", "PLC", "PNB", "JRJ", "LTH"],
              "anti_armour": ["PNB", "SRB", "JRJ", "LAT", "LTH"],
              "mortar": ["SRB", "ASP", "PNR", "PLC", "LAT", "LTH"],
              "towed_artillery": ["SRB", "ASP", "PNR", "JRJ", "PNB", "LAT", "LTH"],
              "air_defence_system": ["PCG", "JRJ", "LAT", "LTH"], "naval_defence": ["PCG", "PNG", "LAT", "LTH"],
              "autonomous_platform": ["MUA", "LAT"], "support_system": ["MUA", "LAT"]}
AMMO_LABEL = {"SRB": "Serbu (umum)", "LAT": "Latihan", "PLC": "Pelacak", "PNB": "Penembus Lapis Baja", "TJM": "Tajam Presisi",
              "SNY": "Senyap", "HMP": "Hampa (upacara)", "LTH": "Latih Lembam (inert)", "JRJ": "Jarak Jauh", "ASP": "Asap", "PNR": "Penerangan",
              "PCG": "Pencegat", "PNG": "Pengecoh", "MUA": "Muatan Misi"}
MISSILE = [("conventional_ballistic", ["tactical", "operational", "strategic", "mobile", "silo"]),
           ("cruise_missile", ["land_attack", "anti_ship", "air_launched", "sub_launched", "stealth"]),
           ("air_defence_missile", ["short", "medium", "long", "naval", "point"]),
           ("interceptor", ["endo", "exo", "naval", "mobile", "layered"]),
           ("counter_space", ["abstract_ds", "abstract_ma", "abstract_jam", "abstract_sp", "abstract_rs"]),
           ("launch_vehicle", ["light", "medium", "heavy", "reusable", "crew"])]
MISSILE_CFG = {"tactical": "Taktis", "operational": "Operasional", "strategic": "Strategis Konvensional", "mobile": "Peluncur Bergerak", "silo": "Silo",
               "land_attack": "Serang Darat", "anti_ship": "Antikapal", "air_launched": "Diluncurkan dari Udara", "sub_launched": "Diluncurkan Kapal Selam",
               "stealth": "Siluman", "short": "Jarak Pendek", "medium": "Jarak Menengah", "long": "Jarak Jauh", "naval": "Kapal", "point": "Pertahanan Titik",
               "endo": "Endo-atmosfer", "exo": "Ekso-atmosfer", "layered": "Berlapis", "abstract_ds": "Kesadaran Ranah Antariksa", "abstract_ma": "Perlindungan Aset Orbit",
               "abstract_jam": "Gangguan Tautan (abstrak)", "abstract_sp": "Superioritas Antariksa (abstrak)", "abstract_rs": "Ketahanan Satelit",
               "light": "Ringan", "medium_lv": "Menengah", "heavy": "Berat", "reusable": "Dapat Dipakai Ulang", "crew": "Berawak"}
SPACECRAFT = [("strategic_orbital_transport", 5), ("military_transport", 5), ("crew_transport", 4), ("orbital_cargo", 4), ("space_station", 4),
              ("space_command", 4), ("space_logistics", 4), ("autonomous_service", 4), ("strategic_space_fleet", 4), ("exploration", 2)]
SPACE_AREAS = ["launch_infrastructure", "reusable_spacecraft", "orbital_logistics", "orbital_servicing", "autonomous_spacecraft",
               "space_station_systems", "long_duration_habitation", "space_cargo_transport", "strategic_spacecraft", "orbital_fleet_command",
               "advanced_space_observation", "space_communication", "space_industrialization", "space_infrastructure",
               "lunar_infrastructure", "mars_infrastructure", "space_security", "strategic_orbital_operations"]
TECH_AREAS = {"naval": ["hull", "propulsion", "sensors", "autonomy", "aviation_integration", "logistics", "undersea"],
              "land": ["protection", "mobility", "firepower", "sensors", "autonomy", "logistics"],
              "air": ["airframe", "propulsion", "avionics", "autonomy", "rotary", "strategic"],
              "weapon": ["small_arms", "support", "artillery", "air_defence", "autonomy"],
              "missile": ["propulsion", "targeting_networks", "strategic", "interception"]}
LAYER_B = {  # how each category exists in HOI4 (Milestone H turns "planned" into concrete equipment variants)
    "naval": "planned_runtime_ship_variant", "land": "planned_runtime_equipment_variant", "air": "planned_runtime_plane_variant",
    "weapon": "planned_runtime_equipment_variant", "ammunition": "catalogue_grouped:p29_ammo_* inventory variables",
    "missile": "catalogue_grouped:p29_icbm_conv_k / air-defence equipment", "spacecraft": "catalogue_grouped:space system variables (Milestone G)",
    "technology": "planned_runtime_technology"}


class Namer:
    """global uniqueness of family names across all domains"""
    def __init__(self):
        self.used = set()

    def take(self, pool, fallbacks=()):
        for src in (pool,) + tuple(fallbacks):
            for n in src:
                if n not in self.used:
                    self.used.add(n)
                    return n
        raise SystemExit("name pools exhausted - add names to tools/p29/catalogue/names.py")


_CODES = {}


def code(name, n=3):
    """unique family code per (name, length): collisions such as BARUNA / BARUNADEWA get a distinguishing suffix"""
    key = (name, n)
    if key in _CODES:
        return _CODES[key]
    letters = "".join(ch for ch in name.replace("-", "") if ch.isalpha()).upper()
    c = letters[:n]
    taken = {v for (nm2, n2), v in _CODES.items() if n2 == n}
    i = 0
    while c in taken:
        i += 1
        c = (letters[:n - 1] + letters[-i]) if i < len(letters) else f"{letters[:n - 1]}{i}"
    _CODES[key] = c
    return c


def title(name):
    return name.replace("-", " ").title()


def profile(domain, gen, deltas):
    base = {"naval": dict(attack=4, defense=5, sensor=4, undersea=3, air_defense=4, command=2, logistics=2, autonomy=2, stealth=2),
            "land": dict(attack=4, defense=4, mobility=4, sensor=3, autonomy=1, logistics=1, amphibious=1, command=1, stealth=1, air_defense=1),
            "air": dict(attack=4, agility=4, range=4, sensor=4, stealth=2, autonomy=1, command=1, logistics=1, naval_strike=1, defense=3)}[domain]
    out = {k: max(1, min(10, v + gen + deltas.get(k, 0))) for k, v in base.items()}
    for k, v in deltas.items():
        if k not in out:
            out[k] = max(1, min(10, 1 + gen + v))
    return out


DOM_LABEL = {"naval": "Maritim", "land": "Darat", "air": "Dirgantara", "weapon": "Persenjataan", "missile": "Rudal", "space": "Antariksa"}
AREA_LABEL = {"hull": "Lambung Modular", "propulsion": "Propulsi", "sensors": "Fusi Sensor", "autonomy": "Otonomi", "aviation_integration": "Integrasi Penerbangan",
              "logistics": "Logistik", "undersea": "Bawah Laut", "protection": "Perlindungan", "mobility": "Mobilitas", "firepower": "Daya Tembak",
              "airframe": "Rangka Pesawat", "avionics": "Avionik", "rotary": "Sayap Putar", "strategic": "Strategis", "small_arms": "Senjata Ringan",
              "support": "Senjata Bantu", "artillery": "Artileri", "air_defence": "Pertahanan Udara", "targeting_networks": "Jaringan Penjejakan",
              "interception": "Pencegatan", "launch_infrastructure": "Infrastruktur Peluncuran", "reusable_spacecraft": "Wahana Pakai Ulang",
              "orbital_logistics": "Logistik Orbit", "orbital_servicing": "Servis Orbit", "autonomous_spacecraft": "Wahana Otonom",
              "space_station_systems": "Sistem Stasiun Antariksa", "long_duration_habitation": "Hunian Jangka Panjang", "space_cargo_transport": "Angkutan Kargo Antariksa",
              "strategic_spacecraft": "Wahana Strategis", "orbital_fleet_command": "Komando Armada Orbit", "advanced_space_observation": "Observasi Antariksa Lanjut",
              "space_communication": "Komunikasi Antariksa", "space_industrialization": "Industrialisasi Antariksa", "space_infrastructure": "Infrastruktur Antariksa",
              "lunar_infrastructure": "Infrastruktur Bulan", "mars_infrastructure": "Infrastruktur Mars", "space_security": "Keamanan Antariksa",
              "strategic_orbital_operations": "Operasi Orbit Strategis"}


def techs():
    recs = []
    for dom, areas in TECH_AREAS.items():
        for a in areas:
            for g in (1, 2, 3, 4):
                recs.append(dict(equipment_id=f"P29_TECH_{dom.upper()}_{a.upper()}_G{g}", name=f"{DOM_LABEL[dom]}: {AREA_LABEL.get(a, title(a))} Generasi {g}",
                                 country="INS", domain="technology", category=f"{dom}_technology", family=a, generation=g,
                                 scenario_year=REF_YEAR, technology_horizon_years=YEARS_AHEAD[g],
                                 technology_prerequisites=[f"P29_TECH_{dom.upper()}_{a.upper()}_G{g - 1}"] if g > 1 else []))
    for a in SPACE_AREAS:
        for g in (1, 2, 3, 4):
            recs.append(dict(equipment_id=f"P29_TECH_SPACE_{a.upper()}_G{g}", name=f"Antariksa: {AREA_LABEL.get(a, title(a))} Generasi {g}", country="INS",
                             domain="technology", category="space_technology", family=a, generation=g, scenario_year=REF_YEAR,
                             technology_horizon_years=YEARS_AHEAD[g],
                             technology_prerequisites=[f"P29_TECH_SPACE_{a.upper()}_G{g - 1}"] if g > 1 else []))
    for r in recs:
        r.update(localisation_key=r["equipment_id"], runtime=LAYER_B["technology"], is_buildable=False, validation_status="generated")
    return recs


def rec(**kw):
    kw.setdefault("country", "INS")
    kw.setdefault("reference_year", REF_YEAR)
    kw.setdefault("scenario_year", REF_YEAR)
    kw["localisation_key"] = kw["equipment_id"]
    kw["visual_asset"] = "GFX_" + kw["equipment_id"]
    kw["visual_status"] = "missing (Milestone H)"
    kw["validation_status"] = "generated"
    return kw


def main():
    nm = Namer()
    cat = []
    platform_fams = []   # (domain, category, family) for platform ammunition
    # ---- naval
    for category, nfam, cfgs in NAVAL:
        for f in range(nfam):
            fam = nm.take(N.NAVAL, (N.LAND, N.AIR, N.WEAPON))
            platform_fams.append(("naval", category, fam))
            for bi, gen in enumerate(HORIZON["naval"][:2 if len(cfgs) == 1 else 2]):
                for ck, clabel, d in cfgs:
                    blk = ROMAN[bi]
                    eid = f"INS_NAV_{code(fam, 6)}_{blk}_{ck.upper()}"
                    cat.append(rec(equipment_id=eid, name=f"Kelas {title(fam)} Blok {blk} ({clabel})", domain="naval", category=category,
                                   family=fam, class_name=f"{title(fam)}-class", block=f"{title(fam)}-{blk}", configuration=clabel,
                                   generation=gen, introduction_year=REF_YEAR - 6 + 4 * bi + f % 3, technology_horizon_years=YEARS_AHEAD[gen],
                                   hulls=[f"KRI {title(fam)}-{h + 1:02d}" for h in range(2 + f % 3)],
                                   upgrade_from=f"INS_NAV_{code(fam, 6)}_{ROMAN[bi - 1]}_{ck.upper()}" if bi else None,
                                   technology_prerequisites=[f"P29_TECH_NAVAL_HULL_G{gen}", f"P29_TECH_NAVAL_{'AUTONOMY' if 'auto' in category else 'SENSORS'}_G{gen}"],
                                   production_category="advanced_naval" if gen >= 3 else "naval", gameplay=profile("naval", gen, d),
                                   runtime=LAYER_B["naval"], is_buildable=True))
    # ---- land
    for category, nfam, cfgs, nblk in LAND:
        for f in range(nfam):
            fam = nm.take(N.LAND, (N.WEAPON, N.AIR, N.NAVAL))
            platform_fams.append(("land", category, fam))
            for bi in range(nblk):
                gen = HORIZON["land"][bi + 1]
                for ck in cfgs:
                    clabel, d = LAND_CFG[ck]
                    blk = ROMAN[bi]
                    model = f"{code(fam)}-{(f + 1) * 10 + bi}{'A' if bi else ''}"
                    eid = f"INS_LND_{code(fam, 6)}_{blk}_{ck.upper()}"
                    cat.append(rec(equipment_id=eid, name=f"{title(fam)} {model} {clabel}", domain="land", category=category, family=fam,
                                   model_designation=model, block=blk, configuration=clabel, generation=gen,
                                   introduction_year=REF_YEAR - 2 + 3 * bi, technology_horizon_years=YEARS_AHEAD[gen],
                                   upgrade_from=f"INS_LND_{code(fam, 6)}_{ROMAN[bi - 1]}_{ck.upper()}" if bi else None,
                                   technology_prerequisites=[f"P29_TECH_LAND_PROTECTION_G{gen}", f"P29_TECH_LAND_{'AUTONOMY' if ck == 'auto' or category == 'ugv' else 'MOBILITY'}_G{gen}"],
                                   production_category="advanced_land" if gen >= 2 else "land", gameplay=profile("land", gen, d),
                                   runtime=LAYER_B["land"], is_buildable=True))
    # ---- air
    for category, nfam, cfgs in AIR:
        for f in range(nfam):
            fam = nm.take(N.AIR, (N.SPACE, N.NAVAL, N.LAND))
            platform_fams.append(("air", category, fam))
            for bi, gen in enumerate(HORIZON["air"][:1] + HORIZON["air"][1:2] if nfam > 8 else HORIZON["air"][1:3]):
                for ck in cfgs[:3 if nfam > 8 else 5]:
                    clabel, d = AIR_CFG[ck]
                    blk = ROMAN[bi]
                    model = f"{code(fam)}-{20 + 10 * gen + f}"
                    eid = f"INS_AIR_{code(fam, 6)}_{blk}_{ck.upper()}"
                    cat.append(rec(equipment_id=eid, name=f"{title(fam)} {model}{blk if bi else ''} {clabel}", domain="air", category=category, family=fam,
                                   model_designation=model, block=blk, configuration=clabel, generation=gen,
                                   introduction_year=REF_YEAR - 3 + 5 * bi, technology_horizon_years=YEARS_AHEAD[gen],
                                   upgrade_from=f"INS_AIR_{code(fam, 6)}_{ROMAN[bi - 1]}_{ck.upper()}" if bi else None,
                                   technology_prerequisites=[f"P29_TECH_AIR_AIRFRAME_G{gen}", f"P29_TECH_AIR_{'ROTARY' if 'helicopter' in category else 'AVIONICS'}_G{gen}"],
                                   production_category="advanced_aerospace" if gen >= 3 else "aerospace", gameplay=profile("air", gen, d),
                                   runtime=LAYER_B["air"], is_buildable=True))
    # ---- weapons + ammunition
    for category, nfam, vars_ in WEAPON:
        for f in range(nfam):
            fam = nm.take(N.WEAPON, (N.LAND, N.NAVAL, N.AIR))
            fcode = code(fam, 4)
            for bi in range(2):
                gen = HORIZON["weapon"][bi + 1]
                for v in vars_:
                    eid = f"INS_WPN_{code(fam, 6)}_{ROMAN[bi]}_{v.upper()}"
                    cat.append(rec(equipment_id=eid, name=f"{title(fam)} {fcode}-{bi + 1}{v[:1].upper()} {WEAPON_CFG[v]}", domain="weapon",
                                   category=category, family=fam, block=ROMAN[bi], configuration=WEAPON_CFG[v], generation=gen,
                                   introduction_year=REF_YEAR - 1 + 3 * bi, technology_horizon_years=YEARS_AHEAD[gen],
                                   upgrade_from=f"INS_WPN_{code(fam, 6)}_I_{v.upper()}" if bi else None,
                                   technology_prerequisites=[f"P29_TECH_WEAPON_{'AUTONOMY' if category == 'autonomous_platform' else 'SUPPORT'}_G{gen}"],
                                   production_category="weapons", gameplay=dict(tier=gen + 3), runtime=LAYER_B["weapon"], is_buildable=True))
            for bi in range(3):
                gen = HORIZON["ammunition"][min(bi + 1, 2)]
                for cls in AMMO_CLASS[category]:
                    eid = f"INS_AMO_{code(fam, 6)}_{cls}{bi + 1}"
                    cat.append(rec(equipment_id=eid, name=f"{fcode}-{cls}/{bi + 1} {AMMO_LABEL[cls]}", domain="ammunition",
                                   category=f"ammunition_{category}", family=f"{fam}-AMUNISI", compatible_family=fam, block=ROMAN[bi],
                                   gameplay_class=AMMO_LABEL[cls], generation=gen, introduction_year=REF_YEAR + 3 * bi,
                                   technology_horizon_years=YEARS_AHEAD[gen], technology_prerequisites=[f"P29_TECH_WEAPON_ARTILLERY_G{gen}"],
                                   production_category="ammunition", inventory_class=f"p29_ammo_{'art' if category in ('mortar', 'towed_artillery') else 'small'}",
                                   gameplay=dict(tier=gen + 2), runtime=LAYER_B["ammunition"], is_buildable=False))
    # ---- platform ammunition (vehicle guns, naval guns/defence, aircraft and drone payload classes)
    PLAT_AMMO = {"main_battle_tank": ["SRB", "PNB", "JRJ", "LAT"], "light_medium_tank": ["SRB", "PNB", "LAT"], "ifv": ["SRB", "PNB", "LAT"],
                 "sp_artillery": ["SRB", "ASP", "PNR", "JRJ", "LAT"], "rocket_artillery": ["SRB", "JRJ", "LAT"],
                 "destroyer": ["SRB", "PCG", "PNG", "LAT"], "frigate": ["SRB", "PCG", "PNG", "LAT"], "corvette": ["SRB", "PCG", "LAT"],
                 "multirole_fighter": ["PCG", "MUA", "LAT"], "air_superiority": ["PCG", "LAT"], "interceptor": ["PCG", "LAT"],
                 "strike_aircraft": ["MUA", "JRJ", "LAT"], "attack_helicopter": ["MUA", "PNB", "LAT"], "combat_drone": ["MUA", "LAT"],
                 "collaborative_aircraft": ["MUA", "LAT"]}
    for dom, category, fam in platform_fams:
        for cls in PLAT_AMMO.get(category, []):
            for bi in range(2):
                gen = HORIZON["naval" if dom == "naval" else "air" if dom == "air" else "land"][bi + 1]
                eid = f"INS_AMO_{code(fam, 6)}_{cls}{bi + 1}"
                cat.append(rec(equipment_id=eid, name=f"{code(fam, 4)}-{cls}/{bi + 1} {AMMO_LABEL[cls]} ({title(fam)})", domain="ammunition",
                               category=f"ammunition_{category}", family=f"{fam}-AMUNISI", compatible_family=fam, block=ROMAN[bi],
                               gameplay_class=AMMO_LABEL[cls], generation=gen, introduction_year=REF_YEAR + 3 * bi,
                               technology_horizon_years=YEARS_AHEAD[gen],
                               technology_prerequisites=[f"P29_TECH_{'NAVAL_SENSORS' if dom == 'naval' else 'AIR_AVIONICS' if dom == 'air' else 'LAND_PROTECTION'}_G{gen}"],
                               production_category="ammunition", inventory_class="p29_ammo_art" if dom != "air" else "p29_ammo_air",
                               gameplay=dict(tier=gen + 2), runtime=LAYER_B["ammunition"], is_buildable=False))
    # ---- missiles
    for category, vars_ in MISSILE:
        for f in range(5):
            fam = nm.take(N.MISSILE, (N.SPACE, N.WEAPON, N.LAND))
            for i, v in enumerate(vars_):
                gen = HORIZON["missile"][min(2, (f + i) // 3)]
                eid = f"INS_MSL_{code(fam, 6)}_{v.upper()}"
                cat.append(rec(equipment_id=eid, name=f"{title(fam)} {code(fam)}-{gen}{i + 1} {MISSILE_CFG.get(v, MISSILE_CFG.get(v + '_lv', v))}",
                               domain="missile", category=category, family=fam, configuration=v, generation=gen,
                               introduction_year=REF_YEAR - 2 + 2 * i, technology_horizon_years=YEARS_AHEAD[gen],
                               technology_prerequisites=[f"P29_TECH_MISSILE_{'INTERCEPTION' if category in ('interceptor', 'air_defence_missile') else 'PROPULSION'}_G{gen}"],
                               production_category="strategic_aerospace", nuclear=False, gameplay=dict(tier=gen + 3),
                               runtime=LAYER_B["missile"], is_buildable=category in ("air_defence_missile", "interceptor")))
    # ---- spacecraft (every design its own name)
    for category, n in SPACECRAFT:
        for i in range(n):
            fam = nm.take(N.SPACE, (N.AIR, N.MISSILE))
            gen = HORIZON["space"][min(2, i)]
            eid = f"INS_SPC_{code(fam, 6)}"
            cap = {"strategic_orbital_transport": "pasukan: korps", "military_transport": "pasukan: brigade", "crew_transport": "awak: 12-40",
                   "orbital_cargo": "kargo: berat"}.get(category, "misi")
            cat.append(rec(equipment_id=eid, name=f"Wahana {title(fam)}", domain="spacecraft", category=category, family=fam,
                           generation=gen, introduction_year=REF_YEAR - 1 + 2 * i, technology_horizon_years=YEARS_AHEAD[gen],
                           capacity_category=cap, technology_prerequisites=[f"P29_TECH_SPACE_{'STRATEGIC_SPACECRAFT' if 'transport' in category else 'SPACE_INFRASTRUCTURE'}_G{gen}"],
                           production_category="space", gameplay=dict(tier=gen + 4), runtime=LAYER_B["spacecraft"], is_buildable=True))
    cat += techs()
    os.makedirs(os.path.join(DATA, "catalogue"), exist_ok=True)
    out = os.path.join(DATA, "catalogue", "garuda_catalogue.json")
    json.dump(dict(generator="tools/p29/catalogue/generate.py", reference_year=REF_YEAR, horizons=HORIZON, records=cat),
              open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("catalogue records:", len(cat), "->", out)


if __name__ == "__main__":
    main()
