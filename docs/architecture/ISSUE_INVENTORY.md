# Issue Inventory (opened in Milestone A, 2026-11-21)

Severity: **C** critical (crash/incorrect scenario), **H** high, **M** medium, **L** low.
Status is updated in place; closed issues name the fixing commit.

| ID | Sev | Area | Description | Evidence | Status |
|---|---|---|---|---|---|
| ISSUE-001 | H | QA | Old harness counted history-execution dates as simulated days → false "ok" | BASELINE_REPORT §4 | Fixed in `tools/p29/harness.py` |
| ISSUE-002 | H | QA | Old harness patched runtime mod in place | `tools/test_scenarios.py` | Fixed (ADR-001) |
| ISSUE-003 | H | GUI | Music station GUI types `p29_nusantara_faceplate` / `p29_nusantara_stations_entry` missing; engine: "will most likely crash" | previous reports `s1..s4_error.log` | Open |
| ISSUE-004 | H | Data | All numbers HOI4-scaled, not real-scale (USA 4,109 deployed planes vs 13,032; nukes abstract) | probe, `world_data.py` docstring | Open → Milestone C/D |
| ISSUE-005 | H | Scenario | Indonesia 2029 does not match user specification (dockyards 8 vs 87; aircraft 13,351 vs 31,797; mil. factories 101 vs 778 buildings) | probe 2029-02-01 | Open → Milestone F |
| ISSUE-006 | M | Map | Suriname owned by HOL; Kurils/S. Sakhalin by JAP; South Sudan, Lesotho, Eswatini, Palestine missing; Korean states ignore DMZ | `data/normalized/geo`, BASELINE §7 | Open → Milestone E |
| ISSUE-007 | H | AI/perf | 1,433–1,472 `unlock_trait_command` invalid AI commands per run (0 in vanilla), 1,283 in the first hour | baseline error logs | Open (root cause unknown) |
| ISSUE-008 | M | Economy | INS civilian factories 582 → 515 within one month in 2029 run | probe | Open |
| ISSUE-009 | M | Names | All state and victory-point names are 1936 names (Batavia, Leningrad, ...) | audit: no STATE_/VICTORY_POINTS_ overrides | Open → Milestone E |
| ISSUE-010 | M | Arch | 108 copied vanilla event files (404,855 lines) + emptied decisions → ~120 "Invalid decision" errors, fragile on patches | audit | Open (ADR-005) |
| ISSUE-011 | L | Data | `p29_drone_equipment` missing from `script_enum_equipment_bonus_type` (doc enum) | error.log | Open |
| ISSUE-012 | L | Content | Vanilla MIO `NOR_organization.txt` references character not recruited in modern history | error.log | Open |
| ISSUE-013 | M | Perf | Mod runs at 95 days/min vs vanilla 141 days/min (−32 %) | BASELINE §2 | Open → profile in Milestone I |
| ISSUE-014 | M | Spectator | Launchers use `-hands_off` with INS as player country: map shown with INS fog of war; bookmark file rewritten for 150 s | `tools/tonton_ai.py` | Open → Milestone H |
| ISSUE-015 | M | Data | Only 40 countries had sourced military data (GFP 2026); others were estimates in code | `reference/gfp_2026.csv` | In progress: 145 GFP countries extracted |
