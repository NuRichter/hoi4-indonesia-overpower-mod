"""Equipment-variant (designer) helper: builds valid module layouts from vanilla slot data."""
import os, json

REF = os.path.join(os.path.dirname(__file__), "..", "data", "engine")
EQ = json.load(open(os.path.join(REF, "equipment_index.json")))
MB = json.load(open(os.path.join(REF, "modules_best.json")))
MODS = MB["modules"]

# curated "best modern" module per category (fallback: newest unlocked module of that category)
CHOICE = {
    "tank_armor_type": "tank_welded_armor", "tank_engine_type": "tank_gas_turbine_engine",
    "tank_suspension_type": "tank_torsion_bar_suspension", "tank_heavy_main_armament": "tank_high_velocity_cannon_3",
    "tank_medium_main_armament": "tank_high_velocity_cannon_2", "tank_modern_turret_type": "tank_modern_tank_turret",
    "tank_radio_module": "tank_radio_3", "tank_small_main_armament": "tank_auto_cannon_2",
    "fighter_weapon": "aircraft_cannon_2_2x", "cas_weapon": "tank_buster_2", "nav_bomber_weapon": "guided_anti_ship_missile",
    "tac_weapon": "medium_bomb_bay", "strat_weapon": "large_bomb_bay",
    "plane_jet_engine_type": "jet_engine_1x", "twin_plane_jet_engine_type": "jet_engine_2x",
    "medium_plane_jet_engine_type": "jet_engine_3x", "quad_large_plane_jet_engine_type": "jet_engine_4x",
    "large_plane_jet_engine_type": "jet_engine_6x",
    "plane_special_module_air_air_radar": "air_air_radar_2", "plane_special_module_air_ground_radar": "air_ground_radar_2",
    "plane_special_module_radio_navigation": "radio_navigation_2", "plane_special_module_bomb_sights": "bomb_sights_2",
    "plane_special_module_small": "self_sealing_fuel_tanks_small", "plane_special_module_medium": "self_sealing_fuel_tanks_medium",
    "plane_special_module_large": "self_sealing_fuel_tanks_large",
    "ship_heavy_armor": None, "ship_cruiser_armor": None,
}


def archetype_of(t):
    e = EQ.get(t, {})
    return e.get("archetype") or t


def module_ok(m, hull):
    allow = MODS[m].get("allow_equipment_type")
    if not allow:
        return True
    return hull in allow or archetype_of(hull) in allow


def best_in(cat, hull):
    pref = CHOICE.get(cat)
    if pref and pref in MODS and module_ok(pref, hull):
        return pref
    cands = sorted([m for m, d in MODS.items() if d["category"] == cat and module_ok(m, hull)
                    and not m[:4].isupper() and not m.split("_")[0].isupper()],
                   key=lambda m: (MODS[m]["year"], m), reverse=True)
    # skip country-specific (TAG_ prefixed) modules
    cands = [m for m in cands if not (len(m) > 4 and m[3] == "_" and m[:3].isupper())]
    return cands[0] if cands else None


def build(hull, prefs, extra_cats=None):
    """prefs: slot -> list of categories (ordered) or explicit module names (prefix '=')."""
    slots = EQ[hull]["resolved_slots"]
    extra_cats = extra_cats or {}
    out = {}
    for slot, info in slots.items():
        if not isinstance(info, dict):
            continue
        allowed = list(info.get("cats", [])) + extra_cats.get(slot, [])
        chosen = None
        for p in prefs.get(slot, []):
            if p.startswith("="):
                m = p[1:]
                if m == "empty":
                    chosen = "empty"; break
                if m in MODS and MODS[m]["category"] in allowed and module_ok(m, hull):
                    chosen = m; break
                continue
            if p in allowed:
                m = best_in(p, hull)
                if m:
                    chosen = m; break
        if chosen is None and info.get("required"):
            for c in allowed:
                m = best_in(c, hull)
                if m:
                    chosen = m; break
        if chosen:
            out[slot] = chosen
    return out


def variant_block(name, hull, modules, indent="\t", icon=None, upgrades=None):
    L = [f"{indent}create_equipment_variant = {{", f"{indent}\tname = \"{name}\"", f"{indent}\ttype = {hull}"]
    L.append(f"{indent}\tparent_version = 0")
    L.append(f"{indent}\tmodules = {{")
    for s, m in modules.items():
        L.append(f"{indent}\t\t{s} = {m}")
    L.append(f"{indent}\t}}")
    if upgrades:
        L.append(f"{indent}\tupgrades = {{")
        for k, v in upgrades.items():
            L.append(f"{indent}\t\t{k} = {v}")
        L.append(f"{indent}\t}}")
    if icon:
        L.append(f"{indent}\ticon = \"{icon}\"")
    L.append(f"{indent}}}")
    return "\n".join(L)


# ---------------- standard modern design set ----------------
SHIP = {
    "DDG": ("ship_hull_cruiser_4", "light_cruiser", {
        "fixed_ship_battery_slot": ["dp_light_battery", "ship_light_medium_battery"],
        "fixed_ship_anti_air_slot": ["ship_anti_air"], "fixed_ship_fire_control_system_slot": ["ship_fire_control_system"],
        "fixed_ship_radar_slot": ["ship_radar"], "fixed_ship_engine_slot": ["cruiser_ship_engine"],
        "fixed_ship_secondaries_slot": ["ship_dp_secondaries"], "fixed_ship_armor_slot": ["ship_cruiser_armor"],
        "front_1_custom_slot": ["ship_anti_air"], "mid_1_custom_slot": ["ship_torpedo", "ship_anti_air"],
        "mid_2_custom_slot": ["ship_sonar", "ship_depth_charge", "ship_anti_air"],
        "rear_1_custom_slot": ["ship_anti_air"], "rear_2_custom_slot": ["ship_airplane_launcher", "ship_anti_air"]}),
    "FFG": ("ship_hull_light_4", "destroyer", {
        "fixed_ship_battery_slot": ["dp_light_battery"], "fixed_ship_anti_air_slot": ["ship_anti_air"],
        "fixed_ship_fire_control_system_slot": ["ship_fire_control_system"], "fixed_ship_radar_slot": ["ship_radar"],
        "fixed_ship_torpedo_slot": ["ship_torpedo"], "fixed_ship_engine_slot": ["light_ship_engine"],
        "front_1_custom_slot": ["ship_anti_air"], "mid_1_custom_slot": ["ship_depth_charge"],
        "mid_2_custom_slot": ["ship_anti_air"], "rear_1_custom_slot": ["ship_depth_charge"]}),
    "FS": ("ship_hull_light_4", "destroyer", {
        "fixed_ship_battery_slot": ["dp_light_battery"], "fixed_ship_anti_air_slot": ["ship_anti_air"],
        "fixed_ship_fire_control_system_slot": ["ship_sonar"], "fixed_ship_radar_slot": ["ship_radar"],
        "fixed_ship_torpedo_slot": ["ship_torpedo"], "fixed_ship_engine_slot": ["light_ship_engine"],
        "front_1_custom_slot": ["ship_depth_charge"], "mid_1_custom_slot": ["ship_depth_charge"],
        "mid_2_custom_slot": ["ship_depth_charge"], "rear_1_custom_slot": ["ship_mine_layer", "ship_depth_charge"]}),
    "PV": ("ship_hull_light_2", "destroyer", {   # patrol / mine-warfare vessels (GFP categories), 1:1 hulls
        "fixed_ship_battery_slot": ["ship_light_battery"], "fixed_ship_anti_air_slot": ["ship_anti_air"],
        "fixed_ship_engine_slot": ["light_ship_engine"], "fixed_ship_torpedo_slot": ["=empty"],
        "front_1_custom_slot": ["ship_depth_charge"], "mid_1_custom_slot": ["ship_mine_layer", "ship_depth_charge"],
        "rear_1_custom_slot": ["ship_anti_air"]}),
    "SS": ("ship_hull_submarine_4", "submarine", {
        "fixed_ship_torpedo_slot": ["ship_torpedo_sub"], "fixed_ship_engine_slot": ["sub_ship_engine"],
        "front_1_custom_slot": ["ship_torpedo_sub"], "mid_1_custom_slot": ["ship_sub_snorkel"],
        "rear_1_custom_slot": ["ship_torpedo_sub"]}),
    "CV": ("ship_hull_carrier_3", "carrier", {
        "fixed_ship_deck_slot_1": ["ship_deck_space"], "fixed_ship_deck_slot_2": ["ship_deck_space"],
        "fixed_ship_anti_air_slot": ["ship_anti_air"], "fixed_ship_radar_slot": ["ship_radar"],
        "fixed_ship_engine_slot": ["carrier_ship_engine"], "fixed_ship_secondaries_slot": ["ship_dp_secondaries"],
        "fixed_ship_armor_slot": ["ship_carrier_armor"], "front_1_custom_slot": ["ship_deck_space", "ship_anti_air"],
        "mid_1_custom_slot": ["ship_deck_space", "ship_anti_air"], "mid_2_custom_slot": ["ship_anti_air"],
        "rear_1_custom_slot": ["ship_deck_space", "ship_anti_air"]}),
    "LHA": ("ship_hull_carrier_2", "carrier", {
        "fixed_ship_deck_slot_1": ["ship_deck_space"], "fixed_ship_deck_slot_2": ["ship_deck_space"],
        "fixed_ship_anti_air_slot": ["ship_anti_air"], "fixed_ship_radar_slot": ["ship_radar"],
        "fixed_ship_engine_slot": ["carrier_ship_engine"], "fixed_ship_secondaries_slot": ["ship_dp_secondaries"],
        "fixed_ship_armor_slot": ["ship_carrier_armor"], "front_1_custom_slot": ["ship_anti_air"],
        "mid_1_custom_slot": ["ship_anti_air"], "mid_2_custom_slot": ["ship_anti_air"]}),
    "MOTHER": ("ship_hull_super_heavy_1", "battleship", {
        "fixed_ship_battery_slot": ["ship_super_heavy_battery", "ship_heavy_battery"],
        "fixed_ship_anti_air_slot": ["ship_anti_air"], "fixed_ship_fire_control_system_slot": ["ship_fire_control_system"],
        "fixed_ship_radar_slot": ["ship_radar"], "fixed_ship_engine_slot": ["heavy_ship_engine"],
        "fixed_ship_secondaries_slot": ["ship_dp_secondaries"], "fixed_ship_armor_slot": ["ship_heavy_armor"],
        "front_1_custom_slot": ["ship_super_heavy_battery", "ship_heavy_battery"],
        "front_2_custom_slot": ["ship_anti_air"], "mid_1_custom_slot": ["ship_airplane_launcher", "ship_anti_air"],
        "mid_2_custom_slot": ["ship_anti_air"], "mid_3_custom_slot": ["ship_dp_secondaries", "ship_anti_air"]}),
}

PLANE = {
    "FIGHTER": ("small_plane_airframe_4", {
        "fixed_main_weapon_slot": ["=aircraft_cannon_2_2x"], "fixed_auxiliary_weapon_slot_1": ["=aircraft_cannon_2_1x"],
        "engine_type_slot": ["=jet_engine_1x"], "special_type_slot_1": ["plane_special_module_air_air_radar"],
        "special_type_slot_2": ["plane_special_module_radio_navigation"]}),
    "CAS": ("small_plane_cas_airframe_4", {
        "fixed_main_weapon_slot": ["=tank_buster_2"], "fixed_auxiliary_weapon_slot_1": ["=rocket_rails"],
        "engine_type_slot": ["=jet_engine_1x"], "special_type_slot_1": ["plane_special_module_air_ground_radar"],
        "special_type_slot_2": ["=armor_plate_small"]}),
    "TAC": ("medium_plane_airframe_4", {
        "fixed_main_weapon_slot": ["tac_weapon"], "fixed_auxiliary_weapon_slot_1": ["=aircraft_cannon_2_2x"],
        "engine_type_slot": ["=jet_engine_2x"], "special_type_slot_1": ["plane_special_module_bomb_sights"],
        "special_type_slot_2": ["plane_special_module_air_ground_radar"], "special_type_slot_3": ["plane_special_module_radio_navigation"]}),
    "STRAT": ("large_plane_airframe_4", {
        "fixed_main_weapon_slot": ["strat_weapon"], "fixed_auxiliary_weapon_slot_1": ["strat_weapon"],
        "engine_type_slot": ["=jet_engine_4x"], "special_type_slot_1": ["plane_special_module_bomb_sights"],
        "special_type_slot_2": ["plane_special_module_radio_navigation"], "special_type_slot_3": ["plane_special_module_air_ground_radar"]}),
    "PATROL": ("large_plane_maritime_patrol_plane_airframe_4", {
        "fixed_main_weapon_slot": ["nav_bomber_weapon"], "engine_type_slot": ["=jet_engine_4x"],
        "special_type_slot_1": ["plane_special_module_air_ground_radar"], "special_type_slot_2": ["plane_special_module_radio_navigation"]}),
    "CVF": ("cv_small_plane_airframe_4", {
        "fixed_main_weapon_slot": ["=aircraft_cannon_2_2x"], "engine_type_slot": ["=jet_engine_1x"],
        "special_type_slot_1": ["plane_special_module_air_air_radar"]}),
}

TANK = {
    "MBT": ("modern_tank_chassis_1", {
        "turret_type_slot": ["=tank_modern_tank_turret"], "main_armament_slot": ["=tank_high_velocity_cannon_3"],
        "suspension_type_slot": ["=tank_torsion_bar_suspension"], "armor_type_slot": ["=tank_welded_armor"],
        "engine_type_slot": ["=tank_gas_turbine_engine"], "special_type_slot_1": ["=tank_radio_3"],
        "special_type_slot_2": ["=stabilizer"], "special_type_slot_3": ["=smoke_launchers"],
        "special_type_slot_4": ["=sloped_armor"]}, {"main_armament_slot": ["tank_medium_main_armament", "tank_heavy_main_armament"]}),
}


def resolve_eq(name):
    if name in EQ:
        return name
    # duplicated archetypes (x_plane_airframes) share slots with the base airframe
    base = name.replace("_cas_", "_").replace("_naval_bomber_", "_").replace("_maritime_patrol_plane_", "_")
    return base


def standard_designs(prefix):
    """Return list of (key, hull, definition_or_None, name, modules)."""
    out = []
    for k, (hull, defn, prefs) in SHIP.items():
        out.append((k, hull, defn, f"{prefix} {k}", build(hull, prefs)))
    for k, (hull, prefs) in PLANE.items():
        out.append((k, hull, None, f"{prefix} {k}", build(resolve_eq(hull), prefs)))
    for k, (hull, prefs, extra) in TANK.items():
        out.append((k, hull, None, f"{prefix} {k}", build(hull, prefs, extra)))
    return out


if __name__ == "__main__":
    for k, hull, d, n, mods in standard_designs("TEST"):
        print("==", k, hull, d)
        for s, m in mods.items():
            print("   ", s, m)
