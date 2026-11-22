"""Border audit (2026-11-22, user: "Evaluasi seluruh perbatasan negara-negara dunia modern per hari ini").

For every state: owner in the built mod vs (a) majority modern country of its RELIABLE province centroids
(geo model 'interpolated' only - 'extrapolated' points lie outside the calibration hull and were up to ~2 degrees
off, which is how Hokkaido was once given to Russia) and (b) the vanilla 1936 owner.
Flags: RISKY (owner differs from vanilla and has no reliable geo support) and STALE (owner equals vanilla but
reliable geo evidence names another country). Reviewed decisions live in data/scenarios/map_modern_fixes.yaml and
tools/world_data.py; docs/architecture/BORDER_AUDIT.md records the review.
Output: reports/validation/border_audit.csv
"""
import collections
import csv
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import DATA, MOD, REPORTS  # noqa: E402

REVIEWED = {  # state: verdict after manual review (de facto control, 2026)
    72: "keep CZE (Zaolzie is Czech; coarse geo)", 118: "keep ENG (Gibraltar)", 227: "keep SOV (de facto, UKR cores)",
    228: "keep SOV (de facto, UKR cores)", 685: "keep PAN", 730: "keep FRA (Saint Pierre and Miquelon)", 1013: "keep OMA (Musandam)",
    1021: "keep SNG", 1023: "keep BRN", 1069: "keep LAO", 852: "keep CRO (Istria mostly Croatian)", 269: "keep SOM (Somaliland not recognised)",
    524: "keep FOR (Taiwan)", 537: "keep SOV (South Sakhalin)", 555: "keep SOV (Kurils de facto, JAP claim)", 636: "keep FIJ",
    702: "keep CBV", 712: "keep AST (Cocos)", 726: "keep SAM", 734: "keep SOL", 884: "keep SSU", 885: "keep SSU", 1071: "keep VAN",
    705: "STP (fixed 2026-11-22, was EQG)", 725: "NRU (fixed, was FIJ)", 639: "KIR (fixed, was FIJ)", 643: "TUV (fixed, was FIJ)",
    633: "MHL (fixed, was FSM)", 536: "JAP (fixed, was SOV)", 80: "UKR (fixed)", 147: "SOV (fixed)", 490: "PRU (fixed)",
}


def main():
    geo = {r["prov"]: r for r in csv.DictReader(open(os.path.join(DATA, "normalized", "geo", "province_geo.csv"), encoding="utf-8"))}
    van = {r["id"]: r for r in csv.DictReader(open(os.path.join(DATA, "engine", "states_vanilla.csv"), encoding="utf-8"))}
    rows = []
    for f in glob.glob(os.path.join(MOD, "history", "states", "*.txt")):
        s = open(f, encoding="utf-8-sig", errors="replace").read()
        sid = re.search(r"\bid\s*=\s*(\d+)", s).group(1)
        ow = re.search(r"\bowner\s*=\s*([A-Z0-9]{3})", s)
        ow = ow.group(1) if ow else ""
        pv = re.search(r"provinces\s*=\s*\{([^}]*)\}", s).group(1).split()
        gi = [geo[p]["model_tag"] for p in pv if p in geo and geo[p]["model"] == "interpolated" and geo[p]["model_tag"]]
        maj = collections.Counter(gi).most_common(1)[0][0] if gi else ""
        v = van.get(sid, {})
        flag = ""
        if ow != v.get("owner1936") and (not gi or maj != ow):
            flag = "RISKY"
        elif ow == v.get("owner1936") and len(gi) >= 2 and maj != ow:
            flag = "STALE"
        verdict = REVIEWED.get(int(sid), "")
        rows.append([int(sid), v.get("name", ""), ow, v.get("owner1936", ""), maj, len(gi), len(pv) - len(gi), flag, verdict])
    rows.sort()
    os.makedirs(os.path.join(REPORTS, "validation"), exist_ok=True)
    with open(os.path.join(REPORTS, "validation", "border_audit.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["state", "name", "owner_mod", "owner_vanilla_1936", "geo_majority_reliable", "n_reliable", "n_unreliable", "flag", "review"])
        w.writerows(rows)
    open_issues = [r for r in rows if r[7] and not r[8]]
    print(f"states {len(rows)} | flagged {sum(1 for r in rows if r[7])} | reviewed {sum(1 for r in rows if r[7] and r[8])} | open {len(open_issues)}")
    for r in open_issues:
        print("  OPEN", r)
    return 0 if not open_issues else 1


if __name__ == "__main__":
    sys.exit(main())
