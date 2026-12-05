# Engineering Changelog

## 2026-12-05: Official country names, licence, release 1.0.0

- Every mapped country now shows its official long name ("Federal Republic of Germany", "Kingdom of Saudi Arabia").
  The names had been generated since 2026-11-22 but another generator overwrote the file (ISSUE-058).
- New in-game test `N02_country_names_5d` reads the names back from a running game.
- The project is MIT licensed. Third-party photos, recordings and raw data keep their own terms (README, Licence).
- Contributor Covenant 2.1, contributing guide, security policy, issue forms and a pull request template in `.github/`.
- First public release, 1.0.0.

## 2026-11-21: Operation Garuda, Milestone A (forensic audit)

Changed / added (no runtime-mod files modified):
- Git repository initialised; baseline commit `3f992e7`; timestamped zip + SHA-256 manifest outside the workspace.
- `tools/.venv` isolated environment (numpy, scipy, shapely, Pillow, PyYAML, jsonschema, psutil, requests).
- `tools/p29/` package: `paths.py` (single path registry), `audit.py` (static forensic audit),
  `harness.py` (overlay-mod test harness with probes, speed/RAM measurement), `run_baseline.py`,
  `fetch_sources.py` (raw data + provenance register), `geo_engine.py` (map calibration, province → modern country),
  `registry.py` (ISO3 ↔ HOI4 tag registry seed).
- `tools/fetch_gfp.py`: Global Firepower 2026 extractor for all 145 countries; raw HTML moved to `data/raw/gfp_2026/`.
- Raw sources downloaded with provenance: Natural Earth admin-0/admin-1, GeoNames cities15000, OWID energy,
  CIA World Factbook (262 files), Wikipedia data tables (with revision ids).
- Docs: baseline-report.md, compatibility.md, system-architecture.md, issue-inventory.md, adr-index.md (ADR-001..007).

Tests run: static audit; in-game vanilla_1936 (150 d), mod_revolusi_2026 (65 d), mod_perang_2029 (64 d).
Known problems: see `docs/architecture/issue-inventory.md`.
Rollback: `git checkout 3f992e7 -- .`

## 2026-11-22: Milestones B-E

- B: workspace restructure (data/, assets/, reports/, archive/, docs/); reproducible rebuild verified.
- C: world database (194 sovereign/partial entities) with provenance; scenario layer (Indonesia 2029, mobilisation,
  projections); engine compatibility layer (`engine_map.py`, rule-tagged targets).
- D: real-scale runtime: OOB 1:1 for 171 countries (1,599 divisions, 6,505 ships, 20,942 deployed aircraft in 2026),
  stockpile = total − deployed, SIPRI warheads with 999 engine cap + reserve refill, US$-anchored equipment prices,
  small arms 1:1 (infantry need ×10), real resource units, energy-mix modifier, `MAX_SHARED_SLOTS = 400`.
- E: Suriname / South Sudan / Sakhalin-Kurils state fixes, 1,014 modern state names, 472 modern city names,
  new tags SSU (active), LES/SWZ (defined). New states and province moves disabled after crash bisection
  (map-architecture.md §3).

Tests: D_real_2026_60d (100 d/min, 1,780 error lines, no crash), D_real_2029_60d (89 d/min, 1,802 lines).
Known problems: unlock_trait_command spam (ISSUE-007); Indonesia 2029 not yet at canon factory counts (Milestone F).

## 2026-11-22: Milestones F-H (+ start of I)

- F: Indonesia 2029 canon layer (`gen_indonesia_2029.py`): reconciled 1:1 stockpiles, canon air/navy/factories,
  logistics & ammunition variables, nuclear parameter 0 enforced (reactors no longer breed bombs), limited conscription base.
- F: National Mobilisation Engine (`gen_mobilisation.py`, `mobilization.yaml`): pressure → tier → conscription
  controller; legacy war-economy conscription lever and the instant "80 juta" pool removed (one mobilisation system).
- Real crew complements for hulls/airframes: deployed Indonesian personnel 2.6 M vs canon 2.5 M active.
- G: strategic AI (6 personalities, 5 retaliation policies, response/ally events, expansion with reach limits,
  anti-hegemony coalition); Alternate Ending Engine (36 archetypes, single final, Earth Federation chain + flag).
- G: theatre statistics (Barat/Timur/Utara/Selatan/Maritim/Cadangan) from live game state.
- H: spectator launcher (`spectate.py`): overlay bookmark, full intel, console `fow`, optional recording +
  post-production charts (`timelapse_compose.py`); 4 BAT launchers regenerated (`gen_launchers.py`).
- H: reference-style overlay panel (6-power comparison table + Indonesian real-scale block).
- Leaders: 140 current heads of state/government with verified free portraits (Wikidata/Commons).
- Commanders: 101 documented deceased Indonesian commanders researched, 79 verified portraits; NOT in runtime
  until `data/commanders/approved.yaml` lists them (`gen_commanders.py`).

Tests: G01 (Australia attacks → coalition response, tier 0 → NATO joins → tier 5), M02 1 y (mobilised 20.4 M → 39.5 M),
D_real_2026_60d regression (97.5 d/min). Bugs found by tests and fixed: invalid `num_ships` trigger, duplicate
war-month counter, reactor nuke production, province-building error for reactors, oversized initial pool.
