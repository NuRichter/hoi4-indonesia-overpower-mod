"""Engine compatibility layer: real quantities (layer A + layer B) -> native HOI4 targets per tag.

Inputs : data/normalized/world_observed.json, data/scenarios/{projection_2029,indonesia_2029,engine_conversion}.yaml,
         data/raw/owid/owid-energy-data.csv (population growth)
Output : data/normalized/engine_targets.json  {"2026": {tag: targets}, "2029": {...}}
Each numeric target is stored as {"v": value, "rule": rule_id, "src": provenance} so every native number can be traced.

Usage: tools/.venv/Scripts/python.exe tools/p29/engine_map.py
"""
import csv
import json
import math
import os
import sys
from collections import defaultdict

import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import NORMALIZED, RAW, SCENARIOS  # noqa: E402

CONV = yaml.safe_load(open(os.path.join(SCENARIOS, "engine_conversion.yaml"), encoding="utf-8"))
PROJ = yaml.safe_load(open(os.path.join(SCENARIOS, "projection_2029.yaml"), encoding="utf-8"))
INS29 = yaml.safe_load(open(os.path.join(SCENARIOS, "indonesia_2029.yaml"), encoding="utf-8"))
AT_WAR_2026 = {"RUS", "UKR"}

EQUIP = ["tanks", "armored_vehicles", "sp_artillery", "towed_artillery", "mlrs", "fighters", "attack_aircraft",
         "transports", "trainers", "special_mission", "tankers", "helicopters", "attack_helicopters",
         "aircraft_carriers", "helicopter_carriers", "destroyers", "frigates", "corvettes", "submarines",
         "patrol_vessels", "mine_warfare", "merchant_marine"]


def T(v, rule, src=""):
    return {"v": v, "rule": rule, "src": src}


def q(rec, k):
    return rec["quantities"].get(k, {}).get("value")


def qsrc(rec, k):
    x = rec["quantities"].get(k, {})
    return f"{x.get('source')}:{x.get('reference_year')}" if x.get("value") is not None else ""


def owid_growth():
    g = {}
    p = os.path.join(RAW, "owid", "owid-energy-data.csv")
    pops = defaultdict(dict)
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if r.get("iso_code") and r.get("population"):
            try:
                pops[r["iso_code"]][int(r["year"])] = float(r["population"])
            except ValueError:
                pass
    for iso, ys in pops.items():
        if 2018 in ys and 2023 in ys and ys[2018] > 0:
            g[iso] = (ys[2023] / ys[2018]) ** (1 / 5) - 1
    return g


def law_for(share):
    for lim, law in CONV["personnel"]["conscription_law_by_mobilised_share"]:
        if share <= lim:
            return law
    return "all_adults_serve"


def level(x, thresholds):
    for lim, lv in thresholds:
        if x <= lim:
            return lv
    return thresholds[-1][1]


def targets_2026(rec):
    iso = rec["iso3"]
    out = {"iso3": iso, "name": rec["name"]}
    pop = q(rec, "population")
    out["population"] = T(pop, "observed", qsrc(rec, "population"))
    act = q(rec, "active_personnel") or 0
    res = q(rec, "reserve_personnel") or 0
    para = q(rec, "paramilitary") or 0
    # P1: ground forces = active - navy - air force (GFP 'army personnel' mixes in reserves for some countries,
    # e.g. Vietnam 5.45 M), clamped to 40-95 % of active; fallback 70 % of active.
    nav_p, air_p = q(rec, "navy_personnel"), q(rec, "airforce_personnel")
    if act and nav_p is not None and air_p is not None:
        army = int(min(0.95 * act, max(0.40 * act, act - nav_p - air_p)))
        army_rule = "P1_active_minus_navy_air"
    else:
        army = round(act * CONV["personnel"]["army_share_default"])
        army_rule = "P1_army_share"
    out["active_personnel"] = T(act, "observed", qsrc(rec, "active_personnel"))
    out["reserve_personnel"] = T(res, "observed", qsrc(rec, "reserve_personnel"))
    out["paramilitary"] = T(para, "observed", qsrc(rec, "paramilitary"))
    out["army_personnel"] = T(army, army_rule, f"navy={nav_p} air={air_p}")
    share = (act + res + para) / pop if pop else 0
    out["conscription_law"] = T(law_for(share), "P2_law_by_share", f"share={share:.4f}")
    # equipment 1:1 (Q1) or fallback (Q2)
    has_inv = q(rec, "tanks") is not None
    for k in EQUIP:
        v = q(rec, k)
        if v is not None:
            out[k] = T(int(v), "Q1_one_to_one", qsrc(rec, k))
        else:
            fb = CONV["equipment"]["fallback_per_1000_active"].get(k)
            out[k] = T(int(round(act / 1000 * fb)) if (fb and not has_inv) else 0, "Q2_fallback" if fb and not has_inv else "Q2_zero", "")
    total_pers = act + res
    out["small_arms"] = T(int(total_pers * CONV["equipment"]["small_arms_per_soldier"]), "Q3_small_arms_ratio", "Small Arms Survey 2018 ratio")
    out["trucks"] = T(int((act + res) / 1000 * CONV["equipment"]["trucks_per_1000_personnel"]), "Q4_trucks_ratio", "")
    nk = q(rec, "nuclear_warheads_stockpile")
    out["nuclear_warheads"] = T(int(nk or 0), "Q1_one_to_one" if nk else "Q2_zero", qsrc(rec, "nuclear_warheads_stockpile"))
    # factories (F1-F3)
    m = CONV["money"]
    milex = q(rec, "military_expenditure_usd")
    gdp_ppp = q(rec, "gdp_ppp_usd")
    gdp_nom = q(rec, "gdp_nominal_usd")
    if milex is None and q(rec, "military_expenditure_pct_gdp") and gdp_nom:
        milex = q(rec, "military_expenditure_pct_gdp") / 100 * gdp_nom
    lo, hi = CONV["factories"]["ppp_factor_bounds"]
    pppf = min(hi, max(lo, gdp_ppp / gdp_nom)) if gdp_ppp and gdp_nom else 1.0
    psh = CONV["factories"]["procurement_share_at_war" if iso in AT_WAR_2026 else "procurement_share_default"]
    mil_year_ic = m["mil_factory_ic_per_day"] * 365 * m["usd_per_ic"]
    mil = (milex or 0) * psh * pppf / mil_year_ic
    out["mil_factories"] = T(int(round(mil)), "F1_mil", f"milex={milex} ppp_factor={pppf:.2f} share={psh}")
    civ = max(CONV["factories"]["minimum_civ"], round((gdp_ppp or 0) / CONV["factories"]["usd_ppp_per_civ_factory"]))
    out["civ_factories"] = T(int(civ), "F2_civ", f"gdp_ppp={gdp_ppp}")
    dock_year_ic = m["dock_ic_per_day"] * 365 * m["usd_per_ic"]
    has_navy = sum(q(rec, k) or 0 for k in ("destroyers", "frigates", "corvettes", "submarines", "aircraft_carriers")) > 0
    nav = (milex or 0) * psh * pppf * CONV["factories"]["naval_procurement_share"] / dock_year_ic if has_navy else 0
    com = CONV["factories"]["commercial_shipbuilding_share"].get(iso, 0) * CONV["factories"]["world_shipbuilding_docks"]
    out["dockyards"] = T(int(round(nav + com)), "F3_dock", f"naval={nav:.1f} commercial={com:.1f}")
    # resources (R1/R2)
    for res_key, spec in CONV["resources"].items():
        if not isinstance(spec, dict):
            continue
        v = q(rec, spec["field"])
        out[f"res_{res_key}"] = T(round((v or 0) / spec["unit_size"], 1), "R1_real_units" if v else "R2_not_listed_zero",
                                  qsrc(rec, spec["field"]))
    # energy (E1)
    tot = q(rec, "electricity_total_twh")
    coal = q(rec, "electricity_coal_twh")
    if tot:
        cs = max(CONV["energy"]["min_coal_share"], (coal or 0) / tot)
        out["energy_noncoal_modifier"] = T(round(-(1 - cs), 3), "E1_energy_mix", f"coal={coal} total={tot}")
    else:
        out["energy_noncoal_modifier"] = T(-0.5, "E1_default", "no electricity data")
    # infrastructure (I1)
    area = q(rec, "land_area_km2")
    roads = q(rec, "roadways_km")
    rails = q(rec, "railways_km")
    out["infrastructure"] = T(level(roads / area, CONV["infrastructure"]["thresholds"]) if roads and area else 2,
                              "I1_road_density" if roads and area else "I1_default", f"roads={roads} area={area}")
    out["rail_level"] = T(level(rails / area * 1000, CONV["infrastructure"]["rail_density_thresholds_km_per_1000km2"])
                          if rails and area else 1, "I2_rail_density", f"rails={rails}")
    return out


def project_2029(t26, iso, growth):
    t = json.loads(json.dumps(t26))
    yrs = 3
    gr = PROJ["generic_annual_growth"]
    pg = growth.get(iso, 0.008)
    if t["population"]["v"]:
        t["population"] = T(int(t["population"]["v"] * (1 + pg) ** yrs), "B_projection_pop", f"owid_cagr={pg:.4f}")
    for k in ("active_personnel", "army_personnel"):
        t[k] = T(int(t[k]["v"] * (1 + gr["active_personnel"]) ** yrs), "B_projection_generic", "")
    for k in ("fighters", "attack_aircraft", "transports", "trainers", "special_mission", "tankers", "helicopters", "attack_helicopters"):
        t[k] = T(int(round(t[k]["v"] * (1 + gr["aircraft"]) ** yrs)), "B_projection_generic", "")
    for k in ("aircraft_carriers", "helicopter_carriers", "destroyers", "frigates", "corvettes", "submarines", "patrol_vessels", "mine_warfare"):
        t[k] = T(int(round(t[k]["v"] * (1 + gr["ships"]) ** yrs)), "B_projection_generic", "")
    t["armored_vehicles"] = T(int(t["armored_vehicles"]["v"] * (1 + gr["armored_vehicles"]) ** yrs), "B_projection_generic", "")
    for k in ("mil_factories", "dockyards"):
        t[k] = T(int(round(t[k]["v"] * (1 + gr["military_expenditure"]) ** yrs)), "B_projection_generic", "")
    t["civ_factories"] = T(int(round(t["civ_factories"]["v"] * (1 + gr["gdp_ppp"]) ** yrs)), "B_projection_generic", "")
    for k, v in (PROJ["program_targets_2029"].get(iso) or {}).items():
        t[k] = T(int(v), "B_program_target", "projection_2029.yaml")
    nk = PROJ["nuclear_warheads_2029"].get(iso)
    if nk:
        t["nuclear_warheads"] = T(int(nk["value"]), "B_nuclear_trend", nk["basis"])
    return t


def indonesia_2029(t26):
    s = INS29
    t = json.loads(json.dumps(t26))
    src = "indonesia_2029.yaml"
    S = lambda v: T(v, "scenario_assumption", src)  # noqa: E731
    t["population"] = S(s["population"]["total"]["value"])
    t["active_personnel"] = S(s["personnel"]["active"]["value"])
    t["reserve_personnel"] = S(s["personnel"]["reserve"]["value"])
    t["army_personnel"] = T(int(s["personnel"]["active"]["value"] * 0.7), "P1_army_share", "70% of active (engine assumption)")
    t["conscription_law"] = T(law_for(s["personnel"]["total_military"]["value"] / s["population"]["total"]["value"]), "P2_law_by_share", "")
    L, A, N = s["land"], s["air"], s["naval"]
    t.update(tanks=S(L["tanks"]["value"]), armored_vehicles=S(L["armored_vehicles"]["value"]),
             towed_artillery=S(L["artillery_and_mortars"]["value"]), sp_artillery=S(0), mlrs=S(L["mobile_launchers_non_icbm"]["value"]),
             fighters=S(A["fighters"]["value"]), attack_aircraft=S(A["attack"]["value"]), tankers=S(A["tankers"]["value"]),
             transports=S(A["transports"]["value"]), special_mission=S(A["radar_aew"]["value"]), trainers=S(0),
             helicopters=S(A["helicopters"]["value"]), attack_helicopters=S(A["attack_helicopters"]["value"]),
             drones=S(A["drones_all_types"]["value"]),
             aircraft_carriers=S(N["aircraft_carriers"]["operational"]), helicopter_carriers=S(N["helicopter_carriers"]["operational"]),
             drone_carriers=S(N["drone_carriers"]["operational"]), motherships=S(N["motherships"]["value"]),
             destroyers=S(N["destroyers"]["value"]), frigates=S(N["frigates"]["value"]), corvettes=S(N["corvettes"]["value"]),
             submarines=S(N["submarines"]["value"]), patrol_vessels=S(N["other_vessels"]["value"]), mine_warfare=S(0),
             logistics_vessels=S(N["tankers_logistics"]["value"]))
    M = s["munitions"]
    t["icbm_conventional"] = S(M["icbm_conventional"]["value"])
    t["missiles_non_icbm"] = S(M["missiles_all_types"]["value"])
    t["small_arms"] = S(M["weapons_all_types"]["value"])
    t["nuclear_warheads"] = T(s["engine_parameters"]["P29_INS_NUCLEAR_WARHEADS"], "engine_parameter", "ADR-007 default 0")
    I = s["infrastructure"]
    t["mil_factories"] = S(I["war_factories_land"] + I["war_factories_aircraft"] + I["war_factories_spacecraft"]
                           + I["factories_ammunition"] + I["factories_rockets_missiles"])
    t["dockyards"] = S(I["war_factories_ship_docks"])
    t["civ_factories"] = T(s["engine_parameters"]["ins_2029_civilian_factories"], "engine_parameter", "not user-specified")
    t["refineries"] = S(I["oil_refineries"])
    t["infrastructure"] = T(5, "I1_road_density", f"roads={I['roadways_km']} km (scenario)")
    t["rail_level"] = T(5, "I2_rail_density", f"rails={I['railways_km']} km (scenario)")
    return t


def main():
    world = json.load(open(os.path.join(NORMALIZED, "world_observed.json"), encoding="utf-8"))
    growth = owid_growth()
    out = {"2026": {}, "2029": {}, "notes": "values: {v, rule, src}; rules in data/scenarios/engine_conversion.yaml"}
    by_tag = defaultdict(list)
    for rec in world["countries"]:
        if rec["tag"]:
            by_tag[rec["tag"]].append(rec)
    for tag, recs in sorted(by_tag.items()):
        rec = recs[0]
        if len(recs) > 1:   # aggregate tags (BAS = Lesser Antilles): sum populations, keep first record otherwise
            rec = json.loads(json.dumps(recs[0]))
            rec["quantities"]["population"]["value"] = sum(q(r, "population") or 0 for r in recs)
            rec["name"] = "+".join(r["name"] for r in recs)
        t26 = targets_2026(rec)
        out["2026"][tag] = t26
        out["2029"][tag] = indonesia_2029(t26) if tag == "INS" else project_2029(t26, rec["iso3"], growth)
    json.dump(out, open(os.path.join(NORMALIZED, "engine_targets.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for y in ("2026", "2029"):
        for tag in ("INS", "USA", "PRC", "SOV", "RAJ", "JAP"):
            t = out[y][tag]
            print(y, tag, {k: t[k]["v"] for k in ("population", "active_personnel", "civ_factories", "mil_factories", "dockyards",
                                                   "tanks", "fighters", "destroyers", "nuclear_warheads", "res_steel", "res_oil",
                                                   "res_coal", "energy_noncoal_modifier", "infrastructure", "conscription_law")})


if __name__ == "__main__":
    main()
