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
| [008](#adr-008-engine-breakthroughs-for-mass-mobilisation-and-multi-front-war-2026-11-22-user-request) | Engine breakthroughs: Korps Mobilisasi Nasional, AI division cap, multi-front areas | Accepted |
| [009](#adr-009-modern-commanders-with-real-photos-2026-11-22-user-approval) | Modern commanders with real licensed photos | Accepted |
| [010](#adr-010-modern-technology-layer-instead-of-an-external-modern-day-mod-2026-11-22) | Modern technology layer (+80 years, modern names); external mods not mergeable | Accepted |
| [011](#adr-011-spectator-host--indonesia-ai-controlled-alerts-hidden-2026-11-22) | Spectator host Indonesia (AI), alerts hidden | Superseded in part by 017 |
| [012](#adr-012-engine-limit-breakthrough-package-2026-11-22-user-request) | Engine-limit breakthrough package (25 validated defines) | Accepted |
| [013](#adr-013-rencana-kampanye-and-doctrine-of-total-retaliation-2026-11-22-user-request) | Rencana Kampanye + doctrine of total retaliation | Accepted |
| [014](#adr-014-penyatuan-neo-nusantara-2026-11-22-user-request) | Penyatuan Neo Nusantara | Accepted |
| [015](#adr-015-computing-back-end-tuning-2026-11-22-user-request) | Computing back-end tuning (defines, OS priority, GPU) | Accepted |
| [016](#adr-016-concurrent-fronts-operasi-pemberangkatan-sealift-and-enemy-targeting-2026-11-22-user-request) | Concurrent fronts, sealift, enemy targeting | Accepted |
| [017](#adr-017-hands-off-host-back-to-haiti-supersedes-the-host-part-of-adr-011-2026-11-22-measured) | Hands-off host back to Haiti (hosting INS disabled its AI) | Tests only; spectator superseded by 025 |
| [018](#adr-018-automation-must-never-touch-the-users-other-applications-2026-11-22-incident) | Automation never touches the user's other applications | Accepted |
| [019](#adr-019-user-decision-full-mothership-deployment-exception-to-addendum-03-32-2026-11-22) | User decision: full mothership deployment (exception to Add. 03 §3.2) | Accepted |
| [020](#adr-020-operasi-ketegasan-nusantara-tension-ladder-indiaafrica-fronts-eastern-bloc-reaction-2026-11-22-user-request) | Operasi Ketegasan: tension ladder, India/Africa fronts, Eastern-bloc reaction | Accepted |
| [021](#adr-021-pakta-pertahanan-nusantara-and-indonesia-vs-everyone-2026-11-22-user-request) | Pakta Pertahanan Nusantara, Indonesia vs Everyone, integration ladder | Accepted |
| [022](#adr-022-us-alliance-network-nato-and-us-treaty-allies-2026-11-22-user-request) | US alliance network: NATO + treaty allies join automatically | Accepted |
| [023](#adr-023-dramatic-news-for-the-viewer-2026-11-22-user-request) | Dramatic news events for the viewer | Accepted |
| [024](#adr-024-deep-qa-end-to-end-suite-pc-acceleration-profile-master-launcher-2026-11-22-user-request) | Deep QA, E2E suite, PC acceleration, master launcher | Accepted |
| [025](#adr-025-user-decision-the-spectator-hosts-indonesia-full-acceleration-profile-2026-11-22) | User decision: spectator hosts Indonesia; full acceleration profile | Accepted |
| [026](#adr-026-wartime-grand-strategy-additions-user-requests-2026-11-22) | Wartime grand strategy additions (islands, US mobilisation, Africa/Levant bases, ASEAN ultimatum, naval supremacy) | Accepted |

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
   Resource `cic` trade costs are re-derived from 2024-2026 commodity prices.
4. **Abstract stocks as scaled variables.** Ammunition, food, water, fuel reserves, workforce, satellites etc. are
   variables with a stated unit (e.g. `p29_ammo_small_m` = millions of rounds); variables stay below the engine's
   fixed-point limit (≈2.1 million).
5. Every conversion is listed in `docs/data-dictionary/world-data-schema.md` §Engine mapping.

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
migrated one by one; build-guide.md lists the authoritative order.

## ADR-007 Indonesia nuclear arsenal
The user scenario specifies 131,000 **conventional** ICBMs (3-25 kt TNT-equivalent, non-nuclear) and does not quantify
nuclear warheads. The dataset stores `nuclear_warheads = null (unspecified)`; the runtime parameter
`P29_INS_NUCLEAR_WARHEADS` defaults to **0** and can be set in `data/scenarios/indonesia_2029.yaml`.
Conventional ICBMs are modelled as ballistic-missile equipment, never as HOI4 nukes.

## ADR-008 Engine breakthroughs for mass mobilisation and multi-front war (2026-11-22, user request)
**Context** The user observed ~500 k available manpower and a ~200-division army although the scenario mobilises
millions. Root causes (verified): (1) the native AI only raises the divisions it "wants"
(`NAI.WANTED_UNITS_*`, hard cap `WANTED_UNITS_MAX_WANTED_CAP = 500`, one division per 21,000 available manpower,
weighted by factories/fronts), so mobilised people stayed in the pool; (2) the peacetime controller could push the
conscription modifier negative (floor −5 %), draining the pool. The user explicitly asked to break engine limits.
**Decision** (a) Korps Mobilisasi Nasional: during war (tier ≥ 2) the mobilisation engine raises up to 80 divisions
per month with `create_unit` (cap 2,000 divisions), templates from the Indonesian OOB, spawning with 5 % equipment so
that weapons and soldiers are drawn 1:1 from the real stockpile and manpower pool by normal reinforcement;
(b) `WANTED_UNITS_MAX_WANTED_CAP` 500 → 1,000 for every AI; (c) conscription modifier floor 0;
(d) multi-front AI: own AI areas (9 theatres from UN subregions) with `invasion_unit_request` and `area_priority`,
`force_concentration_factor −60` in the existential personality.
**Consequence** Indonesia can field tens of millions in divisions over a long war; performance cost is measured in
the M02 re-run; caps are configurable in `data/scenarios/mobilization.yaml`.

## ADR-009 Modern commanders with real photos (2026-11-22, user approval)
**Context** Armies were led by generic or silhouette generals. User: "foto-foto general, ambil saja dari Internet".
**Decision** `fetch_modern_commanders.py` takes living officers (born 1955+, military occupation or rank, with portrait)
per country from Wikidata, ranked by general/admiral rank and sitelinks (Indonesia 40, larger powers 10, others 4).
Heads of state/government, air-force officers and astronauts are excluded. Only photos whose Wikimedia Commons licence is
public domain / CC0 / CC BY / CC BY-SA are used; author, licence and source page are listed in
`docs/credits/commanders.md`. Uniform modest skills (3; best-ranked army officer field marshal 4), no traits at start.
The historical (deceased) roster stays behind `data/commanders/approved.yaml`.
**Consequence** Real names and faces lead AI armies; their in-game actions are AI simulation, not claims about the people.

## ADR-010 Modern technology layer instead of an external modern-day mod (2026-11-22)
**Context** User asked for a fully modern tech tree, using outside mods such as The Fire Rises.
**Findings** The Fire Rises (Workshop 3350890356) targets HOI4 1.17, is Workshop-only (this install is not Steam) and
has no licence that allows reuse. Millennium Dawn is CC BY-NC-ND 3.0 (no derivatives) and replaces the whole
unit/economy system. End of a New Beginning has no stated licence. None can be merged legally or technically.
**Decision** `gen_modern_tech.py` overrides every vanilla technology file with `start_year` +80 (1936 -> 2016,
1950 -> 2030; uniform shift keeps research balance) and renames 651 technologies/equipment into modern Indonesian
terms (report `reports/validation/modern_tech_names.csv`). `gen_ui_modern.py` replaces loading screens, main-menu
backgrounds and bookmark pictures with public-domain modern photographs.

## ADR-011 Spectator host = Indonesia, AI-controlled, alerts hidden (2026-11-22)
**Context** `-hands_off` ignores `-start_tag` and hosts `NGame.HANDS_OFF_START_TAG` (vanilla "HAI", Haiti).
**Decision** `HANDS_OFF_START_TAG = "INS"`: the top bar shows Indonesia while the AI still runs it (focus, research,
raids chosen by the AI were observed). The spectator overlay (not the playable mod) moves the alert icons off-screen;
the statistics panel moved to the bottom-left because the vanilla theatre panel owns the top-right.

## ADR-012 Engine-limit breakthrough package (2026-11-22, user request)
**Context** User: "Semua engine tolong di breakthrough" (Ryzen 5 9600X, RTX 5060 Ti 16 GB). Observed: Indonesian
invasions were tiny and ~90 % of divisions stayed home. Verified vanilla limits: `NNavy.NAVAL_INVASION_PLAN_CAP = 1`,
`BASE_NAVAL_INVASION_DIVISION_CAP = 4`, `NAVAL_INVASION_PREPARE_DAYS = 60`, `NAI.MAX_DISTANCE_NAVAL_INVASION = 200`,
`NAI.AREA_DEFENSE_IMPORTANCE_FACTOR = 1.0` (archipelago coast defence), `NAI.AIFC_MAX_NR_FRONTS = 4`,
`NAI.WANTED_UNITS_MAX_WANTED_CAP = 500`, production-line caps.
**Decision** `gen_engine_rules.BREAKTHROUGH` overrides 25 defines (table with vanilla value and reason in
`common/defines/zz_p29_realscale_defines.lua`); every key is checked against the installed `00_defines.lua` in its
namespace and the build stops if a key does not exist. Also: `create_unit` now runs in state scope (the corps had
silently failed: "create_unit -- invalid scope state"); Korps Ekspedisi spawns 60 % of new divisions in occupied
enemy states when any exist.
**Consequence** Global (all AI countries): larger invasions and less turtling everywhere. Performance is re-measured
in the M02 run (sim days/minute and peak RAM recorded in the test JSON).

## ADR-013 Rencana Kampanye and doctrine of total retaliation (2026-11-22, user request)
**Context** User: Pasifik Barat -> all Indian Ocean islands -> Australia -> onward; "jika ada negara yang deklarasi
perang ke Indonesia ... invasi total; jika sekutu diserang, Indonesia ikut menyerang balik hingga negara itu
menandatangani perjanjian".
**Decision** `data/scenarios/campaign.yaml` + `gen_campaign.py`: implicit phase 0 (liberate Indonesian states), then
configured phases; the first phase holding enemy-controlled states is active (`p29_cmp_phase`). Monthly 5-10
mothership sorties (canon: 5 motherships; more if launched in war) land a 6-division corps at 50 % equipment on a
coastal enemy-held state of the active phase (manpower taken from the pool, equipment refilled 1:1 from the
stockpile). Phase AI plans request invasions/fronts on the phase states with `front_control` rush/execute and
`invade` the phase countries. Doctrine flags in `strategic_ai.yaml`: attacked -> mobilise + escalate always
(ultimatum/negotiate weight 0) and mobilisation pressure floor 100 (tier 5) while the war lasts; ally (faction,
subject or guaranteed) attacked -> always join with `topple_government`, no stay-out option.
**Consequence** Battles remain native AI combat; the phases only decide where Indonesia concentrates. Landings are a
scripted capability (motherships) and are logged (`P29_LANDING`) for the spectator timeline.

## ADR-014 Penyatuan Neo Nusantara (2026-11-22, user request)
**Context** User: Malaysia, Brunei, Filipina, Timor-Leste, Papua Nugini "menjadi satu pangkuan Nusantara, sehingga
teritori dimanfaatkan secara penuh untuk mobilisasi".
**Decision** `data/scenarios/neo_nusantara.yaml` + `gen_neo_nusantara.py`. Peaceful offer decisions; the invited
country's AI decides (subject, faction, Indonesian strength, other wars, ideology, stability). Accepted: annexation with
troops, Indonesian cores on all its states, population (world DB Layer A) added to `p29_pop_k`, mobilisation ceiling
raised by population x (ceiling / Indonesian population); tier 5 now targets the `p29_mob_ceiling_k` variable.
Forced path only after a refusal, only for personalities 3/4/6 and strength ratio >= 3 (annex wargoal; AI decides).
Member states owned by Indonesia (also by conquest) become cores monthly. All members in: proclamation of the
"Republik Federal Neo Nusantara" (cosmetic tag INS_NEO_NUSANTARA, original six-star flag, national spirit).

## ADR-015 Computing back-end tuning (2026-11-22, user request)
**Context** User: "dobrak Computing Back End nya" (Ryzen 5 9600X, RTX 5060 Ti 16 GB). The engine binary is closed
source and is not patched (proprietary executable; patching risks crashes and corrupted saves). Everything the engine
exposes is used instead.
**Decision** (1) 9 validated update-frequency defines (`gen_engine_rules.BACKEND`): war AI thinks more often (force
concentration 5 -> 2 days, roles 48 -> 24 h, encirclement 72 -> 36 h, air 4 -> 2 days, naval goals 7 -> 3 days, events
20 -> 10 days), low-value systems less often (trade routes 45 -> 120, market 11 -> 30, raids 7 -> 30). (2) OS level in
the harness/launcher: HIGH process priority, Windows per-app GPU preference "high performance" (HKCU, reversible),
vsync off during automated tests (settings.txt restored afterwards; the spectator keeps the viewer's vsync).
(3) Spectator raids: the AI-controlled host never prepares raids (they wait for a human launch click).
**Measurement** Test matrix BT0 (vanilla limits) / BT1 (breakthrough) / BT2 (extreme) / BT3 (BT1 + back end).

## ADR-016 Concurrent fronts, Operasi Pemberangkatan (sealift) and enemy targeting (2026-11-22, user request)
**Context** BT1 run: Indonesia reached 1,375 divisions and 55 mothership landings in one year, but divisions piled up
on the home islands (stacks of 80-130) and invasions of neighbours were slow; coalition members (e.g. Australia)
were seen by the Indonesian AI as "attitude_neutral / WantsIgnore". User wants simultaneous fronts: Pasifik Barat,
Pasifik Tengah (motherships), Jepang & Korea, Australia & Oseania, Samudera Hindia islands, and more.
**Decision** Phases replaced by concurrent fronts (`campaign.yaml: fronts`, each with a landing weight; homeland
liberation dominates when Indonesia is invaded). Landings 10-20 sorties/month (5 motherships x 2, more when new
motherships are launched) shared between active fronts. While fighting abroad, new corps divisions are raised abroad
(occupied front state > any occupied state > beachhead) and never at home unless no target exists. Sealift: home
states with > 20 divisions (capital > 40) send up to 10 divisions per state per month to the fronts (destroy at home,
re-raise abroad at 70 % equipment; the rest refills from stockpile). Every country at war with Indonesia gets
`conquer` 250 + `antagonize` 100 in the Indonesian AI (removed again at peace). Spectator log: P29_FRONT opened/closed,
P29_LANDING, P29_SEALIFT, P29_TARGET.

## ADR-017 Hands-off host back to Haiti (supersedes the host part of ADR-011) (2026-11-22, measured)
**Context** ADR-011 made Indonesia the `-hands_off` host so the top bar showed Indonesia. Addendum 03 tests showed the
host is treated as a non-AI country: V1 (host INS) vs V2 (host HAI), identical build and coalition war, 1 year:
speed 28.5 vs 63.1 days/min, Australia surrender progress 0.09 % vs 54.6 %, Indonesian casualties 443 k vs 887 k
(V2 fought far more). Vanilla define comment: "Non-AI countries got full interpolated fronts".
**Decision** `HANDS_OFF_START_TAG` stays vanilla "HAI". The spectator statistics panel is visible in spectator mode
(`p29_spectator` flag) and shows Indonesia; the spectator overlay labels the host "Haiti (host penonton)". The raid
block moved from INS to the host HAI (Indonesia's AI raids launch by themselves; only host raids need a click).
**Consequence** Indonesia is always fully AI-controlled, in tests and when watching.

## ADR-018 Automation must never touch the user's other applications (2026-11-22, incident)
**Incident** `verify_spectator.py` ran while the user worked in a browser: full-screen screenshots captured the
user's own applications, and console keystrokes (`` ` ``, `fow`/`observe`, Enter) were sent to whatever window was
in the foreground because `AppActivate` does not guarantee focus. The four screenshots were deleted unviewed beyond
the first; the user was told to check the browser for stray text.
**Decision** Screenshots capture only the HOI4 window rectangle and only when `hoi4.exe` owns the foreground
window (`verify_spectator.game_window_box`). `spectate.send_console` re-checks before every key group that the
foreground window belongs to `hoi4.exe`, otherwise it stops and reports which commands were not sent.
Automated runs that need the screen are not started while the user is active, unless the user asks for them.

## ADR-019 User decision: full mothership deployment (exception to Addendum 03 §3.2) (2026-11-22)
**Context** Eight fixed-coalition runs (W04 a-h) showed native HOI4 AI ships ~100-300 divisions overseas per year and
reaches ~10-25 % Australian surrender progress; scripted mothership landings (BT1) produced a Philippine capitulation.
The user was asked and chose "Mothership penuh (seperti BT1)".
**Decision** Landings re-enabled (10-20 sorties/month shared by active fronts, 6 divisions each, 50 % equipment,
manpower taken from the pool), Korps Ekspedisi forward spawning 60 %, corps raised abroad while fighting overseas, and
an owner-safe sealift: Indonesia's own divisions in an overcrowded home state are counted with `divisions_in_state`
(country trigger, own units only), removed with `delete_unit = { state = X }` in Indonesia's scope (own units only),
6 garrison divisions re-raised at home, the rest re-raised at the fronts (70 % equipment). Capacity remains bounded
by the motherships (canon 5, more when launched in war). Recorded as a deliberate exception to Addendum 03 §3.2.

## ADR-020 Operasi Ketegasan Nusantara: tension ladder, India/Africa fronts, Eastern-bloc reaction (2026-11-22, user request)
**Context** User: hostile-opinion countries (even neutral ones) may provoke an Indonesian declaration of war and a
full invasion (India front, African campaign, all Pacific and Indian Ocean islands); the president's course may also sour the
Eastern bloc (China, North Korea, Russia).
**Decision** `tension.yaml` + `gen_tension.py`. Monthly tension per country from its opinion of Indonesia
(< -50: +8, < -25: +4, > 0: -3, else -1). >= 40: Krisis Diplomatik event (AI: protest / show of force / de-escalate
by personality). >= 70: targeted decision "Operasi Ketegasan: <country>" - AI-weighted by personality, target size,
current wars and strategic zone (x3 Pacific/Indian Ocean islands, x2 India, Africa, Australia, mainland SE Asia);
taking it declares war (topple_government) and sets the total-war doctrine. New fronts "India & Asia Selatan"
(39 states) and "Kampanye Afrika" (118 states, continent from the installed map). The global front now covers every
state outside the named fronts. Eastern-bloc reaction: chance-based native opinion modifiers (militarisation,
expansion, aggression, regional hegemony) that decay over time and feed the tension ladder both ways.
**Consequence** Wars of choice stay AI decisions; nothing is scheduled. Verified by T01 (2 years, no forced war).

## ADR-021 Pakta Pertahanan Nusantara and "Indonesia vs Everyone" (2026-11-22, user request)
**Context** User: Indonesia is assertive and confident enough to campaign against everyone, except countries that
cooperate through an alliance ("Pakta Pertahanan Nusantara"); allies may in stages join the Republic of Indonesia.
**Decision** `pact.yaml` + `gen_pact.py`: own 1.20 faction template (no regional joining rule; vanilla generic
templates restrict members to neighbours), created by Indonesia at start. Diplomasi Garuda: 2 offers per month to
countries in no faction, not subjects, not at war with Indonesia; the invited AI decides (opinion, other wars,
strategic zone, major status). Refusal: +30 tension and a 2-year refusal flag. Tension ladder (ADR-020) now adds +1
per month for every country outside the pact and +2 while it refuses. Integration: member 12 months -> strategic
partner (puppet) -> 24 months as subject -> joins the Republic (cores, annexation, population and mobilisation
ceiling from the world database); every step accepted or refused by the member's AI.
**Consequence** Over years every non-cooperating country drifts towards Operasi Ketegasan; joining the pact is the
only stable way out. All wars remain AI decisions.

## ADR-022 US alliance network: NATO and US treaty allies (2026-11-22, user request)
**Context** User: when Indonesia fights a NATO country or a US ally, NATO must join automatically. T01 showed the
faction already pulls NATO in when Indonesia attacks a member (France, Oct 2030 -> all 32 members at war a month
later), but US treaty allies outside the faction (e.g. the Philippines) did not trigger the US.
**Decision** `strategic_ai.yaml: alliance_network` (leader USA, treaty allies JAP, KOR, PHI, AST, NZL, FOR,
faction_auto_join). In `on_declare_war`, when Indonesia attacks the US, a member of the US faction or a treaty ally,
the US declares war (topple_government) and every member of the US faction not yet at war follows. Indonesia's
strategic response event fires once per 30-day wave instead of once per declaring country.

## ADR-023 Dramatic news for the viewer (2026-11-22, user request)
**Context** User: "Notifikasi News tampilkan saja, biar dramatis" (alerts stay hidden, ADR-011/017).
**Decision** `gen_drama_news.py`: 18 major news events (Operasi Ketegasan, US/NATO entering, pact member,
protectorate, joining the Republic, capitulation via `on_capitulation`, Neo Nusantara, one per front opening),
sent to human-hosted countries only (the viewer), `timeout_days = 5` so the screen does not fill up.

## ADR-024 Deep QA, end-to-end suite, PC acceleration profile, master launcher (2026-11-22, user request)
**Decision** `qa_deep.py` in `build_all.py` (braces, scripted effects/triggers, event ids, GFX, ideas, opinion
modifiers, localisation completeness/duplicates/BOM, tool syntax) - it found an event description key overwritten
by option "d", two missing modifier icons, the NATO template loss and a commented-out state assignment.
`e2e_report.py` summarises the in-game suite (Revolusi 2026, peace 2029, fixed coalition war, pact 2 years, total
war 3 years). `pc_tune.py` sets HOI4 to the monitor's native 2560x1440 @ 179 Hz (was 2048x1152 @ 60), anisotropy
16x, the RTX (not the 9600X iGPU) as hoi4.exe GPU, Game Mode on; reversible (`--revert`). `PERANG2029.bat` is the
single menu launcher (watch modes, recording, PC tuning, rebuild, QA, reports).

## ADR-025 User decision: the spectator hosts Indonesia; full-acceleration profile (2026-11-22)
**Context** User: "Host nya tetap Indonesia" and full acceleration with GPU, CPU and RAM. ADR-017 measured (native
invasions, no motherships) that hosting INS cost 2.2x speed and Indonesian invasion planning.
**Decision** The two final launchers (spectate.py) host INS through the spectator overlay
(`NGame.HANDS_OFF_START_TAG = "INS"`); the overlay also blocks the host's raids (they wait for a human click) and
hides alerts. Automated comparison tests keep HAI. New tests S01/S02 run the exact spectator configuration (2029 and
2026, no forced war) to measure the current cost with mothership deployment active. `pc_tune.py`: GPU rendering
quality raised (MSAA 8x, shadows 4096, hi-res terrain, post-FX, AF 16x) at native 2560x1440 @ 179 Hz on the RTX;
CPU: HIGH priority at launch; RAM: 32 GB, HOI4 peaks at ~5 GB (not a bottleneck). The simulation thread itself
cannot be moved to the GPU (ADR-015, Addendum 03 §1.5).
**Amendment (same day)** The user saw automated test windows hosting Haiti and asked again for Indonesia: the host is
now INS everywhere (`gen_engine_rules`: `NGame.HANDS_OFF_START_TAG = "INS"`); raids are blocked for INS and HAI in the
main mod. Display: HOI4 resets "borderless" to an 80 % window (2048x1152) at 60 Hz on start-up, so `pc_tune.py` uses
exclusive fullscreen at the monitor's native 2560x1440 @ 179 Hz for the viewer, and every automated test forces a
window and restores settings.txt afterwards (tests must never take over the user's screen).

## ADR-026 Wartime grand strategy additions (user requests 2026-11-22)
**Context** During the QA3 monitoring the user asked for: priority conquest of all Pacific and Indian Ocean islands in
wartime; the USA mobilising during war (troops, land/air/sea equipment) but milder than Indonesia; an Africa
campaign with a large Indonesian troop base; a blitzkrieg on Israel and Lebanon with a large army massed there for a
European land invasion when the AI decides; the Neo Nusantara federation forcing ASEAN to join or face war; Indonesia
winning ~98 % of naval battles.
**Decision** (all data-driven, native effects only, generated):
* `campaign.yaml`: island fronts carry the largest landing weights (60/45/45), Galapagos and Easter Island added;
  new fronts Levant (ISR, LEB, weight 50) and Daratan Eropa (continent europe); `forward_bases` (Africa, Levant):
  full air base + infrastructure on controlled foreign states, 35 % of new divisions raised there.
* `tension.yaml`: Operasi Kepulauan (war-time targeted decision against island nations wholly inside the island
  fronts, pact/faction/subjects excluded) and Operasi Blitzkrieg Levant (ISR, LEB); zone factors levant/eropa.
* `us_mobilization.yaml` / `gen_us_mobilisation.py`: at war the USA adopts extensive conscription + war economy,
  raises up to 15 divisions/month (cap 300; Indonesia 80/2000) and converts plants (+3 arms factories, +1 dockyard
  per month, caps 90/30). Scenario assumptions, not real-world data; equipment reinforces from the US stockpile.
* `neo_nusantara.yaml` asean_ultimatum: after the proclamation one ASEAN member per month receives an ultimatum;
  accept = joins the Federation (annexed, cores), refuse = war (annex_everything); pact members are not attacked.
* `naval_supremacy.yaml`: national spirit with native naval modifiers; target 98 % measured with a ship-loss proxy
  because HOI4 does not log naval battle outcomes.
**Consequences** Each feature needs measured verification (S01/S02/T02/W04 after the rebuild); values are tuning
knobs in the YAML files.

## ADR-027 Performance profile from research + measurement (2026-11-22)
**Context** User: "paksa CPU dan GPU dan RAM berjalan untuk game ini ... cari mendalam di internet". Measured on this
PC: RTX 5060 Ti is used by hoi4.exe (nvidia-smi C+G), GPU load ~7 %; RAM 32 GB DDR5 at 6400 MT/s (EXPO active),
HOI4 peak ~5.4 GB; Ryzen 5 9600X is a single-CCD part (no core-parking issue); power plan High performance.
Research (community sources, not Paradox documentation): frames and the hourly simulation alternate on the main
thread (github.com/1lya-sample/Sample-HOI4-FPS-Boost; Paradox forum "75 FPS cap"), so drawing more frames can slow
the simulation; single-thread speed and RAM speed dominate late-game performance (Steam discussions).
**Decision** CPU: HIGH priority + Windows power throttling (EcoQoS) disabled for hoi4.exe through the documented
Win32 API SetProcessInformation/ProcessPowerThrottling (harness.backend_boost, also used by the final launchers).
Frame pacing and rendering are decided by measurement: A/B cases AB1 (host HAI), AB2 (graphics low), AB3 (vsync on)
against W04_k on the same build. Rejected: the memory-patching FPS mod (Addendum 03 forbids process-memory
manipulation), "-render_thread" (reported to crash), "-threads=1" (anecdotal, untested), BIOS changes.
**ADR-026 amendment (same day)** Naval supremacy generalised to Doktrin Supremasi Garuda (`combat_supremacy.yaml`,
`gen_combat_supremacy.py`): land >= 85 %, naval >= 98 %, air >= 95 % targets. Land is measured with the official
trigger `casualties_inflicted_by` (monthly P29_COMBAT, bucketed lower bound vs Indonesian casualties); naval and air
have no loss counters in HOI4, so only force trends are reported. Allied defence (Front Pembelaan Sekutu, weight
300, native `protect` strategy) added after the Syria case in QA3.

## ADR-028 Canon revision "Neraca 2029" + wartime production + session monitor + game-file modification policy (2026-11-27)
**Context** User: "Revisi Modnya" with the Neraca 2029 (unchanged stocks; changed infrastructure, mobilisation to
120 M with +10-20 M active per war year, monthly wartime growth [min, max] for every category, DIA EMP device, supply
doctrine, naval invasion support, NATO / Indonesian naval posture, covert submarines). Then: "QA mendalam ... ketika
aku menjalankan bat, monitoring full secara auto" and "Modifikasi file game nya, saya izinkan ... memakai environment
penuh pc ku (gpu, ram, cpu)".
**Decision**
* Canon (`indonesia_2029.yaml`): new values with `as_stated`, superseded values kept with notes; patrol vessels 640
  added. Mobilisation: ceiling 120 M, progression +15 M per war year (training cap 20 M/yr).
* `gen_war_production.py` + `war_production.yaml`: wartime monthly growth, tier 2 = min .. tier 5 = max; equipment
  to the stockpile, ships via `create_ship` up to an engine ceiling of 8,000 Indonesian ships (beyond: shipyard queue
  counter), ammunition / space / launchers as variables shown in the stats panel.
* `gen_naval_posture.py`: native naval_dominance plans (NATO: Pacific + Indian Ocean; Indonesia: Indian Ocean,
  Pacific, Atlantic, NA west coast, northernmost seas - the map has no Arctic Ocean regions).
* DIA EMP: the existing decision opens from the start in the 2029 canon. Nuclear plant cap 20/state (400 plants).
* `session_monitor.py`: started by spectate.py (both final .bat), read-only notes in reports/sessions/.
* Game-file modification: HOI4's daily simulation runs on one engine thread inside the closed hoi4.exe; no file or
  binary patch can move it to other cores or the GPU, and binary patching risks crashes. "Modifying the game" is done
  through overriding game files from the mod (reversible): render-load defines on the shared main thread (A/B P1),
  simulation-load limits (division / ship ceilings), CPU profile (HIGH priority, power throttling off). Adopted only
  when measured faster.
* Fixes found in this QA: invasion_preparation sign (ISSUE-022), Neo Nusantara members excluded from island
  operations, forward-base repeat flag, intel hook scope, combat measure scope.

## ADR-029 Resupply, Armada Siaga, dockyard growth, varied commander portraits (2026-11-27)
**Context** User screenshots: "Very low supplies" overseas, convoy escort efficiency 16-27 %, escort presence 2-55 %,
patrols 0/2-0/3 active; requests: aggressive resupply, "fleet yang selalu sedia", "Pabrik Galangan ... selalu bertambah
14-160 tiap bulan", more varied general / division-commander faces. Research (HOI4 wiki, community guides): 1
local_supplies = 0.2 supply; escort needs several task forces per fleet; readiness drops when fleets repair.
**Decision**
* `resupply.yaml` / `gen_resupply.py`: state modifier local_supplies_for_controller 100 on every controlled foreign
  state (monthly, war); convoy floor 30,000 (top-up 3,000/month); floating harbors via the AI (unit_ratio 200; the
  stockpile effect rejects naval equipment); national spirit Armada Siaga Nusantara (repair +100 %, navy org +50 %,
  convoy escort +100 %, supply node range +100 %); fleet-AI defines (NAVY_PREFERED_MAX_SIZE 60, escort/patrol mission
  scores near controlled coasts, reserve ratio 0.1, convoy buffer 2.0, repair threshold 0.35); Indonesian mission
  thresholds escort/patrol -90 (lower = more willing; ISSUE-029).
* Forward bases also gain naval bases (repair / refuel near the front).
* Dockyards grow 14 (peace) .. 160 (tier 5) per month on coastal core states; dockyard state cap 300.
* Script-built ships: escort classes first, cap 5,000.
* Portraits: generic pools use all vanilla SE-Asian/Asian faces; the licensed modern roster grows (INS 150, majors 25,
  others 8). Real photos are used only for the named real person, never for random or fictional characters.

## ADR-030 Daily front supply, Logistik Garuda, Armada Kawal Garuda, corps, paced speed 4 (2026-11-27)
**Context** User: "Supply setiap front, setiap battle harus terpenuhi setiap hari, agresif di logistik"; "Armada kapal
harus tersedia, produksi digenjot, perbaikan dipercepat, mobilisasi armada sangat agresif"; lag at maximum speed late
in complex wars. Screenshots: one-task-force fleets at 17-58 %, very low supplies on far fronts.
**Decision**
* Front supply every 3 days (on_daily_INS counter): local_supplies 100 scoped to INS on every state Indonesia controls
  outside its cores and on enemy-held coastal states of active fronts (beachheads). Daily every_state loops were
  rejected for performance.
* National spirit Logistik Garuda: supply x3.5 total, consumption -80 %, out-of-supply penalty -90 %, attrition -80 %,
  grace 720 h (all totals kept above -100 %).
* Armada Kawal Garuda: create_ship only fills the reserve fleet (ships idled); load_oob (vanilla effect) now spawns a
  complete escort fleet monthly in war (4 task forces x 10 escorts) at the main base, inside the script ship cap.
* Naval posture concentrated (ISSUE-032); mission thresholds -90 (ISSUE-029); repair threshold 0.35.
* Late-game lag (ISSUE-033): corps templates for all wartime builders, unit cap 1,200; speed 4 paced at 0.05 s/hour.
