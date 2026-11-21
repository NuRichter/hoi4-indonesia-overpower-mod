# Issue Inventory

Severity: **C** critical, **H** high, **M** medium, **L** low. Updated 2026-11-22.

| ID | Sev | Area | Description | Status / evidence |
|---|---|---|---|---|
| ISSUE-001 | H | QA | Old harness counted history-execution dates as simulated days | **Fixed** (`harness.py` counts only after "Launching SINGLEPLAYER-game") |
| ISSUE-002 | H | QA | Old harness patched runtime mod in place | **Fixed** (overlay mod, ADR-001) |
| ISSUE-003 | H | GUI | Music-station GUI types missing ("will most likely crash") | Not reproduced in any run on 2026-11-22 (0 occurrences in D/F/G/M runs); kept open for a long run |
| ISSUE-004 | H | Data | HOI4-scaled numbers instead of real scale | **Fixed** (Milestones C/D; probes: USA 160 mil/548 civ/66 docks, PRC 132 docks, SIPRI warheads) |
| ISSUE-005 | H | Scenario | Indonesia 2029 off-canon | **Fixed** (`gen_indonesia_2029.py`; reconciliation report `reports/validation/indonesia_2029_reconciliation.json`) |
| ISSUE-006 | M | Map | Suriname, Kurils, South Sudan, Lesotho, Eswatini, Palestine, Korean DMZ | Partly fixed (Suriname, South Sudan, Sakhalin/Kurils). New states and province moves crash HOI4 1.20 (bisected) → documented limitation (MAP_ARCHITECTURE §3) |
| ISSUE-007 | H | AI/perf | ~1,430 `unlock_trait_command` invalid AI commands per run, mostly in the first hour | Open. Experiment 2026-11-22: capping INS generals at skill 4 and removing starting traits → 1,449 vs 1,466 lines (no effect); INS generals are **not** the cause. Next hypotheses: v1.20 doctrine/mastery traits after `set_grand_doctrine`, vanilla characters of tags without recruits. Engine noise only (no crash) |
| ISSUE-008 | M | Economy | INS civilian factories fell 582 → 515 in 2029 baseline | Superseded: canon layer uses absolute top-up targets; later runs show civ 557 → 586 growth |
| ISSUE-009 | M | Names | 1936 state/city names | **Fixed** (1,014 states, 472 cities) |
| ISSUE-010 | M | Arch | 108 copied vanilla event files, "Invalid decision" noise (~120 lines) | Open (ADR-005) |
| ISSUE-011 | L | Data | `p29_drone_equipment` not in documentation enum | Open (harmless warning) |
| ISSUE-012 | L | Content | Vanilla MIO `NOR_organization.txt` character reference | Open (harmless) |
| ISSUE-013 | M | Perf | Mod slower than vanilla (95 vs 141 d/min) | Measured with real scale: 2026 100 d/min, 2029 87 d/min, 2029 total war 72–80 d/min |
| ISSUE-014 | M | Spectator | INS fog of war, bookmark file rewritten | **Fixed** (`spectate.py`: overlay, full intel, console `fow`, panel) |
| ISSUE-015 | M | Data | Only 40 sourced countries | **Fixed** (145 GFP + Factbook/IISS for 194) |
| ISSUE-016 | H | Engine | Nuclear stockpile capped at 999 by the engine | Mitigated: 999 active + `p29_warhead_reserve` refill on each drop |
| ISSUE-017 | H | Engine | State history rejects building levels > ~15; >25 shared slots silently capped | Mitigated: overflow built on_startup; `MAX_SHARED_SLOTS = 400` |
| ISSUE-018 | M | Scenario | Reactors bred 44 warheads/yr for Indonesia despite parameter 0 | **Fixed** (`p29_INS_tanpa_senjata_nuklir`, nuclear_production_factor −1) |
| ISSUE-019 | M | AI | `num_ships` used as trigger (invalid) | **Fixed** (`has_navy_size`) |
| ISSUE-020 | L | Data | Natural rubber values are an analyst estimate (FAOSTAT API unavailable) | Open (confidence `low`, flagged in DB) |
