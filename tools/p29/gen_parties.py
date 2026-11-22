"""Modern party names (replaces 1936 vanilla names such as 'Gouverneur-generaal' or 'NSDAP').

* ruling ideology slot of each country = party of its current leader (Wikidata P102 'member of political party',
  current statement only), cached in data/raw/wikidata/leader_parties.json
* other ideology slots = neutral modern labels
* Indonesia = scenario parties (PTRI)
Output: localisation/english/replace/p29_parties_l_english.yml
"""
import json
import os
import sys
import urllib.parse

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)
from world_data import COUNTRIES  # noqa: E402
from p29.paths import ASSETS, MOD, RAW  # noqa: E402
from p29.fetch_leaders_wikidata import get  # noqa: E402

GENERIC = {"democratic": ("Blok Demokratik", "Blok Partai-Partai Demokratik"),
           "neutrality": ("Pemerintahan Nonpartai", "Pemerintahan Nonpartai / Teknokratis"),
           "communism": ("Partai Kiri", "Gerakan Partai Kiri"),
           "fascism": ("Front Nasionalis", "Front Nasionalis Kanan Jauh")}
INS = {"neutrality": ("PTRI", "Pemerintahan Transisi Republik Indonesia"),
       "democratic": ("Koalisi Reformasi", "Koalisi Reformasi Demokratik"),
       "communism": ("Front Kiri Nusantara", "Front Kiri Nusantara"),
       "fascism": ("Gerakan Ultranasionalis", "Gerakan Ultranasionalis Indonesia")}


def fetch(qids):
    cache = os.path.join(RAW, "wikidata", "leader_parties.json")
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    vals = " ".join(f"wd:{q}" for q in qids)
    q = f"""SELECT ?p ?partyLabel WHERE {{ VALUES ?p {{ {vals} }} ?p p:P102 ?st . ?st ps:P102 ?party .
            FILTER NOT EXISTS {{ ?st pq:P582 ?end }} SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}"""
    rows = json.loads(get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode(dict(query=q, format="json"))))["results"]["bindings"]
    out = {}
    for r in rows:
        out.setdefault(r["p"]["value"].rsplit("/", 1)[-1], r["partyLabel"]["value"])
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    json.dump(out, open(cache, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return out


def main():
    man = json.load(open(os.path.join(ASSETS, "source", "leaders", "wikidata", "manifest.json"), encoding="utf-8"))
    party = fetch(sorted({m["qid"] for m in man.values()}))
    L = ["﻿l_english:"]
    n_real = 0
    for tag, row in sorted(COUNTRIES.items()):
        ruling = row[1]
        for ide, (short, long) in GENERIC.items():
            if tag == "INS":
                short, long = INS[ide]
            elif ide == ruling and tag in man and man[tag]["qid"] in party:
                short = long = party[man[tag]["qid"]].replace('"', "")
                n_real += 1
            L.append(f' {tag}_{ide}_party: "{short}"')
            L.append(f' {tag}_{ide}_party_long: "{long}"')
    d = os.path.join(MOD, "localisation", "english", "replace")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "p29_parties_l_english.yml"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("party names written for", len(COUNTRIES), "countries; real ruling parties:", n_real)


if __name__ == "__main__":
    main()
