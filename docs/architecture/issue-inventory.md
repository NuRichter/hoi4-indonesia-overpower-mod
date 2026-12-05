# Issue Inventory

Severity: **C** critical, **H** high, **M** medium, **L** low. Updated 2026-11-22.

| ID | Sev | Area | Description | Status / evidence |
|---|---|---|---|---|
| ISSUE-001 | H | QA | Old harness counted history-execution dates as simulated days | **Fixed** (`harness.py` counts only after "Launching SINGLEPLAYER-game") |
| ISSUE-002 | H | QA | Old harness patched runtime mod in place | **Fixed** (overlay mod, ADR-001) |
| ISSUE-003 | H | GUI | Music-station GUI types missing ("will most likely crash") | Not reproduced in any run on 2026-11-22 (0 occurrences in D/F/G/M runs); kept open for a long run |
| ISSUE-004 | H | Data | HOI4-scaled numbers instead of real scale | **Fixed** (Milestones C/D; probes: USA 160 mil/548 civ/66 docks, PRC 132 docks, SIPRI warheads) |
| ISSUE-005 | H | Scenario | Indonesia 2029 off-canon | **Fixed** (`gen_indonesia_2029.py`; reconciliation report `reports/validation/indonesia_2029_reconciliation.json`) |
| ISSUE-006 | M | Map | Suriname, Kurils, South Sudan, Lesotho, Eswatini, Palestine, Korean DMZ | Partly fixed (Suriname, South Sudan, Sakhalin/Kurils). New states and province moves crash HOI4 1.20 (bisected) → documented limitation (map-architecture.md §3) |
| ISSUE-007 | H | AI/perf | ~1,430 `unlock_trait_command` invalid AI commands per run, mostly in the first hour | Open. Experiment 2026-11-22: capping INS generals at skill 4 and removing starting traits → 1,449 vs 1,466 lines (no effect); INS generals are **not** the cause. Next hypotheses: v1.20 doctrine/mastery traits after `set_grand_doctrine`, vanilla characters of tags without recruits. Engine noise only (no crash) |
| ISSUE-008 | M | Economy | INS civilian factories fell 582 → 515 in 2029 baseline | Superseded: canon layer uses absolute top-up targets; later runs show civ 557 → 586 growth |
| ISSUE-009 | M | Names | 1936 state/city names | **Fixed** (1,014 states, 472 cities) |
| ISSUE-010 | M | Arch | 108 copied vanilla event files, "Invalid decision" noise (~120 lines) | Open (ADR-005) |
| ISSUE-011 | L | Data | `p29_drone_equipment` not in documentation enum | Open (harmless warning) |
| ISSUE-012 | L | Content | Vanilla MIO `NOR_organization.txt` character reference | Open (harmless) |
| ISSUE-013 | M | Perf | Mod slower than vanilla (95 vs 141 d/min) | Measured with real scale: 2026 100 d/min, 2029 87 d/min, 2029 total war 72-80 d/min |
| ISSUE-014 | M | Spectator | INS fog of war, bookmark file rewritten | **Fixed** (`spectate.py`: overlay, full intel, console `fow`, panel) |
| ISSUE-015 | M | Data | Only 40 sourced countries | **Fixed** (145 GFP + Factbook/IISS for 194) |
| ISSUE-016 | H | Engine | Nuclear stockpile capped at 999 by the engine | Mitigated: 999 active + `p29_warhead_reserve` refill on each drop |
| ISSUE-017 | H | Engine | State history rejects building levels > ~15; >25 shared slots silently capped | Mitigated: overflow built on_startup; `MAX_SHARED_SLOTS = 400` |
| ISSUE-018 | M | Scenario | Reactors bred 44 warheads/yr for Indonesia despite parameter 0 | **Fixed** (`p29_INS_tanpa_senjata_nuklir`, nuclear_production_factor −1) |
| ISSUE-019 | M | AI | `num_ships` used as trigger (invalid) | **Fixed** (`has_navy_size`) |
| ISSUE-020 | L | Data | Natural rubber values are an analyst estimate (FAOSTAT API unavailable) | Open (confidence `low`, flagged in DB) |

## ISSUE-011 AI invasion orders rejected late in long wars (open, 2026-11-22)
E_total_war_3y (E2E suite): 739 x "AI tried to post an invalid command: order_set_invasion_source_command" (engine log,
vanilla AI command), absent in 1-year runs. Likely the AI selects invasion source ports it no longer controls or that
lie outside the raised invasion limits (ADR-012). Not fatal (no crash, campaigns continue); candidate check: compare
with BT0 vanilla limits on a 3-year run.

## ISSUE-012 Harness relaunch race (fixed, 2026-11-22)
T02 in the E2E suite exited with code 0 after 68 s and empty logs: the previous HOI4 instance was still shutting down.
`harness.kill()` now waits until no hoi4.exe remains before the next launch.

## ISSUE-013 Simulation hang (open, 2026-11-22)
T02 rerun (host HAI, no forced war, build J17): at 2029-03-27 04:00 the game stopped advancing for 27 minutes while
one core stayed at ~100 % (process alive, no crash dump). Last log lines: AI "merge_navies" commands. Not reproduced
in four other runs of the same build. Mitigation: harness hang watchdog (no new in-game day for 300 s -> kill,
result "HANG at <date>"). Suspects to bisect if it recurs: extreme AI defines (AIFC_MAX_NR_FRONTS 30,
MAX_DISTANCE_NAVAL_INVASION 800, invasion gates) vs engine behaviour.

## ISSUE-014 Railway level overflow (fixed, 2026-11-22)
`build_railway` adds levels; `p29_INS_build_railways` added +5 on existing track ("Important assertion failed:
CurrentLevel < NDefines::NSupply::MAX_RAILWAY_LEVEL"). Now +2.

## ISSUE-015 Historical country names in the modern world (fixed, 2026-11-22)
T02: Uganda (UGA, ruling party neutrality) appeared as "Kingdom of Buganda" (vanilla 1936 name). The hand-written
override file covered 56 keys only. New `gen_country_names.py`: all four ideology names of 182 mapped tags from the
factbook long names (notes stripped; documented overrides PAL, TUR; aggregate tags keep their mod name).

## ISSUE-016 Capped buildings added on top of existing levels (fixed, 2026-11-22)
`add_building_construction` adds levels. 2029 setup, focus rewards and `p29_INS_build_bases` added capped buildings
at their cap ("Attempting to set the level of a building above max level!", every run) and the canon factory layer
added the canon totals on top of the history factories (+80 civ, +14 mil, +8 docks over the user's figures).
Now `set_building_level` (vanilla syntax) for capped buildings and target-minus-history for factories; deep-QA
check E11 guards the pattern.

## ISSUE-017 New engine assertions in long multi-front wars (open, 2026-11-22)
T02 (host INS): "Order instance path for a front should not be empty." (1x) and
"It is assumed that AirWing always has the the manpower it needs" (1x). Engine AI internals, non-fatal; watch counts.

## ISSUE-018 Vanilla focus trees reference removed 1936 characters (open, 2026-11-22)
E_total_war_3y (QA3), 2030-12: "common/national_focus/china_communist_sea.txt:11755: is_character: Input
PRC_mao_zedong is not a valid character" (+ PRC_bo_gu, PRC_zhang_guotao). The modern world removed the historical
characters, but vanilla focus trees still reference them; first seen in year 2+. Non-fatal (trigger false).
Next: static audit of every vanilla focus/event/decision reference to a character id not defined in the mod, then
replace the affected countries' trees with the generic tree or guard the references.

## ISSUE-019 War operations not paced (fixed, 2026-11-22)
QA4 S01: Operasi Kepulauan as a targeted decision fired 14 times in 5 days (incl. Taiwan -> US coalition war in July
2029) although each completion set a 30-day cooldown flag: the AI selected several targets in one evaluation.
Now a monthly scripted effect (p29_war_operations_monthly) picks one target per cooldown for Kepulauan and Levant.

## ISSUE-020 Compliance on states without resistance; +1 infrastructure at the cap (fixed, 2026-11-22)
QA4 S01: "p29_war_economy.txt:193: add_compliance Gulf does not have resistance". add_compliance now requires
has_resistance; every +1 infrastructure grant (war economy, focus rewards) requires infrastructure < 5.

## ISSUE-021 QA4 S01 findings (2026-11-22)
* Spectator intel hook used ROOT in on_startup (empty scope): "add_intel: Invalid Scope ... provided: None" -> fixed
  (explicit INS scope in spectate.SPECTATOR_HOOK).
* Land supremacy measured 19.7 % (inflicted >= 471k vs suffered 1,923k) - target 85 % NOT met. The measure only
  counted enemies still at war and used coarse buckets -> now every country Indonesia ever inflicted casualties on,
  26 finer buckets. Re-measure before tuning modifiers.
* Loss ledger "kendaraan" implausible (USA 219k vehicles vs 124k casualties): suspected equipment-market sales /
  transfers counted as losses. P29_LOSSDBG raw inputs logged; open.

## ISSUE-022 Expeditionary doctrine slowed naval invasions (fixed, 2026-11-27)
p29_INS_garuda_ekspedisi had invasion_preparation = +0.5 (Addendum 03). Vanilla uses this modifier only with
negative values (-0.05 .. -0.5 = faster preparation); +0.5 made every Indonesian naval invasion prepare 50 % longer.
Now -0.3 (total with the national spirit -0.8, kept above -1).

## ISSUE-023 Spectator crash after 7 years (open, 2026-11-27)
User spectator session crashed 2036-02-28 (EXCEPTION_ACCESS_VIOLATION, crash dump hoi4_20261123_235917, mod +
spectator overlay, 2560x1440 fullscreen). error.log: 13,303 "AI tried to post an invalid command:
order_set_invasion_source_command" rising from 676 (2030) to 3,538 (2032) and ~2,700/year after. Root cause cannot
be proven without engine symbols. Mitigations: monthly autosave is on (resume possible); ISSUE-022 fix; candidate:
lower the raised naval-invasion caps (NAVAL_INVASION_PLAN_CAP 20, MAX_INVASION_SIZE 72) and re-run a 7-year soak.

## ISSUE-024 Variable used as trigger: num_ships (fixed, 2026-11-27)
R2 error.log "Unknown trigger-type: num_ships" in p29_war_production.txt: num_ships is a dynamic VARIABLE. Replaced;
deep-QA check E12 now flags any documented variable used as a trigger.

## ISSUE-025 create_ship ships are invisible to num_ships / has_navy_size (fixed, 2026-11-27)
R2: 4,400 ships/month were created into the reserve fleet while num_ships stayed ~4,700 -> the ship ceiling never
triggered. Now a cumulative counter (p29_ships_spawned, cap 3,300 script-built ships); the rest is counted in the
shipyard queue (p29_ships_queue_k). R3: cap reached, queue 27.5k by 2030-01.

## ISSUE-026 Mobilisation exceeded the canon rate (fixed, 2026-11-27)
R2: tier 5 bypassed the yearly cap and law-driven manpower added ~2.6 M/month (canon: +10-20 M per year). Now a
linear cap per war month at every tier (+1.25 M/month, tier 5 +1.67 M/month) and the controller may go negative
(conscription_min -0.15). R3: target 21.4 -> 23.0 -> 24.7 M (months 6-8), mobilised tracks it.

## ISSUE-027 Loss ledger counted supply trucks as losses (fixed, 2026-11-27)
USA "lost" 76k vehicles with 47k casualties: motorized_equipment is drawn into supply-hub motorisation. Trucks removed
from the "kendaraan" category.

## ISSUE-028 Land supremacy far below target (open, 2026-11-27)
R3 S01: Indonesia inflicted >= 243k casualties, suffered 1,467k (14 %). The suffered side includes attrition from the
overseas supply shortage (user screenshots: "Very low supplies", escort 16-27 %) and losses at sea. Operasi Resupply
Agresif + Armada Siaga (R4) target the cause; re-measure before tuning the combat modifiers.

## ISSUE-029 Naval mission threshold sign inverted (fixed, 2026-11-27)
gen_resupply set naval_mission_threshold MISSION_CONVOY_ESCORT +250 / MISSION_PATROL +150 for Indonesia. A higher value
RAISES the threshold = LESS willing (HOI4 wiki AI modding; vanilla JAP +150 "puts our threshold at 250", ENG patrol
-100). User screenshots: patrols 0/2 active, escort presence 2-55 %. Now -90 / -90, plus
NNavy.NAVY_REPAIR_BASE_SEARCH_NON_OPERATIONAL_STR 0.65 -> 0.35 (fleets left missions for repair at 65 % strength).

## ISSUE-030 Floating harbors cannot be added with add_equipment_to_stockpile (fixed, 2026-11-27)
R4: "navies and railway guns are not supported for add_equipment_to_stockpile effect". Top-up removed; the AI builds
floating harbors itself (ai_strategy unit_ratio floating_harbor 200): 9 -> 186 in R4 S01. Deep-QA check E13 added.

## ISSUE-031 Canon factories lost to state caps (fixed, 2026-11-27)
R5: Indonesia had 1,650 military factories instead of the canon 1,928: the sqrt(population) spread gave East Java 360
and West Java 214 arms factories (state cap 150) and two states more refineries than the cap 40; the engine clamped
them ("Attempting to set the level of a building above max level!" at start-up). Now spread_capped(): canon minus
history, capped per state, excess moved to states with room; the build fails if the canon cannot fit.

## ISSUE-032 Naval posture fragmented the fleet (fixed, 2026-11-27)
User screenshots (R6): dozens of one-task-force Indonesian fleets across the Pacific / Indian Ocean at 4-60 %
efficiency, region dominance 0, patrols 0/2. gen_naval_posture gave Indonesia 77 naval_dominance targets (whole
Pacific, Indian Ocean, Atlantic ...). Now 12 home-sea regions nearest Nusantara; the covert submarine deployments use
naval_convoy_raid_region (vanilla ENG pattern) in 4 Atlantic, 3 NA west-coast and 3 northern regions.

## ISSUE-033 Late-game lag at maximum speed (mitigated, 2026-11-27)
E_total_war: ~2.8 s per in-game day (3.4 s in 2032, ~2,000 Indonesian divisions), month-start day 4.4 s; speed 5 is
unbound, so frames wait for the simulation. Mitigations: wartime builders raise CORPS (2x divisions, same soldiers),
unit ceiling 1,200; speed 4 paced at 0.05 s/hour (~50 days/min, smooth when the simulation is ahead); render-load
defines under A/B (P1). Benchmark: W04_k (31.6 d/min before).

## ISSUE-034 Pact acceptance for an annexed country (fixed, 2026-11-27)
R8: "add_to_faction tried to add Timor-Leste to Republik Indonesia's faction but the country does not exist" - the
pact offer was answered after Neo Nusantara annexed the country. add_to_faction now requires exists = yes and no
existing faction membership.

## ISSUE-035 Indonesian AI built almost no ships (fixed, 2026-11-27)
R7 W04_k: total_equipment_produced ships 4 -> 6 in a war year while dockyards grew 189 -> 1,806 (land 96k tanks,
air 4.5k planes). NAI.NAVAL_DOCKYARDS_SHIP_FACTOR 1.5 -> 4.0 (wanted ships scale with dockyards; Indonesia already
had ~4,500) and an Indonesian unit_ratio mix (screen 60, submarine 25, carrier 10, capital 5).

## ISSUE-036 Supply limit sanity assertion (fixed, 2026-11-27)
R8: "_ActualSupplyLimit < 10000 ... is waaay to high". Logistik Garuda supply_factor +2.0 (x3.5 total) multiplied the
very large Indonesian capital supply. Now +0.5 (x2.0 total); front supply stays guaranteed by the per-state
local_supplies (scoped to INS), out-of-supply penalty -90 % and 720 h grace.

## ISSUE-038 Ships deployed as weekly fleet waves on four flanks (implemented, 2026-11-27)
User screenshot (R8 W04_k, Pacific): lone 1-ship fleets with warnings; "ayo, spam deploy kapal" + "sesuai pada target di
neraca". War production no longer uses create_ship (reserve fleet, idle ships). p29_ship_deploy_weekly (on_weekly_INS)
loads complete fleets (load_oob) holding the neraca monthly amount x 12/52 per wave, rotating over four naval bases:
13398 Sumatra Barat (Indian Ocean), 7381 Jawa, 12280 Kalimantan / Celebes Sea, 12371 Papua (Pacific). Packages: Armada
Kawal (frigates, corvettes, destroyers; TF 10), Armada Kapal Selam (TF 10), Gugus Kapal Induk (TF 12), Armada Patroli
(TF 30). Caps: combat 5,000, patrol 1,500 script ships; the rest counts in the shipyard queue. Monthly Armada Kawal
Garuda (resupply) set to 0 to keep the neraca total exact. AI_TASKFORCE_REQUIRED_RESERVE_RATIO 0.0. Logs: P29_DEPLOY.

## ISSUE-039 Late-game fleets "red", naval invasions blocked (fixed, 2026-11-27, user video 22.00.53)
Video (bat 2029, Dec 2033 - Jan 2034, 13.6k ships, ~10 days/min): fleets "Active in Regions: 50", 8-ship task forces at
"Operating in assigned fleet area (4%)"; AI invasion plan to Florida: "Insufficient Naval Dominance" 0 of 375-2459 on
every region of the path. Causes: (1) ~50 naval_dominance targets (6 seas x ~10 fronts + 12 home seas); (2) generic
ai_navy patrol/strike templates need light cruisers - Indonesia's light hulls are destroyer sub-units; (3) escort
priority above patrol (Millennium Dawn #4635: escort pulls patrols off invasion paths). Fixes: INS ai_navy goals /
task forces / fleets (gen_ins_naval_ai.py), seas per front 3, home seas 6, patrol before escort, defines
PATROL_FLEETS_PER_INVASION_REGION_ON_PATH 4, AI_MIN_DOMINANCE_MARGIN 50, DOMINANCE_CONTROLLED_THRESHOLD_RATIO 0.40.

## ISSUE-040 No conquest annexation (fixed, 2026-11-27)
Africa / Americas never annexed: a world war never reaches a peace conference. gen_annexation.py: occupied enemy states
in full-control fronts -> transfer_state_to INS; enemies with capital in Africa / Americas / Oceania annexed at
capitulation or surrender > 75 %; 30-day mop-up (delete_unit). R9: S01 46 states + Australia; W05 51 states + Australia;
E 3y 77 states + Free France. New fronts: amerika_selatan (40), amerika_utara (15), mediterania (requires eropa).

## ISSUE-041 Airborne / orbital landings (implemented, 2026-11-27)
Gap between 20 sorties and the mothership landings flown by Divisi Lintas Udara / orbital landers onto passable
enemy-held states bordering Indonesian land (per-front eligibility). R9 first version: 2 of ~10 sorties found targets,
"Province is Impassible" -> fixed; W05 94, E 3y 134 sorties, 0 impassable errors.

## ISSUE-042 Stats panel overflow (fixed) / supply sanity assertion (fixed)
"Kapal ..." line overflowed into the KERUGIAN title, "Mothership" header wrapped -> panel 620 px, lines split, landing
and annexation lines. _ActualSupplyLimit assertion: local_supplies 100 -> 40 -> E 3y: 0 occurrences.

## ISSUE-043 Late-game stagnation, no movement in the Americas (fixed in config, 2026-11-27)
User: "lategame, menguasai eropa, advance troop nya stagnan, tidak ada movement di Amerika". E 3y: the army reached
the builder ceiling (1199 units Aug 2030); landings 82/51/0, airborne 93/40/1, state transfers 58/19/0 (2029/30/31) -
every expeditionary mechanism shared that ceiling. Fix: builder ceiling 1100, landings + airborne / orbital sorties
their own ceiling 1400 (campaign.yaml landings.max_units_total); Americas landing weight x3 once the Europe front is
closed and x2 after 2031-01-01 (late_game_boost). To verify in a long run (bat / E 3y).

## ISSUE-044 Political power +40 per day in the late game (governor added, source open, 2026-11-27)
PP1 (2029, 120 days): Indonesia +4.6..+5.1 per day (gain +3.5, factor +10 %) - the +40 builds up later; no single
mod source that large was found (ideas +4.5 gain, ending ideas +0.1..+0.5 factor each). Governor (gen_pp_governor.py,
political_power.yaml): variable-driven dynamic modifier, monthly step 0.25 toward <= 10 per day (min factor -0.95).
P29_PP / P29_PPGOV logs (session notes) will show the late-game source.

## ISSUE-045 Pact accepted by a country at war with Indonesia (fixed, 2026-11-28)
Bat session: "add_to_faction effect tried to add Marshall Islands to Republik Indonesia faction while nations are at
war" - the offer was answered after the war started. add_to_faction now also requires NOT has_war_with INS.

## ISSUE-046 Homeland surge spawned nothing: unused corps template deleted by the AI (fixed, 2026-11-28)
Bat session: "Inggris LONJAKAN: +37 divisi (total 12)" - the counter counted attempts; ENG had deleted the unused
"Korps Mekanis Modern" template. All mobilisation templates are now locked on startup (set_division_template_lock) and
the log counts the real change of num_divisions.

## ISSUE-047 TOTAL WAR for USA / China / Russia + China 300-500 M personnel (implemented, 2026-11-28)
User: "lebih ekstrim lagi ... seperti TOTAL WAR" and "Cina bisa tembus 300-500 juta pasukan". Reference: USSR mobilised
11.79 M men 22 Jun - 31 Dec 1941 (~1.9 M/month, ~1 % of the population per month). Homeland surge for USA (north_america),
PRC (asia), SOV (europe, asia): scraping_the_barrel + tot_economic_mobilisation, 50 "Korps Total Mekanis" (25 regiments)
per month, ceiling 1200 units. China additionally counts mobilised personnel at the same per-capita pace (14 M/month,
ceiling 500 M) and feeds them into the manpower pool (units stay capped for the engine). W07 (90 days): TOTAL WAR from
Mar 2029, personnel 16 M -> 30 M, +50 divisions/month (152 -> 321). W06: Russia TOTAL WAR +50 (86 -> 173), France +37.

## ISSUE-048 TOTAL WAR as human waves (implemented, 2026-11-28)
User scenario: "China, Rusia, US benar benar spam manusia, ga peduli apapun, benar benar tameng manusia digunakan,
melawan mobilisasi perang Indonesia yang sangat lengkap persenjataan dan logistikal nya" - "seperti itu sih skenario
yang kupikirkan". TOTAL WAR now raises "Korps Gelombang Manusia" (20 infantry + 5 artillery, the largest legal template,
50 % equipment) and adds the spirit p29_gelombang_manusia: training time -75 %, conscription +50 %, morale +25 %,
reinforcement +5 %, attack -15 %, organisation -10 % (scenario values). W07: +50 divisions/month (151 -> 320), no errors.

## ISSUE-049 Aneksasi Total Bumi -> Federasi Bumi (implemented, 2026-11-29)
User: after Australia, Japan, Russia, China, the USA and Europe are annexed / held, Indonesia declares war on every
country for the total annexation of Earth; when every land is Indonesian it becomes the "Earth Federation" -
permanent, "tujuan besar (bukan puncak) dari sang presiden". During the process every country fights a TOTAL WAR
("harapan terakhir manusia melawan rezim sang presiden"). gen_earth_federation.py + earth_federation.yaml:
phase 1 (global flag p29_aneksasi_total_bumi): integrate subjects / faction members, annex_everything war on all others,
transfer occupied land anywhere, annex beaten enemies anywhere; "Harapan Terakhir Umat Manusia" for every enemy
(scraping_the_barrel, total mobilisation, human-wave spirit, "Korps Gelombang Manusia" in every OOB, 2-10 units/month by
controlled states, 250 per country, world budget 400/month). Phase 2 (no other country owns land): p29_earth_proclaim -
cosmetic tag P29_EARTH_FED (re-applied monthly = permanent), spirit p29_federasi_bumi, party "Majelis Federasi Bumi",
map colour (cosmetic.txt override), news. Mop-up sweep now covers all 1081 states. Flag redesigned (original artwork:
blue field, Merah-Putih hoist band, globe, ring of nine golden stars; Gundam's Earth Federation flag (Sunrise IP) and the
International Flag of Planet Earth (O. Pernefeldt) were consulted as concept references only, nothing reproduced).
Fixed on the way: ending "Federasi Bumi" called the undefined event p29_end.201 -> p29_fed.201 (chain never fired).

## ISSUE-050 Mass-war lag during Aneksasi Total Bumi (fixed, 2026-11-29)
User screenshot (EARTH1 stress test, phase 1 forced in Jan 2029): war with 176 countries in one month, 6 FPS at speed 5,
~11 days/min. Fixes: war declarations in waves (6 per month, neighbours of Indonesian land first), Harapan Terakhir
world budget 400 -> 200 units/month (max 6 per country), 13 AI re-planning intervals stretched (performance.yaml,
gen_perf_defines.py resolves every namespace from vanilla; only periodic / "(affects performance)" logic), impassable
states excluded from human-wave spawns. Result: EARTH1 11 -> 47.4 days/min, 0 impassable errors; EARTH2 (proclamation)
73.8 days/min PASS. W04_k 27.6 days/min (R8 38.4) - Indonesia now fields 10,555 ships (R8 ~4,500) from the weekly
neraca fleet waves; the naval AI cost of that fleet, not the new defines, is the remaining cost (trade-off to decide).

## ISSUE-051 Nuclear weapons and ICBMs removed (user decision, 2026-11-29)
"Kita Hilangkan Kekuatan Nuklir dan ICBM Saja, Tidak berguna di Mod Project ini." Arsenals no longer written
(gen_countries.py nk = 0), on_nuke_drop reserve refill replaced by a startup + monthly purge of every country's
warheads (no warhead = no nuclear raid), ICBM canon values set to 0 with value_before kept (indonesia_2029.yaml),
ICBM war-growth category dropped, 131,000 ballistic missiles no longer granted, ICBM salvo decision deleted, the two
ICBM focuses keep their ids (prerequisites) but became "Situs Peluncuran Antariksa" / "Jaringan Satelit Militer".

## ISSUE-052 Papan Peringkat Dunia - interactive statistics (implemented, 2026-11-29)
Old bottom-left panel retired. gen_rankings.py: top-7 boards KEKUATAN (troops, ceiling, air, navy, divisions; ranked by
troops) and KORBAN (personnel, air, navy, land losses; ranked by personnel; never reset - countries that ever bled stay
in global.p29_rk_cas_tags, a re-created country keeps adding). Tabs and flag clicks (detail line) are scripted GUI
effects; dynamic_lists with [THIS.GetFlag]; redraw only on global.p29_rank_version. Loss ledger now runs for every
country (logs only for six powers). Verified in game (P29_RANK log lines, no GUI errors).

## ISSUE-053 Deep QA extended to cross-file connections (2026-11-29)
User: "QA Mendalam setiap file, setiap kemungkinan, setiap Keterhubungan antar files". qa_deep.py E14-E19: scripted GUI
elements bound in .gui, GUI text keys localised (mod + vanilla), displayed variables written somewhere, create_unit
templates present in the owner's OOB, GUI arrays written, on_monthly_<TAG> tags real. First run found 6 real problems
(retired panel still showing removed nuclear / ICBM variables; QA's own vanilla-loc gap) - all fixed.

## ISSUE-054 Speed-5 frame rate (measured, open decision, 2026-11-29)
HOI4 Developer Diary Performance (1.13): rendering keeps the frame rate while one in-game hour takes less than
~16/33/50 ms. Measured here: peace 2029 ~35 ms/hour, coalition war 68-90 ms, world war 53-59 ms. Graphics A/B
(full vs CPU-light) changed nothing in tick time (36.5 vs 35.0 days/min). Mode Lancar scale caps: W04 90 -> 68 ms.
FPS itself could not be measured automatically: PresentMon 2.6 and 1.10 capture no presents on this Windows Insider
build (ETW). A guaranteed 30+ FPS at speed 5 needs ~33 ms ticks -> either a frame-safe speed 5 or a smaller world.

Decision 2026-11-29: user chose option C - keep the current scale with Mode Lancar (no frame-safe speed 5, no world downscale for now).

## ISSUE-055 Papan Peringkat v1 rendering bugs (fixed in v2, 2026-11-29)
User video 21.54.14 + screenshots ("Sangat memalukan"): both gridboxes always drawn (a gridbox ignores *_visible), so
the casualty rows covered power rows 1-2 (wrong names / flags over Indonesia's and China's numbers); max_manpower_k
overflowed to -424,312 / -430,255 (China, India); long names wrapped into the next row; "Laut" / "Darat (divisi)"
header boxes overlapped ("LaDarat"); the "▲" glyph is not in the font ("?aktif?"); the detail line showed zeros before
a click; the panel covered "Open Country List / Logistics". v2: one gridbox bound to global.p29_rank_view refilled per
tab (p29_rk_v0..v4 row variables), ceiling overflow guard, 270 px name column, fixed column boxes, ASCII marker, detail
only after a click, panel raised 60 px. New QA E20 flags any gridbox toggled with *_visible.

## ISSUE-056 Real-time rankings without a daily world loop (2026-11-29)
User: "Statistiknya ini harus real time ... angka angka nya bergerak" + "namun tetap. Gameplay fps smooth stabil".
Daily (on_daily_INS): p29_rank_refresh recomputes only Indonesia and the <=14 countries on the two boards and re-sorts
the boards among them. Weekly (on_weekly_INS): every country recomputed + full world re-rank. Loss ledger monthly ->
weekly. Monthly: P29_RANK log only. Follows the HOI4 performance diary (2024) approach "only check the focus that has
a remote chance" - no every_country loop per day. GUI redraw stays gated by dirty = global.p29_rank_version.

## ISSUE-057 Rankings v3 - exact and real time (2026-11-29, static QA pass, in-game test pending: RANK3_on/off_120d)
User: "Statistik harus realtime, dan super super presisi". Supersedes ISSUE-056 cadence.
- Daily exact ranking of every country: cheap key pass (troops, casualties) over every country, exact top-7 sort,
  full columns only for the board countries + INS. Loss ledger daily for every country at war, weekly for all;
  P29_PP / P29_LOSS logs split into p29_loss_log (monthly).
- Exact numbers to the person with Indonesian separators (13.626.426): digit groups computed by modulo / divide,
  laid out by defined_text (common/scripted_localisation/p29_rankings_scripted_loc.txt). Start-up self-test logs
  P29_FMTTEST (expected: 13626.426 -> 13.626.426; 2147483.647 -> 2.147.483.647; 0.005 -> 5; 60000 -> 60.000; 7 -> 7).
  Open risk: modulo on fractional values (engine fixed point) - the self-test decides.
- Troops = deployed_total_manpower_k (army + navy + air) or the scenario counters if larger.
- Ceiling: max_manpower_k overflows for PRC / RAJ (-424,312 / -430,255 while their states hold 1,415,043 k /
  1,409,128 k; NKO / PER / SOV ceiling / population = 1.005 / 1.005 / 0.973) -> sum of owned state_population_k,
  marked "~". Equipment losses: no engine counter exists (documentation lists only casualties, casualties_k,
  convoys_destroyed) -> ledger estimate, marked "*", legend line in the panel.
- QA E21 (scripted localisation call defined) and E22 (defined_text keys localised) added.
- Engine assertions seen in the 2029-2030 bat session (to analyse after the session): air wing MISSION_TRAINING (:338),
  AI incoming lend-lease (:2037), vOurSpeed > 0 (:2732), _HasCachedTradeInfluence (:11966).

## ISSUE-058 Official country names never reached the game (found and fixed 2026-12-05)

`gen_country_names.py` wrote 1,411 keys (`TAG_ideology` and `TAG_ideology_DEF`, factbook long names) into
`localisation/english/replace/p29_modern_names_l_english.yml`. Later in the same build `gen_map_modern.py` wrote
state and victory point names to that exact file and replaced it, so the country names were lost every time.

Decision: show the official long names. The fix:

* `gen_country_names.py` writes its own file, `replace/p29_country_names_l_english.yml`.
* The `_DEF` form no longer puts "the" in front of every name. Names built around a state noun get it ("the Republic
  of Korea"), plain names do not ("Japan", "Ukraine").
* Factbook text is HTML-unescaped first. "Republic of C&ocirc;te d'Ivoire" had been cut at the semicolon.
* Myanmar uses its UN name instead of the factbook's "Union of Burma".
* New tags (South Sudan and the others from `gen_map_modern.py`) keep only their short name and adjectives in
  `p29_new_tags_l_english.yml`, so no key is defined twice.
* Short forms in the hand-written `p29_countries_l_english.yml` ("DR Congo", "Myanmar", "Benin"...) were removed so
  those countries get their official names too. Deliberate alternatives (a democratic Korea, Taiwan) stay.

Checked in game with `run_tests.py N02_country_names_5d`: "Federal Republic of Germany | the United States of America |
Japan | Ukraine | United Kingdom of Great Britain and Northern Ireland | Republic of South Sudan | Republic of Côte
d'Ivoire | Republic of the Union of Myanmar | the Democratic Republic of the Congo | the Solomon Islands".

## ISSUE-059 Campaign fronts depended on Python's hash seed (fixed 2026-12-05)

`gen_campaign.py` picked a state's continent with `max(set(conts), key=conts.count)`. When a state's provinces split
evenly between two continents, the winner depended on set order, which changes with every Python process. Two local
builds agreed by luck; a fresh clone did not. Ties now go to the alphabetically first continent. Visible effect:
Cairo (state 446, two provinces "africa", two "middle_east") now always belongs to the Africa front.
Found by building a fresh clone of the public repository.
