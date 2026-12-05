<p align="center">
  <img src="docs/images/banner.jpg" alt="HOI4 Indonesia Overpower Mod" width="100%">
</p>

<h1 align="center">HOI4 Indonesia Overpower Mod</h1>

<p align="center">
  <b>The modern world at real scale, an Indonesia nobody has seen yet, and an AI that plays it all out while you watch.</b>
</p>

<p align="center">
  <a href="https://github.com/NuRichter/hoi4-indonesia-overpower-mod/releases/latest"><img src="https://img.shields.io/github/v/release/NuRichter/hoi4-indonesia-overpower-mod?style=flat-square&color=8b1e2b&label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/Hearts_of_Iron_IV-1.20-8b1e2b?style=flat-square" alt="Hearts of Iron IV 1.20">
  <img src="https://img.shields.io/badge/start_dates-2026_%7C_2029-1f2a36?style=flat-square" alt="Start dates 2026 and 2029">
  <img src="https://img.shields.io/badge/countries-194-1f2a36?style=flat-square" alt="194 countries">
  <img src="https://img.shields.io/badge/endings-36-1f2a36?style=flat-square" alt="36 endings">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1f2a36?style=flat-square" alt="MIT licence"></a>
</p>

<p align="center">
  <a href="#what-it-is">What it is</a> ·
  <a href="#the-world">The world</a> ·
  <a href="#the-scenario">The scenario</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#your-president">Your president</a> ·
  <a href="#for-modders">For modders</a> ·
  <a href="#licence">Licence</a>
</p>

<br>

## What it is

In game the mod is called **Perang 2029: Bangkitnya Nusantara** ("War of 2029: The Rise of the Archipelago").

It replaces the 1936 world with today's. Borders, leaders, armies, factories and resources come from public sources and
are counted one to one: one tank in the real world is one tank in your stockpile. Into that world it drops a
fictional Indonesia that rose from a revolution in late 2026 and, by 2029, fields a military the size of a continent.

Then you sit back. Every country, Indonesia included, is run by the AI. You get the map, the news, the rankings
board and one of 36 endings.

> [!NOTE]
> Indonesia's numbers here are a story, not an estimate. Everyone else is modelled from real data. Real public
> figures keep their real offices, but what happens to them in the story is fiction. In-game text is written in
> Bahasa Indonesia.

<p align="center">
  <img src="docs/images/screen-fleet.jpg" width="24%" alt="Loading screen: Armada Nusantara">
  <img src="docs/images/screen-air.jpg" width="24%" alt="Loading screen: Supremasi Udara">
  <img src="docs/images/screen-space.jpg" width="24%" alt="Loading screen: Program Antariksa">
  <img src="docs/images/screen-navy.jpg" width="24%" alt="Loading screen: Ketahanan Atrisi">
</p>

## The world

**Countries at real scale.** A database of 194 sovereign and partly recognised states drives everything. Each value
carries its source, year and confidence: Global Firepower 2026, the CIA World Factbook, SIPRI, the IMF, USGS,
worldsteel, the Energy Institute and the IAEA. Population is manpower. Factories follow defence spending and GDP.
Oil is counted in thousands of barrels a day, steel in tens of thousands of tonnes a year.

**Armies one to one.** Orders of battle for 171 countries are generated from their real inventories: divisions,
ships and aircraft in service, with the rest sitting in the stockpile. Nuclear arsenals follow SIPRI.

**A modern map.** Modern borders on top of the vanilla province mesh, 1,014 renamed states, 472 modern city names,
and South Sudan, Suriname and the Kurils where they belong today. Countries go by their official names, so the map
reads Federal Republic of Germany, Republic of Côte d'Ivoire and United Kingdom of Great Britain and Northern Ireland.

**Faces you recognise.** 140 current heads of state and government and 484 modern commanders in 138 countries, all
with freely licensed photos.

**A modern tech tree.** Research years shifted forward by eighty years and renamed to match, plus the Garuda catalogue:
6,208 fictional Indonesian designs, from rifle rounds to spacecraft.

## The scenario

**Two starts.**

| Start | Date | Setting |
|---|---|---|
| Revolusi Nusantara | 12 December 2026 | A transitional government takes power after a year of unrest. Indonesia is still small. |
| Perang Dunia | 1 January 2029 | Indonesia at full strength. The world has noticed. |

**Indonesia in 2029.** 295.4 million people. 2.5 million active troops and 7.2 million reserves. 17,300 tanks,
550,000 armoured vehicles, 157,200 artillery pieces. 31,797 aircraft and 790,000 drones. At sea: 7 aircraft carriers,
21 helicopter carriers, 32 drone carriers, 5 motherships, 541 destroyers, 201 frigates, 239 corvettes and 1,120
submarines. No nuclear weapons and no ICBMs. All of it lives in one editable file, `data/scenarios/indonesia_2029.yaml`.

**A war economy that grows.** War pressure lifts the national mobilisation through six tiers, toward a ceiling of
120 million under arms, adding 10 to 20 million a year. Training capacity, consumer goods and stability set the pace.
Thirty one production categories expand every month the war goes on.

**An AI with opinions.** Six strategic personalities and five retaliation policies. NATO and the US treaty allies go
to war together. The United States mobilises too, though not as hard. A tension ladder (Operasi Ketegasan) decides
when talk turns into war. A defence pact (Pakta Pertahanan Nusantara) lets friends join Indonesia in stages, and a
regional union (Neo Nusantara) gives Malaysia, Brunei, the Philippines, Timor-Leste and Papua New Guinea a choice.

**Campaigns, not just borders.** Staged theatres across the Pacific and Indian Oceans, Africa, Europe and the
Americas. Landings by sea, by air and from orbit. A goal-based naval AI that keeps fleets where they matter.

**Thirty six endings.** Five families, from global victory to collapse, with only one final ending per game. The
longest road leads to the Earth Federation, and the rest of humanity fights it as a last stand.

**Made for watching.** 34 dramatic news events, a live World Rankings board for power and casualties, modern loading
screens and a small radio of public domain military marches.

## Getting started

**You need** Hearts of Iron IV 1.20 on Windows 10 or 11. The mod was built and tested with every DLC enabled; fewer
DLC has not been tested. Like any mod that changes the rules, it turns achievements off.

There are two ways in:

| | You need | Good for |
|---|---|---|
| **The release zip** | Just the game | Playing, or watching the AI by hand |
| **The full repo** | The game and Python 3.12+ | One-click spectator launchers, your own president, rebuilding the mod |

### From the release zip

1. Download `Perang2029-<version>.zip` from the [latest release](https://github.com/NuRichter/hoi4-indonesia-overpower-mod/releases/latest).
2. Unzip it into `Documents\Paradox Interactive\Hearts of Iron IV\mod\`. You should end up with a `Perang2029` folder
   and a `perang2029.mod` file side by side.
3. Enable **Perang 2029: Bangkitnya Nusantara** in the Paradox launcher, start the game and pick one of the two starts.

To watch instead of play, open the console in game (the key under Esc) and type `observe`.

### From the full repo

1. Clone the repository, or use the green **Code** button and **Download ZIP**.
2. Install [Python](https://www.python.org/downloads/) 3.12 or newer, then run this once from the project folder:

   ```powershell
   python -m venv tools\.venv
   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
   ```

3. Double-click one of the launchers in the project folder:

   * `PERANG2029 - Mulai 2026 (Revolusi Nusantara).bat`
   * `PERANG2029 - Mulai 2029 (Perang Dunia).bat`

The launcher registers the mod, tunes HOI4 for your screen and starts the game with every country on AI. Each
session writes its own notes to `reports/sessions/`. To play rather than watch, run
`tools\.venv\Scripts\python.exe tools\p29\install.py` once and start the game from the Paradox launcher.

<details>
<summary>What the launcher changes on your PC</summary>

<br>

`tools/p29/pc_tune.py` runs first. It sets HOI4's resolution and refresh rate to your monitor's, turns on 16x
anisotropic filtering, asks Windows to run `hoi4.exe` on your fastest GPU and switches on Game Mode. The game itself
starts at high CPU priority. Everything is per user and a backup is written first. To undo it:

```powershell
tools\.venv\Scripts\python.exe tools\p29\pc_tune.py --revert
```

</details>

<details>
<summary>HOI4 is not in the default Steam folder</summary>

<br>

The tools look in your Steam libraries and in the usual folders on drives C to F. If yours lives somewhere else,
create `tools\game-folder.txt` with the full path on one line, for example `D:\Games\Hearts of Iron IV`.
That file never leaves your PC.

</details>

## Your president

Indonesia's president is whoever you put in the [`president/`](president/) folder. Name a photo after the person,
drop it in, double-click `Apply President Photo.bat`:

```
president/Budi Santoso.jpg   ->   President Budi Santoso, with that face, in every portrait, event and ending
```

Out of the box the president is the fictional Arya Wiratama, shown as a silhouette. Your photo and name stay on your
PC: git ignores them, so they never end up in a commit. This needs the full repo with Python. The
[folder guide](president/README.md) has the details.

## For modders

Almost nothing under `Perang2029/` is written by hand. Python generators in `tools/` build it from data, so the right
way to change the mod is to change the data or the generator and rebuild.

```powershell
tools\.venv\Scripts\python.exe tools\p29\build_all.py          # every generator, then QA
tools\.venv\Scripts\python.exe tools\p29\build_all.py --data   # rebuild the world database from raw sources first
```

The build stops at the first failure and ends with three checks: a deep QA pass (braces, effects, events, sprites,
ideas, localisation), the static validator and an audit. A clean build changes nothing on a second run, and a fresh
clone builds without touching a single tracked file.

```
data/
  raw/           source downloads, kept byte for byte with their provenance
  normalized/    the world database (layer A: what is observed)
  scenarios/     Indonesia 2029, mobilisation, campaigns, endings (layer B: what is imagined)
Perang2029/      the mod the game loads (generated)
president/       the president's photo and name
tools/           generators, the test harness and the launchers
docs/            architecture, decisions, data dictionary, credits
```

**Testing.** `tools/p29/harness.py` runs the real game in a throwaway overlay mod, so the mod itself is never
patched for a test. Cases live in `tools/p29/run_tests.py`:

```powershell
tools\.venv\Scripts\python.exe tools\p29\run_tests.py --list
tools\.venv\Scripts\python.exe tools\p29\run_tests.py N02_country_names_5d
```

**Reading on.**
[System architecture](docs/architecture/system-architecture.md) ·
[Data flow](docs/architecture/data-flow.md) ·
[AI](docs/architecture/ai-architecture.md) ·
[Map](docs/architecture/map-architecture.md) ·
[Design decisions](docs/design-decisions/adr-index.md) ·
[Build guide](docs/development/build-guide.md) ·
[Known issues](docs/architecture/issue-inventory.md) ·
[Changelog](docs/development/changelog.md)

## Contributing

Bug reports are welcome, through the forms under [Issues](https://github.com/NuRichter/hoi4-indonesia-overpower-mod/issues/new/choose).
If you want to take the mod somewhere else, fork it and make it yours. The [contributing guide](.github/CONTRIBUTING.md)
explains how the pieces fit, and the [code of conduct](.github/CODE_OF_CONDUCT.md) applies everywhere in this repo.

## Licence

The code, the scenario and everything else written for this project are under the [MIT licence](LICENSE). Use them,
change them, share your version. Just keep the licence notice with it.

Some files were made by other people and keep their own terms:

* **Photos, portraits and recordings** come from Wikimedia Commons, Wikidata and the Internet Archive under public
  domain or free licences. Each one is listed with its author and licence in [`docs/credits/`](docs/credits/).
* **`data/raw/`** holds copies of public sources exactly as they were downloaded, each under its publisher's terms.
  The numbers drawn from them are cited per value in `data/normalized/`.
* **Files based on vanilla Hearts of Iron IV** remain Paradox Interactive's and are only useful with a copy of the game.

Hearts of Iron IV is a trademark of Paradox Interactive. This is an unofficial fan project and is not affiliated with
or endorsed by Paradox.

<br>

<p align="center">
  <sub>Designed with heart by <a href="https://github.com/NuRichter">NuRichter</a></sub>
</p>
