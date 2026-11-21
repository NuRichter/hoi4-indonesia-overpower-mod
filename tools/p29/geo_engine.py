"""Geo engine: calibrate HOI4 map pixels <-> WGS84 lat/lon and classify every land province
into a modern (Natural Earth admin-0) country.

Method
  1. Province centroids from map/provinces.bmp (cached in reference/province_centroids.json, y flipped).
  2. Anchor discovery: every vanilla victory-point province has an English name. Names are matched
     against GeoNames cities15000 (name / ascii / alternate names, which include historic names such as
     'Batavia'). Candidate chosen = nearest to the current projection estimate. Iterated 3 times with
     a tightening tolerance; outliers rejected by residual.
  3. Inverse model pixel->lat/lon: piecewise-linear (Delaunay) interpolation over accepted anchors,
     nearest-anchor local offset outside the convex hull.
  4. Each land province centroid -> point-in-polygon on Natural Earth 1:50m admin-0 (de-facto borders).

Outputs (data/normalized/geo/):
  anchors.csv                accepted calibration anchors with residuals
  province_geo.csv           province id, x, y, lat, lon, ne_adm0, iso3, sovereign_iso3, model_tag
  calibration_report.json    residual statistics (leave-one-out) - the accuracy claim of the map model
"""
import csv
import io
import json
import math
import os
import re
import sys
import unicodedata
import zipfile

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import GAME, NORMALIZED, RAW, ROOT  # noqa: E402
from p29 import registry  # noqa: E402

OUT = os.path.join(NORMALIZED, "geo")
W_MAP = 5632


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def load_centroids():
    d = json.load(open(os.path.join(ROOT, "reference", "province_centroids.json")))
    return {int(k): v for k, v in d.items()}


def load_vps():
    """vanilla victory points: province -> (name, value)"""
    loc = {}
    rx = re.compile(r'^\s*VICTORY_POINTS_(\d+):\d*\s*"(.*)"')
    for root, _, fs in os.walk(os.path.join(GAME, "localisation", "english")):
        for f in fs:
            if f.endswith(".yml"):
                for line in open(os.path.join(root, f), encoding="utf-8-sig", errors="replace"):
                    m = rx.match(line)
                    if m:
                        loc[int(m.group(1))] = m.group(2)
    vps = {}
    sdir = os.path.join(GAME, "history", "states")
    for f in os.listdir(sdir):
        s = open(os.path.join(sdir, f), encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"victory_points\s*=\s*\{\s*(\d+)\s+([\d.]+)\s*\}", s):
            p = int(m.group(1))
            if p in loc:
                vps[p] = (loc[p], float(m.group(2)))
    return vps


def load_geonames():
    z = zipfile.ZipFile(os.path.join(RAW, "geonames", "cities15000.zip"))
    rows = []
    with z.open("cities15000.txt") as fh:
        for line in io.TextIOWrapper(fh, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            rows.append(dict(id=int(p[0]), name=p[1], ascii=p[2], alt=p[3], lat=float(p[4]), lon=float(p[5]),
                             cc=p[8], admin1=p[10], pop=int(p[14] or 0), fcode=p[7]))
    idx = {}
    for i, r in enumerate(rows):
        keys = {norm(r["name"]), norm(r["ascii"])} | {norm(a) for a in r["alt"].split(",") if a and len(a) < 40}
        for k in keys:
            if k:
                idx.setdefault(k, []).append(i)
    return rows, idx


# ---------------------------------------------------------------------------------------------
def seed_forward():
    """coarse forward model lat/lon -> pixel from the 20 hand anchors of the previous session"""
    a = json.load(open(os.path.join(ROOT, "reference", "geo_anchors.json")))
    lat = np.array([x[2] for x in a]); lon = np.array([x[3] for x in a])
    px = np.array([x[4] for x in a]); py = np.array([x[5] for x in a])
    A = np.c_[lon, np.ones_like(lon)]
    kx = np.linalg.lstsq(A, px, rcond=None)[0]
    order = np.argsort(lat)

    def fwd(la, lo):
        return kx[0] * lo + kx[1], np.interp(la, lat[order], py[order],
                                              left=None, right=None)
    return fwd


def build_forward(anchors):
    """forward model from accepted anchors: (lat,lon)->(x,y) linear interpolation + nearest fallback"""
    ll = np.array([[a["lat"], a["lon"]] for a in anchors])
    xy = np.array([[a["x"], a["y"]] for a in anchors])
    lin = LinearNDInterpolator(ll, xy)
    tree = cKDTree(ll)

    def fwd(la, lo):
        v = lin(la, lo)
        if np.isnan(v).any():
            d, i = tree.query([la, lo], k=min(6, len(ll)))
            w = 1 / (np.asarray(d) + 1e-6)
            v = (xy[i] * w[:, None]).sum(0) / w.sum()
            # local offset correction using seed slope (approx 15.64 px / deg lon)
            return v[0], v[1]
        return v[0], v[1]
    return fwd


def build_inverse(anchors):
    xy = np.array([[a["x"], a["y"]] for a in anchors])
    ll = np.array([[a["lat"], a["lon"]] for a in anchors])
    lin = LinearNDInterpolator(xy, ll)
    tree = cKDTree(xy)

    def inv(x, y):
        v = lin(x, y)
        if np.isnan(v).any():
            d, i = tree.query([x, y], k=min(8, len(xy)))
            # local affine fit on nearest anchors (robust extrapolation outside hull)
            X = np.c_[xy[i], np.ones(len(i))]
            coef = np.linalg.lstsq(X, ll[i], rcond=None)[0]
            v = np.array([x, y, 1.0]) @ coef
            return float(v[0]), float(v[1]), "extrapolated"
        return float(v[0]), float(v[1]), "interpolated"
    return inv


def calibrate(cent, vps, rows, idx):
    fwd = seed_forward()
    anchors = []
    for it, tol in enumerate((90, 45, 25)):
        anchors = []
        for p, (name, val) in vps.items():
            c = cent.get(p)
            if not c:
                continue
            cands = idx.get(norm(name), [])
            best = None
            for i in cands:
                r = rows[i]
                try:
                    x, y = fwd(r["lat"], r["lon"])
                except Exception:
                    continue
                if x is None or y is None or (isinstance(x, float) and math.isnan(x)):
                    continue
                dx = min(abs(x - c[0]), W_MAP - abs(x - c[0]))
                d = math.hypot(dx, y - c[1])
                score = d - 2 * math.log10(r["pop"] + 10)
                if best is None or score < best[0]:
                    best = (score, d, r)
            if best and best[1] < tol:
                r = best[2]
                anchors.append(dict(prov=p, name=name, city=r["name"], cc=r["cc"], lat=r["lat"], lon=r["lon"],
                                    x=c[0], y=c[1], resid_px=round(best[1], 1), pop=r["pop"]))
        # avoid dateline wrap problems: drop anchors with |lon|>175
        anchors = [a for a in anchors if abs(a["lon"]) < 175]
        fwd = build_forward(anchors)
        print(f"iteration {it}: tol={tol}px anchors={len(anchors)}")
    return anchors


def loo_error(anchors, k=300):
    """leave-one-out error (km) of the inverse model on a sample of anchors"""
    errs = []
    step = max(1, len(anchors) // k)
    for j in range(0, len(anchors), step):
        rest = anchors[:j] + anchors[j + 1:]
        inv = build_inverse(rest)
        a = anchors[j]
        la, lo, _ = inv(a["x"], a["y"])
        errs.append(haversine(la, lo, a["lat"], a["lon"]))
    errs = np.array(errs)
    return dict(n=len(errs), median_km=round(float(np.median(errs)), 1), p90_km=round(float(np.percentile(errs, 90)), 1),
                max_km=round(float(errs.max()), 1))


def haversine(a, b, c, d):
    R = 6371.0
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def classify_provinces(cent, inv):
    gj = json.load(open(os.path.join(RAW, "naturalearth", "ne_50m_admin_0_countries.geojson"), encoding="utf-8"))
    geoms, props = [], []
    for f in gj["features"]:
        geoms.append(shape(f["geometry"]))
        props.append(f["properties"])
    tree = STRtree(geoms)
    out = []
    for pid, (x, y, typ) in sorted(cent.items()):
        if typ != "land":
            continue
        la, lo, how = inv(x, y)
        pt = Point(lo, la)
        hits = [i for i in tree.query(pt) if geoms[i].contains(pt)]
        dist = 0.0
        if not hits:
            i = int(tree.nearest(pt))
            dist = geoms[i].distance(pt)
            hits = [i] if dist < 1.5 else []
        if hits:
            p = props[hits[0]]
            iso = p["ADM0_A3"]
            sov = p["SOV_A3"]
            sov_iso = registry.NE_SOV.get(sov, sov if len(sov) == 3 and sov[-1] != "1" else iso)
            if p["TYPE"] in ("Dependency",) or (p["TYPE"] == "Country" and sov.endswith("1") and sov not in ("FI1",)):
                sov_iso = registry.NE_SOV.get(sov, iso)
            if iso == "SOL":  # Natural Earth 'SOL' = Somaliland, distinct from Solomon Is. (SLB)
                iso = "SOL_SOMALILAND"
            tag = registry.ISO_TAG.get(iso)
            if tag is None and sov_iso != iso:
                tag = registry.ISO_TAG.get(sov_iso)
            out.append(dict(prov=pid, x=round(x, 1), y=round(y, 1), lat=round(la, 3), lon=round(lo, 3), model=how,
                            ne_adm0=iso, ne_name=p["NAME"], sovereign_iso3=sov_iso, model_tag=tag or "",
                            snap_deg=round(dist, 3)))
        else:
            out.append(dict(prov=pid, x=round(x, 1), y=round(y, 1), lat=round(la, 3), lon=round(lo, 3), model=how,
                            ne_adm0="", ne_name="", sovereign_iso3="", model_tag="", snap_deg=None))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    cent = load_centroids()
    vps = load_vps()
    rows, idx = load_geonames()
    print("victory points", len(vps), "geonames", len(rows))
    anchors = calibrate(cent, vps, rows, idx)
    rep = dict(anchors=len(anchors), vps=len(vps), loo=loo_error(anchors))
    print("leave-one-out error", rep["loo"])
    with open(os.path.join(OUT, "anchors.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(anchors[0]))
        w.writeheader()
        w.writerows(anchors)
    inv = build_inverse(anchors)
    provs = classify_provinces(cent, inv)
    with open(os.path.join(OUT, "province_geo.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(provs[0]))
        w.writeheader()
        w.writerows(provs)
    rep["land_provinces"] = len(provs)
    rep["unclassified"] = sum(1 for p in provs if not p["ne_adm0"])
    rep["extrapolated"] = sum(1 for p in provs if p["model"] == "extrapolated")
    json.dump(rep, open(os.path.join(OUT, "calibration_report.json"), "w"), indent=1)
    print(rep)


if __name__ == "__main__":
    main()
