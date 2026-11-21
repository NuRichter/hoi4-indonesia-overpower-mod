"""Approximate lat/lon <-> HOI4 map pixel conversion, calibrated on known provinces/states.
Used only to pick sea provinces near real-world coordinates (Point Nemo, Atlantic, Arctic...)."""
import os, json, csv, bisect
from PIL import Image

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
REF = os.path.join(os.path.dirname(__file__), "..", "data", "engine")
CACHE = os.path.join(REF, "province_centroids.json")


def centroids():
    if os.path.exists(CACHE):
        return {int(k): v for k, v in json.load(open(CACHE)).items()}
    defs = {}
    with open(os.path.join(G, "map", "definition.csv"), encoding="utf-8", errors="replace") as f:
        for line in f:
            p = line.strip().split(";")
            if len(p) >= 5 and p[0].isdigit():
                defs[(int(p[1]), int(p[2]), int(p[3]))] = (int(p[0]), p[4])
    img = Image.open(os.path.join(G, "map", "provinces.bmp")).convert("RGB")
    W, H = img.size
    px = img.load()
    acc = {}
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            d = defs.get(px[x, y])
            if d:
                a = acc.setdefault(d[0], [0, 0, 0, d[1]])
                a[0] += x; a[1] += y; a[2] += 1
    out = {pid: [a[0] / a[2], H - a[1] / a[2], a[3]] for pid, a in acc.items()}
    json.dump(out, open(CACHE, "w"))
    return out


# anchors: (province_id, lat, lon)  -- province ids looked up from vanilla victory points / capitals
ANCHORS_LATLON = [
    ("Jakarta", 7381, -6.2, 106.8),
]


def fit(anchor_pixels):
    """anchor_pixels: list of (lat, lon, x, y). Returns functions to_xy(lat,lon)."""
    xs = sorted((lon, x) for lat, lon, x, y in anchor_pixels)
    ys = sorted((lat, y) for lat, lon, x, y in anchor_pixels)
    # least squares for x = a*lon + b (lon unwrapped relative to map seam)
    n = len(xs)
    mx = sum(l for l, _ in xs) / n; my = sum(x for _, x in xs) / n
    a = sum((l - mx) * (x - my) for l, x in xs) / sum((l - mx) ** 2 for l, _ in xs)
    b = my - a * mx
    lats = [l for l, _ in ys]; yv = [y for _, y in ys]

    def lat_to_y(lat):
        if lat <= lats[0]:
            k = (yv[1] - yv[0]) / (lats[1] - lats[0]); return yv[0] + (lat - lats[0]) * k
        if lat >= lats[-1]:
            k = (yv[-1] - yv[-2]) / (lats[-1] - lats[-2]); return yv[-1] + (lat - lats[-1]) * k
        i = bisect.bisect_left(lats, lat)
        t = (lat - lats[i - 1]) / (lats[i] - lats[i - 1])
        return yv[i - 1] + t * (yv[i] - yv[i - 1])
    return (lambda lon: a * lon + b), lat_to_y, (a, b)


def nearest_sea(cent, x, y, W=5632, exclude=()):
    best = None
    for pid, (cx, cy, typ) in cent.items():
        if typ != "sea" or pid in exclude:
            continue
        dx = min(abs(cx - x), W - abs(cx - x))
        d = dx * dx + (cy - y) ** 2
        if best is None or d < best[0]:
            best = (d, pid)
    return best[1]
