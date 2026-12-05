# Data Flow

```text
 data/raw/                         (downloaded originals, byte-exact, SHA-256 in data/provenance/source_register.json)
   gfp_2026/*.html  factbook/*.json  wikipedia/*.html(+revid)  usgs/*.pdf  naturalearth/*.geojson  geonames/  owid/
        │  tools/p29/fetch_gfp.py (parse), tools/p29/extract_all.py
        ▼
 data/extracted/*.csv              (long format: iso3, field, value, unit, year, source_id, raw_name)
        │  tools/p29/build_world_db.py  (field precedence, confidence, nulls kept)
        ▼
 data/normalized/world_observed.json   LAYER A (observed, 194 sovereign/partial entities)
 data/normalized/geo/province_geo.csv  (tools/p29/geo_engine.py: map calibration, province → modern country)
        │
        │   data/scenarios/  LAYER B: indonesia_2029.yaml (user canon), projection_2029.yaml, mobilization.yaml,
        │                    strategic_ai.yaml, endings.yaml, map_modern_fixes.yaml, engine_conversion.yaml,
        │                    equipment_prices.yaml
        ▼
 tools/p29/engine_map.py  ──►  data/normalized/engine_targets.json   (native values + rule id + provenance)
        │
        ▼  tools/p29/build_all.py (authoritative order)
 Perang2029/  runtime: history/states (build_world.py), history/countries + units (gen_countries.py, build_indonesia.py,
              gen_indonesia_2029.py), common/* rules (gen_engine_rules.py), map names (gen_map_modern.py),
              mobilisation (gen_mobilisation.py), endings (gen_endings.py), strategic AI (gen_strategic_ai.py)
        │
        ▼  HOI4 (hands-off) via tools/p29/harness.py or tools/p29/spectate.py
 LAYER C: game.log P29_* lines ──► reports/simulation/*.json ──► tools/p29/final_report.py ──► *_report.md
```

Layer C never flows back into A or B (ADR-002).
