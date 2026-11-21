"""Search Wikimedia Commons for Public-Domain / CC0 media and download it into assets/source/<kind>/.
Usage: python fetch_commons.py images|audio
Writes assets/source/<kind>/manifest.json with title, url, license, artist for attribution."""
import json, os, sys, time, urllib.parse, urllib.request, re

API = "https://commons.wikimedia.org/w/api.php"
UA = "Perang2029ModBuilder/1.0 (offline HOI4 fan mod; media license check)"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REDO = {"space_station", "protest", "ruins"}
OK_LIC = ("public domain", "cc0", "pd-usgov", "pd")

IMAGE_QUERIES = {
    "carrier": "aircraft carrier strike group underway U.S. Navy photo",
    "destroyer": "guided-missile destroyer underway U.S. Navy photo",
    "submarine": "submarine surfaced U.S. Navy photo",
    "stealth_fighter": "F-35 Lightning II formation flight U.S. Air Force photo",
    "missile_launch": "missile launch test U.S. Navy photo",
    "rocket_launch": "rocket launch NASA",
    "space_station": "International Space Station photographed from Space Shuttle STS",
    "un_council": "United Nations Security Council meeting",
    "protest": "mass demonstration crowd Jakarta",
    "parade": "military parade soldiers marching",
    "drone": "MQ-9 Reaper drone in flight U.S. Air Force photo",
    "naval_exercise": "RIMPAC ships in formation U.S. Navy photo",
    "indonesia_navy": "Indonesian Navy ship CARAT exercise U.S. Navy photo",
    "jungle_soldiers": "soldiers jungle training exercise U.S. Army photo",
    "server_room": "data center server room",
    "artillery": "artillery firing howitzer U.S. Army photo",
    "jakarta": "Jakarta skyline",
    "parliament_id": "Gedung DPR MPR Jakarta",
    "satellite": "satellite in orbit NASA",
    "ruins": "destroyed buildings after earthquake",
}
AUDIO_QUERIES = {
    "march_stars_stripes": "Stars and Stripes Forever United States Marine Band",
    "march_semper_fidelis": "Semper Fidelis United States Marine Band",
    "march_washington_post": "Washington Post march Marine Band",
    "march_anchors": "Anchors Aweigh United States Navy Band",
    "march_liberty_bell": "Liberty Bell march Marine Band",
    "calm_gymnopedie": "Gymnopedie Musopen",
    "calm_clair": "Clair de lune Musopen",
    "calm_nocturne": "Nocturne Chopin Musopen",
    "epic_mars": "Holst Mars Bringer of War",
    "epic_ride": "Ride of the Valkyries",
    "epic_1812": "1812 Overture",
    "indonesia_raya": "Indonesia Raya",
}


def api(params):
    params = dict(params, format="json")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def search(q, kind, limit=12):
    ft = "filetype:bitmap" if kind == "images" else "filetype:audio"
    data = api({"action": "query", "generator": "search", "gsrsearch": f"{ft} {q}", "gsrnamespace": 6,
                "gsrlimit": limit, "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime",
                **({"iiurlwidth": 1200} if kind == "images" else {})})
    pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = (md.get("LicenseShortName", {}).get("value", "") + " " + md.get("License", {}).get("value", "")).lower()
        if not any(x in lic for x in OK_LIC):
            continue
        if kind == "images" and (ii.get("width", 0) < 800 or ii.get("width", 0) < ii.get("height", 1)):
            continue
        if kind == "audio" and not ii.get("mime", "").endswith("ogg"):
            continue
        artist = re.sub(r"<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120]
        out.append({"title": p["title"], "url": ii.get("thumburl") or ii.get("url"), "orig": ii.get("url"),
                    "license": md.get("LicenseShortName", {}).get("value", ""), "artist": artist,
                    "page": ii.get("descriptionurl")})
    return out


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        f.write(r.read())


def main(kind):
    queries = IMAGE_QUERIES if kind == "images" else AUDIO_QUERIES
    outdir = os.path.join(ROOT, "assets", "source", {"images": "event-pictures"}.get(kind, kind))
    os.makedirs(outdir, exist_ok=True)
    mp = os.path.join(outdir, "manifest.json")
    manifest = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    for key, q in queries.items():
        if key in manifest and key not in REDO:
            continue
        time.sleep(12)
        try:
            res = search(q, kind)
        except Exception as e:
            print("search fail", key, e); continue
        if not res:
            print("no PD result", key); continue
        r = res[0]
        ext = os.path.splitext(urllib.parse.urlparse(r["url"]).path)[1].lower() or ".bin"
        path = os.path.join(outdir, key + ext)
        try:
            download(r["url"], path)
            r["file"] = os.path.basename(path)
            manifest[key] = r
            print("ok", key, r["title"], "|", r["license"])
        except Exception as e:
            print("dl fail", key, e)
        time.sleep(4.0)
        json.dump(manifest, open(mp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump(manifest, open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "images")
