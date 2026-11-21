"""Turn downloaded public-domain photos into HOI4 event pictures (report 209x176, news 397x153).
Every p29 sprite is always defined: missing photos fall back to a vanilla picture."""
import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageOps, ImageEnhance
from ddsutil import save_dds

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
DL = os.path.join(ROOT, "assets", "source", "event-pictures")
KEYS = ["carrier", "destroyer", "submarine", "stealth_fighter", "missile_launch", "rocket_launch", "space_station",
        "un_council", "protest", "naval_exercise", "parliament_id", "satellite", "ruins", "parade", "drone",
        "indonesia_navy", "jungle_soldiers", "server_room", "artillery", "jakarta"]
FALLBACK = {"carrier": "destroyers", "destroyer": "destroyers", "submarine": "destroyers", "naval_exercise": "destroyers",
            "indonesia_navy": "destroyers", "stealth_fighter": "generic_bombers", "drone": "generic_bombers",
            "missile_launch": "generic_bombers", "rocket_launch": "physics_lab_01", "space_station": "physics_lab_01",
            "satellite": "radar_01", "server_room": "physics_lab_01", "un_council": "generic_sign_treaty1",
            "protest": "gathering_protest", "parliament_id": "generic_parliament", "ruins": "generic_ruins",
            "parade": "soldiers_parade", "jungle_soldiers": "soldiers_marching", "artillery": "soldiers_marching",
            "jakarta": "generic_parliament"}
VANILLA = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\gfx\event_pictures"


def frame(img, size, sepia=False):
    img = ImageOps.fit(img.convert("RGB"), size, Image.LANCZOS, centering=(0.5, 0.45))
    if sepia:  # news pictures in HOI4 are muted
        g = ImageOps.grayscale(img)
        img = Image.blend(img, ImageOps.colorize(g, (30, 25, 20), (235, 225, 205)), 0.55)
    return ImageEnhance.Contrast(img).enhance(1.05)


def main():
    out = os.path.join(MOD, "gfx", "event_pictures")
    os.makedirs(out, exist_ok=True)
    man = json.load(open(os.path.join(DL, "manifest.json"), encoding="utf-8")) if os.path.exists(os.path.join(DL, "manifest.json")) else {}
    lines = ["spriteTypes = {"]
    credits = []
    for k in KEYS:
        src = man.get(k, {}).get("file")
        p = os.path.join(DL, src) if src else None
        if p and os.path.exists(p):
            img = Image.open(p)
            save_dds(frame(img, (209, 176)), os.path.join(out, f"p29_report_{k}.dds"))
            save_dds(frame(img, (397, 153), sepia=True), os.path.join(out, f"p29_news_{k}.dds"))
            rep, news = f"gfx/event_pictures/p29_report_{k}.dds", f"gfx/event_pictures/p29_news_{k}.dds"
            credits.append(f"| {k} | {man[k]['title']} | {man[k]['license']} | {man[k].get('artist','')} | {man[k].get('page','')} |")
        else:
            fb = FALLBACK[k]
            rep = f"gfx/event_pictures/report_event_{fb}.dds"
            news = f"gfx/event_pictures/news_event_{fb}.dds"
            if not os.path.exists(os.path.join(VANILLA, f"news_event_{fb}.dds")):
                news = "gfx/event_pictures/news_event_generic_sign_treaty1.dds"
        lines.append(f'\tspriteType = {{ name = "GFX_report_event_p29_{k}" texturefile = "{rep}" }}')
        lines.append(f'\tspriteType = {{ name = "GFX_news_event_p29_{k}" texturefile = "{news}" }}')
    lines.append("}")
    open(os.path.join(MOD, "interface", "p29_eventpictures.gfx"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    with open(os.path.join(ROOT, "docs", "credits", "CREDITS_MEDIA.md"), "w", encoding="utf-8") as f:
        f.write("# Kredit media (Wikimedia Commons, Public Domain / CC0)\n\n| key | file | license | author | page |\n|---|---|---|---|---|\n")
        f.write("\n".join(credits) + "\n")
    print("pictures from photos:", len(credits), "of", len(KEYS))


if __name__ == "__main__":
    main()
