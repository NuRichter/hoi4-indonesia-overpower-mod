"""Generate the Indonesian focus tree (Jalan Nusantara 2029) + generic modern tree + their localisation.
Each focus spec: id, x, y, prereq (list of OR-groups), mutex, cost(weeks), icon, reward, name, desc, filters."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")

LIVE = "OR = { NOT = { has_start_date > 2028.12.31 } date > 2029.1.2 }"


def F(id, x, y, name, desc, icon, reward, prereq=(), mutex=(), cost=2, filters=("FOCUS_FILTER_POLITICAL",), ai=10, available=None):
    return dict(id=id, x=x, y=y, name=name, desc=desc, icon=icon, reward=reward, prereq=prereq, mutex=mutex,
                cost=cost, filters=filters, ai=ai, available=available)


P = "P29_INS_"
# QA 2026-11-22: capped buildings use set_building_level (vanilla syntax); add_building_construction ADDS levels
# and overflowed the caps ("Attempting to set the level of a building above max level!").
ALL = "every_owned_state = { limit = { is_core_of = ROOT } %s }"
INS_FOCUSES = [
    # ---------------------------------------------------------------- REVOLUSI
    F(P + "malam_revolusi", 14, 0, "Malam Revolusi",
      "Dalam satu operasi malam, Pasukan $P29_PRESIDENT_SHORT$ menembus jantung pemerintahan: Gedung DPR/MPR dan Istana Kepresidenan jatuh sebelum fajar. Kini negara menuntut ketertiban.",
      "GFX_goal_generic_occupy_start_war",
      "add_political_power = 100\n\t\tadd_stability = 0.05\n\t\tadd_command_power = 50", cost=1, filters=("FOCUS_FILTER_POLITICAL",)),
    F(P + "bentuk_ptri", 14, 1, "Bentuk PTRI",
      "Pemerintahan Transisi Republik Indonesia dibentuk (30 November - 1 Januari). Legislatif, yudikatif, dan eksekutif tetap berdiri, namun tunduk kepada Presiden sebagai kekuatan tertinggi.",
      "GFX_goal_generic_national_unity",
      "add_stability = 0.10\n\t\tadd_war_support = 0.05\n\t\tadd_political_power = 50", prereq=[[P + "malam_revolusi"]], cost=1),
    F(P + "senat_pilih_presiden", 14, 2, "Senat Memilih $P29_PRESIDENT_SHORT$",
      "12 Desember: Senat memilih $P29_PRESIDENT$ sebagai Presiden Transisional. Ia menjanjikan ekonomi mandiri, teknologi dan rantai pasok mandiri, reformasi kekuatan militer, ketahanan logistik, dan stabilitas regional provinsi.",
      "GFX_goal_generic_political_pressure",
      "set_country_flag = p29_president_in_office\n\t\tadd_political_power = 150\n\t\tremove_ideas = p29_INS_kekacauan_nasional\n\t\tadd_stability = 0.10",
      prereq=[[P + "bentuk_ptri"]], cost=1),

    # ---------------------------------------------------------------- MILITER
    F(P + "reformasi_militer", 3, 3, "Reformasi Militer",
      "7 Januari 2027: struktur TNI dirombak total di bawah satu komando terpadu. Divisi-divisi baru dibentuk dan diperlengkapi dari gudang senjata Pasukan $P29_PRESIDENT_SHORT$.",
      "GFX_goal_generic_army_doctrines",
      "add_ideas = p29_INS_reformasi_militer_idea\n\t\tload_oob = \"P29_INS_reform_2027\"\n\t\tadd_equipment_to_stockpile = { type = mechanized_equipment_3 amount = 30000 producer = INS }\n\t\tadd_equipment_to_stockpile = { type = infantry_equipment_3 amount = 200000 producer = INS }\n\t\tcountry_event = { id = p29_ins.10 }",
      prereq=[[P + "senat_pilih_presiden"]], filters=("FOCUS_FILTER_MANPOWER", "FOCUS_FILTER_ARMY_XP")),
    F(P + "reposisi_kekuatan", 2, 4, "Reformasi Posisi Kekuatan Militer",
      "Komando wilayah dipetakan ulang: pertahanan berlapis dari Sabang sampai Merauke, dengan cadangan strategis di Kalimantan.",
      "GFX_goal_generic_position_armies",
      "add_command_power = 150\n\t\tarmy_experience = 100", prereq=[[P + "reformasi_militer"]], filters=("FOCUS_FILTER_ARMY_XP",)),
    F(P + "ketahanan_logistik", 4, 4, "Ketahanan Logistik",
      "Lumbung pangan untuk 200 tahun, cadangan air 500 tahun, minyak 120 tahun plus satu miliar barel. Indonesia tidak akan pernah kehabisan napas.",
      "GFX_goal_generic_oil_refinery",
      "add_ideas = p29_INS_lumbung_nusantara\n\t\tadd_fuel = 5000000", prereq=[[P + "reformasi_militer"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "doktrin_ketahanan_atrisi", 3, 5, "Doktrin Ketahanan Atrisi",
      "Doktrin pertahanan resmi Indonesia: siapa pun yang menyerang harus siap berperang selama 70-120 tahun. Kami tidak perlu menang cepat; kami hanya perlu tidak pernah kalah.",
      "GFX_goal_generic_defence",
      "add_ideas = p29_INS_doktrin_ketahanan_atrisi\n\t\tremove_ideas = p29_INS_arsenal_100_tahun",
      prereq=[[P + "reposisi_kekuatan"], [P + "ketahanan_logistik"]], filters=("FOCUS_FILTER_ARMY_XP",)),
    F(P + "korps_drone_nasional", 1, 5, "Korps Drone Nasional",
      "200 ribu drone Pasukan $P29_PRESIDENT_SHORT$ menjadi inti Korps Drone Nasional. Produksi massal dimulai.",
      "GFX_goal_generic_air_fighter",
      "add_equipment_to_stockpile = { type = p29_drone_equipment_1 amount = 300000 producer = INS }\n\t\tset_technology = { p29_drone_swarm_doctrine = 1 }",
      prereq=[[P + "reposisi_kekuatan"]], filters=("FOCUS_FILTER_ARMY_XP",)),
    F(P + "angkatan_laut_biru", 5, 5, "Angkatan Laut Samudra Biru",
      "Dari penjaga pantai menjadi kekuatan samudra. Galangan nasional meluncurkan gelombang pertama kapal perusak kelas Merah Putih.",
      "GFX_goal_generic_build_navy",
      "p29_INS_designs_2029 = yes\n\t\tnavy_experience = 100\n\t\tcreate_ship = { type = ship_hull_cruiser_4 equipment_variant = \"Kelas Merah Putih\" creator = INS amount = 60 }\n\t\tcreate_ship = { type = ship_hull_light_4 equipment_variant = \"Kelas Martadinata-II\" creator = INS amount = 40 }\n\t\tcreate_ship = { type = ship_hull_light_4 equipment_variant = \"Kelas Bung Tomo-II\" creator = INS amount = 60 }",
      prereq=[[P + "ketahanan_logistik"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    F(P + "kapal_induk_garuda", 5, 6, "Kapal Induk Garuda",
      "Tujuh kapal induk, 21 kapal induk helikopter, dan 32 kapal induk drone menjadi tulang punggung proyeksi kekuatan Nusantara.",
      "GFX_goal_generic_navy_carrier",
      "p29_INS_designs_2029 = yes\n\t\tcreate_ship = { type = ship_hull_carrier_3 equipment_variant = \"Kelas Garuda Jaya\" creator = INS amount = 7 }\n\t\tcreate_ship = { type = ship_hull_carrier_2 equipment_variant = \"Kelas Bhumi Pertiwi\" creator = INS amount = 21 }\n\t\tcreate_ship = { type = ship_hull_carrier_2 equipment_variant = \"Kelas Rajawali (Kapal Induk Drone)\" creator = INS amount = 32 }",
      prereq=[[P + "angkatan_laut_biru"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    F(P + "armada_kapal_selam", 6, 6, "Armada Kapal Selam Senyap",
      "Seribu lebih kapal selam kelas Nagapasa-II: senyap, otonom, dan bersenjata penuh.",
      "GFX_goal_generic_navy_submarine",
      "p29_INS_designs_2029 = yes\n\t\tcreate_ship = { type = ship_hull_submarine_4 equipment_variant = \"Kelas Nagapasa-II\" creator = INS amount = 500 }",
      prereq=[[P + "angkatan_laut_biru"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    F(P + "angkatan_udara_gen6", 0, 6, "Angkatan Udara Generasi Keenam",
      "Garuda G-5, G-6, dan G-7: jet siluman buatan dalam negeri menggantikan armada lama.",
      "GFX_goal_generic_air_fighter2",
      "p29_INS_designs_2029 = yes\n\t\tair_experience = 100\n\t\tadd_equipment_to_stockpile = { type = small_plane_airframe_4 amount = 2500 producer = INS variant_name = \"Garuda G-5 Siluman\" }\n\t\tadd_equipment_to_stockpile = { type = small_plane_airframe_4 amount = 1500 producer = INS variant_name = \"Garuda G-6 Siluman\" }",
      prereq=[[P + "korps_drone_nasional"]], filters=("FOCUS_FILTER_AIR_XP",)),
    F(P + "pertahanan_udara_berlapis", 0, 7, "Pertahanan Udara Berlapis",
      "Radar 50 tahun lebih maju dihubungkan dengan baterai rudal di setiap provinsi.",
      "GFX_goal_generic_radar",
      ALL % "set_building_level = { type = anti_air_building level = 5 }\n\t\t\tset_building_level = { type = radar_station level = 6 }",
      prereq=[[P + "angkatan_udara_gen6"]], filters=("FOCUS_FILTER_AIR_XP",)),
    F(P + "produksi_alutsista", 2, 8, "Genjot Produksi Alutsista",
      "2028: sembilan belas juta pekerja menggerakkan lini produksi alutsista siang dan malam.",
      "GFX_goal_generic_production",
      "p29_INS_designs_2029 = yes\n\t\tp29_INS_stockpile_2029 = yes\n\t\tadd_ideas = p29_INS_korps_drone_790k\n\t\tremove_ideas = p29_INS_armada_drone_presiden",
      prereq=[[P + "doktrin_ketahanan_atrisi"], [P + "korps_drone_nasional"], [P + "pabrik_perang"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "proyek_mothership", 5, 9, "Megaproyek Mothership",
      "Lima kapal raksasa sepanjang 3 km, lebar 2 km, tinggi 350 m dibangun serentak di laut lepas selatan Indonesia dan Laut Halmahera oleh 9 juta pekerja.",
      "GFX_goal_generic_navy_battleship",
      "p29_INS_designs_2029 = yes\n\t\tset_technology = { ship_hull_super_heavy = 1 }\n\t\tcountry_event = { id = p29_ins.18 }",
      prereq=[[P + "kapal_induk_garuda"], [P + "produksi_alutsista"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    # 2026-11-29: ICBM content removed by user decision 2026-11-29 ('Hilangkan Kekuatan Nuklir dan ICBM'); id kept (prerequisite chain)
    F(P + "icbm_konvensional", 3, 11, "Jaringan Satelit Militer Nusantara",
      "Ribuan satelit pengintai dan komunikasi militer mengawasi seluruh bumi - setiap armada dan setiap divisi terlihat dari orbit.",
      "GFX_goal_generic_scientific_exchange",
      "army_experience = 25\n\t\tnavy_experience = 25\n\t\tair_experience = 25",
      prereq=[[P + "produksi_alutsista"], [P + "silo_icbm"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "mobilisasi_armada", 5, 12, "Mobilisasi Armada 2029",
      "NATO memobilisasi angkatan laut di Pasifik dan Samudera Hindia. Indonesia menjawab: seluruh armada dan mothership dikerahkan dengan amunisi penuh.",
      "GFX_goal_generic_position_armies",
      "add_ideas = p29_INS_mobilisasi_80_juta\n\t\tnews_event = { id = p29_news.2 }",
      prereq=[[P + "proyek_mothership"], [P + "armada_kapal_selam"]], filters=("FOCUS_FILTER_NAVY_XP", "FOCUS_FILTER_MANPOWER")),
    F(P + "operasi_senyap", 6, 13, "Operasi Senyap",
      "Diam-diam, 300 kapal selam menuju Atlantik, 100 ke pesisir barat Amerika Utara, dan 40 ke Arktik.",
      "GFX_goal_generic_wolf_pack",
      "create_ship = { type = ship_hull_submarine_4 equipment_variant = \"Kelas Nagapasa-II\" creator = INS amount = 440 }\n\t\tcountry_event = { id = p29_ins.52 }",
      prereq=[[P + "mobilisasi_armada"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    F(P + "emp_dia", 1, 13, "Perangkat EMP DIA",
      "Senjata khusus: pulsa elektromagnetik terarah yang mampu melumpuhkan seluruh elektronik militer lawan dalam satu teater.",
      "GFX_goal_generic_secret_weapon",
      "set_country_flag = p29_emp_ready", prereq=[[P + "produksi_alutsista"], [P + "supremasi_siber"]], filters=("FOCUS_FILTER_RESEARCH",)),

    # ---------------------------------------------------------------- PEMBANGUNAN
    F(P + "tahap_satu", 10, 3, "Pembangunan Tahap Pertama",
      "10 Januari 2027: 80 juta warga dimobilisasi secara manusiawi. Jalan, jalan tol, rel kereta, internet, WiFi, pusat data, dan gudang logistik merata di seluruh Indonesia.",
      "GFX_goal_generic_construct_infrastructure",
      "add_ideas = p29_INS_pembangunan_nasional\n\t\t" + ALL % "if = { limit = { infrastructure < 5 } add_building_construction = { type = infrastructure level = 1 instant_build = yes } }" + "\n\t\tcountry_event = { id = p29_ins.11 }",
      prereq=[[P + "senat_pilih_presiden"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "jalan_tol_nusantara", 8, 4, "Jalan Tol Trans-Nusantara",
      "Jalan raya dan tol menghubungkan setiap kabupaten. Total jaringan jalan mencapai 7,2 juta km.",
      "GFX_goal_generic_construction",
      ALL % "set_building_level = { type = infrastructure level = 5 }",
      prereq=[[P + "tahap_satu"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "rel_kereta_nusantara", 10, 4, "Rel Kereta Nusantara",
      "122.000 km rel kereta: Sumatra, Jawa, Kalimantan, Sulawesi, dan Papua tersambung jalur logistik.",
      "GFX_goal_generic_construction2",
      "p29_INS_build_railways = yes", prereq=[[P + "tahap_satu"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "pusat_data_nasional", 12, 4, "Pusat Data Nasional",
      "2.120 pusat data dan jaringan serat optik nasional menjadi fondasi kedaulatan digital.",
      "GFX_goal_generic_scientific_exchange",
      "add_research_slot = 1", prereq=[[P + "tahap_satu"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "tahap_dua", 10, 5, "Pembangunan Tahap Kedua",
      "Ekstensi jaringan transportasi, kilang, depot, air, pangan, rantai pasok, pangkalan militer, radar, dermaga, penguatan perbatasan, gudang senjata, dan pabrik perang.",
      "GFX_goal_generic_construct_civ_factory",
      ALL % "add_extra_state_shared_building_slots = 20\n\t\t\tadd_building_construction = { type = industrial_complex level = 6 instant_build = yes }",
      prereq=[[P + "jalan_tol_nusantara"], [P + "rel_kereta_nusantara"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "kilang_dan_depot", 8, 6, "Kilang, Depot, Air, dan Pangan",
      "432 kilang minyak, 543 instalasi air, 3.200 pabrik rantai pangan, dan 10.200 bangunan rantai pasok.",
      "GFX_goal_generic_oil_refinery",
      ALL % "add_building_construction = { type = synthetic_refinery level = 3 instant_build = yes }\n\t\t\tadd_building_construction = { type = fuel_silo level = 2 instant_build = yes }" + "\n\t\tadd_fuel = 3000000",
      prereq=[[P + "tahap_dua"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "pangkalan_dan_radar", 10, 6, "Pangkalan, Radar, dan Perbatasan",
      "Pangkalan militer, pangkalan radar, dermaga angkatan laut, dan penguatan perbatasan di Kalimantan, Timor, dan Papua.",
      "GFX_goal_generic_fortify_city",
      "p29_INS_build_bases = yes", prereq=[[P + "tahap_dua"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "pabrik_perang", 12, 6, "Pabrik Perang Darat dan Udara",
      "345 pabrik perang darat, 102 pabrik pesawat, 87 galangan kapal, dan 210 pabrik amunisi.",
      "GFX_goal_generic_construct_mil_factory",
      "p29_INS_build_war_industry = yes", prereq=[[P + "tahap_dua"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "tahap_tiga", 10, 7, "Pembangunan Tahap Ketiga",
      "Pabrik rudal, infrastruktur antariksa, roket, area bandar antariksa, pusat riset, dan reformasi struktural universitas.",
      "GFX_goal_generic_construction",
      "add_research_slot = 1\n\t\t" + ALL % "set_building_level = { type = rocket_site level = 3 }",
      prereq=[[P + "kilang_dan_depot"], [P + "pangkalan_dan_radar"], [P + "pabrik_perang"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "pabrik_rudal", 8, 8, "Pabrik Rudal Nasional",
      "100 pabrik roket, rudal, dan ICBM. Amunisi rudal nasional menembus 1,2 juta unit.",
      "GFX_goal_generic_secret_weapon",
      "add_equipment_to_stockpile = { type = guided_missile_equipment_3 amount = 400000 producer = INS }\n\t\tadd_equipment_to_stockpile = { type = sam_missile_equipment_1 amount = 600000 producer = INS }",
      prereq=[[P + "tahap_tiga"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "bandar_antariksa", 11, 8, "Bandar Antariksa Nusantara",
      "Bandar antariksa di Biak dan Morotai siap meluncurkan roket buatan sendiri.",
      "GFX_goal_generic_air_production",
      "complete_special_project = { project = sp:sp_air_supersonic_jet }\n\t\tcomplete_special_project = { project = sp:sp_rockets_medium_range_ballistic_missile }",
      prereq=[[P + "tahap_tiga"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "reformasi_universitas", 13, 8, "Reformasi Universitas",
      "Infrastruktur riset dan reformasi struktural universitas: laboratorium kelas dunia di setiap provinsi.",
      "GFX_goal_generic_scientific_exchange",
      "add_research_slot = 1", prereq=[[P + "tahap_tiga"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "tahap_empat", 10, 9, "Pembangunan Tahap Keempat",
      "Pabrik dan gudang drone militer, pabrik spacecraft, infrastruktur antariksa komersial-militer, internet dan AI, semikonduktor, silo rudal.",
      "GFX_goal_generic_construct_military",
      ALL % "set_building_level = { type = energy_infrastructure level = 1 }\n\t\t\tset_building_level = { type = nuclear_reactor level = 1 }",
      prereq=[[P + "pabrik_rudal"], [P + "bandar_antariksa"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "pabrik_semikonduktor", 8, 10, "Fabrikasi Semikonduktor 0,5 nm",
      "19 kompleks semikonduktor dengan rantai pasok 90% mandiri dan proses fabrikasi 0,5 nanometer.",
      "GFX_goal_generic_production2",
      ALL % "add_building_construction = { type = industrial_complex level = 20 instant_build = yes }",
      prereq=[[P + "tahap_empat"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    # 2026-11-29: ICBM content removed by user decision 2026-11-29 ('Hilangkan Kekuatan Nuklir dan ICBM'); id kept (prerequisite chain)
    F(P + "silo_icbm", 10, 10, "Situs Peluncuran Antariksa Nusantara",
      "Situs peluncuran roket antariksa di seluruh Nusantara: satelit, wahana, dan logistik ke Bulan dan Mars.",
      "GFX_goal_generic_scientific_exchange",
      ALL % "set_building_level = { type = rocket_site level = 3 }",
      prereq=[[P + "tahap_empat"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "infrastruktur_ai", 12, 10, "Infrastruktur AI Nasional",
      "Penguatan programmer, developer, manajer, dan pelaku bisnis; AI nasional melatih dirinya di atas pusat data berdaulat.",
      "GFX_goal_generic_scientific_exchange",
      "add_research_slot = 1", prereq=[[P + "tahap_empat"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "pembangunan_selesai", 10, 11, "Pembangunan Rampung",
      "24 Desember 2027: keempat tahap pembangunan rampung dalam waktu kurang dari setahun.",
      "GFX_goal_generic_national_unity",
      "add_stability = 0.10\n\t\tadd_political_power = 200\n\t\tcountry_event = { id = p29_ins.17 }",
      prereq=[[P + "pabrik_semikonduktor"], [P + "silo_icbm"], [P + "infrastruktur_ai"]], filters=("FOCUS_FILTER_INDUSTRY",)),

    # ---------------------------------------------------------------- EKONOMI & TEKNOLOGI
    F(P + "ekonomi_mandiri", 16, 3, "Ekonomi Mandiri",
      "9 April 2027: ekonomi berdiri di atas teknologi dan sumber daya alam sendiri.",
      "GFX_goal_generic_positive_trade_relations",
      "add_ideas = p29_INS_ekonomi_mandiri_idea\n\t\tcountry_event = { id = p29_ins.13 }", prereq=[[P + "senat_pilih_presiden"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "hilirisasi_sda", 14, 4, "Hilirisasi Sumber Daya",
      "Nikel, bauksit, batu bara, dan minyak diolah di dalam negeri. Cadangan baja, beton, dan nikel cukup untuk 600 tahun.",
      "GFX_goal_generic_trade",
      "p29_INS_add_resources = yes", prereq=[[P + "ekonomi_mandiri"]], filters=("FOCUS_FILTER_INDUSTRY",)),
    F(P + "supply_chain_mandiri", 16, 4, "Rantai Pasok Mandiri",
      "Ketergantungan impor diputus satu per satu.",
      "GFX_goal_generic_production",
      "add_tech_bonus = { name = p29_supply_chain bonus = 1.0 uses = 3 category = industry }",
      prereq=[[P + "ekonomi_mandiri"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "pendidikan_prioritas", 18, 4, "Pendidikan Diutamakan",
      "UKT dipangkas besar-besaran, universitas diperkuat, SDM pengajar ditambah, dan administrasi dipisahkan total dari dosen agar dosen fokus mengajar dan meneliti.",
      "GFX_goal_generic_scientific_exchange",
      "add_ideas = p29_INS_pendidikan_unggul", prereq=[[P + "ekonomi_mandiri"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "internet_mandiri", 15, 5, "Kedaulatan Internet",
      "17 Mei 2027: Indonesia mandiri dalam infrastruktur internet dan melepas seluruh ketergantungan internasional.",
      "GFX_goal_generic_radar",
      "add_ideas = p29_INS_internet_mandiri_idea\n\t\tcountry_event = { id = p29_ins.14 }",
      prereq=[[P + "supply_chain_mandiri"], [P + "pusat_data_nasional"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "supremasi_ai", 15, 11, "Supremasi AI",
      "AI Indonesia meninggalkan dunia 69 tahun di belakang.",
      "GFX_goal_generic_scientific_exchange",
      "set_technology = { p29_ai_supremacy = 1 }", prereq=[[P + "internet_mandiri"], [P + "infrastruktur_ai"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "komputasi_kuantum", 14, 12, "Komputasi Kuantum",
      "Unggul 7 tahun di depan dunia dalam teknologi kuantum.",
      "GFX_goal_generic_radar",
      "set_technology = { p29_quantum_computing = 1 }", prereq=[[P + "supremasi_ai"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "supremasi_siber", 16, 12, "Supremasi Siber",
      "Unggul 19 tahun di depan dunia dalam peperangan siber.",
      "GFX_goal_generic_intelligence_exchange",
      "set_country_flag = p29_cyber_ready", prereq=[[P + "supremasi_ai"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "revolusi_teknologi", 15, 13, "Revolusi Teknologi Nusantara",
      "AI, kuantum, siber, dan semikonduktor menyatu menjadi keunggulan strategis yang tak tertandingi.",
      "GFX_goal_generic_secret_weapon",
      "add_ideas = p29_INS_supremasi_teknologi\n\t\tremove_ideas = p29_INS_internet_mandiri_idea",
      prereq=[[P + "komputasi_kuantum"], [P + "supremasi_siber"], [P + "pabrik_semikonduktor"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "satelit_nasional", 18, 9, "Konstelasi Satelit Nasional",
      "1.190 satelit sipil dan 454 satelit militer mengawasi setiap jengkal bumi.",
      "GFX_goal_generic_radar",
      "complete_special_project = { project = sp:sp_air_radar }\n\t\tadd_political_power = 100", prereq=[[P + "bandar_antariksa"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "stasiun_luar_angkasa", 18, 10, "Stasiun Luar Angkasa Nusantara",
      "Indonesia membangun satelit dan stasiun luar angkasa sendiri.",
      "GFX_goal_generic_air_production",
      "add_research_slot = 1", prereq=[[P + "satelit_nasional"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "misi_bulan", 18, 11, "Pangkalan Bulan",
      "105.000 personel menetap di Bulan.",
      "GFX_goal_generic_air_production",
      "add_political_power = 150\n\t\tadd_war_support = 0.05", prereq=[[P + "stasiun_luar_angkasa"]], filters=("FOCUS_FILTER_RESEARCH",)),
    F(P + "misi_mars", 18, 12, "Koloni Mars",
      "12.250 personel menapakkan kaki di Mars. 2.920 spacecraft menyandang bendera Merah Putih.",
      "GFX_goal_generic_air_production",
      "add_ideas = p29_INS_program_antariksa\n\t\tadd_stability = 0.05", prereq=[[P + "misi_bulan"]], filters=("FOCUS_FILTER_RESEARCH",)),

    # ---------------------------------------------------------------- POLITIK & INFORMASI
    F(P + "stabilitas_provinsi", 21, 3, "Stabilitas Regional Provinsi",
      "Gubernur dan panglima daerah diikat dalam satu kerangka stabilitas nasional.",
      "GFX_goal_generic_national_unity",
      "add_stability = 0.10\n\t\tadd_political_power = 50", prereq=[[P + "senat_pilih_presiden"]]),
    F(P + "fondasi_politik_sehat", 21, 4, "Fondasi Politik yang Sehat",
      "Partai dibersihkan dari korupsi; meritokrasi teknokrat menggantikan politik transaksional.",
      "GFX_goal_generic_political_pressure",
      "add_political_power = 150\n\t\tadd_stability = 0.05", prereq=[[P + "stabilitas_provinsi"]]),
    F(P + "kampanye_bijak_internet", 20, 6, "Kampanye Bijak Internet",
      "19 Juni 2027: kampanye besar-besaran untuk bijak berinternet di setiap sekolah, kantor, dan desa.",
      "GFX_goal_generic_propaganda",
      "add_ideas = p29_INS_bijak_internet\n\t\tcountry_event = { id = p29_ins.15 }",
      prereq=[[P + "fondasi_politik_sehat"], [P + "internet_mandiri"]]),
    F(P + "reformasi_bin", 22, 5, "Reformasi Badan Intelijen Negara",
      "23 Juli 2027: BIN dan doktrin pertahanan Indonesia direformasi total.",
      "GFX_goal_generic_intelligence_exchange",
      "add_ideas = p29_INS_bin_baru\n\t\tif = { limit = { NOT = { has_intelligence_agency = yes } } create_intelligence_agency = yes }\n\t\tcountry_event = { id = p29_ins.16 }",
      prereq=[[P + "fondasi_politik_sehat"]]),
    F(P + "doktrin_pertahanan_baru", 23, 6, "Doktrin Pertahanan Semesta Baru",
      "Doktrin pertahanan rakyat semesta diperbarui untuk perang abad ke-21.",
      "GFX_goal_generic_defence",
      "add_command_power = 100\n\t\tarmy_experience = 50",
      prereq=[[P + "reformasi_bin"], [P + "reformasi_militer"]], filters=("FOCUS_FILTER_ARMY_XP",)),
    F(P + "masyarakat_melek_informasi", 20, 7, "Masyarakat Melek Informasi",
      "2028: rakyat Indonesia melek informasi dan sangat sulit diadu domba.",
      "GFX_goal_generic_propaganda",
      "swap_ideas = { remove_idea = p29_INS_bijak_internet add_idea = p29_INS_masyarakat_melek_informasi }",
      prereq=[[P + "kampanye_bijak_internet"]]),
    F(P + "kendali_informasi", 21, 8, "Kendali Informasi",
      "Pengontrolan dan pengendalian informasi yang rapi: hoaks dipatahkan sebelum menyebar.",
      "GFX_goal_generic_propaganda",
      "add_stability = 0.10\n\t\tadd_war_support = 0.10", prereq=[[P + "masyarakat_melek_informasi"], [P + "reformasi_bin"]]),
    F(P + "monarki_teknokrat", 21, 12, "Monarki Teknokrat",
      "Kepemimpinan teknokrat monarki di bawah $P29_PRESIDENT$ dikukuhkan. Lembaga negara tetap berdiri, namun visi dipegang satu tangan.",
      "GFX_goal_generic_political_pressure",
      "swap_ideas = { remove_idea = p29_INS_pemerintahan_transisi add_idea = p29_INS_monarki_teknokrat }\n\t\tadd_popularity = { ideology = neutrality popularity = 0.3 }",
      prereq=[[P + "kendali_informasi"], [P + "pembangunan_selesai"], [P + "ekonomi_mandiri"]]),

    # ---------------------------------------------------------------- GEOPOLITIK
    F(P + "reformasi_geopolitik", 26, 3, "Reformasi Kekuatan Geopolitik",
      "3 Maret 2027: pihak Barat mulai membenci, sementara Tiongkok dan Rusia terus mendekat. Potensi pergeseran kekuatan baru di Asia Tenggara meningkat.",
      "GFX_goal_generic_major_alliance",
      "country_event = { id = p29_ins.12 }", prereq=[[P + "senat_pilih_presiden"]], filters=("FOCUS_FILTER_POLITICAL",)),
    F(P + "diplomasi_asean", 24, 4, "Diplomasi ASEAN",
      "Tetangga harus yakin bahwa Indonesia bukan ancaman bagi mereka.",
      "GFX_goal_generic_improve_relations",
      "every_country = { limit = { capital_scope = { is_on_continent = asia } NOT = { tag = ROOT } } add_opinion_modifier = { target = ROOT modifier = p29_asean_partner } }\n\t\tadd_political_power = 50",
      prereq=[[P + "reformasi_geopolitik"]]),
    F(P + "poros_timur", 25, 5, "Poros Timur",
      "Menerima uluran tangan Tiongkok dan Rusia.",
      "GFX_goal_generic_dangerous_deal",
      "PRC = { country_event = { id = p29_dip.1 } }\n\t\tSOV = { country_event = { id = p29_dip.1 } }",
      prereq=[[P + "reformasi_geopolitik"]], mutex=[P + "non_blok_baru", P + "agenda_nusantara"]),
    F(P + "non_blok_baru", 26, 5, "Non-Blok Baru",
      "Bebas aktif versi abad ke-21: tidak memihak siapa pun, tidak takut kepada siapa pun.",
      "GFX_goal_generic_neutrality_focus",
      "add_stability = 0.10\n\t\tadd_political_power = 100", prereq=[[P + "reformasi_geopolitik"]], mutex=[P + "poros_timur", P + "agenda_nusantara"]),
    F(P + "agenda_nusantara", 27, 5, "Agenda Jangka Panjang Nusantara",
      "Indonesia punya agenda geopolitik sendiri, dan dunia tidak perlu mengetahuinya sekarang.",
      "GFX_goal_generic_military_sphere",
      "add_war_support = 0.10\n\t\tadd_political_power = 100", prereq=[[P + "reformasi_geopolitik"]], mutex=[P + "poros_timur", P + "non_blok_baru"]),
    F(P + "pakta_nusantara", 25, 6, "Pakta Pertahanan Nusantara",
      "Indonesia mengundang negara-negara Asia Tenggara dan Pasifik ke dalam pakta pertahanan bersama.",
      "GFX_goal_generic_alliance",
      "p29_INS_form_pakta = yes", prereq=[[P + "diplomasi_asean"], [P + "non_blok_baru", P + "agenda_nusantara"]]),
    F(P + "hegemoni_maritim", 26, 8, "Hegemoni Maritim",
      "Selat Malaka, Sunda, Lombok, dan Makassar dijaga mutlak oleh armada Nusantara.",
      "GFX_goal_generic_navy_doctrines_tactics",
      "navy_experience = 100\n\t\tadd_state_claim = 711\n\t\tadd_state_claim = 712",
      prereq=[[P + "pakta_nusantara"]], filters=("FOCUS_FILTER_NAVY_XP",)),
    F(P + "dunia_waspada", 26, 13, "Dunia Waspada",
      "Global Firepower 2029: Indonesia peringkat 3 dunia, hanya tertahan karena tidak memiliki senjata nuklir. Dunia bersiap, memastikan Indonesia bukan musuh mereka.",
      "GFX_goal_generic_major_war",
      "news_event = { id = p29_news.1 }", prereq=[[P + "mobilisasi_armada", P + "hegemoni_maritim"]]),
    F(P + "perdamaian_bersenjata", 25, 14, "Perdamaian Bersenjata",
      "Indonesia tidak berniat perang. Tapi siapa pun yang mencoba akan menghadapi Doktrin Ketahanan Atrisi.",
      "GFX_goal_generic_defence",
      "add_ideas = p29_INS_perdamaian_bersenjata", prereq=[[P + "dunia_waspada"]], mutex=[P + "pax_nusantara"], cost=4),
    F(P + "pax_nusantara", 27, 14, "Pax Nusantara",
      "Tatanan baru di Asia-Pasifik. Kekuatan luar tidak lagi menentukan nasib kawasan ini.",
      "GFX_goal_generic_territory_or_war",
      "add_ideas = p29_INS_pax_nusantara\n\t\tadd_named_threat = { threat = 5 name = P29_PAX_NUSANTARA_THREAT }",
      prereq=[[P + "dunia_waspada"]], mutex=[P + "perdamaian_bersenjata"], cost=4, ai=2),
]

G = "P29_GEN_"
GEN_FOCUSES = [
    F(G + "modernisasi_ekonomi", 2, 0, "Modernisasi Ekonomi", "Ekonomi nasional menyesuaikan diri dengan tatanan dunia 2020-an.",
      "GFX_goal_generic_positive_trade_relations", "add_political_power = 75", filters=("FOCUS_FILTER_INDUSTRY",), ai=15),
    F(G + "industri_digital", 1, 1, "Industri Digital", "Otomasi dan digitalisasi pabrik.", "GFX_goal_generic_construct_civ_factory",
      "random_owned_controlled_state = { limit = { is_core_of = ROOT free_building_slots = { building = industrial_complex size > 1 include_locked = yes } } prioritize = { 1 } add_extra_state_shared_building_slots = 2 add_building_construction = { type = industrial_complex level = 2 instant_build = yes } }",
      prereq=[[G + "modernisasi_ekonomi"]], filters=("FOCUS_FILTER_INDUSTRY",), ai=15),
    F(G + "infrastruktur_nasional", 3, 1, "Infrastruktur Nasional", "Jalan, pelabuhan, dan jaringan listrik.", "GFX_goal_generic_construct_infrastructure",
      "every_owned_state = { limit = { is_core_of = ROOT infrastructure < 5 } add_building_construction = { type = infrastructure level = 1 instant_build = yes } }",
      prereq=[[G + "modernisasi_ekonomi"]], filters=("FOCUS_FILTER_INDUSTRY",), ai=12),
    F(G + "riset_dan_inovasi", 2, 2, "Riset dan Inovasi", "Investasi pada universitas dan laboratorium nasional.", "GFX_goal_generic_scientific_exchange",
      "add_research_slot = 1", prereq=[[G + "industri_digital"], [G + "infrastruktur_nasional"]], filters=("FOCUS_FILTER_RESEARCH",), ai=15),
    F(G + "industri_pertahanan", 2, 3, "Industri Pertahanan", "Pabrik senjata nasional diperluas.", "GFX_goal_generic_construct_mil_factory",
      "random_owned_controlled_state = { limit = { is_core_of = ROOT } prioritize = { 1 } add_extra_state_shared_building_slots = 2 add_building_construction = { type = arms_factory level = 2 instant_build = yes } }",
      prereq=[[G + "riset_dan_inovasi"]], filters=("FOCUS_FILTER_INDUSTRY",), ai=10),
    F(G + "modernisasi_militer", 6, 0, "Modernisasi Militer", "Angkatan bersenjata menyesuaikan diri dengan peperangan modern.", "GFX_goal_generic_army_doctrines",
      "army_experience = 25\n\t\tadd_command_power = 25", filters=("FOCUS_FILTER_ARMY_XP",), ai=10),
    F(G + "angkatan_darat_profesional", 5, 1, "Angkatan Darat Profesional", "Pelatihan dan profesionalisme.", "GFX_goal_generic_allies_build_infantry",
      "army_experience = 50", prereq=[[G + "modernisasi_militer"]], filters=("FOCUS_FILTER_ARMY_XP",), ai=8),
    F(G + "angkatan_laut_modern", 6, 1, "Angkatan Laut Modern", "Kapal patroli dan fregat baru.", "GFX_goal_generic_build_navy",
      "navy_experience = 50", prereq=[[G + "modernisasi_militer"]], filters=("FOCUS_FILTER_NAVY_XP",), ai=6),
    F(G + "angkatan_udara_modern", 7, 1, "Angkatan Udara Modern", "Jet tempur multiperan.", "GFX_goal_generic_build_airforce",
      "air_experience = 50", prereq=[[G + "modernisasi_militer"]], filters=("FOCUS_FILTER_AIR_XP",), ai=6),
    F(G + "pertahanan_rudal", 6, 2, "Pertahanan Rudal", "Sistem pertahanan udara berlapis.", "GFX_goal_generic_radar",
      "capital_scope = { if = { limit = { anti_air_building < 3 } set_building_level = { type = anti_air_building level = 3 } } if = { limit = { radar_station < 2 } set_building_level = { type = radar_station level = 2 } } }",
      prereq=[[G + "angkatan_darat_profesional", G + "angkatan_laut_modern", G + "angkatan_udara_modern"]], filters=("FOCUS_FILTER_AIR_XP",), ai=8),
    F(G + "kesiapan_tempur", 6, 3, "Kesiapan Tempur", "Latihan gabungan dan stok amunisi.", "GFX_goal_generic_war_with_comintern",
      "add_war_support = 0.05\n\t\tadd_command_power = 50", prereq=[[G + "pertahanan_rudal"]], filters=("FOCUS_FILTER_ARMY_XP",), ai=6),
    F(G + "diplomasi_modern", 10, 0, "Diplomasi Modern", "Diplomasi multilateral di dunia multipolar.", "GFX_goal_generic_improve_relations",
      "add_political_power = 75", ai=8),
    F(G + "kerja_sama_regional", 10, 1, "Kerja Sama Regional", "Membangun kepercayaan dengan tetangga.", "GFX_goal_generic_positive_trade_relations",
      "add_stability = 0.05", prereq=[[G + "diplomasi_modern"]], ai=8),
    F(G + "tanggapi_kebangkitan_nusantara", 10, 2, "Tanggapi Kebangkitan Nusantara",
      "Indonesia muncul sebagai kekuatan militer kelas dunia. Negara kita harus menyesuaikan postur pertahanan.", "GFX_goal_generic_major_war",
      "add_war_support = 0.10\n\t\tarmy_experience = 50\n\t\tnavy_experience = 50", prereq=[[G + "kerja_sama_regional"]],
      available="INS = { has_completed_focus = P29_INS_mobilisasi_armada }", ai=4),
]


def fmt(f, tree_live_guard):
    L = ["\tfocus = {", f"\t\tid = {f['id']}", f"\t\ticon = {f['icon']}", f"\t\tx = {f['x']}", f"\t\ty = {f['y']}", f"\t\tcost = {f['cost']}"]
    for grp in f["prereq"]:
        L.append("\t\tprerequisite = { " + " ".join(f"focus = {p}" for p in grp) + " }")
    if f["mutex"]:
        L.append("\t\tmutually_exclusive = { " + " ".join(f"focus = {p}" for p in f["mutex"]) + " }")
    if f["available"]:
        L.append(f"\t\tavailable = {{ {f['available']} }}")
    L.append("\t\tsearch_filters = { " + " ".join(f["filters"]) + " }")
    L.append(f"\t\tai_will_do = {{ factor = {f['ai']} }}")
    L.append("\t\tcompletion_reward = {")
    if tree_live_guard:
        L.append(f"\t\tif = {{\n\t\tlimit = {{ {LIVE} }}\n\t\t{f['reward']}\n\t\t}}")
    else:
        L.append(f"\t\t{f['reward']}")
    L.append("\t\t}")
    L.append("\t}")
    return "\n".join(L)


def loc_line(k, v):
    v = v.replace('"', "'")
    return f' {k}: "{v}"'


def main():
    nf = os.path.join(MOD, "common", "national_focus")
    os.makedirs(nf, exist_ok=True)
    with open(os.path.join(nf, "p29_INS_focus.txt"), "w", encoding="utf-8") as f:
        f.write("focus_tree = {\n\tid = p29_INS_focus\n\tcountry = {\n\t\tfactor = 0\n\t\tmodifier = { add = 200 original_tag = INS }\n\t}\n")
        f.write("\tdefault = no\n\treset_on_civilwar = no\n\tinitial_show_position = { focus = P29_INS_malam_revolusi }\n\n")
        for x in INS_FOCUSES:
            f.write(fmt(x, True) + "\n\n")
        f.write("}\n")
    with open(os.path.join(nf, "p29_generic_modern_focus.txt"), "w", encoding="utf-8") as f:
        f.write("focus_tree = {\n\tid = p29_generic_modern_focus\n\tcountry = {\n\t\tfactor = 0\n\t\tmodifier = { add = 100 NOT = { original_tag = INS } }\n\t}\n")
        f.write("\tdefault = no\n\treset_on_civilwar = no\n\tinitial_show_position = { focus = P29_GEN_modernisasi_ekonomi }\n\n")
        for x in GEN_FOCUSES:
            f.write(fmt(x, False) + "\n\n")
        f.write("}\n")
    locdir = os.path.join(MOD, "localisation", "english")
    os.makedirs(locdir, exist_ok=True)
    with open(os.path.join(locdir, "p29_focus_l_english.yml"), "w", encoding="utf-8-sig") as f:
        f.write("l_english:\n")
        for x in INS_FOCUSES + GEN_FOCUSES:
            f.write(loc_line(x["id"], x["name"]) + "\n")
            f.write(loc_line(x["id"] + "_desc", x["desc"]) + "\n")
    # scripted effect: mark the whole INS build-up as completed (2029 bookmark)
    se = os.path.join(MOD, "common", "scripted_effects")
    os.makedirs(se, exist_ok=True)
    skip = {P + "perdamaian_bersenjata", P + "pax_nusantara", P + "dunia_waspada", P + "poros_timur",
            P + "non_blok_baru", P + "agenda_nusantara", P + "pakta_nusantara", P + "hegemoni_maritim",
            }
    with open(os.path.join(se, "p29_focus_generated_effects.txt"), "w", encoding="utf-8") as f:
        f.write("# GENERATED by tools/build_focus.py\np29_INS_complete_buildup_focuses = {\n")
        for x in INS_FOCUSES:
            if x["id"] not in skip:
                f.write(f"\tcomplete_national_focus = {x['id']}\n")
        f.write("}\n")
    print("INS focuses:", len(INS_FOCUSES), "generic:", len(GEN_FOCUSES))


if __name__ == "__main__":
    main()
