"""Download freely licensed official portraits of 2026 world leaders (Wikimedia Commons thumbnails)."""
import json, os, sys, time, urllib.parse, urllib.request, re

API = "https://commons.wikimedia.org/w/api.php"
UA = "Perang2029ModBuilder/1.0 (offline HOI4 fan mod; portrait license check)"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "source", "leaders")
OK = ("public domain", "cc0", "cc by", "cc-by", "pd")

LEADERS = {  # tag: (character id, display name, ideology sub-type, search query)
    "USA": ("USA_donald_trump", "Donald Trump", "conservatism", "Donald Trump official presidential portrait 2025"),
    "PRC": ("PRC_xi_jinping", "Xi Jinping", "marxism", "Xi Jinping portrait kremlin"),
    "SOV": ("SOV_vladimir_putin", "Vladimir Putin", "despotism", "Vladimir Putin official portrait kremlin"),
    "RAJ": ("RAJ_narendra_modi", "Narendra Modi", "conservatism", "Narendra Modi 2024 portrait"),
    "JAP": ("JAP_sanae_takaichi", "Sanae Takaichi", "conservatism", "Sanae Takaichi portrait"),
    "KOR": ("KOR_lee_jae_myung", "Lee Jae-myung", "liberalism", "Lee Jae-myung official portrait"),
    "NKO": ("NKO_kim_jong_un", "Kim Jong Un", "stalinism", "Kim Jong-un portrait kremlin"),
    "FOR": ("FOR_lai_ching_te", "Lai Ching-te", "liberalism", "Lai Ching-te 2024 portrait"),
    "AST": ("AST_anthony_albanese", "Anthony Albanese", "socialism", "Anthony Albanese portrait"),
    "MAL": ("MAL_anwar_ibrahim", "Anwar Ibrahim", "liberalism", "Anwar Ibrahim official portrait"),
    "SNG": ("SNG_lawrence_wong", "Lawrence Wong", "conservatism", "Lawrence Wong portrait"),
    "PHI": ("PHI_bongbong_marcos", "Ferdinand Marcos Jr.", "conservatism", "Bongbong Marcos official portrait"),
    "SIA": ("SIA_anutin_charnvirakul", "Anutin Charnvirakul", "conservatism", "Anutin Charnvirakul"),
    "FRA": ("FRA_emmanuel_macron", "Emmanuel Macron", "liberalism", "Emmanuel Macron official portrait"),
    "GER": ("GER_friedrich_merz", "Friedrich Merz", "conservatism", "Friedrich Merz portrait"),
    "TUR": ("TUR_recep_tayyip_erdogan", "Recep Tayyip Erdoğan", "oligarchism", "Recep Tayyip Erdogan portrait kremlin"),
    "UKR": ("UKR_volodymyr_zelenskyy", "Volodymyr Zelenskyy", "liberalism", "Volodymyr Zelensky official portrait"),
}


def api(params):
    url = API + "?" + urllib.parse.urlencode(dict(params, format="json"))
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as r:
        return json.loads(r.read().decode())


def main():
    os.makedirs(OUT, exist_ok=True)
    mp = os.path.join(OUT, "manifest.json")
    man = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
    for tag, (cid, name, ideo, q) in LEADERS.items():
        if tag in man:
            continue
        time.sleep(10)
        try:
            data = api({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6,
                        "gsrlimit": 10, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 400})
        except Exception as e:
            print("search fail", tag, e); continue
        pages = sorted((data.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 99))
        pick = None
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]
            md = ii.get("extmetadata", {})
            lic = md.get("LicenseShortName", {}).get("value", "")
            if not any(x in lic.lower() for x in OK):
                continue
            if ii.get("height", 0) < ii.get("width", 1) * 0.9:   # want portrait orientation
                continue
            pick = (p["title"], ii.get("thumburl"), lic, re.sub(r"<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120], ii.get("descriptionurl"))
            break
        if not pick:
            print("no portrait", tag); continue
        dst = os.path.join(OUT, f"{tag}.jpg")
        try:
            with urllib.request.urlopen(urllib.request.Request(pick[1], headers={"User-Agent": UA}), timeout=60) as r:
                open(dst, "wb").write(r.read())
        except Exception as e:
            print("dl fail", tag, e); continue
        man[tag] = dict(id=cid, name=name, ideology=ideo, title=pick[0], license=pick[2], artist=pick[3], page=pick[4], file=f"{tag}.jpg")
        json.dump(man, open(mp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print("ok", tag, pick[0][:70], "|", pick[2])


if __name__ == "__main__":
    main()
