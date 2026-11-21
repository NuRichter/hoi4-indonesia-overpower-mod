# World Data Schema and Engine Mapping

## 1. Layers (ADR-002)

| Layer | File | Content | Label |
|---|---|---|---|
| A observed | `data/normalized/world_observed.json` | real-world baseline, one record per country | `layer: observed` |
| B scenario/projection | `data/scenarios/indonesia_2029.yaml`, `projection_2029.yaml`, `mobilization.yaml` | user scenario (fictional) and projections | `scenario_assumption` / `projection` |
| engine targets | `data/normalized/engine_targets.json` | native HOI4 values derived from A+B, each with rule id | `rule` |
| C simulation | `reports/simulation/*.json` (probe logs) | state read back from the running game | never written to A/B |

## 2. Country record (`world_observed.json → countries[]`)

| Field | Type | Meaning |
|---|---|---|
| `iso3` | str | ISO 3166-1 alpha-3 (Natural Earth `ADM0_A3`; `KOS` Kosovo, `SOL_SOMALILAND`) |
| `tag` | str/null | HOI4 tag; null = not represented on the vanilla province map |
| `name`, `official_name` | str | Natural Earth short name; CIA Factbook conventional long form |
| `classification` | enum | `sovereign_un`, `sovereign_observer`, `partially_recognised`, `dependency`, `aggregate`, `disputed_area` |
| `sovereign_iso3` | str | sovereign for dependencies |
| `represented_in_game` | bool | has a tag |
| `government_type` | str | CIA Factbook |
| `capital` | obj | `name`, `lat`, `lon`, `source` |
| `quantities.<field>` | obj | `value`, `unit`, `reference_year`, `source`, `confidence`, `layer`, `notes` |

`value = null` with `confidence = missing` means no source had the field. Producer lists (steel, minerals)
omit non-producers: the DB keeps `null`, the engine layer applies rule R2 (zero).

Coverage (2026-11-22, 194 sovereign/partially recognised entities): population 191, active personnel 178,
equipment inventories 145 (GFP), GDP PPP 189, oil 154, coal 148, roads 145, nuclear warheads 9 (all nuclear states).
Full table: `reports/validation/world_db_coverage.json`.

## 3. Fields and units

| Field | Unit | Primary source (precedence) |
|---|---|---|
| population | persons | GFP 2026 → CIA Factbook 2025 |
| active_personnel / reserve_personnel / paramilitary | persons | GFP 2026 → IISS-based Wikipedia table (2025) → Factbook |
| army/navy/airforce_personnel | persons | GFP 2026 |
| tanks, armored_vehicles, sp_artillery, towed_artillery, mlrs | count | GFP 2026 |
| fighters, attack_aircraft, transports, trainers, special_mission, tankers, helicopters, attack_helicopters | airframes | GFP 2026 |
| aircraft_carriers … mine_warfare, merchant_marine | hulls | GFP 2026 |
| nuclear_warheads_stockpile / _deployed | warheads | SIPRI 2025 (Wikipedia table rev. 1386301986) |
| gdp_ppp_usd / gdp_nominal_usd | USD | IMF WEO 2026 (Wikipedia rev.) → GFP → Factbook |
| military_expenditure_usd | USD/yr | SIPRI 2025 (top 40) → GFP defence budget |
| oil_production_bbl_day | bbl/day | Jan-2026 table → GFP → Factbook |
| coal_production_t | t/yr | Energy Institute 2024 → GFP → Factbook |
| steel_crude_t | t/yr | worldsteel 2025 (2024 fallback) |
| aluminium_primary_t, bauxite_t, nickel_mine_t, iron_ore_usable_t | t/yr | USGS via Wikipedia "Lists of countries by mineral production" |
| chromite_t, tungsten_mine_t | t/yr | USGS Mineral Commodity Summaries 2025 (PDF, parsed) |
| natural_rubber_t | t/yr | **analyst estimate, confidence low** (`data/curated/natural_rubber_2023.csv`; FAOSTAT API unavailable) |
| electricity_*_twh | TWh/yr | Ember/EI via Wikipedia (2024–2025) |
| nuclear_reactors_operating / _building, nuclear_capacity_mw | count / MW | IAEA PRIS via Wikipedia |
| roadways_km, railways_km, waterways_km, ports, airports | km / count | GFP 2026 → Factbook |

Every raw file is registered in `data/provenance/source_register.json`; Wikipedia values carry the revision id
in `source` (`wiki_worldsteel@1382704044`).

## 4. Engine mapping (ADR-003, `data/scenarios/engine_conversion.yaml`)

| Real quantity | Native HOI4 representation | Rule | Notes |
|---|---|---|---|
| population | state `manpower` | observed / B_projection_pop | distributed over states by vanilla population weights |
| active ground forces | divisions (≈12,000 manpower each) | P1 | active − navy − air force personnel |
| navy / air force personnel | ship and aircraft crews (native `manpower` of hulls/airframes) | — | not double-counted in divisions |
| mobilised share | conscription law | P2 | (active+reserve+paramilitary)/population |
| tanks, IFV/APC, guns, MLRS | equipment 1:1 (deployed + stockpile) | Q1 | stockpile = total − deployed |
| small arms | `infantry_equipment` 1:1 | Q3 | battalion need patched 100 → 1,000; total = 1.5 × (active+reserve) estimate |
| trucks | `motorized_equipment` | Q4 | 60 per 1,000 personnel (estimate) |
| missing inventories | fallback ratios per 1,000 active | Q2 | flagged `Q2_fallback` |
| aircraft | air wings 1:1 | Q1 | helicopters = `helicopter_equipment` (land) 1:1 |
| ships | hulls 1:1 | Q1 | patrol & mine-warfare vessels included (performance measured) |
| merchant marine | convoys 1:1 | Q1 | |
| nuclear warheads | HOI4 nukes 1:1 | Q1 | Indonesia: parameter, default 0 (ADR-007) |
| defence-industrial output | military factories | F1 | 1 IC = US$1 M; 1 factory ≈ US$1.64 bn/yr at full efficiency |
| GDP (PPP) | civilian factories | F2 | 1 factory per US$60 bn PPP |
| naval + commercial shipbuilding | dockyards | F3 | Clarksons 2024 shares (approx.) |
| oil, steel, aluminium, chromite, tungsten, rubber, coal | state resources in real units | R1/R2 | 1 unit = 1,000 bbl/day; 50 kt; 10 kt; 50 kt; 500 t; 10 kt; 1 Mt per year |
| electricity mix | `factory_energy_consumption` dynamic modifier | E1 | −(1 − coal share) |
| road / rail density | infrastructure / railway level | I1/I2 | km per km² thresholds |
| ammunition, food, water, fuel reserves, satellites, workforce | scaled script variables | V | Milestone F (units stated per variable) |
