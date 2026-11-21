"""Final simulation report from actual game data (Addendum 02 §7.5). Parses the P29_* lines written by the
running game (probes, mobilisation engine, strategic AI, coalition, ending engine) - nothing is invented.

Usage: tools/.venv/Scripts/python.exe tools/p29/final_report.py <game.log or case json> [out.md]
"""
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict

KV = re.compile(r"(\w+)=([-\w.]+)")
DATE = re.compile(r"\d{1,2}:\d\d, (\d{1,2} \w+, \d{4})")


def parse(lines):
    probes = defaultdict(OrderedDict)
    mob, sai, events, endings, checks = [], [], [], [], []
    for l in lines:
        if "P29_" not in l:
            continue
        d = DATE.search(l)
        date = d.group(1) if d else ""
        body = l[l.find("P29_"):]
        kv = dict(KV.findall(body))
        if body.startswith("P29_PROBE"):
            tag = body.split()[5] if len(body.split()) > 5 else "?"
            m = re.search(r"\d{4}\s+([A-Z]{3})\s", body)
            tag = m.group(1) if m else tag
            probes[tag][date] = kv
        elif body.startswith("P29_MOB"):
            mob.append((date, kv))
        elif body.startswith("P29_SAI ") or body.startswith("P29_SAI\t"):
            sai.append((date, kv))
        elif body.startswith(("P29_SAI_", "P29_COALITION", "P29_TEST")):
            events.append((date, body.split("]", 1)[-1].strip() if "]" in body else body))
        elif body.startswith("P29_ENDING"):
            endings.append((date, body))
        elif body.startswith("P29_ENDCHECK"):
            checks.append((date, kv))
    return probes, mob, sai, events, endings, checks


def table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(r.get(c, "")) for c in cols) + " |" for r in rows]
    return "\n".join(out)


def main():
    src = sys.argv[1]
    if src.endswith(".json"):
        d = json.load(open(src, encoding="utf-8"))
        lines = d.get("p29_log", [])
        meta = {k: d.get(k) for k in ("case", "result", "start", "end", "sim_days", "sim_days_per_minute", "peak_ram_mb", "error_lines")}
        gl = src.replace(".json", "_game.log")
        if os.path.exists(gl):
            lines = open(gl, encoding="utf-8", errors="replace").read().splitlines()
    else:
        lines = open(src, encoding="utf-8", errors="replace").read().splitlines()
        meta = {}
    probes, mob, sai, events, endings, checks = parse(lines)
    out = [f"# Laporan Simulasi Perang2029", "", "Dihasilkan dari log game asli (`P29_*`).", ""]
    if meta:
        out += ["## Ringkasan teknis", table([meta], list(meta)), ""]
    out += ["## Ending", ""]
    out += [f"- **{d}** {e}" for d, e in endings] or ["- Belum ada ending final (simulasi belum mencapai kondisi terminal)."]
    out += ["", "## Indonesia dari waktu ke waktu", ""]
    ins = probes.get("INS", {})
    rows = [dict(tanggal=dt, **{k: v for k, v in kv.items() if k in ("states", "div", "mil", "civ", "nav", "ships", "planes", "mp_k", "cas_k", "surr")})
            for dt, kv in ins.items()]
    out.append(table(rows, ["tanggal", "states", "div", "mil", "civ", "nav", "ships", "planes", "mp_k", "cas_k", "surr"]) if rows else "_tidak ada probe_")
    out += ["", "## Riwayat mobilisasi nasional", ""]
    rows = [dict(tanggal=dt, **{k: kv.get(k, "") for k in ("tier", "pressure", "enemies", "war_m", "target_k", "mobilised_k", "deployed_k", "cons", "cas_m_k", "ammo_m", "art_k")}) for dt, kv in mob]
    out.append(table(rows, ["tanggal", "tier", "pressure", "enemies", "war_m", "target_k", "mobilised_k", "deployed_k", "cons", "cas_m_k", "ammo_m", "art_k"]) if rows else "_tidak ada data_")
    out += ["", "## Kepribadian strategis & kebijakan retaliasi", ""]
    rows = [dict(tanggal=dt, **kv) for dt, kv in sai[::3]]
    out.append(table(rows, ["tanggal", "personality", "policy", "war", "gain"]) if rows else "_tidak ada data_")
    out += ["", "## Peristiwa strategis", ""]
    out += [f"- {d}: {e}" for d, e in events] or ["- (tidak ada)"]
    out += ["", "## Kekuatan besar (probe terakhir)", ""]
    last = []
    for tag, series in sorted(probes.items()):
        if series:
            dt, kv = list(series.items())[-1]
            last.append(dict(tag=tag, tanggal=dt, **{k: kv.get(k, "") for k in ("states", "div", "mil", "civ", "ships", "planes", "nukes", "cas_k", "surr")}))
    out.append(table(last, ["tag", "tanggal", "states", "div", "mil", "civ", "ships", "planes", "nukes", "cas_k", "surr"]))
    md = "\n".join(out) + "\n"
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + "_report.md"
    open(dst, "w", encoding="utf-8").write(md)
    print("report:", dst, "| probes:", sum(len(v) for v in probes.values()), "mob:", len(mob), "endings:", len(endings))


if __name__ == "__main__":
    main()
