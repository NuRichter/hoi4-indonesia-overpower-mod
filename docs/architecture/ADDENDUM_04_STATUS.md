# Addendum 04 — Garuda Technological Supremacy: status

## Milestone B — naming and equipment taxonomy: DONE (catalogue Layer A)
* Generator `tools/p29/catalogue/generate.py` (deterministic), name pools `tools/p29/catalogue/names.py`,
  validator `tools/p29/catalogue/validate.py`; both run in `build_all.py`.
* Output: `data/catalogue/garuda_catalogue.json` (6,208 records), readable exports `docs/catalogue/<domain>.csv`,
  report `reports/validation/catalogue_report.md`.

| Test | Target | Records | Result |
|---|---|---|---|
| N01 naval designs | 250 | 560 | PASS |
| L01 land designs | 1,200 | 1,204 | PASS |
| A01 aircraft / helicopters / drones | 450 | 844 | PASS |
| W01 weapons and artillery | 1,000 | 1,000 | PASS |
| M01 ammunition designations | 1,500 | 2,226 | PASS |
| S01 spacecraft | 40 | 40 | PASS |
| R01 missile / strategic aerospace | 150 | 150 | PASS |
| T01 space technologies | 60 | 72 | PASS |
Integrity: unique IDs, names and localisation keys; every prerequisite resolves to a catalogue technology; upgrade
chains resolve; families never span domains; every record declares its Layer-B representation.

### Design grammar
* Design = FAMILY (unique themed name) x BLOCK (generation, introduction year) x CONFIGURATION (role variant that
  changes the abstract gameplay profile: command, reconnaissance, amphibious kit, autonomous, ...). No serial-number
  copies.
* Family names: naval = islands, seas, straits, sea deities; land = wayang figures, traditional weapons, fauna,
  volcanoes, historical kingdoms; air = birds, winds, sky realms; space = stars and Javanese/Sanskrit astronomy;
  weapons = traditional arms and flora; missiles = astra of the epics. A name is used by one family only.
* Naval: `Kelas <Name> Blok <I/II> (<configuration>)`, hulls `KRI <Name>-01..`; land/air: model designation
  `<CODE>-<number>[A]`; ammunition: `<CODE>-<class>/<block> <class label>` with abstract classes (assault, training,
  tracer, armour-piercing, long-range, smoke, illumination, interceptor, decoy, mission payload) - no compositions
  or specifications.
* Horizons (Addendum 04 §1.1): naval generations 2-4, land 1-2, air 2-4, space 2-4; a generation records its
  fictional horizon in years (2: +10, 3: +20, 4: +30).
* Missiles are conventional (`nuclear: false`); nuclear inventory stays the separate ADR-007 parameter.

### Layer B (runtime) - honest state
| Representation | Records | Meaning |
|---|---|---|
| catalogue_grouped | 2,416 | ammunition, most missiles and spacecraft: shown in the catalogue, mapped to existing inventory variables |
| planned_runtime_* | 3,792 | designs that Milestone H turns into HOI4 equipment variants / ship and plane designs / technologies |
Nothing from the catalogue is in the game yet. Graphics: 6,024 records have no artwork yet (Milestone H).

## Next milestones
* A — public 2029 baseline document (sources, uncertainties) for the horizon claims.
* C/D/E/F/G — per-domain runtime mapping: select flagship families per category as real equipment variants with
  production cost, resources and technologies; keep the rest as documented catalogue variants.
* G — space: orbital transport as a capacity-limited deployment decision (§8.4), abstract space superiority.
* H/I — icons and models for the runtime families, encyclopedia view, modern presentation for every country.
* J — performance test of the expanded equipment set.
