"""Current heads of state / government of every country from Wikidata, with portrait files verified on
Wikimedia Commons (licence, author, source page). Only freely licensed files are downloaded
(public domain, CC0, CC BY, CC BY-SA). Output: assets/source/leaders/wikidata/<TAG>.jpg + manifest.json

Leader choice per country (documented rule): parliamentary systems -> head of government; presidential,
semi-presidential, one-party and monarchic-executive systems -> head of state (CIA Factbook government type).
Usage: tools/.venv/Scripts/python.exe tools/p29/fetch_leaders_wikidata.py
"""
import csv
import datetime
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import ASSETS, DATA  # noqa: E402
from p29 import registry  # noqa: E402

UA = "Perang2029-private-HOI4-mod/1.0 (offline personal mod; portrait licence verification)"
OUT = os.path.join(ASSETS, "source", "leaders", "wikidata")
OK = ("public domain", "pd", "cc0", "cc by", "cc-by")
SPARQL = """
SELECT ?iso ?countryLabel ?hos ?hosLabel ?hosImg ?hog ?hogLabel ?hogImg WHERE {
  { ?country wdt:P31 wd:Q3624078 . } UNION { VALUES ?country { wd:Q865 wd:Q1246 wd:Q219060 } }
  ?country wdt:P298 ?iso .
  OPTIONAL { ?country p:P35 ?s1 . ?s1 ps:P35 ?hos . FILTER NOT EXISTS { ?s1 pq:P582 ?e1 } OPTIONAL { ?hos wdt:P18 ?hosImg } }
  OPTIONAL { ?country p:P6 ?s2 . ?s2 ps:P6 ?hog . FILTER NOT EXISTS { ?s2 pq:P582 ?e2 } OPTIONAL { ?hog wdt:P18 ?hogImg } }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}"""


def get(url, tries=3):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90).read()
        except Exception as e:
            print("retry", url[:80], e)
            time.sleep(10 * (i + 1))
    raise RuntimeError(url)


def commons_meta(titles):
    out = {}
    for i in range(0, len(titles), 40):
        chunk = titles[i:i + 40]
        q = urllib.parse.urlencode(dict(action="query", prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=420,
                                        titles="|".join("File:" + t for t in chunk), format="json"))
        d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))
        norm = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
        for p in d["query"]["pages"].values():
            if "imageinfo" not in p:
                continue
            ii = p["imageinfo"][0]
            em = ii.get("extmetadata", {})
            title = norm.get(p["title"], p["title"]).replace("File:", "")
            out[title] = dict(thumb=ii.get("thumburl"), page=ii.get("descriptionurl"),
                              licence=re.sub("<[^>]+>", "", em.get("LicenseShortName", {}).get("value", "")),
                              artist=re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", ""))[:160],
                              credit=re.sub("<[^>]+>", "", em.get("Credit", {}).get("value", ""))[:160])
        time.sleep(1)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = json.loads(get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode(dict(query=SPARQL, format="json"))))["results"]["bindings"]
    gov = {r["iso3"]: r["government_type"].lower() for r in csv.DictReader(open(os.path.join(DATA, "extracted", "factbook_government.csv"), encoding="utf-8"))}
    by = {}
    for r in rows:
        iso = r["iso"]["value"]
        tag = registry.ISO_TAG.get(iso) or registry.ISO_TAG.get({"XKX": "KOS", "PSE": "PSX"}.get(iso, ""))
        if not tag or registry.CLASS.get(iso) == "aggregate":
            continue
        e = by.setdefault(tag, dict(iso=iso, country=r["countryLabel"]["value"], hos=set(), hog=set()))
        for k in ("hos", "hog"):
            if k in r:
                e[k].add((r[k + "Label"]["value"], r[k]["value"].rsplit("/", 1)[-1],
                          urllib.parse.unquote(r[k + "Img"]["value"].rsplit("/", 1)[-1]) if k + "Img" in r else None))
    choice = {}
    for tag, e in by.items():
        g = gov.get(e["iso"], "")
        parliamentary = "parliamentary" in g and "semi-presidential" not in g and "presidential republic" not in g
        prefer = ["hog", "hos"] if parliamentary else ["hos", "hog"]
        if "monarchy" in g and "parliamentary" in g:
            prefer = ["hog", "hos"]
        pick = None
        for k in prefer:
            cands = sorted([c for c in e[k] if c[2]], key=lambda c: c[1])
            if cands:
                pick = (k, cands[0])
                break
        if pick:
            choice[tag] = dict(iso=e["iso"], country=e["country"], role=pick[0], name=pick[1][0], qid=pick[1][1], file=pick[1][2],
                               government_type=g)
    meta = commons_meta(sorted({c["file"] for c in choice.values()}))
    manifest = {}
    today = datetime.date.today().isoformat()
    for tag, c in sorted(choice.items()):
        m = meta.get(c["file"])
        if not m or not m["thumb"]:
            continue
        lic = m["licence"].lower()
        status = "verified" if any(lic.startswith(x) or x in lic for x in OK) else "rejected_licence"
        rec = dict(c, licence=m["licence"], artist=m["artist"], credit=m["credit"], source_url=m["page"],
                   retrieval_date=today, verification_status=status)
        if status == "verified":
            dst = os.path.join(OUT, f"{tag}.jpg")
            if not os.path.exists(dst):
                try:
                    blob = get(m["thumb"])
                    if blob[:3] == bytes([0xFF, 0xD8, 0xFF]) or blob[:4] == bytes([0x89, 0x50, 0x4E, 0x47]):   # JPEG / PNG magic
                        open(dst, "wb").write(blob)
                    else:
                        rec["verification_status"] = "download_failed"
                except RuntimeError:
                    rec["verification_status"] = "download_failed"
                time.sleep(1.5)
            if os.path.exists(dst):
                rec["asset"] = os.path.relpath(dst, ASSETS).replace(os.sep, "/")
        manifest[tag] = rec
    json.dump(manifest, open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    ok = sum(1 for r in manifest.values() if r["verification_status"] == "verified")
    print(f"countries with leader: {len(choice)}; portraits verified: {ok}; rejected: {len(manifest) - ok}")


if __name__ == "__main__":
    main()
