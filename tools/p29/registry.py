"""Canonical country registry seed: ISO 3166-1 alpha-3 <-> HOI4 tag mapping and classification.

This table is maintained by hand (it is a modelling decision, not external data).
classification values:
  sovereign_un         UN member state
  sovereign_observer   UN observer / widely but not universally recognised (Palestine)
  partially_recognised de-facto state with limited recognition (Taiwan, Kosovo, Somaliland, N. Cyprus)
  dependency           territory of a sovereign (mapped onto its sovereign's tag)
  aggregate            several micro-states merged into one HOI4 tag because the map has one province
  disputed_area        area without agreed sovereignty (Western Sahara, Siachen, Antarctica)
"""

# ISO3 -> (tag or None, classification). Tag None = not representable on the vanilla province map
# (or deliberately merged into its sovereign, see SOVEREIGN_OF).
ISO_TAG = {
    "AFG": "AFG", "ALB": "ALB", "DZA": "ALG", "AGO": "ANG", "ARG": "ARG", "ARM": "ARM", "AUS": "AST", "AUT": "AUS",
    "AZE": "AZR", "BHS": "BAH", "BGD": "BAN", "BEL": "BEL", "BHR": "BHR", "BTN": "BHU", "BLR": "BLR", "BLZ": "BLZ",
    "BOL": "BOL", "BIH": "BOS", "BWA": "BOT", "BRA": "BRA", "BDI": "BRD", "MMR": "BRM", "BRN": "BRN", "BGR": "BUL",
    "KHM": "CAM", "CAN": "CAN", "CAF": "CAR", "CPV": "CBV", "TCD": "CHA", "CHL": "CHL", "CMR": "CMR", "COD": "COG",
    "COL": "COL", "CRI": "COS", "HRV": "CRO", "CUB": "CUB", "CYP": "CYP", "CZE": "CZE", "BEN": "DAH", "DNK": "DEN",
    "DJI": "DJI", "DOM": "DOM", "ECU": "ECU", "EGY": "EGY", "SLV": "ELS", "GBR": "ENG", "GNQ": "EQG", "ERI": "ERI",
    "EST": "EST", "ETH": "ETH", "FJI": "FIJ", "FIN": "FIN", "TWN": "FOR", "FRA": "FRA", "FSM": "FSM", "GAB": "GAB",
    "GMB": "GAM", "GEO": "GEO", "DEU": "GER", "GHA": "GHA", "GIN": "GNA", "GNB": "GNB", "GRC": "GRE", "GTM": "GUA",
    "GUY": "GYA", "HTI": "HAI", "NLD": "HOL", "HND": "HON", "HUN": "HUN", "ISL": "ICE", "IDN": "INS", "IRL": "IRE",
    "IRQ": "IRQ", "ISR": "ISR", "ITA": "ITA", "CIV": "IVO", "JAM": "JAM", "JPN": "JAP", "JOR": "JOR", "KAZ": "KAZ",
    "KEN": "KEN", "KOR": "KOR", "KOS": "KOS", "KWT": "KUW", "KGZ": "KYR", "LAO": "LAO", "LVA": "LAT", "LBY": "LBA",
    "LBN": "LEB", "LBR": "LIB", "LTU": "LIT", "LUX": "LUX", "MKD": "MAC", "MDG": "MAD", "MYS": "MAL", "MEX": "MEX",
    "MDV": "MLD", "MLI": "MLI", "MLT": "MLT", "MWI": "MLW", "MNE": "MNT", "MDA": "MOL", "MNG": "MON", "MAR": "MOR",
    "MRT": "MRT", "MOZ": "MZB", "NPL": "NEP", "NGA": "NGA", "NER": "NGR", "NIC": "NIC", "PRK": "NKO", "NAM": "NMB",
    "NOR": "NOR", "NZL": "NZL", "OMN": "OMA", "PAK": "PAK", "PAN": "PAN", "PRY": "PAR", "IRN": "PER", "PHL": "PHI",
    "PLW": "PLU", "PNG": "PNG", "POL": "POL", "PRT": "POR", "CHN": "PRC", "PER": "PRU", "QAT": "QAT", "IND": "RAJ",
    "COG": "RCG", "ROU": "ROM", "RWA": "RWA", "ZAF": "SAF", "WSM": "SAM", "SAU": "SAU", "SEN": "SEN", "SRB": "SER",
    "THA": "SIA", "SLE": "SIE", "SVK": "SLO", "SVN": "SLV", "SGP": "SNG", "SLB": "SOL", "SOM": "SOM", "RUS": "SOV",
    "ESP": "SPR", "LKA": "SRL", "SDN": "SUD", "SWE": "SWE", "CHE": "SWI", "SYR": "SYR", "TJK": "TAJ", "TLS": "TML",
    "TKM": "TMS", "TGO": "TOG", "TTO": "TRI", "TUN": "TUN", "TUR": "TUR", "TZA": "TZN", "ARE": "UAE", "UGA": "UGA",
    "UKR": "UKR", "URY": "URG", "USA": "USA", "UZB": "UZB", "VUT": "VAN", "VEN": "VEN", "VNM": "VIN", "BFA": "VOL",
    "YEM": "YEM", "ZMB": "ZAM", "ZWE": "ZIM", "SUR": "SUR",
    # SSU/LES/SWZ are NEW tags created by this mod (South Sudan, Lesotho, Eswatini); others not represented
    "SDS": "SSU", "LSO": "LES", "SWZ": "SWZ", "PSX": "PAL", "SAH": "WES", "SOL_SOMALILAND": None, "CYN": None,
    "COM": None, "MUS": None, "SYC": None, "STP": "STP", "BRB": "BAS", "LCA": "BAS", "VCT": "BAS", "GRD": "BAS",
    "ATG": "BAS", "DMA": "BAS", "KNA": "BAS", "TON": None, "KIR": "KIR", "MHL": "MHL", "NRU": "NRU", "TUV": "TUV",
    "AND": None, "MCO": None, "LIE": None, "SMR": None, "VAT": None,
}

CLASS = {
    "TWN": "partially_recognised", "KOS": "partially_recognised", "CYN": "partially_recognised",
    "SOL_SOMALILAND": "partially_recognised", "PSX": "sovereign_observer", "SAH": "disputed_area",
    "KAS": "disputed_area", "ATA": "disputed_area",
    "BRB": "aggregate", "LCA": "aggregate", "VCT": "aggregate", "GRD": "aggregate", "ATG": "aggregate",
    "DMA": "aggregate", "KNA": "aggregate",
}

# Natural Earth sovereignty codes for dependencies -> sovereign ISO3
NE_SOV = {"DN1": "DNK", "FR1": "FRA", "GB1": "GBR", "US1": "USA", "NL1": "NLD", "AU1": "AUS", "FI1": "FIN",
          "NZ1": "NZL", "CH1": "CHN", "IS1": "ISR", "CU1": "CUB", "KA1": "KAZ"}


def classify(iso, ne_type=None):
    if iso in CLASS:
        return CLASS[iso]
    if ne_type in ("Dependency",):
        return "dependency"
    return "sovereign_un"
