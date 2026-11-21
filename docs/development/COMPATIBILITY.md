# Compatibility and Environment

Discovered locally on 2026-11-21 (not assumed).

| Item | Value | How discovered |
|---|---|---|
| OS | Windows 11 Pro 10.0.26300 | `Win32_OperatingSystem` |
| CPU | AMD Ryzen 5 9600X, 6 cores / 12 threads | `Win32_Processor` |
| RAM | 31.1 GB (≈16 GB free at audit time) | `Win32_OperatingSystem` |
| GPU | NVIDIA GeForce RTX 5060 Ti + AMD Radeon iGPU | `Win32_VideoController` |
| Disk C: | 279 GB free | `Get-PSDrive` |
| HOI4 install | `C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV` (default Steam layout) | `hoi4.exe` probe in `tools/p29/paths.py` |
| HOI4 version | **Operation Postern v1.20.0.0.8873 (0c4f)**, rawVersion 1.20.0.0 | `launcher-settings.json` |
| DLC folders | 49 (dlc001 … dlc054, incl. Götterdämmerung, No Compromise No Surrender, Thunder at our Gates, To the Bitter End) | `dlc/` |
| User data | `Documents\Paradox Interactive\Hearts of Iron IV` | default path, overridable with `P29_USER_DIR` |
| Mod registration | `mod/perang2029.mod` → absolute `path=` to `Perang2029/`; enabled via `dlc_load.json` | file inspection |
| Python | 3.14.10 (system) — project tooling runs in **`tools/.venv`** (numpy 2.5, scipy 1.18, shapely 2.2, Pillow 13, PyYAML, jsonschema, psutil) | `python --version`, venv |
| Git | 2.56.0; repo initialised 2026-11-21, `core.autocrlf=false` (repo-local) | `git --version` |
| ffmpeg | 9.0.2 (winget) — used for timelapse capture/inspection | `which ffmpeg` |
| VS Code | 1.145.2 (CWTools extension candidate) | `code --version` |
| .NET SDK | not installed (CWTools CLI would need it) | `dotnet` missing |

## Engine facts relevant to this mod (v1.20)

* `coal` is a strategic resource and feeds an **energy** system (`RESOURCE_TO_ENERGY_COEFFICIENT = 9`,
  `BASE_ENERGY_COST = 0.25` per factory, scaling to a cap of 6.6). Powered factories: 4.5 IC/day (mil), 5 CP/day (civ).
* Native missile equipment exists: `ballistic_missile_equipment`, `guided_missile_equipment`,
  `sam_missile_equipment`, `nuclear_missile_equipment` (mission `drop_nuke`), plus `mothership_equipment`.
* Custom buildings are supported (`common/buildings`, `special_icon`, `state_modifiers`, `country_modifiers`,
  `province_max`/`state_max`).
* Script variables are fixed-point (≈ ±2,147,483 with 3 decimals). Engine-side counters exist in thousands
  (`manpower_k`, `fuel_k`, `casualties_k`, `num_equipment_in_armies_k`). Real quantities above ~2 million
  must be stored scaled (thousands/millions) in variables.
* `on_daily/on_weekly/on_monthly` are **per-country** on_actions; `on_monthly_TAG` exists.
* Console: `observe`, `fow`, `gamespeed 0-5` exist in release builds (see `documentation/console_commands_documentation.md`).

## Steam Workshop

Workshop items (e.g. *The Fire Rises*, id 3350890356)
cannot be subscribed from here. The Fire Rises is used only as a design reference from public pages; none of its
files or assets are copied.

## The Fire Rises (design reference only)

Public sources (Steam Workshop changelog/description, TV Tropes) describe it as an alternate-2020 modern-day mod
(divergent events, civil-war factions, Russo-Ukrainian war scenario) targeting **HOI4 1.17** (release 1.0.8 "Red Dawn").
It is therefore not compatible with this installation (1.20) and is not used as a dependency. Used only
as inspiration for the "small divergence → different world" narrative framing; no files or assets were copied.
Sources: https://steamcommunity.com/sharedfiles/filedetails/changelog/3350890356 ,
https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/TheFireRisesMod
