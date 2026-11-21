"""Download raw external datasets into data/raw/<source>/ and register provenance.

Every download is recorded in data/provenance/source_register.json with URL, retrieval time (UTC),
SHA-256, licence and publisher. Raw files are treated as untrusted data (parsed only, never executed).

Usage: tools/.venv/Scripts/python.exe tools/p29/fetch_sources.py [source ...]
"""
import datetime
import hashlib
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import DATA, RAW  # noqa: E402

UA = "Perang2029-private-HOI4-mod-data-builder/1.0"
REGISTER = os.path.join(DATA, "provenance", "source_register.json")

SOURCES = {
    "naturalearth_admin0": dict(
        url="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
        file="naturalearth/ne_50m_admin_0_countries.geojson", publisher="Natural Earth",
        licence="Public domain (Natural Earth terms of use)", note="Admin-0 country polygons 1:50m, de-facto borders"),
    "naturalearth_admin1": dict(
        url="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson",
        file="naturalearth/ne_10m_admin_1_states_provinces.geojson", publisher="Natural Earth",
        licence="Public domain (Natural Earth terms of use)", note="Admin-1 provinces 1:10m (modern state names)"),
    "geonames_cities15000": dict(
        url="https://download.geonames.org/export/dump/cities15000.zip",
        file="geonames/cities15000.zip", publisher="GeoNames", licence="CC BY 4.0",
        note="Cities with population > 15,000 incl. alternate (historic) names"),
    "owid_energy": dict(
        url="https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv",
        file="owid/owid-energy-data.csv", publisher="Our World in Data (Ember, Energy Institute)",
        licence="CC BY 4.0", note="Electricity generation by source per country-year"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def register(key, meta, path):
    reg = json.load(open(REGISTER, encoding="utf-8")) if os.path.exists(REGISTER) else {}
    reg[key] = dict(meta, local=os.path.relpath(path, DATA).replace("\\", "/"), sha256=sha256(path),
                    bytes=os.path.getsize(path),
                    retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    os.makedirs(os.path.dirname(REGISTER), exist_ok=True)
    json.dump(reg, open(REGISTER, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)


def download(url, path, tries=3):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as f:
                while True:
                    ch = r.read(1 << 20)
                    if not ch:
                        break
                    f.write(ch)
            os.replace(path + ".part", path)
            return True
        except Exception as e:  # network errors are reported, not hidden
            print("retry", url, e)
            time.sleep(5 * (i + 1))
    return False


def fetch_factbook():
    """CIA World Factbook JSON mirror (public domain US-government work)."""
    idx_url = "https://api.github.com/repos/factbook/factbook.json/git/trees/master?recursive=1"
    req = urllib.request.Request(idx_url, headers={"User-Agent": UA})
    tree = json.loads(urllib.request.urlopen(req, timeout=60).read())
    files = [x["path"] for x in tree["tree"] if x["path"].endswith(".json") and "/" in x["path"]]
    base = os.path.join(RAW, "factbook")
    n = 0
    for f in files:
        dst = os.path.join(base, f)
        if not os.path.exists(dst):
            ok = download("https://raw.githubusercontent.com/factbook/factbook.json/master/" + f, dst)
            n += ok
            time.sleep(0.15)
    meta = dict(url="https://github.com/factbook/factbook.json", publisher="CIA World Factbook (mirror by factbook.json project)",
                licence="Public domain (US Government work)", note=f"{len(files)} country JSON files")
    json.dump(files, open(os.path.join(base, "_index.json"), "w"))
    register("cia_factbook", meta, os.path.join(base, "_index.json"))
    print("factbook files", len(files), "new", n)


def main():
    want = sys.argv[1:] or list(SOURCES) + ["factbook"]
    for key in want:
        if key == "factbook":
            fetch_factbook()
            continue
        meta = SOURCES[key]
        path = os.path.join(RAW, meta["file"])
        if not os.path.exists(path):
            if not download(meta["url"], path):
                print("FAILED", key)
                continue
        register(key, {k: v for k, v in meta.items() if k != "file"}, path)
        print("ok", key, os.path.getsize(path))


if __name__ == "__main__":
    main()
