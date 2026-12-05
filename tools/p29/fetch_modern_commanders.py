"""Modern (living) military commanders with photos for every country (user approval 2026-11-22:
"foto-foto general, ambil saja dari Internet"; ADR-009).

Source: Wikidata - people with citizenship of the country, occupation military officer / military personnel or a
military rank, alive, born 1955 or later, with a portrait (P18). Ranked by general/admiral rank, then by number of
Wikipedia sitelinks. Heads of state/government (leader manifest, descriptions) and air-force / astronaut officers are
excluded (HOI4 has no air commanders). Every photo's licence is read from Wikimedia Commons and only free licences
(public domain, CC0, CC BY, CC BY-SA) are kept; artist/credit/licence are stored in the manifest.
Output: data/commanders/modern_roster.json, assets/source/commander_portraits/modern/<qid>.jpg
"""
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import ASSETS, DATA  # noqa: E402
from p29 import registry  # noqa: E402
from p29.fetch_leaders_wikidata import commons_meta, get, OK  # noqa: E402

OUT = os.path.join(ASSETS, "source", "commander_portraits", "modern")
ROSTER = os.path.join(DATA, "commanders", "modern_roster.json")
PER_TAG = {"INS": 150}   # 2026-11-27 "foto jenderal ... agar variatif" (was 40)
MAJORS = {"USA", "PRC", "SOV", "RAJ", "JAP", "ENG", "FRA", "GER", "KOR", "TUR", "PAK", "ITA", "ISR", "PER", "AST", "BRA",
          "SAU", "EGY", "UKR", "PRK", "VIN", "PHI", "SIA", "MAL"}
N_MAJOR, N_OTHER = 25, 8   # 2026-11-27 more variety (was 10, 4)
SPARQL = """
SELECT ?iso ?p ?pLabel ?img ?birth ?desc (COUNT(DISTINCT ?sl) AS ?links)
       (GROUP_CONCAT(DISTINCT ?rankL; separator="|") AS ?ranks) (GROUP_CONCAT(DISTINCT ?brL; separator="|") AS ?branches) WHERE {
  VALUES ?iso { %s }
  ?c wdt:P298 ?iso .
  ?p wdt:P27 ?c ; wdt:P31 wd:Q5 ; wdt:P18 ?img ; wdt:P569 ?birth .
  { ?p wdt:P106 wd:Q189290 } UNION { ?p wdt:P106 wd:Q47064 } UNION { ?p wdt:P410 ?anyRank }
  FILTER NOT EXISTS { ?p wdt:P570 ?death }
  FILTER(YEAR(?birth) >= 1955)
  OPTIONAL { ?p wdt:P410 ?rk . ?rk rdfs:label ?rankL FILTER(LANG(?rankL) = "en") }
  OPTIONAL { ?p wdt:P241 ?br . ?br rdfs:label ?brL FILTER(LANG(?brL) = "en") }
  OPTIONAL { ?p schema:description ?desc FILTER(LANG(?desc) = "en") }
  OPTIONAL { ?sl schema:about ?p }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,id,fr,es,ru,zh,ar". }
} GROUP BY ?iso ?p ?pLabel ?img ?birth ?desc"""
EXCLUDE = re.compile(r"president|prime minister|king|queen|emperor|sultan|emir|chancellor|astronaut|cosmonaut|"
                     r"air force|angkatan udara|air marshal|air chief|aviator|pilot|footballer|actor|singer", re.I)
GENERAL = re.compile(r"general|admiral|marshal|jenderal|laksamana|commander|chief of", re.I)
NAVAL = re.compile(r"admiral|navy|naval|laksamana|fleet", re.I)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(OUT, exist_ok=True)
    leaders = json.load(open(os.path.join(ASSETS, "source", "leaders", "wikidata", "manifest.json"), encoding="utf-8"))
    leader_q = {m["qid"] for m in leaders.values()}
    iso_tag = {iso: tag for iso, tag in registry.ISO_TAG.items()}
    isos = sorted(iso_tag)
    cand = {}
    for i in range(0, len(isos), 8):
        chunk = isos[i:i + 8]
        q = SPARQL % " ".join(f'"{x}"' for x in chunk)
        try:
            rows = json.loads(get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode(dict(query=q, format="json"))))["results"]["bindings"]
        except Exception as e:   # one slow chunk must not stop the world roster
            print("chunk failed", chunk, e)
            continue
        for r in rows:
            g = lambda k: r.get(k, {}).get("value", "")  # noqa: E731
            qid = g("p").rsplit("/", 1)[-1]
            tag = iso_tag[g("iso")]
            text = " ".join([g("desc"), g("ranks"), g("branches")])
            if qid in leader_q or EXCLUDE.search(text) or re.match(r"^Q\d+$", g("pLabel")):
                continue
            score = int(g("links") or 0) + (100 if GENERAL.search(g("ranks") + " " + g("desc")) else 0)
            c = cand.setdefault(tag, {})
            if qid not in c or c[qid]["score"] < score:
                c[qid] = dict(qid=qid, tag=tag, name=g("pLabel"), birth=g("birth")[:10], description=g("desc"),
                              ranks=g("ranks"), branches=g("branches"), score=score,
                              role="navy_leader" if NAVAL.search(text) else "corps_commander",
                              file=urllib.parse.unquote(g("img").rsplit("/", 1)[-1]).replace("_", " "))
        print(f"{chunk[0]}..{chunk[-1]}: total tags with candidates {len(cand)}")
        time.sleep(2)
    chosen = []
    for tag, c in cand.items():
        n = PER_TAG.get(tag, N_MAJOR if tag in MAJORS else N_OTHER)
        chosen += sorted(c.values(), key=lambda x: -x["score"])[:n]
    meta = commons_meta(sorted({c["file"] for c in chosen}))
    out = []
    for c in chosen:
        m = meta.get(c["file"])
        if not m or not m.get("thumb") or not any(m["licence"].lower().startswith(k) for k in OK):
            continue
        dst = os.path.join(OUT, f"{c['qid']}.jpg")
        if not os.path.exists(dst):
            try:
                blob = get(m["thumb"])
            except Exception as e:
                print("download failed", c["name"], e)
                continue
            if not (blob[:3] == bytes([0xFF, 0xD8, 0xFF]) or blob[:4] == bytes([0x89, 0x50, 0x4E, 0x47])):
                continue
            open(dst, "wb").write(blob)
            time.sleep(1.0)
        c.update(asset_path=os.path.relpath(dst, ASSETS).replace("\\", "/"), source_url=m["page"], licence=m["licence"],
                 artist=m["artist"], credit=m["credit"], retrieved=time.strftime("%Y-%m-%d"))
        out.append(c)
    json.dump(dict(generated=time.strftime("%Y-%m-%d"), approval="user 2026-11-22 (ADR-009)", commanders=out),
              open(ROSTER, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    tags = {c["tag"] for c in out}
    print(f"modern commanders with licensed photos: {len(out)} in {len(tags)} countries; INS: {sum(c['tag'] == 'INS' for c in out)}")


if __name__ == "__main__":
    main()
