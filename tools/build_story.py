"""Story generator: modern world timeline (2027-2029), Crisis 2029 chain, ending cards.
Writes events/p29_story_events.txt, localisation/english/p29_story_l_english.yml,
common/on_actions/p29_story_on_actions.txt, common/scripted_effects/p29_story_effects.txt."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
EV, LOC = [], []

PIC = {  # picture keys -> sprite (custom p29 sprites fall back to vanilla where missing; see build_media.py)
    "carrier": "GFX_report_event_p29_carrier", "destroyer": "GFX_report_event_p29_destroyer",
    "submarine": "GFX_report_event_p29_submarine", "jets": "GFX_report_event_p29_stealth_fighter",
    "missile": "GFX_report_event_p29_missile_launch", "rocket": "GFX_report_event_p29_rocket_launch",
    "space": "GFX_report_event_p29_space_station", "un": "GFX_report_event_p29_un_council",
    "protest": "GFX_report_event_p29_protest", "fleet": "GFX_report_event_p29_naval_exercise",
    "parliament": "GFX_report_event_p29_parliament_id", "satellite": "GFX_report_event_p29_satellite",
    "ruins": "GFX_report_event_p29_ruins",
    "n_carrier": "GFX_news_event_p29_carrier", "n_un": "GFX_news_event_p29_un_council",
    "n_missile": "GFX_news_event_p29_missile_launch", "n_fleet": "GFX_news_event_p29_naval_exercise",
    "n_protest": "GFX_news_event_p29_protest", "n_ruins": "GFX_news_event_p29_ruins",
    "n_jets": "GFX_news_event_p29_stealth_fighter", "n_rocket": "GFX_news_event_p29_rocket_launch",
    "n_satellite": "GFX_news_event_p29_satellite", "n_parliament": "GFX_news_event_p29_parliament_id",
}


def loc(k, v):
    LOC.append(f' {k}: "{v.replace(chr(34), chr(39))}"')


def event(eid, title, desc, pic, options, kind="country_event", hidden=False, trigger=None, extra=""):
    """options: list of (text, effect_str, ai_chance_base or None)."""
    ns, n = eid.split(".")
    L = [f"{kind} = {{", f"\tid = {eid}"]
    if not hidden:
        L += [f"\ttitle = {eid}.t", f"\tdesc = {eid}.d", f"\tpicture = {PIC.get(pic, pic)}"]
        loc(f"{eid}.t", title); loc(f"{eid}.d", desc)
        if kind == "news_event":
            L.append("\tmajor = yes")
    else:
        L.append("\thidden = yes")
    L.append("\tis_triggered_only = yes")
    if trigger:
        L.append(f"\ttrigger = {{ {trigger} }}")
    if extra:
        L.append(extra)
    for i, (text, eff, ai) in enumerate(options):
        letter = "abcdefgh"[i]
        L.append("\toption = {")
        if not hidden:
            L.append(f"\t\tname = {eid}.{letter}")
            loc(f"{eid}.{letter}", text)
        if ai is not None:
            L.append(f"\t\tai_chance = {{ base = {ai} }}")
        if eff:
            L.append("\t\t" + eff.replace("\n", "\n\t\t"))
        L.append("\t}")
    L.append("}")
    EV.append("\n".join(L))


def news_to_humans(eid, days=0):
    d = f" days = {days}" if days else ""
    return f"every_country = {{ limit = {{ is_ai = no }} news_event = {{ id = {eid}{d} }} }}"


#############################################################################
# 1. MODERN WORLD TIMELINE 2027-2029 (fired from INS, scheduled on 2026 start)
#############################################################################
event("p29_world.1", "Perang Rusia-Ukraina Memasuki Tahun Kelima",
      "24 Februari 2027. Lima tahun setelah invasi skala penuh, garis depan nyaris membeku. Rusia kehilangan ribuan prajurit tiap pekan, Ukraina bertahan dengan drone dan bantuan Eropa. Washington terus memediasi perundingan tingkat kerja.",
      "n_ruins", [("Dunia lelah menunggu.", "", None)], kind="news_event")
event("p29_world.2", "Balikatan 2027: Sekutu Berlatih di Gerbang Laut Cina Selatan",
      "Latihan gabungan Amerika Serikat, Filipina, Jepang, dan Australia digelar di Luzon. Beijing menjawab dengan latihan tembak langsung di timur Luzon. Jakarta mengamati dalam diam.",
      "n_fleet", [("Ketegangan di laut terus naik.", "", None)], kind="news_event")
event("p29_world.3", "Gencatan Senjata di Ukraina",
      "Setelah berbulan-bulan perundingan yang dimediasi Amerika, Moskow dan Kyiv menyepakati gencatan senjata di sepanjang garis kontak. Tidak ada perdamaian, hanya konflik yang dibekukan.",
      "n_un", [("Perang membeku, bukan berakhir.", "", None)], kind="news_event")
event("p29_world.3h", "", "", None, [("", """if = {
	limit = { country_exists = SOV country_exists = UKR SOV = { has_war_with = UKR } }
	SOV = { white_peace = UKR }
}
""" + news_to_humans("p29_world.3"), None)], hidden=True)
event("p29_world.4", "Krisis Selat Taiwan 2027",
      "Tentara Pembebasan Rakyat menggelar latihan blokade terbesar dalam sejarah di sekitar Taiwan. Kapal induk Amerika bergerak ke Laut Filipina. Pasar saham Asia anjlok.",
      "n_carrier", [("Dunia menahan napas.", "", None)], kind="news_event")
event("p29_world.5", "KTT NATO: Jalan Menuju 5% PDB",
      "Para pemimpin NATO menegaskan target belanja pertahanan 5% PDB pada 2035: 3,5% untuk pasukan dan senjata, 1,5% untuk infrastruktur dan ketahanan. Eropa bersiap menanggung pertahanannya sendiri saat Washington memindahkan pusat gravitasinya ke Indo-Pasifik.",
      "n_un", [("Era baru persenjataan.", "", None)], kind="news_event")
event("p29_world.5h", "", "", None, [("", """every_country = {
	limit = { has_idea = p29_nato_member }
	add_war_support = 0.05
	add_timed_idea = { idea = p29_nato_rearmament days = 730 }
}
""" + news_to_humans("p29_world.5"), None)], hidden=True)
event("p29_world.6", "Beijing Memutuskan Nasib Taiwan",
      "Politbiro menggelar rapat tertutup. Dengan Amerika tersedot ke krisis di banyak front, sebagian jenderal mendesak operasi penyatuan sekarang juga.",
      "carrier", [
          ("Lancarkan operasi penyatuan.", "declare_war_on = { target = FOR type = annex_everything }\n" + news_to_humans("p29_world.7"), 15),
          ("Tunggu momentum yang lebih baik.", "add_political_power = 50", 85)],
      trigger="tag = PRC country_exists = FOR NOT = { has_war_with = FOR }")
event("p29_world.7", "Perang di Selat Taiwan",
      "Tiongkok melancarkan operasi militer terhadap Taiwan. Washington harus memilih: memenuhi jaminannya atau menghindari perang besar dengan kekuatan nuklir.",
      "n_missile", [("Asia terbakar.", "", None)], kind="news_event")
event("p29_world.8", "Pemilu Presiden Amerika Serikat 2028",
      "Rakyat Amerika memilih presiden baru di tengah persaingan dengan Tiongkok dan kebangkitan Indonesia. Hasilnya menentukan sikap Washington terhadap Asia Tenggara.",
      "parliament", [
          ("Presiden baru berhaluan keras terhadap Indonesia.", "add_war_support = 0.10\nadd_ai_strategy = { type = antagonize id = INS value = 150 }\nset_global_flag = p29_us_hawk", 55),
          ("Presiden baru mengutamakan diplomasi.", "add_stability = 0.05\nadd_ai_strategy = { type = befriend id = INS value = 50 }\nset_global_flag = p29_us_dove", 45)],
      trigger="tag = USA")
event("p29_world.9", "Citra Satelit Mengungkap Mothership Indonesia",
      "Satelit komersial memotret lima struktur raksasa sepanjang tiga kilometer di laut selatan Indonesia dan Laut Halmahera. Para analis tidak percaya: Indonesia membangun kapal terbesar dalam sejarah umat manusia.",
      "n_satellite", [("Ini mengubah perhitungan semua orang.", "", None)], kind="news_event")

#############################################################################
# 2. CRISIS 2029
#############################################################################
C = "p29_crisis"
event(f"{C}.1", "Krisis 2029: Ultimatum Washington",
      "Februari 2029. Amerika Serikat, atas nama NATO dan sekutu Pasifik, menyampaikan ultimatum: Indonesia harus menarik seluruh kapal selamnya dari Atlantik, Pasifik Timur, dan Arktik, membongkar silo ICBM, serta membuka program Mothership untuk inspeksi internasional dalam 60 hari. Dunia menunggu jawaban Jakarta.",
      "un", [
          ("Tolak mentah-mentah. Kedaulatan tidak untuk dirundingkan.", "set_country_flag = p29_rejected_ultimatum\nadd_war_support = 0.10\nUSA = { country_event = { id = p29_crisis.2 days = 30 } }", 40),
          ("Bawa ke meja perundingan di Jenewa.", "country_event = { id = p29_crisis.10 days = 20 }", 50),
          ("Tarik kapal selam dari Atlantik sebagai isyarat damai.", "add_stability = -0.05\nset_country_flag = p29_deescalated\nevery_country = { limit = { has_idea = p29_nato_member } add_opinion_modifier = { target = INS modifier = p29_deescalation_gesture } }\ncountry_event = { id = p29_crisis.10 days = 30 }", 10)],
      trigger="tag = INS")
event(f"{C}.2", "Indonesia Menolak Ultimatum",
      "Jakarta menolak seluruh tuntutan. Kapal selam Indonesia masih terdeteksi di Atlantik Utara dan lepas pantai California. Kepala Staf Gabungan menyiapkan tiga opsi bagi Presiden.",
      "carrier", [
          ("Blokade laut Indo-Pasifik dan sanksi total.", "set_global_flag = p29_blockade\nevery_country = { limit = { OR = { tag = JAP tag = KOR tag = AST tag = NZL tag = PHI tag = FOR } exists = yes is_in_faction = no } USA = { add_to_faction = PREV } }\nINS = { add_timed_idea = { idea = p29_blockaded days = 365 } country_event = { id = p29_crisis.3 days = 45 } }\n" + news_to_humans("p29_crisis.20"), 50),
          ("Operasi Pacific Shield: perang.", "set_global_flag = p29_total_war\ndeclare_war_on = { target = INS type = topple_government }\n" + news_to_humans("p29_crisis.21") + "\nevery_country = { limit = { is_major = yes NOT = { is_in_faction_with = USA } NOT = { tag = INS } } country_event = { id = p29_crisis.11 days = 7 } }", 30),
          ("Mundur dari konfrontasi, buka jalur diplomasi.", "INS = { country_event = { id = p29_crisis.10 days = 15 } }\nadd_stability = -0.05", 20)],
      trigger="tag = USA country_exists = INS")
event(f"{C}.3", "Blokade Indo-Pasifik",
      "Armada NATO dan sekutu Pasifik menutup jalur laut menuju Indonesia. Namun lumbung pangan 200 tahun, air 500 tahun, dan minyak 120 tahun membuat blokade ini lebih simbolis daripada mematikan.",
      "fleet", [
          ("Operasi Samudra: terobos blokade.", "set_global_flag = p29_total_war\ndeclare_war_on = { target = USA type = topple_government }\n" + news_to_humans("p29_crisis.21") + "\nevery_country = { limit = { is_major = yes NOT = { is_in_faction_with = USA } NOT = { tag = INS } } country_event = { id = p29_crisis.11 days = 7 } }", 35),
          ("Bertahan. Ekonomi mandiri akan mengalahkan blokade.", "add_timed_idea = { idea = p29_siege_economy days = 180 }\nset_country_flag = p29_endured_blockade\ncountry_event = { id = p29_crisis.10 days = 120 }", 45),
          ("Minta dukungan Beijing dan Moskow.", "every_country = { limit = { OR = { tag = PRC tag = SOV } exists = yes } country_event = { id = p29_crisis.4 days = 3 } }", 20)],
      trigger="tag = INS")
event(f"{C}.4", "Jakarta Meminta Dukungan",
      "Indonesia meminta dukungan menghadapi blokade NATO. Ini peluang membentuk poros baru yang menantang tatanan Barat, atau jebakan perang dengan Amerika.",
      "un", [
          ("Bentuk Poros Eurasia-Nusantara.", "if = { limit = { is_in_faction = no INS = { is_in_faction = no } } create_faction = P29_POROS_EURASIA INS = { ROOT = { add_to_faction = PREV } } }\nelse_if = { limit = { is_in_faction = no INS = { is_faction_leader = yes } } INS = { add_to_faction = ROOT } }\nadd_opinion_modifier = { target = INS modifier = p29_eastern_courting }", 40),
          ("Kirim bantuan, tetap netral.", "send_equipment = { equipment = infantry_equipment amount = 50000 target = INS }\nadd_opinion_modifier = { target = INS modifier = p29_eastern_courting }", 45),
          ("Jauhi konflik ini.", "", 15)],
      trigger="country_exists = INS")
event(f"{C}.5", "Insiden Selat Malaka",
      "Sebuah kapal perusak sekutu NATO dan KRI kelas Merah Putih saling mengunci radar di Selat Malaka. Satu tembakan peringatan meleset. Dunia menunggu reaksi Jakarta.",
      "destroyer", [
          ("Balas tembakan. Selat ini milik kita.", "set_global_flag = p29_total_war\nif = { limit = { NOT = { has_war_with = USA } country_exists = USA } declare_war_on = { target = USA type = topple_government } }\n" + news_to_humans("p29_crisis.21"), 25),
          ("Protes keras lewat diplomasi.", "add_political_power = 50\nadd_war_support = 0.05", 75)],
      trigger="tag = INS has_global_flag = p29_blockade NOT = { has_global_flag = p29_total_war }")
event(f"{C}.6", "Kudeta Balasan",
      "Sekelompok elite lama, perwira yang dipecat, dan jaringan yang didanai asing bergerak merebut kembali kekuasaan. Beberapa batalion di Jawa Barat membangkang.",
      "protest", [
          ("Hancurkan pemberontakan dengan kekuatan penuh.", "start_civil_war = { ideology = democratic size = 0.08 }\nset_country_flag = p29_counter_coup", 70),
          ("Negosiasi: beri amnesti dan kursi di Senat.", "add_stability = -0.10\nadd_political_power = -150\nadd_popularity = { ideology = democratic popularity = 0.10 }", 30)],
      trigger="tag = INS has_government = neutrality")
event(f"{C}.7", "Krisis Papua",
      "Kelompok bersenjata separatis yang mendapat pasokan dari luar menyerang pos-pos di Papua. Jakarta menuding ada tangan asing dari selatan.",
      "jets", [
          ("Operasi militer terpadu di Papua.", "add_timed_idea = { idea = p29_papua_operation days = 180 }\narmy_experience = 50", 50),
          ("Otonomi khusus diperluas.", "add_stability = 0.05\nadd_war_support = -0.05", 35),
          ("Tuduh Canberra dan siapkan klaim.", "if = { limit = { country_exists = AST } create_wargoal = { type = annex_everything target = AST } AST = { add_opinion_modifier = { target = INS modifier = p29_western_distrust } } }", 15)],
      trigger="tag = INS")
event(f"{C}.8", "Beijing Meminta Pangkalan di Natuna",
      "Dengan perang di Selat Taiwan, Beijing meminta akses militer ke Natuna dan Selat Karimata. Imbalannya: aliansi strategis.",
      "carrier", [
          ("Tolak. Natuna adalah Indonesia.", "PRC = { add_opinion_modifier = { target = INS modifier = p29_western_distrust } }\nadd_war_support = 0.10", 60),
          ("Terima dan bergabung dengan Beijing.", "give_military_access = PRC\nPRC = { add_opinion_modifier = { target = INS modifier = p29_pakta_member } }\nif = { limit = { country_exists = FOR PRC = { has_war_with = FOR } } declare_war_on = { target = FOR type = annex_everything } }", 25),
          ("Ambil kesempatan: rebut posisi di Laut Cina Selatan sendiri.", "if = { limit = { country_exists = PRC } create_wargoal = { type = take_state_focus target = PRC generator = { 591 } } }", 15)],
      trigger="tag = INS country_exists = PRC")
event(f"{C}.10", "KTT Jenewa",
      "Delegasi Indonesia, NATO, Tiongkok, dan Rusia bertemu di Jenewa. Untuk pertama kalinya sejak Revolusi, Jakarta duduk sejajar dengan semua kekuatan besar dunia.",
      "un", [
          ("Pakta Non-Agresi Indo-Pasifik.", "set_global_flag = p29_geneva_peace\nevery_country = { limit = { OR = { tag = USA tag = AST tag = JAP tag = PRC } exists = yes NOT = { has_war_with = INS } NOT = { has_non_aggression_pact_with = INS } } diplomatic_relation = { country = INS relation = non_aggression_pact active = yes } }\nadd_stability = 0.10\n" + news_to_humans("p29_crisis.22"), 55),
          ("Tuntut pengakuan zona maritim Nusantara.", "add_political_power = 100\nUSA = { country_event = { id = p29_crisis.2 days = 60 } }", 30),
          ("Walk out dari perundingan.", "add_war_support = 0.10\nUSA = { country_event = { id = p29_crisis.2 days = 20 } }", 15)],
      trigger="tag = INS")
event(f"{C}.11", "Perang Indonesia vs NATO: Pilih Pihak",
      "Perang antara Indonesia dan NATO beserta sekutu Pasifik meletus. Negara kita harus memutuskan posisi dalam konflik terbesar sejak Perang Dunia II.",
      "n_carrier", [
          ("Berdiri bersama NATO.", "if = { limit = { country_exists = INS NOT = { has_war_with = INS } } declare_war_on = { target = INS type = topple_government } }", 25),
          ("Berdiri bersama Indonesia.", "if = { limit = { country_exists = USA NOT = { has_war_with = USA } } declare_war_on = { target = USA type = topple_government } }", 20),
          ("Tetap netral.", "add_stability = 0.05", 55)],
      trigger="country_exists = INS")
event(f"{C}.12", "Tawaran Gencatan Senjata",
      "Setelah satu tahun perang atrisi, kedua pihak menderita. Perantara Swiss dan Turki menawarkan gencatan senjata di garis kontak saat ini.",
      "un", [
          ("Terima gencatan senjata.", "set_global_flag = p29_ceasefire\nevery_enemy_country = { white_peace = INS }\ncountry_event = { id = p29_end.3 days = 3 }", 40),
          ("Perang atrisi berlanjut. Kami punya 100 tahun.", "add_war_support = 0.10\nset_country_flag = p29_refused_ceasefire", 60)],
      trigger="tag = INS has_war = yes")
event(f"{C}.20", "Blokade Indo-Pasifik Dimulai",
      "Amerika Serikat dan sekutunya memberlakukan blokade laut dan sanksi total terhadap Indonesia. Jepang, Korea Selatan, Australia, Selandia Baru, Filipina, dan Taiwan bergabung dalam aliansi Washington.",
      "n_fleet", [("Indo-Pasifik di ambang perang.", "", None)], kind="news_event")
event(f"{C}.21", "Perang Pasifik 2029",
      "Perang pecah antara Indonesia dan NATO beserta sekutu Pasifik. Lima Mothership Indonesia, ribuan kapal perusak, dan seribu lebih kapal selam bergerak. Dunia memasuki konflik terbesar abad ke-21.",
      "n_missile", [("Sejarah dunia berubah hari ini.", "", None)], kind="news_event")
event(f"{C}.22", "Pakta Jenewa Ditandatangani",
      "Indonesia dan kekuatan-kekuatan besar menandatangani pakta non-agresi Indo-Pasifik. Krisis 2029 mereda, untuk saat ini.",
      "n_un", [("Damai yang dijaga senjata.", "", None)], kind="news_event")

#############################################################################
# 3. ENDING CARDS
#############################################################################
E = "p29_end"
ENDINGS = [
    (1, "Federasi Bumi", "Bendera Merah Putih berkibar dari Jakarta hingga Washington, Moskow, dan Beijing. Untuk pertama kalinya dalam sejarah, umat manusia berada di bawah satu pemerintahan: Federasi Bumi yang berpusat di Nusantara.", "space"),
    (2, "Hegemoni Indo-Pasifik", "Canberra, Manila, Kuala Lumpur, dan Singapura berada di bawah kendali Indonesia. Indo-Pasifik kini memiliki satu kekuatan penentu.", "fleet"),
    (3, "Gencatan Senjata Terhormat", "Perang berhenti di garis kontak. Tidak ada yang menang mutlak, tetapi dunia kini tahu: Indonesia tidak bisa dikalahkan. Doktrin Ketahanan Atrisi terbukti.", "un"),
    (4, "Jatuhnya Hegemoni Amerika", "Amerika Serikat menyerah. Tatanan dunia yang berdiri sejak 1945 runtuh, dan pusat gravitasi dunia berpindah ke khatulistiwa.", "ruins"),
    (5, "Indonesia Kalah", "Jakarta jatuh. Pemerintahan Transisi dibubarkan oleh pasukan koalisi. Sejarah akan berdebat apakah Revolusi 2026 adalah awal kebangkitan atau awal kehancuran.", "ruins"),
    (6, "Perdamaian Nusantara", "1 Januari 2032. Tidak satu peluru pun ditembakkan dalam perang besar. Indonesia menjadi kekuatan dunia tanpa menaklukkan siapa pun, dan dunia belajar hidup berdampingan dengan raksasa baru.", "parliament"),
    (7, "Perang Dingin Abadi", "Bertahun-tahun ketegangan tanpa perang terbuka. Armada Indonesia dan NATO saling membayangi di setiap samudra. Dunia hidup dalam keseimbangan teror konvensional.", "submarine"),
    (8, "Pakta Nusantara Raya", "Delapan negara atau lebih bernaung di bawah Pakta Pertahanan Nusantara. Asia Tenggara dan Pasifik bersatu dalam blok baru yang setara dengan NATO.", "un"),
    (9, "Revolusi Gagal", "Kudeta balasan berhasil. Pemerintahan Transisi runtuh dan Republik kembali ke tangan elite lama. Proyek Nusantara berhenti di tengah jalan.", "protest"),
    (10, "Penguasa Tujuh Samudra", "Selat Malaka, Terusan Suez, Terusan Panama, Gibraltar, dan Bosporus berada di bawah kendali Indonesia. Tidak ada kapal yang berlayar tanpa izin Jakarta.", "carrier"),
    (11, "Kemenangan Poros Timur", "Bersama Tiongkok dan Rusia, Indonesia meruntuhkan dominasi Barat. Dunia kini multipolar dengan Jakarta sebagai salah satu porosnya.", "missile"),
    (12, "Perang Atrisi Abadi", "Lima tahun perang tanpa henti. Lumbung 200 tahun dan arsenal 100 tahun membuat Indonesia tetap berdiri, sementara lawan-lawannya kelelahan.", "ruins"),
    (13, "Republik Mars", "Koloni Mars Nusantara berkembang pesat. Di tengah perdamaian, umat manusia menatap bintang dengan bendera Merah Putih di garis depan.", "rocket"),
    (14, "Monarki Teknokrat Abadi", "Tahun 2040. Arya Wiratama masih memimpin negara yang stabil, makmur, dan ditakuti. Monarki teknokrat menjadi model yang ditiru separuh dunia.", "parliament"),
    (15, "Kehancuran Bersama", "Senjata nuklir dijatuhkan di tanah Nusantara. Indonesia tidak pernah membangun bom atom, namun kini harus hidup di dunia yang telah melewati garis merah.", "ruins"),
]
CAPTURES = [(16, 361, "Bendera di Washington", "Pasukan Indonesia memasuki Washington D.C. Gedung Capitol berada di bawah kendali Nusantara."),
            (17, 219, "Bendera di Kremlin", "Pasukan Indonesia menguasai Moskow."),
            (18, 608, "Bendera di Beijing", "Pasukan Indonesia menguasai Beijing."),
            (19, 285, "Bendera di Canberra", "Pasukan Indonesia menguasai New South Wales dan Canberra."),
            (20, 126, "Bendera di London", "Pasukan Indonesia menguasai London."),
            (21, 16, "Bendera di Paris", "Pasukan Indonesia menguasai Paris."),
            (22, 282, "Bendera di Tokyo", "Pasukan Indonesia menguasai Tokyo."),
            (23, 439, "Bendera di New Delhi", "Pasukan Indonesia menguasai New Delhi."),
            (24, 629, "Pearl Harbor Jatuh", "Pangkalan Armada Pasifik Amerika di Hawaii jatuh ke tangan Indonesia.")]
for n, title, desc, pic in ENDINGS:
    event(f"{E}.{n}", "AKHIR: " + title, desc, pic,
          [("Lanjutkan sejarah.", f"set_global_flag = p29_ending_{n}\n" + news_to_humans(f"{E}.{100 + n}"), None)])
    event(f"{E}.{100 + n}", "Dunia 2029+: " + title, desc, "n_" + pic if "n_" + pic in PIC else "n_un",
          [("Sejarah mencatatnya.", "", None)], kind="news_event")
for n, sid, title, desc in CAPTURES:
    event(f"{E}.{n}", title, desc, "jets", [("Maju terus!", f"set_global_flag = p29_capture_{n}\n" + news_to_humans(f"{E}.{100 + n}"), None)])
    event(f"{E}.{100 + n}", title, desc, "n_jets", [("Dunia terguncang.", "", None)], kind="news_event")


def fire_once(n, cond):
    return f"if = {{ limit = {{ NOT = {{ has_global_flag = p29_ending_{n} }} {cond} }} country_event = {{ id = {E}.{n} }} }}"


CHECKS = [
    fire_once(1, "num_of_controlled_states > 650"),
    fire_once(2, "controls_state = 285 controls_state = 327 controls_state = 336 controls_state = 1021"),
    fire_once(4, "OR = { NOT = { country_exists = USA } USA = { has_capitulated = yes } } has_global_flag = p29_total_war"),
    fire_once(5, "OR = { has_capitulated = yes surrender_progress > 0.85 }"),
    fire_once(6, "date > 2032.1.1 NOT = { has_global_flag = p29_total_war } has_war = no"),
    fire_once(7, "date > 2034.1.1 NOT = { has_global_flag = p29_total_war } has_war = no has_global_flag = p29_blockade"),
    fire_once(8, "is_faction_leader = yes num_faction_members > 7"),
    fire_once(9, "has_country_flag = p29_counter_coup has_civil_war = no NOT = { has_government = neutrality }"),
    fire_once(10, "controls_state = 1021 controls_state = 446 controls_state = 685 controls_state = 118 controls_state = 797"),
    fire_once(11, "OR = { NOT = { country_exists = USA } USA = { has_capitulated = yes } } is_in_faction_with = PRC"),
    fire_once(12, "check_variable = { p29_months_war_usa > 59 }"),
    fire_once(13, "has_completed_focus = P29_INS_misi_mars date > 2033.1.1 has_war = no"),
    fire_once(14, "date > 2040.1.1 has_country_flag = p29_president_in_office has_government = neutrality has_stability > 0.8"),
    fire_once(15, "check_variable = { global.p29_nukes_on_ins > 0 }"),
] + [f"if = {{ limit = {{ NOT = {{ has_global_flag = p29_capture_{n} }} controls_state = {sid} }} country_event = {{ id = {E}.{n} }} }}" for n, sid, _, _ in CAPTURES]

MONTHLY = """p29_INS_monthly = {
	p29_INS_war_economy_tick = yes
	if = {
		limit = { has_war_with = USA }
		set_country_flag = p29_war_happened
		add_to_variable = { p29_months_war_usa = 1 }
		if = {
			limit = { check_variable = { p29_months_war_usa > 11 } NOT = { has_country_flag = p29_ceasefire_offered } }
			set_country_flag = p29_ceasefire_offered
			country_event = { id = p29_crisis.12 days = 5 }
		}
	}
	# random crises during 2029-2031
	if = {
		limit = { date > 2029.3.1 date < 2031.12.31 NOT = { has_country_flag = p29_papua_crisis_done } }
		random = { chance = 6 set_country_flag = p29_papua_crisis_done country_event = { id = p29_crisis.7 days = 3 } }
	}
	if = {
		limit = { date > 2029.4.1 date < 2031.12.31 NOT = { has_country_flag = p29_coup_crisis_done } has_stability < 0.6 }
		random = { chance = 15 set_country_flag = p29_coup_crisis_done country_event = { id = p29_crisis.6 days = 3 } }
	}
	if = {
		limit = { date > 2029.3.1 has_global_flag = p29_blockade NOT = { has_global_flag = p29_total_war } NOT = { has_country_flag = p29_malacca_done } }
		random = { chance = 20 set_country_flag = p29_malacca_done country_event = { id = p29_crisis.5 days = 2 } }
	}
	if = {
		limit = { country_exists = PRC country_exists = FOR PRC = { has_war_with = FOR } NOT = { has_country_flag = p29_natuna_done } }
		set_country_flag = p29_natuna_done
		country_event = { id = p29_crisis.8 days = 5 }
	}
""" + "\n".join("\t" + c for c in CHECKS) + "\n}\n"

SCHEDULE_2026 = """p29_schedule_world_timeline_2026 = {
	country_event = { id = p29_world.1h days = 74 }
	country_event = { id = p29_world.2h days = 130 }
	country_event = { id = p29_world.3h days = 210 }
	country_event = { id = p29_world.4h days = 300 }
	country_event = { id = p29_world.5h days = 220 }
	PRC = { country_event = { id = p29_world.6 days = 600 } }
	USA = { country_event = { id = p29_world.8 days = 696 } }
	country_event = { id = p29_world.9h days = 640 }
	country_event = { id = p29_crisis.1 days = 785 }
}
p29_schedule_crisis_2029 = {
	country_event = { id = p29_crisis.1 days = 31 }
	PRC = { country_event = { id = p29_world.6 days = 200 } }
}
"""
for k, eid in (("1h", "p29_world.1"), ("2h", "p29_world.2"), ("4h", "p29_world.4"), ("9h", "p29_world.9")):
    event(f"p29_world.{k}", "", "", None, [("", news_to_humans(eid), None)], hidden=True)


#############################################################################
# 4. KILAS BALIK 2027-2028 (montase berita cepat di awal bookmark 2029)
#    + LAPORAN PERTAHANAN (pertumbuhan militer era Arya) + PERBANDINGAN DUNIA (GFP 2026 riil)
#############################################################################
R = "p29_recap"
RECAP = [
    ("Kilas Balik: Revolusi Nusantara (Desember 2026)", "Gibran mundur 19 November. Pasukan Arya merebut DPR dan Istana dalam satu malam. Prabowo lengser 30 November. Senat memilih Arya Wiratama sebagai Presiden Transisional pada 12 Desember 2026.", "n_parliament"),
    ("Kilas Balik 2027: Reformasi dan Pembangunan", "7 Januari: reformasi militer total. 10 Januari: 80 juta warga dimobilisasi secara manusiawi untuk empat tahap pembangunan: jalan, tol, rel, internet, pusat data, kilang, pangkalan, pabrik perang, pabrik rudal, bandar antariksa, semikonduktor, dan silo ICBM. Semuanya rampung 24 Desember 2027.", "n_jets"),
    ("Kilas Balik 2027: Kedaulatan Penuh", "3 Maret: reformasi geopolitik, Barat mulai membenci, Beijing dan Moskow mendekat. 9 April: ekonomi mandiri. 17 Mei: kedaulatan internet dan revolusi pendidikan. 19 Juni: kampanye Bijak Internet. 23 Juli: reformasi total BIN dan doktrin pertahanan.", "n_satellite"),
    ("Kilas Balik 2027: Dunia", "Perang Rusia-Ukraina memasuki tahun kelima lalu membeku dalam gencatan senjata. Latihan blokade terbesar Tiongkok di sekitar Taiwan mengguncang pasar Asia. NATO menegaskan jalan menuju belanja pertahanan 5% PDB.", "n_un"),
    ("Kilas Balik 2028: Masyarakat dan Arsenal", "Rakyat Indonesia melek informasi dan sulit diadu domba. 19 juta pekerja menggenjot produksi alutsista, sementara 9 juta pekerja membangun lima Mothership dalam waktu kurang dari 8 bulan di laut selatan dan Laut Halmahera. Indonesia mandiri dalam rantai pasok roket, satelit, dan stasiun luar angkasa.", "n_carrier"),
    ("Kilas Balik 2028: Dunia", "Amerika Serikat memilih presiden baru di tengah persaingan dengan Tiongkok. Satelit komersial memotret lima struktur raksasa sepanjang tiga kilometer di perairan Indonesia. Dunia mulai memastikan Indonesia bukan musuh mereka.", "n_satellite"),
]
for i, (t, d, pic) in enumerate(RECAP, 1):
    event(f"{R}.{i}", t, d, pic, [("Lanjut.", "", None)], kind="news_event")

event(f"{R}.20", "Laporan Pertahanan Nasional 2027",
      "Akhir 2026 (data riil Global Firepower 2026): 404.500 personel aktif, 331 tank, 28.064 kendaraan lapis baja, 460 pesawat (41 jet tempur), 212 helikopter, 10 fregat, 26 korvet, 4 kapal selam, ditambah Pasukan Arya: 40.000 prajurit, 200.000 drone, 100 kapal otonom.\\n\\nAkhir 2027: 1.200.000 personel aktif, 3.000.000 cadangan, 6.800 tank, 210.000 kendaraan lapis baja, 62.000 artileri & mortir, 5.100 peluncur bergerak, 11.500 pesawat (3.100 jet tempur), 2.400 helikopter serang, 420.000 drone, 3 kapal induk, 9 kapal induk helikopter, 14 kapal induk drone, 230 kapal perusak, 90 fregat, 120 korvet, 480 kapal selam, dan 38.000 ICBM konvensional.",
      "parliament", [("Lanjutkan pembangunan.", "", None)])
event(f"{R}.21", "Laporan Pertahanan Nasional 2029",
      "1 Januari 2029: 2.500.000 personel aktif dan 7.200.000 cadangan (potensi mobilisasi 80 juta/tahun). 17.300 tank, 550.000 kendaraan lapis baja, 157.200 artileri & mortir, 13.300 peluncur bergerak, 10.000 peluncur ICBM bergerak, 79.030 tabung silo di 3.400 situs, 131.000 ICBM konvensional. 31.797 pesawat (8.190 jet tempur: 5% Gen-3, 10% Gen-4, 45% Gen-5, 30% Gen-6, 10% Gen-7), 1.940 penyerang, 677 tanker, 1.510 angkut, 590 pesawat radar, 6.890 helikopter serang, 12.000 helikopter, 790.000 drone. 7 kapal induk (+8 dibangun), 21 kapal induk helikopter (+11), 32 kapal induk drone (+52), 5 Mothership, 541 kapal perusak, 201 fregat, 239 korvet, 1.120 kapal selam.",
      "carrier", [("Doktrin kita: Ketahanan Atrisi.", "", None)])
event(f"{R}.22", "Global Firepower 2029: Perbandingan Kekuatan",
      "Angka riil kekuatan besar (Global Firepower 2026) dibandingkan Indonesia 2029:\\n\\nAMERIKA SERIKAT: 1.333.030 personel aktif, 4.666 tank, 13.032 pesawat (1.791 jet tempur), 11 kapal induk, 83 kapal perusak, 66 kapal selam, anggaran USD 831,5 miliar.\\nRUSIA: 1.320.000 personel, 5.630 tank, 4.237 pesawat, 1 kapal induk, 13 kapal perusak, 66 kapal selam.\\nTIONGKOK: 2.035.000 personel, 5.870 tank, 3.529 pesawat (1.443 jet tempur), 3 kapal induk, 53 kapal perusak, 61 kapal selam.\\nINDIA: 1.431.000 personel, 3.913 tank, 2.183 pesawat, 2 kapal induk, 13 kapal perusak, 18 kapal selam.\\n\\nINDONESIA 2029: 2.500.000 personel, 17.300 tank, 31.797 pesawat, 7 kapal induk + 5 Mothership, 541 kapal perusak, 1.120 kapal selam. Peringkat 3 dunia hanya karena tidak memiliki senjata nuklir.",
      "n_carrier", [("Angka berbicara.", "", None)], kind="news_event")

# --- eskalasi awal 2029: penumpukan pasukan -> latihan -> diplomasi -> ultimatum ---
event(f"{C}.30", "Penumpukan Pasukan di Darwin, Guam, dan Okinawa",
      "Citra satelit memperlihatkan pesawat pembom strategis Amerika di Guam, Marinir di Darwin, dan dua gugus kapal induk menuju Laut Filipina. Jepang dan Australia menaikkan status siaga.",
      "n_fleet", [("Jakarta mencatat setiap gerakan.", "", None)], kind="news_event")
event(f"{C}.31", "Latihan Gabungan Nusantara Raya 2029",
      "Panglima mengusulkan latihan gabungan terbesar dalam sejarah: armada, Mothership, jet Gen-6, dan uji tembak ICBM konvensional di Samudera Hindia.",
      "fleet", [
          ("Gelar latihan besar-besaran. Tunjukkan kekuatan.", "add_war_support = 0.10\nadd_named_threat = { threat = 5 name = P29_INDONESIA_RISING_THREAT }\nevery_country = { limit = { has_idea = p29_nato_member } add_opinion_modifier = { target = INS modifier = p29_western_distrust } }", 55),
          ("Latihan tertutup. Jangan beri alasan bagi lawan.", "add_stability = 0.05", 45)],
      trigger="tag = INS")
event(f"{C}.32", "Utusan Beijing dan Moskow",
      "Utusan khusus Tiongkok dan Rusia tiba di Jakarta dengan tawaran: kerja sama strategis, berbagi intelijen, dan jaminan veto di Dewan Keamanan PBB bila Barat menekan Indonesia.",
      "un", [
          ("Terima kerja sama strategis.", "set_country_flag = p29_eastern_backing\nevery_country = { limit = { OR = { tag = PRC tag = SOV } exists = yes } add_opinion_modifier = { target = INS modifier = p29_eastern_courting } if = { limit = { NOT = { has_non_aggression_pact_with = INS } } diplomatic_relation = { country = INS relation = non_aggression_pact active = yes } } }", 40),
          ("Terima dengan sopan, tetap bebas aktif.", "add_political_power = 75", 50),
          ("Tolak. Indonesia berdiri sendiri.", "add_war_support = 0.05\nadd_stability = 0.05", 10)],
      trigger="tag = INS")

SCHED_EXTRA_2029 = "\n".join([f"\tnews_event = {{ id = {R}.{i} days = {i} }}" for i in range(1, len(RECAP) + 1)]
                             + [f"\tcountry_event = {{ id = {R}.21 days = 8 }}", f"\tnews_event = {{ id = {R}.22 days = 9 }}",
                                "\tnews_event = { id = p29_news.2 days = 11 }", f"\tnews_event = {{ id = {C}.30 days = 14 }}",
                                f"\tcountry_event = {{ id = {C}.31 days = 18 }}", f"\tcountry_event = {{ id = {C}.32 days = 24 }}"])
SCHED_EXTRA_2026 = "\n".join(["\tcountry_event = { id = p29_recap.20 days = 386 }", "\tcountry_event = { id = p29_recap.21 days = 751 }",
                              "\tnews_event = { id = p29_recap.22 days = 755 }", "\tnews_event = { id = p29_news.2 days = 760 }",
                              f"\tnews_event = {{ id = {C}.30 days = 765 }}", f"\tcountry_event = {{ id = {C}.31 days = 770 }}",
                              f"\tcountry_event = {{ id = {C}.32 days = 777 }}"])
SCHEDULE_2026 = SCHEDULE_2026.replace("\tcountry_event = { id = p29_crisis.1 days = 785 }\n}", "\tcountry_event = { id = p29_crisis.1 days = 785 }\n" + SCHED_EXTRA_2026 + "\n}")
SCHEDULE_2026 = SCHEDULE_2026.replace("p29_schedule_crisis_2029 = {\n", "p29_schedule_crisis_2029 = {\n" + SCHED_EXTRA_2029 + "\n")


def main():
    with open(os.path.join(MOD, "events", "p29_story_events.txt"), "w", encoding="utf-8") as f:
        f.write("# GENERATED by tools/build_story.py\nadd_namespace = p29_world\nadd_namespace = p29_crisis\nadd_namespace = p29_end\nadd_namespace = p29_recap\n\n")
        f.write("\n\n".join(EV) + "\n")
    with open(os.path.join(MOD, "localisation", "english", "p29_story_l_english.yml"), "w", encoding="utf-8-sig") as f:
        f.write("l_english:\n" + "\n".join(LOC) + "\n")
        f.write(' P29_POROS_EURASIA: "Poros Eurasia-Nusantara"\n')
        f.write(' p29_blockaded: "Diblokade NATO"\n p29_siege_economy: "Ekonomi Pengepungan"\n p29_papua_operation: "Operasi Terpadu Papua"\n')
        f.write(' p29_nato_rearmament: "Persenjataan Kembali NATO"\n p29_deescalation_gesture: "Isyarat De-eskalasi"\n')
    with open(os.path.join(MOD, "common", "scripted_effects", "p29_story_effects.txt"), "w", encoding="utf-8") as f:
        f.write("# GENERATED by tools/build_story.py\n" + MONTHLY + "\n" + SCHEDULE_2026)
    with open(os.path.join(MOD, "common", "on_actions", "p29_story_on_actions.txt"), "w", encoding="utf-8") as f:
        f.write("""on_actions = {
	on_monthly_INS = {
		effect = { p29_INS_monthly = yes }
	}
	on_nuke_drop = {
		effect = {
			if = {
				limit = { FROM = { OR = { owner = { tag = INS } controller = { tag = INS } } } }
				add_to_variable = { global.p29_nukes_on_ins = 1 }
			}
		}
	}
}
""")
    print("events:", len(EV), "loc lines:", len(LOC))


if __name__ == "__main__":
    main()
