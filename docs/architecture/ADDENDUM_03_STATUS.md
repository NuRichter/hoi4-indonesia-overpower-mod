# Addendum 03 — Computing Breakthrough & Expeditionary Warfare: status

Living document. Every number below comes from a command or test run named next to it; nothing is estimated.

## Milestone 1 — engine and hardware benchmark (in progress)

### Local game build
| Item | Value | Source |
|---|---|---|
| Version | Operation Postern v1.20.0.0.8873 (0c4f) | `launcher-settings.json` |
| Revision | 8873ec772e165f42df38b0be9506ccce29b4c4c6 | `hoi4_rev.txt` |
| Executable date | 2026-11-19 | file timestamp |
| Threading | worker pool ("Spawning %d worker threads" in `hoi4.exe`); 73 threads observed in a running session | `strings`, psutil |

### Workstation (measured 2026-11-22)
| Component | Value | Source |
|---|---|---|
| CPU | AMD Ryzen 5 9600X, 6 cores / 12 logical | Win32_Processor |
| RAM | 31.1 GB | Win32_ComputerSystem |
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB, compute capability 12.0, driver 621.24 | nvidia-smi |
| Power plan | High performance | powercfg |

### Official threading information (Steam developer posts)
* "Developer Diary | Performance" (9 Oct 2023, 1.13 Stella Polaris): bottleneck is the game simulation, not the
  Clausewitz engine; some simulation parts moved from serial to simultaneous processing; up to ~30 % faster.
* "Developer Diary | Performance and Modding" (Nov 2024): few parallelisation options left; sequential code
  optimised; dynamic memory allocation could serialise parallel code; market automation cost ~2 ms/day;
  equipment variants are not free but acceptable.
* "Open Beta SE Update 2" (12/14 Aug 2026, beta v1.19.2.0.910f): "Updated the threading libraries used in HoI4 to
  work better for some more modern hardware configurations" and "Updated multiple parallel computations to better
  utilize the new threading library". The local build v1.20.0.0 is later than that beta; no post names the threaded
  systems, so "included" is inferred from version order, not proven.
* No official threading launch option was found; no modding performance rule beyond the above.
Sources: https://store.steampowered.com/news/posts/?appids=394360&enddate=1697125633&feed=steam_community_announcements ,
https://store.steampowered.com/news/posts/?appids=394360&enddate=1733391292&feed=steam_community_announcements ,
https://store.steampowered.com/news/posts/?appids=394360&enddate=1787922453&feed=steam_community_announcements

### Measured runtime profile (V1 coalition war, 1 year, 2029)
* game process uses on average 4.6 of 12 logical processors (peak 5.5);
* one logical processor is pinned at ~99 % (the serial part of the daily/hourly tick), the others run 38-60 %;
* GPU utilisation during simulation ~2 %: the GPU renders the map only. The simulation does not and cannot run on CUDA.
**Conclusion**: simulation speed is bound by one serial thread. The useful levers are less script work per tick
and fewer game objects, not more threads. Raising AI update frequencies cost 11 % speed (BT1 36.5 -> BT3 32.4
days/min) without a better war result, so those defines were reverted (ADR-015 amended).

### Breakthrough matrix (same coalition war, 1 year)
| Test | Speed (days/min) | Peak RAM | INS divisions | Landings | Result |
|---|---|---|---|---|---|
| BT0 vanilla limits | 66.8 | 4.9 GB | 1,126 | 0 | enemies barely touched |
| BT1 breakthrough package | 36.5 | 5.0 GB | 1,375 | 55 | Philippines capitulated, Australia 13 %, Japan 12 % |
| BT2 extreme limits | 37.1 | 5.1 GB | 1,268 | 51 | Philippines capitulated, Australia 0 %, Japan 5.5 % |
| BT3 BT1 + AI frequency tuning | 32.4 | 4.9 GB | 1,349 | 55 | Philippines capitulated, Australia 5 %, Japan 5.5 % |
Speed loss BT0 -> BT1 is the cost of a far more intense war (6x casualties), not of the defines themselves.

### Host and run-to-run variance (2026-11-22)
| Test | Host | Coalition (AI-chosen) | Speed | Result |
|---|---|---|---|---|
| V1 | INS | USA + NATO + AST/JAP/KOR/NZL/PHI/FOR | 28.5 | Australia 0.09 %, casualties 443 k |
| V2 | HAI | same as V1 | 63.1 | Australia 54.6 %, casualties 887 k |
| V3 | HAI | USA + NATO only (Indo-Pacific states stayed out) | 74.5 | no Indo-Pacific enemy at war, casualties 101 k |
Hosting Indonesia makes it a non-AI country (ADR-017). Coalition composition varies by run, so comparisons now use a
fixed Indo-Pacific coalition hook (W04) and repeats.

### Native expeditionary deployment, fixed Indo-Pacific coalition (W04, 1 year, 2 runs per step)
| Step | Divisions abroad (avg share) | Australia surrender progress | Casualties |
|---|---|---|---|
| a/b breakthrough + staging + buffers 60 % | 11 % / 17 % | 0.2 % / 12.6 % | 582 k / 762 k |
| c/d + 10 AI invasion-gate defines (strength gate, 80 % unit ratio, invasion size 72, fleet escort) | 29 % / 28 % | 10.8 % / 13.7 % | 900 k / 1.01 M |
| e/f + home-defence weights, no buffers, 35 % marines | 26 % / 25 % | 25.4 % / 11.2 % | 924 k / 1.0 M |
| g/h + naval dominance on invasion seas, corps stops at 60 % idle | 32 % / 34 % (army shrank to 309-411) | 11.0 % / 9.7 % | 1.22 M / 1.38 M |
Native HOI4 AI ships roughly 100-300 divisions overseas per year whatever the army size. For comparison the
(now disabled, Addendum 03 §3.2) scripted landings reached a Philippine capitulation within a year (BT1).

### User decision: full mothership deployment (ADR-019) - W04 i/j
| Runs | Divisions abroad (avg share) | Capitulated within 1 year | Australia | USA | Speed |
|---|---|---|---|---|---|
| c/d native | 28-29 % (243-289) | none | 11-14 % | 0 % | 65-66 |
| i/j mothership (108 landings, 550-820 divisions sealifted) | 79 % (1,174-1,244) | Japan, Korea, Philippines in both runs; Australia in run i | 100 % / 12.5 % | 6.6 % / 5.6 % | 56-62 |
Known issue: 7 `create_unit ... Province is Impassible` in run i (target state with impassable provinces; those
divisions are not raised).

## Compliance decisions taken immediately
| Requirement | Previous implementation | Decision |
|---|---|---|
| §3.2 no teleporting divisions to distant enemy territory | mothership landings (`create_unit` on enemy coast), sealift (destroy at home, re-raise abroad), Korps Ekspedisi (raise in occupied states) | all three disabled in config (`landings.enabled`, `sealift.enabled`, `forward_share`), code kept for reference |
| §5.4 no idle domestic stacking, native mechanics | — | corps divisions are raised at the home naval base facing each active front; `put_unit_buffers` keeps 60 % of armies at those staging ports split by front weight; doctrine idea "Doktrin Garuda: Operasi Ekspedisi Cepat" uses native naval-invasion modifiers (division cap +40, plan cap +10, prep -7 days, invasion preparation +50 %, amphibious +50 %) — convoys and naval supremacy still required |
| §1.5 no fake CUDA claims | — | documented above; GPU is used only by external tools |
| §1.6 profile B | tests and downloads ran together | heavy external work is not started while a game test runs (network fetch only) |

## Next milestones
2. Parallel pipeline: process-pool build steps that are independent (validation, localisation, asset conversion);
   GPU (PyTorch/CuPy) only where measured faster (image batches, world-data vectors).
3. Modern equipment architecture: community-mod audit and licence matrix, equipment registry, icons and models
   coverage report (T01-T10).
4-7. Readiness / expeditionary AI / logistics / homeland optimisation: validated by W01-W10 and F01-F06 with
   new probe fields (divisions at home vs abroad, convoys, supply).
8. Long-duration regression (multi-year, multi-seed).
