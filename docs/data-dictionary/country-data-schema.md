# Country Data Schema

## 1. Observed record (`data/normalized/world_observed.json → countries[i]`)

```json
{
  "iso3": "IDN", "tag": "INS", "name": "Indonesia", "official_name": "Republic of Indonesia",
  "classification": "sovereign_un", "sovereign_iso3": "IDN", "represented_in_game": true,
  "government_type": "presidential republic",
  "capital": {"name": "Jakarta", "lat": -6.17, "lon": 106.82, "source": "cia_factbook"},
  "quantities": {
    "population": {"value": 281562465, "unit": "persons", "reference_year": 2026, "source": "gfp_2026",
                   "confidence": "secondary_compiled", "layer": "observed", "notes": ""},
    "natural_rubber_t": {"value": 2650000, "unit": "t/yr", "reference_year": 2023,
                         "source": "analyst_estimate:data/curated/natural_rubber_2023.csv", "confidence": "low", ...},
    "nuclear_warheads_stockpile": {"value": null, "confidence": "missing", ...}
  }
}
```

Confidence vocabulary: `official_registry`, `official_statistics`, `official_estimate`, `industry_association`,
`industry_statistics`, `expert_estimate`, `secondary_compiled`, `low`, `missing`, plus for layer B
`scenario_defined` and `projection_low`.

## 2. Engine target record (`data/normalized/engine_targets.json → "2026"|"2029" → TAG`)

Every native value is `{"v": <value>, "rule": <rule id>, "src": <provenance or formula inputs>}`; e.g.

```json
"mil_factories": {"v": 145, "rule": "F1_mil", "src": "milex=954000000000.0 ppp_factor=1.00 share=0.25"},
"tanks": {"v": 4666, "rule": "Q1_one_to_one", "src": "gfp_2026:2026"},
"conscription_law": {"v": "volunteer_only", "rule": "P2_law_by_share", "src": "share=0.0062"}
```

Rule ids are defined in `data/scenarios/engine_conversion.yaml` and listed in `world-data-schema.md §4`.
Indonesia 2029 values carry `rule = scenario_assumption` (user canon) or `engine_parameter` (needed by the engine
but not specified by the user, e.g. civilian factories 450, nuclear warheads 0).

## 3. Scenario record (`data/scenarios/indonesia_2029.yaml`)

User figures are stored verbatim with `as_stated` text; ambiguities are explicit
(`munitions.missiles_all_types.ambiguity`, `munitions.weapons_all_types.ambiguity`); the 2039 logistics targets keep
the user's year label.

## 4. Simulation record (layer C)

`reports/simulation/<case>.json`: `p29_log` lines (`P29_PROBE` per power per month, `P29_MOB`, `P29_SAI`,
`P29_SAI_RESPONSE`, `P29_THEATRE`, `P29_ENDCHECK`, `P29_ENDING`) + harness measurements (speed, RAM, errors).
