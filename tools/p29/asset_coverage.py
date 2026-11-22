"""Visual asset coverage report (Addendum 03 §4.6, test T10). Honest inventory of what the player sees in 2029:
which equipment / technology icons, unit models and texts are modern (provided by Perang2029) and which are
still vanilla 1936-1945 artwork.

Output: reports/validation/visual_asset_coverage.csv + summary printed.
Method: a sprite or model counts as "modern" only if Perang2029 itself defines or overrides it (same sprite name or
same texture path); localisation counts as modern if the key is overridden by a Perang2029 file.
"""
import csv
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import GAME, MOD, REPORTS  # noqa: E402


def sprites(root):
    out = {}
    for f in glob.glob(os.path.join(root, "interface", "**", "*.gfx"), recursive=True):
        s = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)"?\s*texture[Ff]ile\s*=\s*"([^"]+)"', s):
            out[m.group(1)] = m.group(2).replace("\\", "/").lower()
    return out


def files(root, sub, ext):
    return {os.path.relpath(p, root).replace("\\", "/").lower() for p in glob.glob(os.path.join(root, sub, "**", f"*{ext}"), recursive=True)}


def loc_keys(root):
    keys = set()
    for f in glob.glob(os.path.join(root, "localisation", "**", "*.yml"), recursive=True):
        for line in open(f, encoding="utf-8-sig", errors="replace"):
            m = re.match(r"^\s*([A-Za-z0-9_\.]+):\d*\s*\"", line)
            if m:
                keys.add(m.group(1))
    return keys


def main():
    vs, ms = sprites(GAME), sprites(MOD)
    mod_tex = files(MOD, "gfx", ".dds") | files(MOD, "gfx", ".tga") | files(MOD, "gfx", ".png")
    mod_loc = loc_keys(MOD)
    eq = set()
    for f in glob.glob(os.path.join(GAME, "common", "units", "equipment", "*.txt")):
        eq |= set(re.findall(r"\n\t([a-z0-9_]+)\s*=\s*\{", open(f, encoding="utf-8-sig", errors="replace").read()))
    tech = set()
    for f in glob.glob(os.path.join(GAME, "common", "technologies", "*.txt")):
        tech |= set(re.findall(r"\n\t([a-z0-9_]+)\s*=\s*\{", open(f, encoding="utf-8-sig", errors="replace").read()))
    rows = []

    def icon_status(name):
        if name in ms:
            return "modern (Perang2029 sprite)"
        t = vs.get(name)
        if t and t in mod_tex:
            return "modern (texture overridden)"
        return "VANILLA" if t else "no sprite"

    for e in sorted(eq):
        cands = [f"GFX_{e}_medium", f"GFX_{e}_icon_medium"]
        name = next((c for c in cands if c in vs or c in ms), cands[0])
        rows.append(("equipment_icon", e, icon_status(name), "modern" if e in mod_loc else "vanilla text"))
    for t in sorted(tech):
        name = f"GFX_{t}_medium"
        rows.append(("technology_icon", t, icon_status(name), "modern" if t in mod_loc else "vanilla text"))
    ent_v = files(GAME, "gfx/entities", ".asset") | files(GAME, "gfx/entities", ".gfx")
    ent_m = files(MOD, "gfx/entities", ".asset") | files(MOD, "gfx/entities", ".gfx")
    rows.append(("unit_3d_models", "gfx/entities", f"{len(ent_m)} of {len(ent_v)} entity files overridden", "-"))
    for kind in ("loadingscreens", "event_pictures", "leaders", "flags"):
        rows.append((kind, f"gfx/{kind}", f"{len(files(MOD, 'gfx/' + kind, '.dds') | files(MOD, 'gfx/' + kind, '.tga'))} Perang2029 files", "-"))
    os.makedirs(os.path.join(REPORTS, "validation"), exist_ok=True)
    with open(os.path.join(REPORTS, "validation", "visual_asset_coverage.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kind", "key", "artwork", "text"])
        w.writerows(rows)
    for kind in ("equipment_icon", "technology_icon"):
        sub = [r for r in rows if r[0] == kind]
        van = sum(r[2] == "VANILLA" for r in sub)
        mod = sum(r[2].startswith("modern") for r in sub)
        txt = sum(r[3] == "modern" for r in sub)
        print(f"{kind}: {len(sub)} keys | artwork modern {mod}, VANILLA {van}, no sprite {len(sub) - van - mod} | modern text {txt}")
    for r in rows:
        if r[0] in ("unit_3d_models", "loadingscreens", "event_pictures", "leaders", "flags"):
            print(f"{r[0]}: {r[2]}")


if __name__ == "__main__":
    main()


def medium_sprite_census():
    """All *_medium icon sprites (equipment, archetypes, technologies, country variants) in vanilla vs Perang2029."""
    vs, ms = sprites(GAME), sprites(MOD)
    mod_tex = files(MOD, "gfx", ".dds") | files(MOD, "gfx", ".tga")
    v = {k: t for k, t in vs.items() if k.endswith("_medium")}
    over = sum(1 for k, t in v.items() if k in ms or t in mod_tex)
    print(f"all *_medium icon sprites: vanilla {len(v)}, overridden by Perang2029 {over}")


if __name__ == "__main__":
    medium_sprite_census()
