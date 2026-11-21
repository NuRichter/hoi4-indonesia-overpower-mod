"""Real-world 2026 heads of government as country leaders (portraits: Wikimedia Commons, free licenses).
Run AFTER build_countries.py (it patches the generated history files)."""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageOps
from ddsutil import save_dds
from fetch_leaders import LEADERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
DL = os.path.join(ROOT, "assets", "source", "leaders")
RETIRE_2029 = {"USA", "FRA"}   # masa jabatan berakhir sebelum 2029 (pemilu AS 2028, Prancis 2027)


def main():
    man = json.load(open(os.path.join(DL, "manifest.json"), encoding="utf-8"))
    gfx = ["spriteTypes = {"]
    chars = ["characters = {"]
    loc = ["l_english:"]
    credits = ["# Kredit potret pemimpin dunia (Wikimedia Commons)", "", "| tokoh | file | lisensi | pembuat | halaman |", "|---|---|---|---|---|"]
    os.makedirs(os.path.join(MOD, "gfx", "leaders", "P29"), exist_ok=True)
    hist = os.path.join(MOD, "history", "countries")
    done = 0
    for tag, m in man.items():
        cid, name, ideo = m["id"], m["name"], m["ideology"]
        img = Image.open(os.path.join(DL, m["file"])).convert("RGB")
        por = ImageOps.fit(img, (156, 210), Image.LANCZOS, centering=(0.5, 0.3))
        save_dds(por, os.path.join(MOD, "gfx", "leaders", "P29", f"{cid}.dds"))
        save_dds(ImageOps.fit(img, (65, 67), Image.LANCZOS, centering=(0.5, 0.3)), os.path.join(MOD, "gfx", "leaders", "P29", f"{cid}_small.dds"))
        gfx.append(f'\tspriteType = {{ name = "GFX_portrait_{cid}" texturefile = "gfx/leaders/P29/{cid}.dds" }}')
        gfx.append(f'\tspriteType = {{ name = "GFX_idea_{cid}" texturefile = "gfx/leaders/P29/{cid}_small.dds" }}')
        chars.append(f"""\t{cid} = {{
\t\tname = {cid}
\t\tportraits = {{ civilian = {{ large = GFX_portrait_{cid} small = GFX_idea_{cid} }} }}
\t\tcountry_leader = {{ ideology = {ideo} expire = "2100.1.1.1" id = -1 }}
\t}}""")
        loc.append(f' {cid}: "{name}"')
        credits.append(f"| {name} | {m['title']} | {m['license']} | {m['artist']} | {m['page']} |")
        # patch history: recruit before the 2029 block; retire in 2029 where the term has ended
        fn = next((f for f in os.listdir(hist) if f.startswith(tag + " ") or f.startswith(tag + "-")), None)
        if not fn:
            continue
        p = os.path.join(hist, fn)
        s = open(p, encoding="utf-8").read()
        if f"recruit_character = {cid}" not in s:
            s = s.replace("\nset_politics = {", f"\nrecruit_character = {cid}\nset_politics = {{", 1)
            if tag in RETIRE_2029 and "2029.1.1 = {" in s:
                s = s.replace("2029.1.1 = {", f"2029.1.1 = {{\n\tretire_character = {cid}", 1)
            open(p, "w", encoding="utf-8").write(s)
            done += 1
    gfx.append("}")
    chars.append("}")
    open(os.path.join(MOD, "interface", "p29_leaders.gfx"), "w", encoding="utf-8").write("\n".join(gfx) + "\n")
    open(os.path.join(MOD, "common", "characters", "p29_world_leaders.txt"), "w", encoding="utf-8").write("\n".join(chars) + "\n")
    open(os.path.join(MOD, "localisation", "english", "p29_leaders_l_english.yml"), "w", encoding="utf-8-sig").write("\n".join(loc) + "\n")
    open(os.path.join(ROOT, "docs", "credits", "CREDITS_LEADERS.md"), "w", encoding="utf-8").write("\n".join(credits) + "\n")
    print("leaders:", len(man), "history patched:", done)


if __name__ == "__main__":
    main()
