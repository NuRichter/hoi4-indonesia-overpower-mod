"""Build the canonical world database (layer A, observed real-world baseline).

Inputs : data/extracted/*.csv, data/curated/*.csv, Natural Earth registry, tools/p29/registry.py
Outputs: data/normalized/world_observed.json   (one record per country, every quantity with provenance)
         data/normalized/world_observed_wide.csv (convenience view, values only)
         reports/validation/world_db_coverage.json

Precedence per field is explicit in FIELD_SOURCES (first source with a value wins). Every chosen value keeps
value, unit, reference_year, source, confidence and layer="observed". Missing => null (never 0).
"""
import csv
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import DATA, NORMALIZED, RAW, REPORTS  # noqa: E402
from p29 import registry  # noqa: E402

EXT = os.path.join(DATA, "extracted")

# confidence by source family
CONF = {"gfp_2026": "secondary_compiled", "cia_factbook": "official_estimate", "wiki_worldsteel": "industry_association",
        "wiki_usgs_minerals": "official_estimate", "usgs_mcs2025": "official_estimate", "wiki_ei_coal": "industry_statistics",
        "wiki_oil_jan2026": "secondary_compiled", "wiki_electricity": "secondary_compiled", "wiki_sipri_nukes": "expert_estimate",
        "wiki_iaea_pris": "official_registry", "wiki_iiss_personnel": "expert_estimate", "wiki_imf_weo": "official_estimate",
        "wiki_sipri_milex": "expert_estimate", "wiki_faostat_rice": "official_statistics", "analyst_estimate": "low"}

FIELD_SOURCES = {
    # people
    "population": ["gfp_2026", "cia_factbook"],
    "population_male": ["cia_factbook"], "population_female": ["cia_factbook"],
    "labor_force": ["gfp_2026", "cia_factbook"],
    "available_manpower": ["gfp_2026"], "fit_for_service": ["gfp_2026"], "reaching_mil_age": ["gfp_2026"],
    "yearly_mobilization": ["gfp_2026"],
    # military personnel
    "active_personnel": ["gfp_2026", "wiki_iiss_personnel", "cia_factbook"],
    "reserve_personnel": ["gfp_2026", "wiki_iiss_personnel"],
    "paramilitary": ["gfp_2026", "wiki_iiss_personnel"],
    "army_personnel": ["gfp_2026"], "navy_personnel": ["gfp_2026"], "airforce_personnel": ["gfp_2026"],
    # equipment (GFP is the only global per-category inventory source available offline)
    **{k: ["gfp_2026"] for k in ("aircraft_total", "fighters", "attack_aircraft", "transports", "trainers", "special_mission",
                                 "tankers", "helicopters", "attack_helicopters", "tanks", "armored_vehicles", "sp_artillery",
                                 "towed_artillery", "mlrs", "naval_total", "naval_tonnage", "aircraft_carriers",
                                 "helicopter_carriers", "destroyers", "frigates", "corvettes", "submarines", "patrol_vessels",
                                 "mine_warfare", "merchant_marine")},
    "nuclear_warheads_stockpile": ["wiki_sipri_nukes"], "nuclear_warheads_deployed": ["wiki_sipri_nukes"],
    # economy
    "gdp_ppp_usd": ["wiki_imf_weo", "gfp_2026:ppp_usd", "cia_factbook:gdp_ppp_usd_2021"],
    "gdp_nominal_usd": ["wiki_imf_weo", "cia_factbook:gdp_official_usd"],
    "military_expenditure_usd": ["wiki_sipri_milex", "gfp_2026:defense_budget_usd"],
    "military_expenditure_pct_gdp": ["cia_factbook"],
    "external_debt_usd": ["gfp_2026"], "fx_gold_usd": ["gfp_2026"],
    # resources
    "oil_production_bbl_day": ["wiki_oil_jan2026", "gfp_2026", "cia_factbook"],
    "oil_consumption_bbl_day": ["gfp_2026"], "oil_reserves_bbl": ["gfp_2026", "cia_factbook"],
    "gas_production_m3": ["gfp_2026"], "gas_reserves_m3": ["gfp_2026"],
    "coal_production_t": ["wiki_ei_coal", "gfp_2026", "cia_factbook"],
    "coal_consumption_t": ["gfp_2026"], "coal_reserves_t": ["gfp_2026", "cia_factbook"],
    "steel_crude_t": ["wiki_worldsteel"], "aluminium_primary_t": ["wiki_usgs_minerals"], "bauxite_t": ["wiki_usgs_minerals"],
    "nickel_mine_t": ["wiki_usgs_minerals"], "iron_ore_usable_t": ["wiki_usgs_minerals"],
    "chromite_t": ["usgs_mcs2025"], "tungsten_mine_t": ["usgs_mcs2025"], "natural_rubber_t": ["analyst_estimate"],
    "rice_paddy_t": ["wiki_faostat_rice"],
    # energy
    "electricity_total_twh": ["wiki_electricity"], "electricity_coal_twh": ["wiki_electricity"],
    "electricity_gas_twh": ["wiki_electricity"], "electricity_nuclear_twh": ["wiki_electricity"],
    "electricity_hydro_twh": ["wiki_electricity"], "electricity_wind_twh": ["wiki_electricity"],
    "electricity_solar_twh": ["wiki_electricity"],
    "electricity_capacity_kw": ["cia_factbook"],
    "nuclear_reactors_operating": ["wiki_iaea_pris"], "nuclear_reactors_building": ["wiki_iaea_pris"],
    "nuclear_capacity_mw": ["wiki_iaea_pris"],
    # infrastructure / geography
    "roadways_km": ["gfp_2026", "cia_factbook"], "railways_km": ["gfp_2026", "cia_factbook"],
    "waterways_km": ["gfp_2026", "cia_factbook"], "ports": ["gfp_2026", "cia_factbook"],
    "airports": ["gfp_2026", "cia_factbook"], "internet_pct": ["gfp_2026"],
    "land_area_km2": ["gfp_2026"], "coastline_km": ["gfp_2026"], "borders_km": ["gfp_2026"],
    # comparative index
    "gfp_rank": ["gfp_2026"], "pwrindx": ["gfp_2026"],
}


def load_long():
    by = defaultdict(lambda: defaultdict(list))   # iso -> field -> [rows]
    for fn in ("gfp_2026_long.csv", "factbook_2025.csv", "wikipedia_tables.csv", "usgs_mcs2025.csv"):
        for r in csv.DictReader(open(os.path.join(EXT, fn), encoding="utf-8")):
            fam = r["source_id"].split("@")[0]
            if fam.startswith("usgs_mcs2025"):
                fam = "usgs_mcs2025"
            by[r["iso3"]][r["field"]].append(dict(r, family=fam))
    for line in open(os.path.join(DATA, "curated", "natural_rubber_2023.csv"), encoding="utf-8"):
        if line.startswith("#") or line.startswith("iso3"):
            continue
        iso, v, unit, year, conf = line.strip().split(",")
        by[iso]["natural_rubber_t"].append(dict(iso3=iso, field="natural_rubber_t", value=v, unit=unit, year=year,
                                                source_id="analyst_estimate:data/curated/natural_rubber_2023.csv",
                                                family="analyst_estimate"))
    return by


def _year(y):
    import re
    m = re.search(r"(19|20)\d\d", str(y or ""))
    return int(m.group(0)) if m else None


def pick(rows_by_field, field):
    for spec in FIELD_SOURCES[field]:
        fam, _, alt = spec.partition(":")
        cands = [r for r in rows_by_field.get(alt or field, []) if r["family"] == fam and r["value"] not in ("", None)]
        if cands:
            cands.sort(key=lambda r: str(r["year"]), reverse=True)   # newest reference year first
            r = cands[0]
            v = float(r["value"])
            return dict(value=int(v) if v.is_integer() else v, unit=r["unit"], reference_year=_year(r["year"]),
                        source=r["source_id"], confidence=CONF.get(fam, "unknown"), layer="observed",
                        notes=f"field {alt} reinterpreted" if alt else "")
    return dict(value=None, unit=None, reference_year=None, source=None, confidence="missing", layer="observed", notes="")


def main():
    by = load_long()
    gj = json.load(open(os.path.join(RAW, "naturalearth", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
    ne = {}
    for f in gj["features"]:
        p = f["properties"]
        iso = "SOL_SOMALILAND" if p["ADM0_A3"] == "SOL" else p["ADM0_A3"]
        ne[iso] = p
    gov = {r["iso3"]: r for r in csv.DictReader(open(os.path.join(EXT, "factbook_government.csv"), encoding="utf-8"))}
    universe = set(registry.ISO_TAG) | {i for i, p in ne.items() if p["TYPE"] in ("Sovereign country", "Country", "Sovereignty", "Disputed", "Indeterminate")}
    records = []
    for iso in sorted(universe):
        p = ne.get(iso, {})
        if p.get("TYPE") == "Dependency" and iso not in registry.ISO_TAG:
            continue
        g = gov.get(iso, {})
        cls = registry.classify(iso, p.get("TYPE"))
        if p.get("TYPE") == "Country" and p.get("SOV_A3", "").endswith("1") and iso not in registry.ISO_TAG:
            cls = "dependency"
        tag = registry.ISO_TAG.get(iso)
        rec = dict(iso3=iso, tag=tag, name=p.get("NAME") or g.get("short_name") or iso,
                   official_name=g.get("long_name") or p.get("FORMAL_EN"), classification=cls,
                   sovereign_iso3=registry.NE_SOV.get(p.get("SOV_A3"), iso) if cls == "dependency" else iso,
                   represented_in_game=bool(tag), government_type=g.get("government_type") or None,
                   capital=dict(name=g.get("capital") or None, lat=float(g["lat"]) if g.get("lat") else None,
                                lon=float(g["lon"]) if g.get("lon") else None, source="cia_factbook" if g else None),
                   quantities={f: pick(by.get(iso, {}), f) for f in FIELD_SOURCES})
        records.append(rec)
    os.makedirs(NORMALIZED, exist_ok=True)
    json.dump(dict(layer="observed", description="Real-world baseline; see docs/data-dictionary/world-data-schema.md",
                   countries=records), open(os.path.join(NORMALIZED, "world_observed.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    fields = list(FIELD_SOURCES)
    with open(os.path.join(NORMALIZED, "world_observed_wide.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["iso3", "tag", "name", "classification", "capital"] + fields)
        for r in records:
            w.writerow([r["iso3"], r["tag"] or "", r["name"], r["classification"], r["capital"]["name"] or ""] +
                       ["" if r["quantities"][k]["value"] is None else r["quantities"][k]["value"] for k in fields])
    # coverage
    rep = {"countries": len(records), "by_classification": defaultdict(int), "represented_in_game": 0, "field_coverage": {}}
    for r in records:
        rep["by_classification"][r["classification"]] += 1
        rep["represented_in_game"] += r["represented_in_game"]
    sov = [r for r in records if r["classification"] in ("sovereign_un", "sovereign_observer", "partially_recognised")]
    rep["sovereign_or_partial"] = len(sov)
    for k in fields:
        rep["field_coverage"][k] = f"{sum(1 for r in sov if r['quantities'][k]['value'] is not None)}/{len(sov)}"
    rep["missing_tag_sovereigns"] = sorted(r["iso3"] for r in sov if not r["tag"])
    os.makedirs(os.path.join(REPORTS, "validation"), exist_ok=True)
    json.dump(rep, open(os.path.join(REPORTS, "validation", "world_db_coverage.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "field_coverage"}, indent=0))
    print({k: rep["field_coverage"][k] for k in ("population", "active_personnel", "tanks", "steel_crude_t", "gdp_ppp_usd",
                                                 "oil_production_bbl_day", "coal_production_t", "roadways_km", "nuclear_warheads_stockpile")})


if __name__ == "__main__":
    main()
