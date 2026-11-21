"""Extract every raw source into long-format tables: data/extracted/<source>.csv

Columns: iso3, field, value, unit, year, source_id, raw_name
No judgement is applied here (no gap filling, no projections). Unresolved country names are listed in
data/extracted/_unresolved.json so they can be added to p29/names.py.

Usage: tools/.venv/Scripts/python.exe tools/p29/extract_all.py
"""
import csv
import glob
import io
import json
import math
import os
import re
import sys

import pandas as pd
from bs4 import BeautifulSoup
from pypdf import PdfReader

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import DATA, RAW  # noqa: E402
from p29 import names  # noqa: E402

EXT = os.path.join(DATA, "extracted")
WIKI = os.path.join(RAW, "wikipedia")
UNRESOLVED = {}
COLS = ["iso3", "field", "value", "unit", "year", "source_id", "raw_name"]


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return None if (isinstance(v, float) and math.isnan(v)) else float(v)
    s = re.sub(r"\[[^\]]*\]", "", str(v)).replace(",", "").replace("−", "-").strip()
    if s in ("", "-", "—", "–", "NA", "N/A", "nan", "�"):
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


def resolve(raw, source):
    iso = names.iso3(raw)
    if not iso:
        n = names.norm(raw)
        if n and n not in ("world", "world total", "other countries", "others", "other", "total", "european union", "eu"):
            UNRESOLVED.setdefault(source, set()).add(str(raw)[:60])
    return iso


def write(source, rows):
    os.makedirs(EXT, exist_ok=True)
    with open(os.path.join(EXT, f"{source}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLS})
    print(f"{source}: {len(rows)} rows")


def wiki_table(fn, i):
    html = open(os.path.join(WIKI, fn), encoding="utf-8").read()
    t = pd.read_html(io.StringIO(html))[i]
    t.columns = [" | ".join(str(x) for x in c) if isinstance(c, tuple) else str(c) for c in t.columns]
    return t


def wiki_rev(fn):
    m = os.path.join(WIKI, fn + ".meta.json")
    return json.load(open(m))["revid"] if os.path.exists(m) else None


def col(t, *subs):
    for c in t.columns:
        if all(s.lower() in c.lower() for s in subs):
            return c
    raise KeyError(subs)


# ------------------------------------------------------------------------------------------- GFP
def gfp():
    p = os.path.join(EXT, "gfp_2026.csv")
    units = {"population": "persons", "available_manpower": "persons", "fit_for_service": "persons",
             "reaching_mil_age": "persons/yr", "total_personnel": "persons", "active_personnel": "persons",
             "reserve_personnel": "persons", "paramilitary": "persons", "airforce_personnel": "persons",
             "army_personnel": "persons", "navy_personnel": "persons", "yearly_mobilization": "persons/yr",
             "naval_tonnage": "tonnes", "oil_production_bbl_day": "bbl/day", "oil_consumption_bbl_day": "bbl/day",
             "oil_reserves_bbl": "bbl", "gas_production_m3": "m3/yr", "gas_consumption_m3": "m3/yr",
             "gas_reserves_m3": "m3", "coal_production_t": "t/yr", "coal_consumption_t": "t/yr",
             "coal_reserves_t": "t", "internet_pct": "percent", "labor_force": "persons", "ports": "ports",
             "airports": "airports", "roadways_km": "km", "railways_km": "km", "waterways_km": "km",
             "ppp_usd": "USD", "fx_gold_usd": "USD", "defense_budget_usd": "USD/yr", "external_debt_usd": "USD",
             "land_area_km2": "km2", "coastline_km": "km", "borders_km": "km", "merchant_marine": "vessels",
             "gfp_rank": "rank", "pwrindx": "index"}
    rows = []
    for r in csv.DictReader(open(p, encoding="utf-8")):
        iso = names.iso_of_tag(r["tag"])
        if iso is None:
            UNRESOLVED.setdefault("gfp_2026", set()).add(r["gfp_id"])
            continue
        for k, v in r.items():
            if k in ("gfp_id", "tag") or v in ("", None):
                continue
            rows.append(dict(iso3=iso, field=k, value=v, unit=units.get(k, "count"), year=2026,
                             source_id="gfp_2026", raw_name=r["gfp_id"]))
    write("gfp_2026_long", rows)


# --------------------------------------------------------------------------------------- Factbook
NUM_UNIT = re.compile(r"\$?(-?[\d,]+(?:\.\d+)?)\s*(trillion|billion|million|thousand)?", re.I)
MULT = {"trillion": 1e12, "billion": 1e9, "million": 1e6, "thousand": 1e3, None: 1}


def fb_num(txt):
    if not txt:
        return None, None
    m = NUM_UNIT.search(txt)
    if not m:
        return None, None
    v = float(m.group(1).replace(",", "")) * MULT[(m.group(2) or "").lower() or None]
    y = re.search(r"\((\d{4})", txt)
    return v, (int(y.group(1)) if y else None)


def fb_get(d, *path):
    x = d
    for p in path:
        if not isinstance(x, dict):
            return None
        x = x.get(p)
    if isinstance(x, dict):
        x = x.get("text")
    return x


def dms(txt):
    m = re.match(r"\s*(\d+)\s+(\d+)\s*([NS]),\s*(\d+)\s+(\d+)\s*([EW])", txt or "")
    if not m:
        return None, None
    lat = int(m.group(1)) + int(m.group(2)) / 60
    lon = int(m.group(4)) + int(m.group(5)) / 60
    return (-lat if m.group(3) == "S" else lat), (-lon if m.group(6) == "W" else lon)


def factbook():
    gj = json.load(open(os.path.join(RAW, "naturalearth", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
    fips = {f["properties"]["FIPS_10"].lower(): f["properties"]["ADM0_A3"] for f in gj["features"]
            if f["properties"].get("FIPS_10") not in (None, "-99")}
    rows, caps = [], []
    for p in glob.glob(os.path.join(RAW, "factbook", "*", "*.json")):
        code = os.path.splitext(os.path.basename(p))[0]
        if "meta" in p or code.startswith("_"):
            continue
        d = json.load(open(p, encoding="utf-8"))
        short = fb_get(d, "Government", "Country name", "conventional short form") or ""
        iso = fips.get(code) or resolve(short, "factbook")
        if iso == "SOL":
            iso = "SOL_SOMALILAND"
        if not iso:
            continue

        def add(field, path, unit, conv=None):
            v, y = fb_num(fb_get(d, *path))
            if v is not None:
                rows.append(dict(iso3=iso, field=field, value=conv(v) if conv else v, unit=unit, year=y or "",
                                 source_id="cia_factbook", raw_name=short))
        add("population", ("People and Society", "Population", "total"), "persons")
        add("population_male", ("People and Society", "Population", "male"), "persons")
        add("population_female", ("People and Society", "Population", "female"), "persons")
        gdp = (d.get("Economy") or {}).get("Real GDP (purchasing power parity)") or {}
        for k in sorted(gdp):
            if k.startswith("Real GDP"):
                v, y = fb_num(fb_get(gdp, k))
                if v:
                    rows.append(dict(iso3=iso, field="gdp_ppp_usd_2021", value=v, unit="USD (2021 dollars)", year=y or "",
                                     source_id="cia_factbook", raw_name=short))
                break
        add("gdp_official_usd", ("Economy", "GDP (official exchange rate)"), "USD")
        add("labor_force", ("Economy", "Labor force"), "persons")
        add("railways_km", ("Transportation", "Railways", "total"), "km")
        add("roadways_km", ("Transportation", "Roadways", "total"), "km")
        add("waterways_km", ("Transportation", "Waterways"), "km")
        add("airports", ("Transportation", "Airports"), "airports")
        add("ports", ("Transportation", "Ports", "total ports"), "ports")
        add("electricity_capacity_kw", ("Energy", "Electricity", "installed generating capacity"), "kW")
        add("electricity_consumption_kwh", ("Energy", "Electricity", "consumption"), "kWh/yr")
        add("coal_production_t", ("Energy", "Coal", "production"), "t/yr")
        add("coal_reserves_t", ("Energy", "Coal", "proven reserves"), "t")
        add("oil_production_bbl_day", ("Energy", "Petroleum", "total petroleum production"), "bbl/day")
        add("oil_reserves_bbl", ("Energy", "Petroleum", "crude oil estimated reserves"), "bbl")
        mx = (d.get("Military and Security") or {}).get("Military expenditures") or {}
        for k in sorted(mx, reverse=True):
            v, y = fb_num(fb_get(mx, k))
            if v is not None:
                rows.append(dict(iso3=iso, field="military_expenditure_pct_gdp", value=v, unit="percent of GDP",
                                 year=y or "", source_id="cia_factbook", raw_name=short))
                break
        pers = fb_get(d, "Military and Security", "Military and security service personnel strengths")
        if pers:
            m = re.search(r"([\d,]{3,})\s+(?:active|total|personnel|military|troops|armed)", pers.replace("approximately ", ""))
            if m:
                rows.append(dict(iso3=iso, field="active_personnel", value=float(m.group(1).replace(",", "")),
                                 unit="persons", year=(re.search(r"\((\d{4})\)", pers) or [None, ""])[1],
                                 source_id="cia_factbook", raw_name=short))
        cap = fb_get(d, "Government", "Capital", "name")
        lat, lon = dms(fb_get(d, "Government", "Capital", "geographic coordinates"))
        caps.append(dict(iso3=iso, capital=(cap or "").split(";")[0].strip(), lat=lat, lon=lon,
                         long_name=fb_get(d, "Government", "Country name", "conventional long form") or "",
                         short_name=short, government_type=fb_get(d, "Government", "Government type") or ""))
    write("factbook_2025", rows)
    with open(os.path.join(EXT, "factbook_government.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(caps[0]))
        w.writeheader()
        w.writerows(caps)


# -------------------------------------------------------------------------------------- Wikipedia
def wiki():
    rows = []

    def emit(fn, i, name_col, specs, source_id):
        t = wiki_table(fn, i)
        rev = wiki_rev(fn)
        nc = col(t, name_col)
        for _, r in t.iterrows():
            raw = r[nc]
            iso = resolve(raw, source_id)
            if not iso:
                continue
            for field, c, unit, year, mult in specs:
                v = num(r[c] if c in t.columns else None)
                if v is not None:
                    rows.append(dict(iso3=iso, field=field, value=v * mult, unit=unit,
                                     year=year if not callable(year) else year(r), source_id=f"{source_id}@{rev}",
                                     raw_name=str(raw)[:60]))
        return t

    t = wiki_table("List_of_countries_by_steel_production.html", 0)
    emit("List_of_countries_by_steel_production.html", 0, "Country", [
        ("steel_crude_t", col(t, "2025"), "t/yr", 2025, 1e6), ("steel_crude_t", col(t, "2024"), "t/yr", 2024, 1e6)],
        "wiki_worldsteel")
    t = wiki_table("List_of_countries_by_aluminium_production.html", 4)
    emit("List_of_countries_by_aluminium_production.html", 4, "Country", [
        ("aluminium_primary_t", col(t, "Primary aluminium"), "t/yr", 2024, 1e3),
        ("bauxite_t", col(t, "Bauxite", "Production"), "t/yr", 2024, 1e3)], "wiki_usgs_minerals")
    t = wiki_table("List_of_countries_by_aluminium_production.html", 8)
    emit("List_of_countries_by_aluminium_production.html", 8, "Country", [
        ("nickel_mine_t", col(t, "Mine"), "t/yr", 2024, 1)], "wiki_usgs_minerals")
    t = wiki_table("List_of_countries_by_aluminium_production.html", 7)
    emit("List_of_countries_by_aluminium_production.html", 7, "Country", [
        ("iron_ore_usable_t", t.columns[1], "t/yr", 2023, 1e3)], "wiki_usgs_minerals")
    t = wiki_table("List_of_countries_by_coal_production.html", 0)
    emit("List_of_countries_by_coal_production.html", 0, "Country", [
        ("coal_production_t", col(t, "2024"), "t/yr", 2024, 1e6)], "wiki_ei_coal")
    t = wiki_table("List_of_countries_by_oil_production.html", 0)
    emit("List_of_countries_by_oil_production.html", 0, "Country", [
        ("oil_production_bbl_day", t.columns[1], "bbl/day", 2026, 1e3)], "wiki_oil_jan2026")
    t = wiki_table("List_of_countries_by_electricity_production.html", 0)
    yc = col(t, "Year")
    specs = [("electricity_total_twh", col(t, "Total"), "TWh/yr", lambda r: r[yc], 1)]
    for c in t.columns:
        if c.startswith("Fossil") or c.startswith("Renewables") or c.startswith("Nuclear"):
            key = c.split(" | ")[-1].lower().replace(" (twh)", "").replace(".", "")
            specs.append((f"electricity_{key}_twh", c, "TWh/yr", lambda r: r[yc], 1))
    emit("List_of_countries_by_electricity_production.html", 0, "Location", specs, "wiki_electricity")
    t = wiki_table("List_of_states_with_nuclear_weapons.html", 1)
    emit("List_of_states_with_nuclear_weapons.html", 1, "Country", [
        ("nuclear_warheads_stockpile", col(t, "Total"), "warheads", 2025, 1),
        ("nuclear_warheads_deployed", col(t, "Deployed"), "warheads", 2025, 1)], "wiki_sipri_nukes")
    t = wiki_table("Nuclear_power_by_country.html", 0)
    emit("Nuclear_power_by_country.html", 0, "Country", [
        ("nuclear_reactors_operating", col(t, "In use"), "reactors", 2025, 1),
        ("nuclear_reactors_building", col(t, "Being built"), "reactors", 2025, 1),
        ("nuclear_capacity_mw", col(t, "Capacity"), "MW", 2025, 1)], "wiki_iaea_pris")
    t = wiki_table("List_of_countries_by_number_of_military_and_paramilitary_personnel.html", 1)
    emit("List_of_countries_by_number_of_military_and_paramilitary_personnel.html", 1, "Country", [
        ("active_personnel", col(t, "Active"), "persons", 2025, 1),
        ("reserve_personnel", col(t, "Reserve"), "persons", 2025, 1),
        ("paramilitary", col(t, "Paramilitary"), "persons", 2025, 1)], "wiki_iiss_personnel")
    t = wiki_table("List_of_countries_by_GDP_PPP.html", 1)
    emit("List_of_countries_by_GDP_PPP.html", 1, "Country", [
        ("gdp_ppp_usd", col(t, "IMF"), "USD (current intl $)", 2026, 1e6)], "wiki_imf_weo")
    t = wiki_table("List_of_countries_by_GDP_nominal.html", 2)
    emit("List_of_countries_by_GDP_nominal.html", 2, "Country", [
        ("gdp_nominal_usd", col(t, "IMF"), "USD", 2026, 1e6)], "wiki_imf_weo")
    t = wiki_table("List_of_countries_by_military_expenditures.html", 1)
    emit("List_of_countries_by_military_expenditures.html", 1, "Country", [
        ("military_expenditure_usd", col(t, "Spending"), "USD/yr", 2025, 1e9)], "wiki_sipri_milex")
    t = wiki_table("List_of_countries_by_rice_production.html", 0)
    emit("List_of_countries_by_rice_production.html", 0, "Country", [
        ("rice_paddy_t", col(t, "Rice production"), "t/yr", 2023, 1)], "wiki_faostat_rice")
    write("wikipedia_tables", rows)


# ------------------------------------------------------------------------------------------- USGS
def usgs():
    rows = []
    for mineral, field, unit, mult in (("tungsten", "tungsten_mine_t", "t W content/yr", 1),
                                       ("chromium", "chromite_t", "t gross weight/yr", 1e3)):
        txt = "\n".join(pg.extract_text() for pg in PdfReader(os.path.join(RAW, "usgs", f"mcs2025-{mineral}.pdf")).pages)
        i = txt.find("World Mine Production")
        block = txt[i:i + 1500].split("World Resources")[0]
        for line in block.splitlines():
            m = re.match(r"\s*([A-Za-z ,.]+?)\s+([\d,]+|\S)\s+([\d,]+)\s", line + " ")
            if not m:
                continue
            raw = m.group(1).strip()
            # USGS marks estimates with a trailing 'e' glued to the name (e.g. 'Indiae')
            if not names.iso3(raw) and raw.endswith("e") and names.iso3(raw[:-1]):
                raw = raw[:-1]
            if raw.lower().startswith(("world", "other", "united states")) and "united states" not in raw.lower():
                continue
            raw = {"Korea, North": "North Korea"}.get(raw, raw)
            iso = resolve(raw, "usgs_mcs2025")
            v = num(m.group(3))
            if iso and v is not None:
                rows.append(dict(iso3=iso, field=field, value=v * mult, unit=unit, year=2024,
                                 source_id=f"usgs_mcs2025_{mineral}", raw_name=raw))
    write("usgs_mcs2025", rows)


def main():
    gfp()
    factbook()
    wiki()
    usgs()
    json.dump({k: sorted(v) for k, v in UNRESOLVED.items()}, open(os.path.join(EXT, "_unresolved.json"), "w"), indent=1)
    print("unresolved:", {k: len(v) for k, v in UNRESOLVED.items()})


if __name__ == "__main__":
    main()
