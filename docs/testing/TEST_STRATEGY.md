# Test Strategy

## Levels

| Level | Tool | Gate |
|---|---|---|
| Static | `tools/validate_mod.py` (braces, loc, sprites, modifiers, variants), `tools/p29/audit.py` (overrides, tags, ownership, OOB references, recurring scripts) | 0 problems |
| Build reproducibility | `tools/p29/build_all.py` twice → `git diff` empty for `Perang2029/` | no content diff |
| Integration (in game) | `tools/p29/harness.py` + `run_tests.py` | game reaches target date, no crash, no new error class |
| Simulation | probe lines (`P29_PROBE`, `P29_MOB`, `P29_SAI*`, `P29_ENDCHECK`, `P29_ENDING`) parsed by `final_report.py` | assertions per case below |
| Performance | harness: startup time, simulated days/min (from game.log timestamps), peak RAM, error-line count | compared with baseline |

The harness never edits `Perang2029/` (ADR-001); evidence of earlier runs of the same case is archived in
`reports/simulation/history/`.

## Case matrix (status 2026-11-22)

| Case | Scenario | Asserts | Status |
|---|---|---|---|
| D_real_2026_60d | Revolusi 2026, 60 d | starts, real-scale probes (USA 160 mil / 548 civ / 66 docks …) | pass (100 d/min) |
| D_real_2029_60d | Perang 2029, 60 d | INS canon factories, nukes 0, ships/planes | pass (87–89 d/min) |
| D_real_2029_war_120d | USA declares war | mobilisation log present | pass (found 4 defects, fixed) |
| M02_coalition_war_1y | USA+NATO vs INS, 365 d | mobilised rises gradually under tier 5; deployed ≈ real personnel | pass (20.4 M → 39.5 M) |
| G01_single_attacker_180d | Australia attacks INS | response event + lower tier than coalition | running |
| M02_coalition_war_180d | coalition, with strategic AI | P29_SAI lines, personality 4 | running |
| M01/M03/M04/M05, C01–C03, G02–G08, E01–E08 | Addendum 02 matrix | see Addendum | planned; E-cases need ≥3-year runs and forced terminal states |

## Known limitations of the tests

* Outcomes are random (HOI4 RNG); seeds cannot be fixed from the command line, so "multiple seeds" = repeated runs.
* Hands-off mode uses Indonesia as host country; events for INS are resolved by the AI.
* 10-year runs take ~45–60 min wall time at 70–100 simulated days/min.
