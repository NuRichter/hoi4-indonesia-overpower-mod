# Architecture Decision Records

| ADR | Title | Status |
|---|---|---|
| [001](#adr-001-tests-use-an-overlay-mod) | Tests use an overlay mod, never patch the runtime mod | Accepted 2026-11-21 |
| [002](#adr-002-three-data-layers) | Three data layers: observed, scenario/projection, simulation | Accepted |
| [003](#adr-003-real-scale-quantity-policy) | Real-scale quantity policy and engine compatibility layer | Accepted |
| [004](#adr-004-map-strategy) | Keep vanilla province geometry; modern borders by province/state reassignment | Accepted |
| [005](#adr-005-vanilla-content-suppression) | Vanilla content suppression (copied event files) kept short-term | Accepted, to revisit |
| [006](#adr-006-tooling-layout) | New tooling in `tools/p29` with isolated venv; legacy generators kept until replaced | Accepted |
| [007](#adr-007-indonesia-nuclear-arsenal) | Indonesia nuclear arsenal is a configurable scenario parameter, default 0 | Accepted |

## ADR-001 Tests use an overlay mod
**Context** The old harness rewrote `Perang2029/common/bookmarks/p29_bookmarks.txt` and wrote a hook into
`common/on_actions`; a harness crash would ship a modified mod. **Decision** `tools/p29/harness.py` generates
`build/test_overlay/` (descriptor `dependencies = { "Perang 2029: Bangkitnya Nusantara" }`) holding the single test
bookmark and probe on_actions, registers `mod/p29_test_overlay.mod`, and restores `dlc_load.json` in `finally`.
**Consequence** The runtime mod is read-only for tests; tests are reproducible.

## ADR-002 Three data layers
A = observed real-world baseline (dated, sourced). B = projections and user scenario (explicitly labelled
`projection` or `scenario_assumption`). C = simulated state (read from the game via probes / save files, never
written back into A or B). Missing values are `null` with a confidence label, never 0.

## ADR-003 Real-scale quantity policy
1. **Counted items are 1:1.** 1 equipment unit = 1 rifle / tank / vehicle / gun / aircraft / missile; 1 ship = 1 hull;
   1 manpower = 1 person; 1 HOI4 nuke = 1 warhead. Infantry-type battalions are patched so that 1,000 soldiers need
   1,000 small arms (vanilla: 100).
2. **Money anchor.** 1 IC = US$1 million (2026 USD) of production value. Equipment `build_cost_ic` is set from
   documented unit prices. A powered military factory (4.5 IC/day) therefore represents ≈US$1.6 billion/year of
   output at 100 % efficiency; factory counts per country are derived from documented defence-industrial output,
   not chosen for balance. Indonesia's scenario factory buildings are mapped 1:1 to buildings.
3. **Resources in real units.** oil: 1 unit = 1,000 bbl/day; steel: 1 unit = 50,000 t/yr; aluminium: 10,000 t/yr;
   chromium (ore): 50,000 t/yr; tungsten: 500 t/yr; rubber: 10,000 t/yr; coal: 1,000,000 t/yr.
   Resource `cic` trade costs are re-derived from 2024–2026 commodity prices.
4. **Abstract stocks as scaled variables.** Ammunition, food, water, fuel reserves, workforce, satellites etc. are
   variables with a stated unit (e.g. `p29_ammo_small_m` = millions of rounds); variables stay below the engine's
   fixed-point limit (≈2.1 million).
5. Every conversion is listed in `docs/data-dictionary/WORLD_DATA_SCHEMA.md` §Engine mapping.

## ADR-004 Map strategy
Calibration (841 anchors, LOO median 40 km) shows the vanilla province mesh agrees with modern de-facto borders
for 97.6 % of land provinces under the inherited state assignment. Remaining errors are fixable by reassigning
provinces between states and adding new states (history/states only; `provinces.bmp`, `definition.csv`,
adjacencies and strategic regions stay vanilla). Bitmap editing is not needed and is avoided.

## ADR-005 Vanilla content suppression
The inherited approach (copy every vanilla event file, add `NOT = { has_global_flag = p29_modern_world }`) works
but creates 404,855 lines of override. Kept until a narrower mechanism (on_action override + decision category
`allowed`) is proven in tests; tracked as ISSUE-010.

## ADR-006 Tooling layout
`tools/p29/` (package, imports paths from `p29/paths.py`) + `tools/.venv`. Legacy `tools/*.py` stay runnable and are
migrated one by one; BUILD_GUIDE lists the authoritative order.

## ADR-007 Indonesia nuclear arsenal
The user scenario specifies 131,000 **conventional** ICBMs (3–25 kt TNT-equivalent, non-nuclear) and does not quantify
nuclear warheads. The dataset stores `nuclear_warheads = null (unspecified)`; the runtime parameter
`P29_INS_NUCLEAR_WARHEADS` defaults to **0** and can be set in `data/scenarios/indonesia_2029.yaml`.
Conventional ICBMs are modelled as ballistic-missile equipment, never as HOI4 nukes.
