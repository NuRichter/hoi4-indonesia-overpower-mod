"""Compare production approaches (adaptive war economy doctrines) from the P_production_* test runs.
Reads the INS monthly probes of each run (first vs last month) and the war-economy tier log; writes
reports/simulation/production_approaches.md. Only game-produced numbers are used."""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import REPORTS  # noqa: E402

KEYS = ["states", "div", "mil", "civ", "nav", "ships", "planes", "mp_k", "cas_k", "surr"]


def series(lines, tag="INS"):
    out = []
    for l in lines:
        if "P29_PROBE" in l and f" {tag} " in l:
            out.append({k: float(v) for k, v in re.findall(r"(\w+)=([-\d.]+)", l) if k in KEYS})
    return out


def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(REPORTS, "simulation", "P_production_*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        s = series(d.get("p29_log", []))
        tiers = [int(m.group(1)) for l in d.get("p29_log", []) for m in [re.search(r"P29_WARECON tier=(\d+)", l)] if m]
        if not s:
            continue
        a, b = s[0], s[-1]
        row = {"approach": d["case"].replace("P_production_", "").replace("_1y", ""), "months": len(s),
               "max_tier": max(tiers) if tiers else "", "speed_d_min": d.get("sim_days_per_minute")}
        for k in ("div", "ships", "planes", "mil", "civ", "nav"):
            row[f"{k}_start"] = int(a.get(k, 0))
            row[f"{k}_end"] = int(b.get(k, 0))
        row["casualties_k"] = round(b.get("cas_k", 0))
        row["states_end"] = int(b.get("states", 0))
        row["surrender_end"] = b.get("surr", 0)
        rows.append(row)
    cols = ["approach", "months", "max_tier", "div_start", "div_end", "ships_start", "ships_end", "planes_start", "planes_end",
            "mil_end", "civ_end", "nav_end", "casualties_k", "states_end", "surrender_end", "speed_d_min"]
    md = ["# Perbandingan pendekatan produksi (perang koalisi NATO, 1 tahun)", "",
          "Sumber: probe bulanan INS dari run `P_production_*` (log game asli).", "",
          "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    md += ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in rows]
    out = os.path.join(REPORTS, "simulation", "production_approaches.md")
    open(out, "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
