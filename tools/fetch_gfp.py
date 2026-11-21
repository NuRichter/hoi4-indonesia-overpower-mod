"""Download & parse Global Firepower 2026 country pages (145 negara) -> reference/real_world/gfp_2026_full.csv
Raw HTML di-cache di downloads/gfp_2026/<id>.html (dibaca sebagai data saja).
Usage: python fetch_gfp.py [--offline]"""
import csv, html, json, os, re, sys, time, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CACHE = os.path.join(ROOT, "downloads", "gfp_2026")
OUT = os.path.join(ROOT, "reference", "real_world")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) HOI4-fan-mod-research"
BASE = "https://www.globalfirepower.com/country-military-strength-detail.php?country_id="

# GFP id -> HOI4 tag (tag dipakai mod ini)
GFP_TAG = {
    "afghanistan": "AFG", "albania": "ALB", "algeria": "ALG", "angola": "ANG", "argentina": "ARG",
    "armenia": "ARM", "australia": "AST", "austria": "AUS", "azerbaijan": "AZR", "bahrain": "BHR",
    "bangladesh": "BAN", "belarus": "BLR", "belgium": "BEL", "beliz": "BLZ", "benin": "DAH",
    "bhutan": "BHU", "bolivia": "BOL", "bosnia-and-herzegovina": "BOS", "botswana": "BOT",
    "brazil": "BRA", "bulgaria": "BUL", "burkina-faso": "VOL", "cambodia": "CAM", "cameroon": "CMR",
    "canada": "CAN", "central-african-republic": "CAR", "chad": "CHA", "chile": "CHL", "china": "PRC",
    "colombia": "COL", "croatia": "CRO", "cuba": "CUB", "czech-republic": "CZE",
    "democratic-republic-of-the-congo": "COG", "denmark": "DEN", "dominican-republic": "DOM",
    "ecuador": "ECU", "egypt": "EGY", "el-salvador": "ELS", "eritrea": "ERI", "estonia": "EST",
    "ethiopia": "ETH", "finland": "FIN", "france": "FRA", "gabon": "GAB", "georgia": "GEO",
    "germany": "GER", "ghana": "GHA", "greece": "GRE", "guatemala": "GUA", "honduras": "HON",
    "hungary": "HUN", "iceland": "ICE", "india": "RAJ", "indonesia": "INS", "iran": "PER",
    "iraq": "IRQ", "ireland": "IRE", "israel": "ISR", "italy": "ITA", "ivory-coast": "IVO",
    "japan": "JAP", "jordan": "JOR", "kazakhstan": "KAZ", "kenya": "KEN", "kosovo": "KOS",
    "kuwait": "KUW", "kyrgyzstan": "KYR", "laos": "LAO", "latvia": "LAT", "lebanon": "LEB",
    "liberia": "LIB", "libya": "LBA", "lithuania": "LIT", "luxembourg": "LUX", "madagascar": "MAD",
    "malaysia": "MAL", "mali": "MLI", "mauritania": "MRT", "mexico": "MEX", "moldova": "MOL",
    "mongolia": "MON", "montenegro": "MNT", "morocco": "MOR", "mozambique": "MZB", "myanmar": "BRM",
    "namibia": "NMB", "nepal": "NEP", "netherlands": "HOL", "new-zealand": "NZL", "nicaragua": "NIC",
    "niger": "NGR", "nigeria": "NGA", "north-korea": "NKO", "north-macedonia": "MAC", "norway": "NOR",
    "oman": "OMA", "pakistan": "PAK", "panama": "PAN", "paraguay": "PAR", "peru": "PRU",
    "philippines": "PHI", "poland": "POL", "portugal": "POR", "qatar": "QAT",
    "republic-of-the-congo": "RCG", "romania": "ROM", "russia": "SOV", "saudi-arabia": "SAU",
    "senegal": "SEN", "serbia": "SER", "sierra-leone": "SIE", "singapore": "SNG", "slovakia": "SLO",
    "slovenia": "SLV", "somalia": "SOM", "south-africa": "SAF", "south-korea": "KOR",
    "south-sudan": "SSU", "spain": "SPR", "sri-lanka": "SRL", "sudan": "SUD", "suriname": "SUR",
    "sweden": "SWE", "switzerland": "SWI", "syria": "SYR", "taiwan": "FOR", "tajikistan": "TAJ",
    "tanzania": "TZN", "thailand": "SIA", "tunisia": "TUN", "turkey": "TUR", "turkmenistan": "TMS",
    "uganda": "UGA", "ukraine": "UKR", "united-arab-emirates": "UAE", "united-kingdom": "ENG",
    "united-states-of-america": "USA", "uruguay": "URG", "uzbekistan": "UZB", "venezuela": "VEN",
    "vietnam": "VIN", "yemen": "YEM", "zambia": "ZAM", "zimbabwe": "ZIM",
}

# (kolom, label di halaman, mode) ; mode: num = angka pertama setelah label, stock = "Stock: N"
FIELDS = [
    ("ppp_usd", "Purchasing Power Parity:", "num"), ("fx_gold_usd", "Foreign Exchange/Gold:", "num"),
    ("defense_budget_usd", "Defense Budget:", "num"), ("external_debt_usd", "External Debt:", "num"),
    ("land_area_km2", "Square Land Area:", "num"), ("coastline_km", "Coastline Coverage:", "num"),
    ("borders_km", "Shared Borders:", "num"),
    ("population", "Total Population:", "num"), ("available_manpower", "Available Manpower", "num"),
    ("fit_for_service", "Fit-for-Service", "num"), ("reaching_mil_age", "Reaching Mil Age Annually", "num"),
    ("total_personnel", "Tot Mil. Personnel (est.)", "num"), ("active_personnel", "Active Personnel", "num"),
    ("reserve_personnel", "Reserve Personnel", "num"), ("paramilitary", "Paramilitary", "num"),
    ("airforce_personnel", "Air Force Personnel*", "num"), ("army_personnel", "Army Personnel*", "num"),
    ("navy_personnel", "Navy Personnel*", "num"), ("yearly_mobilization", "Yearly Mobilization Potential", "num"),
    ("aircraft_total", "Aircraft Total:", "stock"), ("fighters", "Fighters:", "stock"),
    ("attack_aircraft", "Attack Types:", "stock"), ("transports", "Transports (Fixed-Wing):", "stock"),
    ("trainers", "Trainers:", "stock"), ("special_mission", "Special-Mission:", "stock"),
    ("tankers", "Tanker Fleet:", "stock"), ("helicopters", "Helicopters:", "stock"),
    ("attack_helicopters", "Attack Helicopters:", "stock"),
    ("tanks", "Tanks:", "stock"), ("armored_vehicles", "Vehicles:", "stock"),
    ("sp_artillery", "Self-Propelled Artillery:", "stock"), ("towed_artillery", "Towed Artillery:", "stock"),
    ("mlrs", "MLRS (Rocket Artillery):", "stock"),
    ("naval_total", "Total Assets:", "num"), ("naval_tonnage", "Total Tonnage:", "num"),
    ("aircraft_carriers", "Aircraft Carriers:", "num"), ("helicopter_carriers", "Helicopter Carriers:", "num"),
    ("destroyers", "Destroyers:", "num"), ("frigates", "Frigates:", "num"), ("corvettes", "Corvettes:", "num"),
    ("submarines", "Submarines:", "num"), ("patrol_vessels", "Patrol Vessels:", "num"),
    ("mine_warfare", "Mine Warfare:", "num"),
    ("oil_production_bbl_day", "Oil Production:", "num"), ("oil_consumption_bbl_day", "Oil Consumption:", "num"),
    ("oil_reserves_bbl", "Oil Proven Reserves:", "num"), ("gas_production_m3", "Natural Gas Production:", "num"),
    ("gas_consumption_m3", "Natural Gas Consumption:", "num"), ("gas_reserves_m3", "Nat.Gas Proven Rez:", "num"),
    ("coal_production_t", "Coal Production:", "num"), ("coal_consumption_t", "Coal Consumption:", "num"),
    ("coal_reserves_t", "Coal Proven Reserves:", "num"),
    ("internet_pct", "Internet Coverage:", "num"), ("labor_force", "Labor Force:", "num"),
    ("merchant_marine", "Merchant Marine Fleet:", "num"), ("ports", "Ports / Trade Terminals:", "num"),
    ("airports", "Airports:", "num"), ("roadways_km", "Roadway Coverage:", "num"),
    ("railways_km", "Railway Coverage:", "num"), ("waterways_km", "Waterways (usable):", "num"),
]
NUM = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")


def flat(raw):
    t = re.sub(r"<script.*?</script>", "", raw, flags=re.S)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
    s = html.unescape(re.sub(r"<[^>]+>", "|", t))
    return re.sub(r"\s*\|[\s|]*", "|", s)


def parse(s):
    row = {}
    m = re.search(r"is ranked\|(\d+)\|of 145", s)
    row["gfp_rank"] = int(m.group(1)) if m else ""
    m = re.search(r"PwrIndx\* score of\|([\d.]+)", s)
    row["pwrindx"] = float(m.group(1)) if m else ""
    for col, label, mode in FIELDS:
        i = s.find("|" + label + "|")
        if i < 0:
            row[col] = ""
            continue
        seg = s[i + len(label) + 2: i + len(label) + 80]
        if mode == "stock":
            m = re.search(r"Stock:\s*([\d,]+)", seg)
        else:
            m = NUM.search(seg)
        row[col] = float(m.group(1 if mode == "stock" else 0).replace(",", "")) if m else ""
        if row[col] != "" and float(row[col]).is_integer():
            row[col] = int(row[col])
    return row


def main():
    offline = "--offline" in sys.argv
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for gid, tag in sorted(GFP_TAG.items()):
        path = os.path.join(CACHE, gid + ".html")
        if not os.path.exists(path):
            if offline:
                continue
            for attempt in range(3):
                try:
                    req = urllib.request.Request(BASE + gid, headers={"User-Agent": UA})
                    data = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
                    open(path, "w", encoding="utf-8").write(data)
                    break
                except Exception as e:
                    print("retry", gid, e)
                    time.sleep(5)
            time.sleep(1.2)
        if not os.path.exists(path):
            print("MISSING", gid)
            continue
        r = parse(flat(open(path, encoding="utf-8").read()))
        r = {"gfp_id": gid, "tag": tag, **r}
        rows.append(r)
        print(tag, r.get("gfp_rank"), r.get("population"), r.get("active_personnel"), r.get("tanks"))
    cols = ["gfp_id", "tag", "gfp_rank", "pwrindx"] + [c for c, _, _ in FIELDS]
    with open(os.path.join(OUT, "gfp_2026_full.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["gfp_rank"] or 999)):
            w.writerow(r)
    print("rows", len(rows))


if __name__ == "__main__":
    main()
