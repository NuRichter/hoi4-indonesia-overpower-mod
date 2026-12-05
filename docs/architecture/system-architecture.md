# System Architecture: Perang2029 ("Operation Garuda")

## 1. Assessment of the inherited architecture (Milestone A)

The inherited project (one session, 2026-11-21) is a **generator-driven mod**: Python scripts in `tools/`
write almost all of `Perang2029/`. That decision is sound and is kept. Its weaknesses:

| # | Finding | Consequence |
|---|---|---|
| A1 | Source data is spread over Python literals (`tools/world_data.py`: populations, factory counts, OOB sizes) and `reference/*.csv`, without units, dates or provenance | Values cannot be audited or regenerated from sources; "real" and "HOI4-scaled" numbers are mixed |
| A2 | Numbers were deliberately **scaled to HOI4 balance** (docstring of `world_data.py`), e.g. nukes "kept small so the AI does not destroy the world", USA 4,109 planes vs 13,032 real | Contradicts the real-scale requirement |
| A3 | Raw downloads, extracted engine references, test reports and datasets share `downloads/` and `reference/` | No separation of raw vs normalized vs generated data |
| A4 | Vanilla suppression by copying 108 vanilla event files (404,855 lines) with an injected trigger, plus emptied decision/AI files | Large override surface; every HOI4 patch can break it; produces ~120 "invalid decision" errors |
| A5 | Test harness patched the runtime mod in place and counted history-execution dates as simulated days | False "ok" results (see `docs/testing/baseline-report.md`) |
| A6 | No validation of GUI components (music station GUI missing, engine warns of crash) | Static validator reported 0 problems while the game logged crash warnings |
| A7 | State/city names left at 1936 values; 5 sovereign states missing; Suriname still Dutch; Kurils Japanese | "Modern world" incomplete |
| A8 | No version control | No rollback (fixed: git baseline `3f992e7`) |

Working components preserved: country history/OOB generators, Indonesia focus tree (67 focuses), story events,
war-economy tiers, equipment designer (`tools/designs.py`), leader portraits pipeline, music station data,
vanilla-content neutralisation (until replaced).

## 2. Target architecture

```text
Mod Indonesia Overpower/            (workspace, git repository)
├── Perang2029/                     HOI4 RUNTIME ONLY (generated + hand-maintained script); what the game loads
├── data/
│   ├── raw/<source>/               downloaded originals (GFP HTML, Factbook JSON, Natural Earth, GeoNames, OWID, Wikipedia)
│   ├── extracted/                  one CSV per source, parsed 1:1 from raw (no judgement)
│   ├── normalized/                 canonical world database (country registry, quantities with provenance, geo)
│   ├── scenarios/                  scenario layers: observed_2026, projection_2029, user scenario (Indonesia 2029)
│   ├── schemas/                    JSON Schemas for the above
│   ├── engine/                     facts extracted from the installed game (equipment, techs, script docs)
│   └── provenance/                 source_register.json (URL, date, licence, SHA-256)
├── tools/
│   ├── p29/                        new package: paths, fetchers, data engine, geo engine, generators, harness, audit
│   ├── *.py                        legacy generators (kept until replaced; documented in build-guide.md)
│   └── .venv/                      isolated Python environment (not committed)
├── tests/                          static / integration / simulation / performance test definitions
├── reports/                        validation/ is committed; test runs, sessions and logs stay local
├── assets/                         source images (JPG/PNG) + manifests; runtime DDS is generated into Perang2029/gfx
├── docs/                           architecture, data dictionary, testing, development, ADRs
├── president/                      the president's photo and name (personal files stay local)
└── build/                          disposable build products (test overlay mod); not committed
```

Rules:
1. The game receives only `Perang2029/`. Nothing in `data/`, `reports/`, `tools/` is referenced by the game.
2. Every generated runtime file carries a header comment naming its generator.
3. Real quantities live in `data/normalized` + `data/scenarios`; the **engine compatibility layer**
   (`tools/p29/engine_map.py`) converts them to native HOI4 representations and records each conversion.
4. Tests never write into `Perang2029/`.

## 3. Data flow

See `data-flow.md`. Summary:

```text
raw sources ──extract──> data/extracted ──normalize+provenance──> data/normalized (layer A: observed)
                                                         │
                         data/scenarios (layer B: projections 2029, Indonesia user scenario)
                                                         │
                                         engine compatibility layer (documented conversions)
                                                         │
                              Perang2029/history, common, localisation, gfx  (runtime)
                                                         │
                                    HOI4 simulation (layer C: game state, read back through probes)
```

## 4. Quantity model

See `docs/data-dictionary/world-data-schema.md` and ADR-003. Native HOI4 counters are used **1:1** where the
engine counts physical items (people, small arms after the battalion patch, tanks, vehicles, guns, aircraft,
ships, missiles, nuclear warheads). Where the engine is abstract (factories, resources, fuel, ammunition, food,
water) the real value is stored in a scaled variable and the native value is a documented conversion.
