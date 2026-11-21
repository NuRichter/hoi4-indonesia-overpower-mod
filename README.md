# Perang 2029: Bangkitnya Nusantara (mod HOI4 v1.20 "Operation Postern")

Skenario modern alternatif. Indonesia di bawah Presiden Transisional **Arya Wiratama** bangkit dari Revolusi 2026 menjadi kekuatan militer peringkat 3 dunia, lalu menghadapi **Krisis 2029**.

## Cara main / menonton

| Cara | Langkah |
|---|---|
| **Tonton AI (Perang 2029)** | Klik dua kali `Tonton AI - Perang 2029.bat`. Game terbuka, AI memainkan Indonesia dan seluruh dunia. Anda hanya menonton. |
| Tonton AI (Revolusi 2026) | `Tonton AI - Revolusi 2026.bat` |
| Main sendiri | Jalankan HOI4 biasa. Mod aktif via `Documents/Paradox Interactive/Hearts of Iron IV/dlc_load.json`. Pilih bookmark **Revolusi Nusantara** (12 Des 2026) atau **Perang 2029** (1 Jan 2029). |

## Isi mod

- **Dunia modern 2026**: 1.081 state dipetakan ulang ke perbatasan modern; 171 negara dengan ideologi, hukum, teknologi, special project, desain kapal/pesawat/tank modern; populasi PBB 2025; militer berdasarkan **Global Firepower 2026** (40 negara riil) dan proyeksi **2029** (`reference/projections_2029.md`). Perang Rusia-Ukraina masih berjalan di awal 2026, NATO = faksi pimpinan AS.
- **Pemimpin dunia nyata** (13 negara, potret resmi berlisensi bebas): Trump, Xi Jinping, Putin, Takaichi, Lee Jae-myung, Kim Jong Un, Albanese, Anwar Ibrahim, Lawrence Wong, Marcos Jr., Anutin, Macron, Zelenskyy. Kredit: `CREDITS_LEADERS.md`.
- **Indonesia**: 67 fokus nasional (Revolusi → Reformasi Militer → 4 Tahap Pembangunan → Ekonomi & Teknologi → Politik & Informasi → Geopolitik), 20+ national spirit, tokoh fiksi + potret Arya, unit Kompi Drone kustom, keputusan EMP DIA / Operasi Siber / Salvo ICBM / Mobilisasi Total / 5 Megaproyek Mothership.
- **Bookmark 2029**: armada 2.166 kapal (5 Mothership di Titik Nemo, Atlantik Selatan, Pasifik & Atlantik dekat Antartika, Samudera Hindia; 440 kapal selam Operasi Senyap di Atlantik, pesisir barat AS, Arktik), 166 divisi, ~16.000 pesawat + cadangan.
- **Kilas balik cepat 2027-2028** di awal bookmark 2029: montase berita Indonesia & dunia, Laporan Pertahanan 2029, dan perbandingan Global Firepower dengan angka riil AS/Rusia/Tiongkok/India.
- **Krisis 2029**: penumpukan pasukan NATO → latihan Nusantara Raya → utusan Beijing-Moskow → ultimatum Washington → blokade / perang total / KTT Jenewa; krisis acak: Selat Malaka, kudeta balasan, Papua, Natuna-Taiwan; negara besar memilih pihak; tawaran gencatan senjata setelah 12 bulan.
- **24 ending card**: Federasi Bumi, Hegemoni Indo-Pasifik, Gencatan Senjata Terhormat, Jatuhnya Hegemoni Amerika, Indonesia Kalah, Perdamaian Nusantara, Perang Dingin Abadi, Pakta Nusantara Raya, Revolusi Gagal, Penguasa Tujuh Samudra, Kemenangan Poros Timur, Perang Atrisi Abadi, Republik Mars, Monarki Teknokrat Abadi, Kehancuran Bersama + 9 kartu penaklukan ibu kota.
- **Ekonomi Perang Adaptif**: tiap bulan perang, tier produksi 0-10 naik sesuai lama perang, cakupan musuh, dan sumber daya strategis yang dikuasai. Hasilnya: bonus output pabrik, pengiriman alutsista bulanan (darat, udara, rudal, kapal per 3 bulan, Mothership per 12 bulan di tier puncak), mobilisasi manpower, dan industrialisasi wilayah taklukan (pabrik + SDM + SDA lokal). Enam doktrin produksi: Seimbang, Laut, Udara & Antariksa, Darat, Atrisi 100 Tahun, Mobilisasi Total.
- **AI**: strategi Indonesia (dominasi laut Nusantara, produksi, diplomasi ASEAN, invasi saat perang), respons NATO/AS/Australia/ASEAN/Tiongkok/Rusia. Strategi & keputusan vanilla era 1936 dinonaktifkan; event timeline vanilla diblokir (`p29_modern_world`).
- **Media**: 17 foto berita domain publik (Wikimedia Commons) dan stasiun musik "Nusantara 2029" (mars domain publik). Kredit: `CREDITS_MEDIA.md`, `CREDITS_MUSIC.md`.

## Uji otomatis

```
cd tools
python test_scenarios.py            # 4 skenario: 2026, 2029, 2029+perang total, 2026+perang regional
```
Harness membuka game sendiri (`-start_tag=INS -hands_off`), memantau `game.log`/`error.log`/crash, lalu menulis laporan ke `reference/test_reports/`.

## Membangun ulang mod

```
cd tools
python analyze_equipment.py && python extract_docs.py
python build_world.py && python build_countries.py && python build_leaders.py
python build_indonesia.py && python build_world.py
python build_focus.py && python build_story.py
python neutralize_vanilla_events.py && python build_media.py && python build_music.py
python validate_mod.py
```

## Referensi

- Dokumentasi skrip bawaan game v1.20 (`documentation/*.md`) dan file vanilla v1.20.
- Global Firepower 2026 (https://www.globalfirepower.com) - data 40 negara di `reference/gfp_2026.csv`.
- ISW / Al Jazeera (perang Rusia-Ukraina Nov 2026), CFR/ACLED (Selat Taiwan & Laut Cina Selatan 2026), NATO (target 5% PDB), Setkab RI/Dawn (Rafale Indonesia 2026), Kemlu Jepang & Nation Thailand (PM Takaichi, PM Anutin, Nov 2026).
