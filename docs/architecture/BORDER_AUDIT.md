# Border audit — modern borders (de facto control, November 2026)

Tool: `tools/p29/border_audit.py` (runs in `build_all.py`, fails the build if a flagged state has no review).
Data: `reports/validation/border_audit.csv`.

## Method
For every one of the 1,081 states: owner in the built mod vs (a) the majority modern country of its **reliable**
province centroids and (b) the vanilla 1936 owner. Only geo points marked `interpolated` are trusted: points outside
the calibration hull (`extrapolated`) were up to ~2 degrees off at the map edges. That error is how Hokkaido was
once given to Russia through a manual override ("536 = Sakhalin/Kurils" - state 536 is Hokkaido).

## Corrections (2026-11-22)
| State | Was | Now | Reason |
|---|---|---|---|
| 536 Hokkaido | SOV | **JAP** | wrong override based on extrapolated points |
| 80 (Northern) Bukovina | ROM | **UKR** | Chernivtsi oblast; all reliable provinces in Ukraine |
| 147 Salla | FIN | **SOV** | area ceded 1940; 3/3 reliable provinces in Russia |
| 490 Pastaza | ECU | **PRU** | Amazon territory, Peruvian since the 1942 Rio Protocol |
| 705 Sao Tome | EQG | **STP** (new tag) | independent since 1975 |
| 725 Nauru | FIJ | **NRU** (new tag) | independent since 1968 |
| 639 Gilbert Islands | FIJ | **KIR** (new tag) | Kiribati, independent since 1979 |
| 643 Ellice Islands | FIJ | **TUV** (new tag) | Tuvalu, independent since 1978 |
| 633 Marshall Islands | FSM | **MHL** (new tag) | Republic of the Marshall Islands, separate from Micronesia |
| 296 Guinea-Bissau, 702 Cape Verde | (POR after an editing slip) | **GNB / CBV** | regression found by the audit itself, fixed |
New tags get flags drawn from the national flag designs (public-domain state symbols), history from the world
database, no armed forces where the country has none.

## Reviewed and kept (de facto control)
Crimea, Donetsk, Luhansk, Kaliningrad, South Sakhalin, Kurils: Russia (Ukrainian / Japanese claims stay as cores or
claims). Kherson and Zaporizhzhia: Ukraine (regional capitals Ukrainian-held). Taiwan: FOR. Somaliland: Somalia (not
recognised). Western Sahara: Morocco. Kashmir: India / Pakistan as administered. Kosovo independent. Hong Kong and
Macau: China. Gibraltar, Falklands, South Georgia: UK. Saint Pierre and Miquelon: France. Trans-Olza: Czechia.
Istria: Croatia (small Slovenian share cannot be split - province moves crash v1.20).

## Known limits
* States cannot be split or created in v1.20 without crashing (ADR-004), so mixed states follow their majority.
* West Bank / Gaza (PAL) and Lesotho/Eswatini remain inside larger vanilla states for the same reason.
