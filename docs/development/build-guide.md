# Build Guide

## 1. One-time setup

```powershell
cd "Mod Indonesia Overpower"
python -m venv tools\.venv
tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
```

Game and user-data paths are auto-discovered by `tools/p29/paths.py`; override with the environment variables
`P29_GAME_DIR` and `P29_USER_DIR` if HOI4 lives elsewhere.

## 2. Data acquisition (network; only when refreshing sources)

```powershell
tools\.venv\Scripts\python.exe tools\p29\fetch_sources.py       # Natural Earth, GeoNames, OWID, Factbook
tools\.venv\Scripts\python.exe tools\p29\fetch_gfp.py           # Global Firepower 2026, 145 countries (cached HTML)
```

Every download is registered in `data/provenance/source_register.json` (URL, UTC time, SHA-256, licence).
Raw files under `data/raw/` are never edited (git attribute `-text`).

## 3. Data engine

```powershell
tools\.venv\Scripts\python.exe tools\p29\geo_engine.py          # map calibration + province -> modern country
```

(Further data-engine steps are added here as Milestones C-F land.)

## 4. Runtime generation (legacy generators, still authoritative for these files)

Order matters (`build_world` runs twice because it consumes `airbase_needs.json` written by `build_countries`):

```powershell
cd tools
python analyze_equipment.py; python extract_docs.py
python build_world.py; python build_countries.py; python build_leaders.py
python build_indonesia.py; python build_world.py
python build_focus.py; python build_story.py
python neutralize_vanilla_events.py; python build_media.py; python build_music.py
python validate_mod.py
```

Reproducibility check (2026-11-21): running the full sequence twice yields **no content change** in
`Perang2029/` (only line endings differed before `.gitattributes` normalisation).

## 5. Tests

```powershell
tools\.venv\Scripts\python.exe tools\p29\audit.py               # static forensic audit -> reports/baseline/audit.json
tools\.venv\Scripts\python.exe tools\p29\run_baseline.py        # in-game runs via overlay mod -> reports/baseline/
```

Tests never modify `Perang2029/` (ADR-001). Close HOI4 before running in-game tests; the harness kills `hoi4.exe`.

## 6. Directory roles

| Path | Role | Edited by |
|---|---|---|
| `Perang2029/` | HOI4 runtime | generators (+ hand-written script where noted in file headers) |
| `data/raw/` | downloaded originals | fetch scripts only |
| `data/extracted/` | 1:1 parsed tables per source | extract scripts |
| `data/normalized/` | canonical world database | data engine |
| `data/scenarios/` | projections + user scenario | hand-maintained YAML + data engine |
| `data/engine/` | facts read from the installed game | `analyze_equipment.py`, `extract_docs.py`, `dump_states.py` |
| `data/legacy/` | intermediates of the legacy generators | legacy generators |
| `assets/source/` | licensed source media + manifests | fetch scripts |
| `reports/` | validation reports (committed); test runs and session notes (local only) | harness / audit |
| `president/` | the president's photo and name | you, then `tools/p29/president.py` |
| `build/` | disposable (test overlay mod) | harness |
