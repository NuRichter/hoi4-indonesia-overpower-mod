# PERANG2029 — Operation Garuda (mod HOI4 v1.20 "Operation Postern")

Simulasi dunia modern skala nyata. Indonesia di bawah Presiden Transisional **Arya Wiratama** (skenario fiksi
sejarah alternatif) bangkit dari Revolusi 2026 menjadi kekuatan militer raksasa pada 2029. Semua negara dikendalikan
AI; Anda menonton. Hasil akhir tidak ditentukan — ditentukan oleh keputusan AI (36 kemungkinan akhir).

> Skenario Indonesia 2029 adalah asumsi fiksi pengguna, bukan klaim tentang kemampuan Indonesia yang sebenarnya.

## Menonton

| Peluncur | Isi |
|---|---|
| `Tonton AI - Revolusi 2026.bat` | mulai 12 Des 2026 (Pemerintahan Transisi) |
| `Tonton AI - Perang 2029.bat` | mulai 1 Jan 2029 (Indonesia kekuatan kanon) |
| `Tonton AI - Perang Total 2029.bat` | 2029 + AS menyatakan perang pada hari pertama |
| `Rekam Timelapse - Perang 2029.bat` | seperti Perang 2029 + rekaman MP4 (ffmpeg) ke `reports/timelapse/` |

Peluncur membuat mod overlay sementara (bookmark + intel penuh), membuka HOI4 dalam mode *hands-off*, lalu
mematikan kabut perang (`fow`). Panel **Komando Nusantara — Statistik Nyata** (kiri atas) menampilkan angka hidup:
personel termobilisasi, tier mobilisasi, amunisi, ICBM konvensional, ketahanan logistik, kepribadian strategis AI,
dan pembanding AS/Tiongkok/Rusia/India. `dlc_load.json` dikembalikan otomatis saat game ditutup.

Prasyarat sekali saja: `python -m venv tools\.venv` lalu `tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt`.

## Apa yang dimodelkan

* **Skala nyata (1:1)**: penduduk = manpower; 1 senjata ringan / tank / kendaraan / meriam / pesawat / kapal / rudal =
  1 unit; hulu ledak nuklir SIPRI (batas engine 999 + cadangan otomatis); pabrik dari belanja pertahanan & PDB
  (1 IC = US$1 juta); sumber daya dalam satuan nyata (1 minyak = 1.000 barel/hari, 1 baja = 50.000 t/tahun, 1 batu bara
  = 1 juta t/tahun, ...); bauran listrik nyata. Lihat `docs/data-dictionary/WORLD_DATA_SCHEMA.md`.
* **Basis data dunia**: 194 negara berdaulat/parsial dengan sumber, tahun, dan tingkat keyakinan untuk setiap angka
  (Global Firepower 2026, CIA Factbook, SIPRI, IMF, USGS, worldsteel, Energy Institute, IAEA). `data/normalized/`.
* **Peta modern**: perbatasan modern di atas mesh provinsi vanilla (97,6 % provinsi sesuai), 1.014 nama provinsi dan
  472 nama kota modern, Suriname, Sudan Selatan, Sakhalin/Kuril. Keterbatasan engine: `docs/architecture/MAP_ARCHITECTURE.md`.
* **Indonesia 2029 (kanon pengguna)**: 295,4 jt penduduk; 2,5 jt aktif + 7,2 jt cadangan; 17.300 tank; 550.000 kendaraan
  lapis baja; 157.200 artileri; 31.797 pesawat; 790.000 drone; 7 kapal induk, 21 LHA, 32 kapal induk drone, 5 mothership,
  541 perusak, 201 fregat, 239 korvet, 1.120 kapal selam, ~1.700 kapal lain; 131.000 ICBM **konvensional**; 778 pabrik
  militer, 87 galangan, 432 kilang, 103 PLTN; stok amunisi & ketahanan logistik sebagai variabel. Nuklir Indonesia:
  parameter, bawaan 0.
* **Mesin Mobilisasi Nasional**: tekanan perang → tier 0–5 → kontrol wajib militer menuju target (9 jt → 90 jt maks),
  dibatasi kapasitas latihan, dengan biaya kualitas, barang konsumsi, stabilitas.
* **AI strategis**: 6 kepribadian, 5 kebijakan retaliasi, respons terhadap deklarasi perang, kewajiban pertahanan
  bersama (hanya defensif), ekspansi dengan batas jangkauan global, koalisi anti-hegemoni dunia.
* **Mesin akhir sejarah**: 36 arketipe (kemenangan global, kemenangan strategis, damai/gencatan, kekalahan,
  pembubaran/transformasi) — hanya satu akhir final, termasuk rangkaian Federasi Bumi.

## Pengembangan

* Arsitektur: `docs/architecture/SYSTEM_ARCHITECTURE.md`, alur data `DATA_FLOW.md`, AI `AI_ARCHITECTURE.md`
* Build: `tools\.venv\Scripts\python.exe tools\p29\build_all.py` (urutan resmi; `--data` membangun ulang basis data)
* Tes: `tools\.venv\Scripts\python.exe tools\p29\run_tests.py <kasus>`; laporan dari log game:
  `tools\p29\final_report.py reports\simulation\<kasus>.json`
* Keputusan desain: `docs/design-decisions/ADR_INDEX.md`; perubahan: `docs/development/CHANGELOG.md`;
  masalah terbuka: `docs/architecture/ISSUE_INVENTORY.md`
* Kredit media: `docs/credits/`
