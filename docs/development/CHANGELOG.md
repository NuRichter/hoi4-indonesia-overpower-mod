# Engineering Changelog

## 2026-11-21 — Operation Garuda, Milestone A (forensic audit)

Changed / added (no runtime-mod files modified):
- Git repository initialised; baseline commit `3f992e7`; timestamped zip + SHA-256 manifest outside the workspace.
- `tools/.venv` isolated environment (numpy, scipy, shapely, Pillow, PyYAML, jsonschema, psutil, requests).
- `tools/p29/` package: `paths.py` (single path registry), `audit.py` (static forensic audit),
  `harness.py` (overlay-mod test harness with probes, speed/RAM measurement), `run_baseline.py`,
  `fetch_sources.py` (raw data + provenance register), `geo_engine.py` (map calibration, province → modern country),
  `registry.py` (ISO3 ↔ HOI4 tag registry seed).
- `tools/fetch_gfp.py`: Global Firepower 2026 extractor for all 145 countries; raw HTML moved to `data/raw/gfp_2026/`.
- Raw sources downloaded with provenance: Natural Earth admin-0/admin-1, GeoNames cities15000, OWID energy,
  CIA World Factbook (262 files), Wikipedia data tables (with revision ids).
- Docs: BASELINE_REPORT, COMPATIBILITY, SYSTEM_ARCHITECTURE, ISSUE_INVENTORY, ADR_INDEX (ADR-001..007).

Tests run: static audit; in-game vanilla_1936 (150 d), mod_revolusi_2026 (65 d), mod_perang_2029 (64 d).
Known problems: see `docs/architecture/ISSUE_INVENTORY.md`.
Rollback: `git checkout 3f992e7 -- .`
