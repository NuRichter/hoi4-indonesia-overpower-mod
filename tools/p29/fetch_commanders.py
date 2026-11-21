"""Researched candidate roster of documented Indonesian military commanders (Addendum 02 §3).

Source: Wikidata (Indonesian citizens with a military occupation or military rank, deceased, with portrait),
portrait licence verified on Wikimedia Commons. Living persons are excluded on purpose (no real living person is
placed into the fictional coup/war scenario without explicit user approval).
Output: data/commanders/roster_candidates.json and assets/source/commander_portraits/<qid>.jpg (verified only).
The roster is NOT wired into the runtime until the user approves it (data/commanders/approved.yaml).
"""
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
from p29.fetch_leaders_wikidata import commons_meta, get, OK  # noqa: E402

OUT = os.path.join(ASSETS, "source", "commander_portraits")
SPARQL = """
SELECT DISTINCT ?p ?pLabel ?img ?birth ?death ?rankLabel ?desc (COUNT(?sl) AS ?links) WHERE {
  ?p wdt:P31 wd:Q5 ; wdt:P27 wd:Q252 ; wdt:P18 ?img ; wdt:P570 ?death .
  { ?p wdt:P106 wd:Q189290 } UNION { ?p wdt:P106 wd:Q47064 } UNION { ?p wdt:P410 ?r0 }
  OPTIONAL { ?p wdt:P410 ?rank }
  OPTIONAL { ?p wdt:P569 ?birth }
  OPTIONAL { ?p schema:description ?desc FILTER(LANG(?desc) = "en") }
  ?sl schema:about ?p .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "id,en". }
} GROUP BY ?p ?pLabel ?img ?birth ?death ?rankLabel ?desc ORDER BY DESC(?links) LIMIT 120"""


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = json.loads(get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode(dict(query=SPARQL, format="json"))))["results"]["bindings"]
    people = {}
    for r in rows:
        qid = r["p"]["value"].rsplit("/", 1)[-1]
        e = people.setdefault(qid, dict(qid=qid, display_name=r["pLabel"]["value"],
                                        image_file=urllib.parse.unquote(r["img"]["value"].rsplit("/", 1)[-1]),
                                        birth=r.get("birth", {}).get("value", "")[:10], death=r.get("death", {}).get("value", "")[:10],
                                        ranks=set(), description=r.get("desc", {}).get("value", ""), sitelinks=int(r["links"]["value"])))
        if "rankLabel" in r:
            e["ranks"].add(r["rankLabel"]["value"])
    meta = commons_meta(sorted({p["image_file"] for p in people.values()}))
    today = datetime.date.today().isoformat()
    roster = []
    for qid, p in sorted(people.items(), key=lambda kv: -kv[1]["sitelinks"]):
        m = meta.get(p["image_file"], {})
        lic = (m.get("licence") or "").lower()
        status = "verified" if m.get("thumb") and any(x in lic for x in OK) else "rejected_licence" if m else "no_metadata"
        rec = dict(character_id="INS_hist_" + re.sub(r"[^a-z0-9]+", "_", p["display_name"].lower()).strip("_"),
                   display_name=p["display_name"], wikidata=f"https://www.wikidata.org/wiki/{qid}",
                   ranks=sorted(p["ranks"]), birth=p["birth"], death=p["death"], description=p["description"],
                   historical_period=f"{p['birth'][:4]}–{p['death'][:4]}", source_url=m.get("page"),
                   source_institution="Wikimedia Commons", license=m.get("licence"), attribution=m.get("artist"),
                   retrieval_date=today, verification_status=status, approved_for_runtime=False)
        if status == "verified":
            dst = os.path.join(OUT, f"{qid}.jpg")
            if not os.path.exists(dst):
                try:
                    open(dst, "wb").write(get(m["thumb"]))
                except RuntimeError:
                    rec["verification_status"] = "download_failed"
                time.sleep(1.5)
            if os.path.exists(dst):
                rec["asset_path"] = os.path.relpath(dst, ASSETS).replace(os.sep, "/")
        roster.append(rec)
    os.makedirs(os.path.join(DATA, "commanders"), exist_ok=True)
    json.dump(dict(note="Candidate roster of documented, deceased Indonesian military figures. Not used in the runtime "
                        "until listed in data/commanders/approved.yaml by the user.", candidates=roster),
              open(os.path.join(DATA, "commanders", "roster_candidates.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("candidates:", len(roster), "verified portraits:", sum(1 for r in roster if r["verification_status"] == "verified"))
    for r in roster[:15]:
        print(" ", r["display_name"], r["historical_period"], r["license"], r["verification_status"])


if __name__ == "__main__":
    main()
