"""Country-name -> ISO3 resolver built from Natural Earth names plus explicit aliases.
Unresolved names are reported by the extractors (never silently dropped)."""
import json
import os
import re
import unicodedata

from p29.paths import RAW
from p29 import registry

ALIASES = {
    "united states": "USA", "united states of america": "USA", "us": "USA", "usa": "USA",
    "russia": "RUS", "russian federation": "RUS", "south korea": "KOR", "korea south": "KOR", "korea republic of": "KOR",
    "republic of korea": "KOR", "north korea": "PRK", "korea north": "PRK", "dprk": "PRK",
    "iran": "IRN", "iran islamic republic of": "IRN", "cote d ivoire": "CIV", "ivory coast": "CIV",
    "dr congo": "COD", "democratic republic of the congo": "COD", "congo democratic republic of the": "COD",
    "congo kinshasa": "COD", "congo dem rep": "COD", "republic of the congo": "COG", "congo republic of the": "COG",
    "congo brazzaville": "COG", "congo": "COG", "congo rep": "COG", "czech republic": "CZE", "czechia": "CZE",
    "burma": "MMR", "myanmar": "MMR", "turkey": "TUR", "turkiye": "TUR", "viet nam": "VNM", "vietnam": "VNM",
    "laos": "LAO", "lao pdr": "LAO", "syria": "SYR", "taiwan": "TWN", "republic of china": "TWN", "palestine": "PSX",
    "state of palestine": "PSX", "west bank": "PSX", "gaza strip": "PSX", "eswatini": "SWZ", "swaziland": "SWZ",
    "cabo verde": "CPV", "cape verde": "CPV", "timor leste": "TLS", "east timor": "TLS", "bosnia and herzegovina": "BIH",
    "north macedonia": "MKD", "macedonia": "MKD", "gambia the": "GMB", "the gambia": "GMB", "gambia": "GMB",
    "bahamas the": "BHS", "the bahamas": "BHS", "bahamas": "BHS", "micronesia federated states of": "FSM",
    "micronesia": "FSM", "brunei": "BRN", "united arab emirates": "ARE", "uae": "ARE", "united kingdom": "GBR",
    "uk": "GBR", "great britain": "GBR", "kyrgyz republic": "KGZ", "kyrgyzstan": "KGZ", "slovak republic": "SVK",
    "slovakia": "SVK", "bangaladesh": "BGD", "beliz": "BLZ", "china": "CHN", "people s republic of china": "CHN",
    "mainland china": "CHN", "hong kong": "HKG", "macau": "MAC", "macao": "MAC", "kosovo": "KOS",
    "south sudan": "SDS", "sudan": "SDN", "somaliland": "SOL_SOMALILAND", "northern cyprus": "CYN",
    "western sahara": "SAH", "vatican city": "VAT", "holy see": "VAT", "sao tome and principe": "STP",
    "saint kitts and nevis": "KNA", "saint lucia": "LCA", "saint vincent and the grenadines": "VCT",
    "antigua and barbuda": "ATG", "trinidad and tobago": "TTO", "papua new guinea": "PNG", "solomon islands": "SLB",
    "marshall islands": "MHL", "netherlands": "NLD", "the netherlands": "NLD", "egypt": "EGY", "yemen": "YEM",
    "venezuela": "VEN", "bolivia": "BOL", "tanzania": "TZA", "moldova": "MDA", "european union": None, "world": None,
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\[[^\]]*\]", "", s)          # wiki footnotes
    s = re.sub(r"\(.*?\)", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    return s


_INDEX = None


def _index():
    global _INDEX
    if _INDEX is None:
        gj = json.load(open(os.path.join(RAW, "naturalearth", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
        idx = {}
        for f in gj["features"]:
            p = f["properties"]
            iso = p["ADM0_A3"]
            if iso == "SOL":
                iso = "SOL_SOMALILAND"
            for k in ("NAME", "NAME_LONG", "ADMIN", "FORMAL_EN", "NAME_ALT", "NAME_SORT", "BRK_NAME", "GEOUNIT", "NAME_CIAWF"):
                v = p.get(k)
                if v:
                    idx.setdefault(norm(v), iso)
        for k, v in ALIASES.items():
            idx[norm(k)] = v
        _INDEX = idx
    return _INDEX


def iso3(name):
    n = norm(name)
    if not n:
        return None
    idx = _index()
    if n in idx:
        return idx[n]
    n2 = re.sub(r"^the ", "", n)
    return idx.get(n2)


def iso_of_tag(tag):
    for iso, t in registry.ISO_TAG.items():
        if t == tag and registry.CLASS.get(iso) != "aggregate":
            return iso
    return None
