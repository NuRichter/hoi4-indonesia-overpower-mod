import os, sys, csv, re
sys.path.insert(0, os.path.dirname(__file__))
import pdx
from PIL import Image
G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
loc = pdx.load_loc(os.path.join(G, "localisation", "english"))
# province centroids
defs = {}
with open(os.path.join(G, "map", "definition.csv"), encoding="utf-8", errors="replace") as f:
    for line in f:
        p = line.strip().split(";")
        if len(p) >= 5 and p[0].isdigit():
            defs[(int(p[1]), int(p[2]), int(p[3]))] = (int(p[0]), p[4], p[6] if len(p) > 6 else "")
img = Image.open(os.path.join(G, "map", "provinces.bmp")).convert("RGB")
W, H = img.size
px = img.load()
import collections
sx = collections.defaultdict(int); sy = collections.defaultdict(int); cnt = collections.defaultdict(int)
for y in range(0, H, 2):
    for x in range(0, W, 2):
        d = defs.get(px[x, y])
        if d:
            pid = d[0]; sx[pid] += x; sy[pid] += y; cnt[pid] += 1
cent = {pid: (sx[pid]/cnt[pid], H - sy[pid]/cnt[pid]) for pid in cnt}
rows = []
for fn in os.listdir(os.path.join(G, "history", "states")):
    items = pdx.read(os.path.join(G, "history", "states", fn))
    st = pdx.get(items, "state")
    sid = int(pdx.get(st, "id"))
    name = loc.get(pdx.unq(pdx.get(st, "name")), pdx.unq(pdx.get(st, "name")))
    hist = pdx.get(st, "history", [])
    owner = pdx.get(hist, "owner")
    cores = pdx.get_all(hist, "add_core_of")
    late_owner = owner
    for k, op, v in hist:
        if k and re.match(r"^\d{4}\.", k) and isinstance(v, list):
            o = pdx.get(v, "owner")
            if o: late_owner = o
            cores += pdx.get_all(v, "add_core_of")
    provs = [int(t) for _, _, t in pdx.get(st, "provinces", []) if isinstance(t, str) and t.isdigit()]
    xs = [cent[p][0] for p in provs if p in cent]; ys = [cent[p][1] for p in provs if p in cent]
    cx = sum(xs)/len(xs) if xs else 0; cy = sum(ys)/len(ys) if ys else 0
    rows.append([sid, name, owner, late_owner, " ".join(sorted(set(cores))), pdx.get(st, "state_category"), pdx.get(st, "manpower"), len(provs), int(cx), int(cy), fn])
rows.sort()
with open(os.path.join(os.path.dirname(__file__), "..", "data", "engine", "states_vanilla.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id","name","owner1936","owner1939","cores","category","manpower","nprov","x","y","file"]); w.writerows(rows)
print(len(rows), W, H)
