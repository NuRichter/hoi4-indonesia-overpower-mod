# Community modern-era mod audit (Addendum 03 §4.2-4.3)

Data: Steam Web API `ISteamRemoteStorage/GetPublishedFileDetails` (2026-11-22, raw JSON in
`data/raw/community_mods/steam_published_file_details.json`); Steam HTML pages returned HTTP 429, so the API was used.
Millennium Dawn licence from its GitLab project metadata (checked earlier the same day).

Facts that apply to every item:
* The mod targets HOI4 1.20.0.0 (rev 8873). Workshop items
  cannot be subscribed or downloaded here, so none of them can be loaded as a dependency in this environment.
* Without an explicit grant, mod files are the author's copyrighted work: no asset may be copied into Perang2029.

| # | Mod (Workshop id) | Updated | Size | Game version named | Permission statement | Decision |
|---|---|---|---|---|---|---|
| A | Millennium Dawn: A Modern Day Mod (2777392649) | 2026-10-27 | 7,245 MB | 1.19 | GitLab licence CC BY-NC-ND 3.0 (no derivatives); "Do not use other mods or submods with Millennium Dawn unless it expressly states that it is compatible" | **1 Reference only**: equipment categories / tech-tree structure studied; total conversion overriding the same files as Perang2029; no derivative use allowed |
| B | Novum Vexillum 1.19+ (Paradox Mods 139479) | n/a | n/a | 1.19+ (title) | page is JavaScript-rendered, no text retrieved | **1 Reference only** until its licence can be read |
| C | The Fire Rises (3350890356) | 2026-11-05 | 6,222 MB | 1.19 | none found | **1 Reference only** (total conversion, no grant) |
| D | [PROTO] Total Armament Overhaul (3792497694) | 2026-11-02 | 40 MB | 1.19.4 | none found | **1 Reference only**: designer/module architecture |
| E | Advanced Tank Designer (3765940551) | 2026-07-23 | 7.5 MB | 1.19 | none found | **1 Reference only**: tank module logic |
| F | Make Modern Tanks Great Again (3746157316) | 2026-08-20 | 1.2 MB | 1.19 | none found | **1 Reference only** |
| G | Millennium Dawn More Plane Models (3562097190) | 2026-10-17 | 56 MB | MD submod | models partly used with Kaheti_kartli's permission; no grant to third parties | **5 Rejected** for integration (Millennium Dawn submod, no grant) |
| H | Millennium Dawn More Tank Models (3562685596) | 2026-10-17 | 154 MB | MD submod | same as G | **5 Rejected** for integration |
| I | GEO Modern Models Mod for Millennium Dawn (2851016346) | 2024-07-23 | 554 MB | MD submod | "Unauthorised redistribution or modification is prohibited." "(Do not re-texture it either without my permission)" | **5 Rejected**: explicitly prohibited |

Decision categories (§4.3): 1 studied as architecture reference, 2 development dependency, 3 integrated through
permission, 4 reimplemented independently, 5 rejected. **Perang2029's own modern layer is category 4**
(`gen_modern_tech.py` names/years, `gen_ui_modern.py` public-domain imagery). Category 3 is possible only if an
author grants written permission; the user can request it, and it would then be recorded here with the grant text.

Open items: version compatibility with 1.20 cannot be verified without the files; Novum Vexillum licence unread.
