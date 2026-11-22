"""Modern-world (2026) data for the Perang 2029 mod.
All numbers are approximations (UN WPP 2024/2025 population estimates, IISS / Global Firepower
order-of-magnitude military sizes) scaled to HOI4 mechanics. Edit freely and re-run build_mod.py."""

# ---------------------------------------------------------------------------
# 1. State ownership changes vs. the vanilla 1939 owner. Anything not listed keeps its 1939 owner.
# ---------------------------------------------------------------------------
OWN = {}
def assign(tag, ids):
    for i in ids:
        OWN[i] = tag

# --- Southeast Asia / Oceania ---
assign("INS", [334, 335, 667, 668, 669, 672, 673, 738, 1022, 1047, 1048, 1049, 1050, 1051, 1052,
               1053, 1054, 1055, 1056, 1057, 1058])
assign("TML", [721])
assign("PNG", [523, 737, 979, 1073, 1070])
assign("SOL", [634, 734])
assign("VAN", [1071])
assign("FIJ", [636])
assign("NRU", [725]); assign("KIR", [639]); assign("TUV", [643])   # border audit 2026-11-22: independent states, not Fiji
assign("SAM", [726])
assign("FSM", [684])
assign("MHL", [633])   # border audit 2026-11-22: Marshall Islands, not Micronesia
assign("PLU", [647])
assign("AST", [711, 712])
assign("USA", [646, 1072])
assign("MAL", [333, 336, 1024, 1059, 1060, 1061, 1062, 1063, 1064, 1065])
assign("BRN", [1023])
assign("SNG", [1021])
assign("VIN", [286, 671, 1017, 1066])
assign("CAM", [741, 1067])
assign("LAO", [670, 1068, 1069])
# --- East Asia ---
PRC_STATES = [283, 591, 592, 593, 595, 596, 597, 598, 600, 602, 603, 605, 606, 607, 608, 613, 614, 620,
              743, 744, 748, 749, 750, 751, 752, 753, 1033, 1034, 1035, 1036, 1037, 1038, 1039, 1041,  # CHI
              594, 599,  # GXC
              328, 610, 714, 715, 716, 717, 761,  # MAN
              611, 612, 1043,  # MEN
              615, 621, 622, 746, 1032, 1046,  # PRC
              287, 617, 618, 619, 759, 760, 1042,  # SIK
              322, 601, 757, 758,  # TIB
              604, 616, 754, 755, 756, 1040, 1044, 1045,  # XSM
              325, 747,  # YUN
              326, 729, 728, 609, 745]  # HK, Macau, Guangzhouwan, East Hebei, Dalian
assign("PRC", PRC_STATES)
assign("FOR", [524])
assign("KOR", [525, 1029, 1030, 1031])
assign("NKO", [527, 1028])
assign("SOV", [537, 555, 329, 763, 146, 722, 137, 227, 228])
# --- Former USSR ---
assign("UKR", [192, 193, 196, 197, 198, 199, 200, 201, 202, 203, 221, 225, 226, 259, 834, 89, 91, 93, 766, 73])
assign("BLR", [194, 204, 206, 207, 241, 94, 95, 96])
assign("LIT", [784, 188])
assign("MOL", [78])
assign("GEO", [231, 826])
assign("ARM", [230])
assign("AZR", [229])
assign("KAZ", [402, 404, 406, 407, 583, 586, 587, 588, 589, 590, 881, 882])
assign("UZB", [405, 585, 823, 830, 831])
assign("TMS", [584, 832])
assign("KYR", [732])
assign("TAJ", [742])
# --- Central / Eastern Europe ---
assign("POL", [5, 63, 66, 67, 68])
assign("GER", [42, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 64, 65, 909, 978])
assign("AUS", [4, 152, 153, 848, 975, 976])
assign("CZE", [9, 69, 74, 75, 972, 72])
assign("SLO", [70, 71, 664])
assign("BUL", [77])
assign("SER", [45, 107, 108, 764, 803])
assign("KOS", [802])
assign("MNT", [105])
assign("MAC", [106, 970])
assign("BOS", [104, 804])
assign("CRO", [103, 109, 163, 852])
assign("SLV", [102, 853, 736])
assign("ALB", [44, 805, 934])
assign("GRE", [164])
# --- Africa ---
assign("COG", [295, 538, 718, 888, 889, 890])
assign("RWA", [768]); assign("BRD", [769])
assign("SOM", [269, 559, 844]); assign("DJI", [268]); assign("ERI", [550])
assign("ETH", [271, 835, 836, 837, 838, 839, 840, 841, 842, 843, 908])
assign("LBA", [273, 448, 449, 450, 451, 661, 662, 663])
assign("EGY", [446, 447, 452, 453, 456, 457, 552, 907])
assign("SUD", [549, 551, 767, 883, 884, 885, 886, 887])
assign("KEN", [547, 903, 904, 905]); assign("UGA", [548]); assign("TZN", [546])
assign("ZIM", [545]); assign("BOT", [542]); assign("ZAM", [771, 981]); assign("MLW", [770])
assign("NMB", [541, 893, 894, 895])
assign("NGA", [558, 900, 901, 902]); assign("GHA", [274]); assign("SIE", [700]); assign("GAM", [701])
assign("SEN", [272]); assign("MLI", [556, 782, 898, 899]); assign("MRT", [557, 786]); assign("GAB", [539])
assign("CAR", [660]); assign("RCG", [772]); assign("CMR", [773]); assign("CHA", [774, 775])
assign("DAH", [776]); assign("TOG", [777]); assign("VOL", [778]); assign("IVO", [779]); assign("GNA", [780])
assign("NGR", [781, 515]); assign("MAD", [543])
assign("ALG", [459, 460, 513, 514]); assign("TUN", [458, 665]); assign("MOR", [461, 462, 290, 783, 699])
assign("EQG", [297]); assign("STP", [705]); assign("GNB", [296]); assign("CBV", [702])   # border audit 2026-11-22: STP split from EQG
assign("ANG", [540, 796, 891, 892]); assign("MZB", [544, 896, 897])
# --- Middle East ---
assign("YEM", [659, 992, 906]); assign("UAE", [658]); assign("QAT", [765]); assign("BHR", [1014])
assign("OMA", [1015]); assign("ISR", [454]); assign("TUR", [799]); assign("CYP", [183]); assign("MLT", [116])
# --- South Asia ---
assign("PAK", [440, 442, 443, 444, 445, 787, 987, 988, 1012, 989])
assign("BAN", [430])
assign("SRL", [422]); assign("MLD", [281])
assign("RAJ", [320, 321, 733])
# --- Americas / misc ---
assign("CAN", [331, 332])
assign("PAN", [685])
assign("JAM", [689]); assign("BAH", [690, 693]); assign("TRI", [691]); assign("GYA", [687]); assign("BLZ", [311])
assign("BAS", [308, 692])
assign("JAP", [282, 526, 528, 529, 530, 531, 532, 533, 534, 535, 536, 1018, 1019, 1020, 645, 648])

# Cores to (re)apply on top of the owner core.  Disputed: owner keeps control, claimant keeps a core.
EXTRA_CORES = {137: ["UKR"], 227: ["UKR"], 228: ["UKR"], 524: ["PRC"], 454: ["PAL"], 699: ["WES"],
               826: ["ABK"], 802: ["SER"], 441: ["PAK"], 787: ["RAJ"], 1029: ["NKO"], 527: ["KOR"],
               1028: ["KOR"], 525: ["NKO"], 1030: ["NKO"], 1031: ["NKO"]}

# ---------------------------------------------------------------------------
# 2. Country table: pop (millions, 2026), ideology, active military (thousands), industry
#    civ/mil/dock targets (HOI4 factories), navy profile key, capital override.
# ---------------------------------------------------------------------------
D, N, C, F = "democratic", "neutrality", "communism", "fascism"
# tag: (pop_m, ideology, active_k, civ, mil, dock)
COUNTRIES = {
    # Asia-Pacific
    "INS": (286.0, N, 445, 60, 14, 8),
    "PRC": (1408.0, C, 2035, 320, 170, 130),
    "JAP": (123.0, D, 247, 120, 30, 45),
    "KOR": (51.6, D, 500, 85, 28, 50),
    "NKO": (26.6, C, 1280, 8, 18, 3),
    "FOR": (23.3, D, 170, 45, 14, 10),
    "MON": (3.5, D, 10, 3, 0, 0),
    "PHI": (116.0, D, 150, 22, 3, 4),
    "VIN": (101.5, C, 450, 32, 8, 6),
    "SIA": (71.6, D, 360, 30, 6, 4),
    "BRM": (54.9, N, 400, 6, 4, 1),
    "MAL": (35.9, D, 113, 24, 3, 4),
    "SNG": (6.0, D, 51, 14, 2, 4),
    "CAM": (17.8, N, 124, 4, 1, 0),
    "LAO": (7.8, C, 30, 2, 0, 0),
    "BRN": (0.46, N, 7, 2, 0, 0),
    "TML": (1.4, D, 2, 1, 0, 0),
    "AST": (27.5, D, 60, 40, 8, 6),
    "NZL": (5.3, D, 9, 8, 1, 1),
    "PNG": (10.6, D, 4, 2, 0, 0),
    "FIJ": (1.1, D, 4, 1, 0, 0),
    "SOL": (0.84, D, 1, 1, 0, 0),
    "VAN": (0.33, D, 1, 1, 0, 0),
    "SAM": (0.22, D, 1, 1, 0, 0),
    "FSM": (0.15, D, 1, 1, 0, 0),
    "MHL": (0.042, D, 0.1, 1, 0, 0),   # no armed forces (US defence under the Compact)
    "NRU": (0.012, D, 0.1, 1, 0, 0),   # no armed forces
    "KIR": (0.13, D, 0.1, 1, 0, 0),    # no armed forces
    "TUV": (0.011, D, 0.1, 1, 0, 0),   # no armed forces
    "PLU": (0.02, D, 1, 1, 0, 0),
    # South / Central Asia
    "RAJ": (1463.0, D, 1455, 190, 55, 20),
    "PAK": (255.0, N, 650, 22, 12, 4),
    "BAN": (175.0, D, 163, 18, 2, 2),
    "SRL": (23.1, D, 255, 4, 1, 1),
    "NEP": (29.6, D, 95, 2, 0, 0),
    "BHU": (0.79, N, 8, 1, 0, 0),
    "MLD": (0.53, D, 4, 1, 0, 0),
    "AFG": (43.8, N, 150, 2, 1, 0),
    "KAZ": (20.6, N, 70, 14, 3, 1),
    "UZB": (37.0, N, 48, 10, 2, 0),
    "TMS": (7.5, N, 36, 4, 1, 0),
    "KYR": (7.2, N, 11, 2, 0, 0),
    "TAJ": (10.6, N, 9, 2, 0, 0),
    # Middle East
    "TUR": (87.0, N, 355, 70, 28, 12),
    "PER": (91.5, N, 610, 38, 22, 4),
    "IRQ": (46.5, D, 193, 14, 3, 0),
    "SYR": (25.0, N, 60, 3, 1, 0),
    "LEB": (5.8, D, 60, 3, 0, 0),
    "JOR": (11.5, N, 100, 4, 1, 0),
    "ISR": (15.5, D, 170, 24, 14, 2),
    "SAU": (34.0, N, 257, 40, 10, 2),
    "YEM": (40.0, N, 40, 2, 0, 0),
    "OMA": (5.3, N, 43, 4, 1, 0),
    "UAE": (11.0, N, 65, 18, 4, 2),
    "QAT": (3.1, N, 17, 6, 1, 0),
    "BHR": (1.6, N, 18, 2, 0, 0),
    "KUW": (5.0, N, 18, 5, 0, 0),
    "EGY": (117.0, N, 440, 30, 12, 4),
    "CYP": (1.4, D, 12, 2, 0, 0),
    # Europe
    "ENG": (69.5, D, 141, 85, 26, 14),
    "FRA": (66.6, D, 200, 85, 30, 14),
    "GER": (84.0, D, 181, 125, 30, 12),
    "ITA": (59.0, D, 165, 70, 18, 10),
    "SPR": (48.5, D, 120, 50, 9, 6),
    "POR": (10.4, D, 25, 8, 1, 1),
    "HOL": (18.0, D, 33, 26, 3, 4),
    "BEL": (11.8, D, 24, 15, 2, 1),
    "LUX": (0.68, D, 1, 2, 0, 0),
    "SWI": (8.9, D, 20, 18, 3, 0),
    "AUS": (9.1, D, 16, 13, 2, 0),
    "IRE": (5.3, D, 8, 9, 0, 0),
    "DEN": (6.0, D, 15, 8, 1, 2),
    "NOR": (5.6, D, 25, 8, 2, 2),
    "SWE": (10.6, D, 24, 15, 5, 2),
    "FIN": (5.6, D, 24, 7, 3, 1),
    "ICE": (0.39, D, 0, 1, 0, 0),
    "EST": (1.3, D, 7, 2, 0, 0),
    "LAT": (1.8, D, 7, 2, 0, 0),
    "LIT": (2.8, D, 23, 3, 1, 0),
    "POL": (38.0, D, 216, 40, 18, 3),
    "CZE": (10.9, D, 27, 14, 4, 0),
    "SLO": (5.4, D, 18, 7, 1, 0),
    "HUN": (9.6, D, 35, 10, 2, 0),
    "ROM": (19.0, D, 70, 16, 4, 1),
    "BUL": (6.4, D, 37, 6, 1, 1),
    "GRE": (10.3, D, 142, 10, 3, 2),
    "ALB": (2.7, D, 7, 2, 0, 0),
    "MAC": (1.8, D, 8, 2, 0, 0),
    "SER": (6.6, D, 28, 5, 2, 0),
    "KOS": (1.6, D, 3, 1, 0, 0),
    "MNT": (0.62, D, 2, 1, 0, 0),
    "BOS": (3.1, D, 10, 2, 0, 0),
    "CRO": (3.9, D, 15, 4, 1, 1),
    "SLV": (2.1, D, 7, 3, 0, 0),
    "MOL": (2.4, D, 6, 1, 0, 0),
    "UKR": (33.0, D, 900, 22, 26, 2),
    "BLR": (9.1, N, 48, 7, 3, 0),
    "SOV": (144.0, N, 1320, 90, 90, 16),
    "GEO": (3.7, N, 21, 2, 0, 0),
    "ARM": (3.0, D, 42, 2, 1, 0),
    "AZR": (10.4, N, 66, 6, 2, 0),
    "MLT": (0.54, D, 2, 1, 0, 0),
    # Americas
    "USA": (342.0, D, 1330, 270, 145, 60),
    "CAN": (40.1, D, 68, 42, 6, 4),
    "MEX": (132.0, D, 236, 50, 5, 2),
    "GUA": (18.7, D, 18, 3, 0, 0),
    "HON": (11.0, D, 15, 2, 0, 0),
    "ELS": (6.4, N, 25, 2, 0, 0),
    "NIC": (7.1, N, 12, 1, 0, 0),
    "COS": (5.2, D, 0, 2, 0, 0),
    "PAN": (4.5, D, 0, 3, 0, 0),
    "CUB": (10.9, C, 50, 2, 1, 0),
    "HAI": (11.9, N, 1, 1, 0, 0),
    "DOM": (11.4, D, 56, 5, 0, 0),
    "JAM": (2.8, D, 6, 1, 0, 0),
    "TRI": (1.5, D, 4, 2, 0, 0),
    "BAH": (0.41, D, 1, 1, 0, 0),
    "BLZ": (0.42, D, 1, 1, 0, 0),
    "BAS": (0.6, D, 1, 1, 0, 0),
    "COL": (53.0, D, 293, 18, 4, 1),
    "VEN": (28.5, N, 123, 6, 2, 1),
    "ECU": (18.3, D, 40, 5, 0, 0),
    "PRU": (34.6, D, 81, 8, 1, 1),
    "BOL": (12.6, D, 34, 3, 0, 0),
    "CHL": (19.8, D, 77, 10, 2, 1),
    "ARG": (45.9, D, 72, 25, 3, 2),
    "URG": (3.4, D, 21, 3, 0, 0),
    "PAR": (7.0, D, 14, 2, 0, 0),
    "BRA": (212.0, D, 375, 75, 12, 5),
    "GYA": (0.83, D, 3, 1, 0, 0),
    "SUR": (0.64, D, 2, 1, 0, 0),
    # Africa
    "NGA": (232.0, D, 143, 22, 3, 1),
    "ETH": (132.0, N, 162, 8, 2, 0),
    "COG": (112.0, N, 134, 5, 1, 0),
    "TZN": (70.0, N, 27, 5, 0, 0),
    "SAF": (67.0, D, 74, 30, 5, 2),
    "KEN": (57.0, D, 24, 7, 1, 0),
    "UGA": (51.0, N, 45, 4, 0, 0),
    "SUD": (63.0, N, 120, 4, 1, 0),
    "ALG": (47.0, N, 139, 14, 5, 1),
    "MOR": (39.0, N, 196, 12, 3, 1),
    "ANG": (39.0, N, 107, 6, 1, 0),
    "MZB": (35.6, N, 11, 3, 0, 0),
    "GHA": (35.0, D, 15, 5, 0, 0),
    "MAD": (32.0, D, 13, 2, 0, 0),
    "CMR": (29.9, N, 25, 3, 0, 0),
    "IVO": (32.7, D, 27, 4, 0, 0),
    "NGR": (27.9, N, 33, 2, 0, 0),
    "VOL": (24.0, N, 11, 2, 0, 0),
    "MLI": (25.0, N, 41, 2, 0, 0),
    "MLW": (22.0, D, 11, 1, 0, 0),
    "ZAM": (21.9, D, 15, 2, 0, 0),
    "CHA": (21.0, N, 33, 1, 0, 0),
    "SOM": (19.6, N, 20, 1, 0, 0),
    "SEN": (18.9, D, 14, 3, 0, 0),
    "ZIM": (16.9, N, 30, 3, 0, 0),
    "GNA": (15.0, N, 10, 1, 0, 0),
    "RWA": (14.6, N, 33, 2, 0, 0),
    "DAH": (14.8, D, 12, 2, 0, 0),
    "BRD": (14.4, N, 30, 1, 0, 0),
    "TUN": (12.4, N, 36, 4, 0, 0),
    "TOG": (9.7, N, 9, 1, 0, 0),
    "SIE": (8.8, D, 9, 1, 0, 0),
    "LBA": (7.5, N, 30, 3, 0, 0),
    "RCG": (6.4, N, 12, 2, 0, 0),
    "LIB": (5.6, D, 2, 1, 0, 0),
    "CAR": (5.5, N, 8, 1, 0, 0),
    "MRT": (5.3, N, 16, 1, 0, 0),
    "ERI": (3.6, N, 200, 1, 0, 0),
    "NMB": (3.1, D, 10, 2, 0, 0),
    "GAM": (2.8, D, 1, 1, 0, 0),
    "BOT": (2.5, D, 9, 2, 0, 0),
    "GAB": (2.5, N, 5, 2, 0, 0),
    "GNB": (2.2, N, 4, 1, 0, 0),
    "EQG": (2.0, N, 1, 1, 0, 0),
    "STP": (0.23, D, 0.3, 1, 0, 0),
    "DJI": (1.2, N, 10, 1, 0, 0),
    "CBV": (0.53, D, 1, 1, 0, 0),
}

# Leftover owners from 1939 that must not exist in 2026 (their states are reassigned above).
DEAD_TAGS = {"CHI", "MAN", "MEN", "SIK", "TIB", "XSM", "YUN", "GXC", "SHX", "TAN"}  # PAL revived (West Bank, map_modern_fixes.yaml)

CAPITALS = {"INS": 1058, "PRC": 608, "KOR": 525, "NKO": 527, "FOR": 524, "TML": 721, "SNG": 1021,
            "BRN": 1023, "VIN": 671, "CAM": 741, "LAO": 670, "UKR": 202, "BLR": 206, "KAZ": 590,
            "UZB": 405, "TMS": 584, "KYR": 732, "TAJ": 742, "GEO": 231, "ARM": 230, "AZR": 229,
            "MOL": 78, "LIT": 11, "PNG": 523, "SOL": 634, "VAN": 1071, "FIJ": 636, "SAM": 726,
            "FSM": 684, "PLU": 647, "MAL": 336, "PAK": 440, "BAN": 430, "SRL": 422, "MLD": 281,
            "SOV": 219, "GER": 64, "AUS": 4, "CZE": 9, "SLO": 70, "SER": 107, "KOS": 802, "MNT": 105,
            "MAC": 106, "BOS": 104, "CRO": 109, "SLV": 853, "ALB": 44, "POL": 10, "COG": 295,
            "ETH": 271, "LBA": 448, "EGY": 907, "SUD": 551, "ISR": 454, "CYP": 183, "MLT": 116,
            "RWA": 768, "BRD": 769, "SOM": 559, "DJI": 268, "ERI": 550, "KEN": 547, "UGA": 548,
            "TZN": 546, "ZIM": 545, "BOT": 542, "ZAM": 771, "MLW": 770, "NMB": 541, "NGA": 558,
            "GHA": 274, "SIE": 700, "GAM": 701, "SEN": 272, "MLI": 556, "MRT": 557, "GAB": 539,
            "CAR": 660, "RCG": 772, "CMR": 773, "CHA": 774, "DAH": 776, "TOG": 777, "VOL": 778,
            "IVO": 779, "GNA": 780, "NGR": 781, "MAD": 543, "ALG": 459, "TUN": 458, "MOR": 461,
            "EQG": 297, "GNB": 296, "CBV": 702, "ANG": 540, "MZB": 544, "YEM": 293, "UAE": 658,
            "QAT": 765, "BHR": 1014, "OMA": 294, "JAM": 689, "BAH": 690, "TRI": 691, "GYA": 687,
            "BLZ": 311, "BAS": 692, "RAJ": 439, "JAP": 282, "USA": 361, "CAN": 276, "ENG": 126,
            "FRA": 16, "ITA": 2, "SPR": 41, "TUR": 49, "PHI": 327, "SIA": 1076, "BRM": 995,
            "AST": 285, "NZL": 284}

# Majors that get full modern navy/air OOBs.  (carriers, helo_carriers, destroyers(=cruiser hull DDG),
# frigates, corvettes, subs, fighters, multirole/attack, bombers, awacs/patrol, transports)
NAVY_AIR = {
    "USA": dict(cv=11, lha=9, ddg=83, ff=0, fs=25, ss=71, fighter=1800, cas=700, tac=400, strat=140, patrol=120, transport=600),
    "PRC": dict(cv=3, lha=4, ddg=50, ff=50, fs=50, ss=60, fighter=1250, cas=350, tac=300, strat=200, patrol=60, transport=280),
    "SOV": dict(cv=1, lha=0, ddg=14, ff=12, fs=80, ss=60, fighter=800, cas=600, tac=200, strat=120, patrol=40, transport=400),
    "RAJ": dict(cv=2, lha=0, ddg=13, ff=14, fs=18, ss=18, fighter=600, cas=130, tac=80, strat=0, patrol=30, transport=250),
    "JAP": dict(cv=2, lha=2, ddg=42, ff=12, fs=6, ss=24, fighter=330, cas=0, tac=30, strat=0, patrol=80, transport=60),
    "KOR": dict(cv=0, lha=2, ddg=12, ff=15, fs=10, ss=22, fighter=410, cas=70, tac=40, strat=0, patrol=16, transport=40),
    "ENG": dict(cv=2, lha=0, ddg=6, ff=9, fs=0, ss=10, fighter=180, cas=0, tac=40, strat=0, patrol=9, transport=60),
    "FRA": dict(cv=1, lha=3, ddg=11, ff=11, fs=6, ss=9, fighter=220, cas=0, tac=40, strat=0, patrol=20, transport=90),
    "ITA": dict(cv=2, lha=0, ddg=4, ff=12, fs=6, ss=8, fighter=150, cas=50, tac=30, strat=0, patrol=10, transport=40),
    "GER": dict(cv=0, lha=0, ddg=3, ff=8, fs=5, ss=6, fighter=200, cas=0, tac=40, strat=0, patrol=8, transport=50),
    "TUR": dict(cv=0, lha=1, ddg=0, ff=16, fs=10, ss=12, fighter=200, cas=80, tac=30, strat=0, patrol=10, transport=80),
    "AST": dict(cv=0, lha=2, ddg=3, ff=8, fs=0, ss=6, fighter=100, cas=0, tac=20, strat=0, patrol=14, transport=40),
    "FOR": dict(cv=0, lha=0, ddg=4, ff=22, fs=10, ss=4, fighter=290, cas=0, tac=20, strat=0, patrol=12, transport=30),
    "PAK": dict(cv=0, lha=0, ddg=0, ff=10, fs=8, ss=8, fighter=330, cas=90, tac=20, strat=0, patrol=10, transport=60),
    "SAU": dict(cv=0, lha=0, ddg=0, ff=7, fs=4, ss=0, fighter=280, cas=80, tac=30, strat=0, patrol=6, transport=50),
    "ISR": dict(cv=0, lha=0, ddg=0, ff=0, fs=7, ss=5, fighter=240, cas=40, tac=20, strat=0, patrol=6, transport=20),
    "EGY": dict(cv=0, lha=2, ddg=0, ff=13, fs=7, ss=8, fighter=240, cas=90, tac=20, strat=0, patrol=6, transport=60),
    "PER": dict(cv=0, lha=0, ddg=0, ff=7, fs=10, ss=19, fighter=190, cas=30, tac=20, strat=0, patrol=4, transport=60),
    "NKO": dict(cv=0, lha=0, ddg=1, ff=2, fs=20, ss=70, fighter=440, cas=80, tac=80, strat=0, patrol=0, transport=60),
    "BRA": dict(cv=0, lha=1, ddg=0, ff=7, fs=4, ss=7, fighter=60, cas=60, tac=10, strat=0, patrol=10, transport=80),
    "SPR": dict(cv=0, lha=1, ddg=0, ff=11, fs=0, ss=2, fighter=140, cas=0, tac=10, strat=0, patrol=6, transport=40),
    "CAN": dict(cv=0, lha=0, ddg=0, ff=12, fs=0, ss=4, fighter=88, cas=0, tac=0, strat=0, patrol=14, transport=40),
    "VIN": dict(cv=0, lha=0, ddg=0, ff=9, fs=14, ss=6, fighter=75, cas=30, tac=0, strat=0, patrol=0, transport=30),
    "SNG": dict(cv=0, lha=0, ddg=0, ff=6, fs=8, ss=4, fighter=100, cas=0, tac=0, strat=0, patrol=5, transport=10),
    "MAL": dict(cv=0, lha=0, ddg=0, ff=4, fs=6, ss=2, fighter=40, cas=10, tac=0, strat=0, patrol=4, transport=20),
    "PHI": dict(cv=0, lha=0, ddg=0, ff=4, fs=4, ss=0, fighter=12, cas=30, tac=0, strat=0, patrol=0, transport=20),
    "SIA": dict(cv=0, lha=1, ddg=0, ff=8, fs=7, ss=0, fighter=110, cas=30, tac=0, strat=0, patrol=3, transport=30),
    "GRE": dict(cv=0, lha=0, ddg=0, ff=13, fs=0, ss=11, fighter=200, cas=0, tac=0, strat=0, patrol=0, transport=20),
    "POL": dict(cv=0, lha=0, ddg=0, ff=2, fs=2, ss=1, fighter=90, cas=30, tac=0, strat=0, patrol=0, transport=30),
    "NOR": dict(cv=0, lha=0, ddg=0, ff=4, fs=6, ss=6, fighter=52, cas=0, tac=0, strat=0, patrol=5, transport=10),
    "HOL": dict(cv=0, lha=0, ddg=0, ff=6, fs=4, ss=4, fighter=52, cas=0, tac=0, strat=0, patrol=0, transport=10),
    "UKR": dict(cv=0, lha=0, ddg=0, ff=1, fs=2, ss=0, fighter=60, cas=20, tac=10, strat=0, patrol=0, transport=20),
    "UAE": dict(cv=0, lha=0, ddg=0, ff=2, fs=8, ss=0, fighter=140, cas=20, tac=0, strat=0, patrol=4, transport=20),
}
