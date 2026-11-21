# Baseline Report — Milestone A (2026-11-21)

State of the project **before** the Operation Garuda overhaul. All numbers below come from runs
executed on this machine on 2026-11-21; raw evidence is in `reports/baseline/`.

## 1. Backup and rollback

| Item | Location |
|---|---|
| Full snapshot (2,716 files, 35 MB, reference videos excluded) | `../Mod Indonesia Overpower_backups/P29_baseline_20261121_233231.zip` |
| SHA-256 of every file (videos included, hash only) | `../Mod Indonesia Overpower_backups/P29_baseline_20261121_233231_sha256.json` |
| Git baseline commit | `3f992e7` ("baseline: Perang2029 state before Operation Garuda overhaul") |

Rollback: `git checkout 3f992e7 -- .` (tracked files) or unzip the snapshot over an empty folder.
Note: `tools/fetch_gfp.py` and the GFP raw HTML were created by this session minutes before the
baseline commit; they were deliberately left out of commit `3f992e7` and committed afterwards.

## 2. Test runs (new harness `tools/p29/harness.py`)

The harness never edits `Perang2029/`. Scenario selection and probes are injected through a generated
overlay mod (`build/test_overlay/`, `dependencies = { "Perang 2029: Bangkitnya Nusantara" }`);
`dlc_load.json` is restored in a `finally` block.

| Case | Mods | Start | Simulated | Wall | Speed (days/min) | Startup to first tick | Peak RAM | error.log lines |
|---|---|---|---|---|---|---|---|---|
| vanilla_1936 | none | 1936-01-01 | 150 d | 88 s | **140.6** | 20 s | 4,520 MB | **6** |
| mod_revolusi_2026 | Perang2029 | 2026-12-12 | 65 d | 63 s | **95.1** | 20 s | 4,582 MB | **1,680** |
| mod_perang_2029 | Perang2029 | 2029-01-01 | 64 d | 68 s | **96.0** | 25 s | 4,613 MB | **1,640** |

Speed is measured from `game.log` timestamps after `Launching SINGLEPLAYER-game` (hands-off AI, max speed).
The mod is **~32 % slower** than vanilla at comparable horizons.

## 3. Error classification

| Count (2029 run) | Category | Origin | Severity |
|---|---|---|---|
| 1,433 | `AI tried to post an invalid command: unlock_trait_command` | mod only (0 in vanilla). 1,283 of them in the first in-game hour | **High** (AI command spam, wasted AI ticks; root cause open, see ISSUE-007) |
| ~120 | `Invalid decision in has_active_timed_decision trigger: has_active_mission = <1936 mission>` | vanilla scripts referencing decisions the mod emptied | Medium (noise; caused by emptied vanilla decision files) |
| 12 | `NOR_johan_ludwig_mowinckel: Invalid Scope` (MIO file) | vanilla MIO referencing a character the mod no longer recruits | Low |
| 2 | `p29_drone_equipment ... not in script enum script_enum_equipment_bonus_type` | mod | Low (documentation enum only) |
| 3 (previous session) | `Missing music_station faceplate GUI component ... Undefined GUI_TYPE p29_nusantara_stations_entry - This will most likely crash` | mod music station | **High** (engine warns of crash risk) — not reproduced in today's 64-day runs but present in all 4 previous reports |

## 4. What the previous test reports really showed

`reference/test_reports/suite_final.txt` reported `result=ok` for all four scenarios. Re-reading the harness
(`tools/test_scenarios.py`) shows why that verdict was misleading:

1. **"ok" only meant "the in-game date advanced N days"**. No assertion on scenario content (divisions,
   ownership, inventories) was made.
2. **History-execution lines were counted as simulation.** `game.log` prints dated lines while executing
   history (`2026.12.12 -> 2029.1.1`). For the 2029 bookmark that alone satisfies "60 days reached"
   without simulating a single day. Reproduced today: the first 2029 run "passed" after 23 s with 0 simulated days.
   Fixed in the new harness.
3. **The runtime mod was patched in place** (bookmark file rewritten, hook file written into
   `Perang2029/common/on_actions`). A harness crash would leave the shipped mod modified.
4. Horizons were 60–120 days; no 1-, 3-, 5- or 10-year runs exist.
5. Every scenario carried 1,640+ error lines; the reports classified them but none were treated as failures.

## 5. Observed starting state (monthly probe, 2029 bookmark, 1 Feb 2029)

| Tag | States | Divisions | Mil. fact. | Civ. fact. | Dockyards | Ships | Deployed planes | Manpower (k) | Fuel (k) | Nukes |
|---|---|---|---|---|---|---|---|---|---|---|
| INS | 21 | 167 | 101 | 582 → 515 (1 Mar) | **8** | 2,166 | 13,351 | 81,442 | 2,386 | 0 |
| USA | 54 | 68 | 144 | 281 | 58 | 207 | 4,109 | 11,180 | 683 | 41 |
| PRC | 78 | 103 | 170 | 349 | 126 | 251 | 3,069 | 62,396 | 315 | 31 |

Gaps against the user's scenario and real-world references (to be fixed in Milestones C–F):

* INS dockyards 8 vs scenario "War Factory Buildings (Ships Dock): 87"; INS deployed aircraft 13,351 vs 31,797.
* USA deployed aircraft 4,109 vs Global Firepower 2026 stock 13,032 (real-scale not applied).
* Nuclear stocks are abstract HOI4 units (USA 41, PRC 31) instead of warhead counts.
* INS civilian factories fall by 67 within one month (ISSUE-008, cause under investigation).

## 6. Static audit summary (`reports/baseline/audit.json`)

* 2,468 runtime files; **1,826 override vanilla filenames** (1,081 states, 364 country histories,
  130 AI strategy plans, 108 event files = 404,855 lines of copied vanilla events, 76 decision files, 46 AI strategy files).
* Province geometry is vanilla (no `map/` folder, all 1,081 state province sets unchanged).
  Modern borders are produced only by re-assigning vanilla states.
* 172 country tags own states; 1 new tag (NKO). No invalid owners, no missing OOB files, all owners have
  history and name localisation.
* No `STATE_*` / `VICTORY_POINTS_*` overrides: **all state and city names are the 1936 names** (Batavia, Leningrad, ...).
* Recurring script: one `on_monthly_INS`, one `on_startup`; few global iterations. Performance cost is not
  dominated by scripts (see ISSUE-007 for the AI-side cost).

## 7. Modern-border accuracy (geo engine, `data/normalized/geo/`)

The map was calibrated against 841 victory-point cities (GeoNames). Leave-one-out position error:
median **39.7 km**, 90th percentile 118.5 km. Of 9,982 classified land provinces, **97.6 %** are owned by the
tag that Natural Earth (1:50m, de-facto) places them in. Largest real discrepancies:

| Owner in mod | Modern country | Provinces | Assessment |
|---|---|---|---|
| SOV | UKR | 20 | Russian-occupied Ukraine; intentional (war ongoing) but must be documented as occupation, not border |
| HOL | SUR | 3 | **Bug**: Suriname independent since 1975, has no states |
| JAP | SOV | 6 | **Bug**: Kuril Islands / southern Sakhalin given to Japan |
| PRC / NKO / KOR | Korean peninsula | 12 | State boundaries do not follow the DMZ (needs state split) |
| SUD | South Sudan | 10 | **Missing country** (no tag) |
| SAF | Lesotho, Eswatini | 2 | Missing countries |
| ISR/JOR | Palestine | 4 | West Bank not represented |

Remaining mismatches are single border provinces within the model's error margin.

## 8. Environment

See `docs/development/COMPATIBILITY.md`.
