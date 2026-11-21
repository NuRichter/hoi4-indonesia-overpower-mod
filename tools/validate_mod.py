"""Static validator for the Perang 2029 mod: braces, modifiers, localisation, GFX, variants, sub-units."""
import os, re, sys, json, collections
sys.path.insert(0, os.path.dirname(__file__))
import pdx

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
DOCS = json.load(open(os.path.join(ROOT, "data", "engine", "script_docs.json")))
MODIFIERS = set(DOCS["modifiers"])
problems = collections.defaultdict(list)


def files(base, exts):
    for r, _, fs in os.walk(base):
        for f in fs:
            if f.lower().endswith(exts):
                yield os.path.join(r, f)


# ---------------- braces ----------------
VANILLA_COPIES = set(os.listdir(r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\events"))
for p in files(MOD, (".txt", ".gfx", ".mod")):
    if os.path.basename(p) in VANILLA_COPIES and os.sep + "events" + os.sep in p:
        continue
    s = re.sub(r"#[^\n]*", "", re.sub(r'"[^"]*"', '""', open(p, encoding="utf-8-sig", errors="replace").read()))
    if s.count("{") != s.count("}"):
        problems["braces"].append(f"{os.path.relpath(p, MOD)}: {{={s.count('{')} }}={s.count('}')}")

# ---------------- localisation ----------------
loc = {}
rx = re.compile(r'^\s*([\w\.\-]+):\d*\s*"(.*)"\s*$')
for base in (os.path.join(G, "localisation", "english"), os.path.join(MOD, "localisation", "english")):
    for p in files(base, (".yml",)):
        if base.startswith(MOD) and not open(p, "rb").read(3) == b"\xef\xbb\xbf":
            problems["bom"].append(p)
        for line in open(p, encoding="utf-8-sig", errors="replace"):
            m = rx.match(line)
            if m:
                loc[m.group(1)] = m.group(2)


def need_loc(k, where):
    if k not in loc:
        problems["loc"].append(f"{k}  ({where})")


# ---------------- sprites ----------------
sprites = set()
for base in (os.path.join(G, "interface"), os.path.join(MOD, "interface")):
    for p in files(base, (".gfx",)):
        sprites |= set(re.findall(r'name\s*=\s*"?(GFX_[A-Za-z0-9_\-]+)"?', open(p, encoding="utf-8-sig", errors="replace").read()))


def need_sprite(s, where):
    if s not in sprites:
        problems["gfx"].append(f"{s}  ({where})")


# ---------------- modifiers ----------------
DYN = re.compile(r"^(production_speed_\w+_factor|\w+_cost_factor|experience_gain_\w+)$")
def check_mod_block(block, where):
    for k, op, v in block:
        if k is None or isinstance(v, list):
            continue
        if k not in MODIFIERS and not DYN.match(k):
            problems["modifier"].append(f"{k}  ({where})")

for p in files(os.path.join(MOD, "common", "ideas"), (".txt",)):
    if not os.path.basename(p).startswith("p29"):
        continue
    ideas = pdx.get(pdx.read(p), "ideas", [])
    for cat, _, cblock in ideas:
        for name, _, idea in cblock:
            if not isinstance(idea, list):
                continue
            need_loc(name, "idea")
            pic = pdx.get(idea, "picture")
            if pic:
                need_sprite("GFX_idea_" + pic, f"idea {name}")
            m = pdx.get(idea, "modifier")
            if m:
                check_mod_block(m, f"idea {name}")
for p in files(os.path.join(MOD, "common", "country_leader"), (".txt",)):
    for name, _, t in pdx.get(pdx.read(p), "leader_traits", []):
        need_loc(name, "trait")
        check_mod_block([x for x in t if x[0] not in ("random", "sprite", "ai_will_do")], f"trait {name}")

# ---------------- focus ----------------
focus_ids = set()
for p in files(os.path.join(MOD, "common", "national_focus"), (".txt",)):
    tree = pdx.get(pdx.read(p), "focus_tree", [])
    for k, _, f in tree:
        if k == "focus":
            fid = pdx.get(f, "id"); focus_ids.add(fid)
            need_loc(fid, "focus"); need_loc(fid + "_desc", "focus desc")
            need_sprite(pdx.get(f, "icon"), f"focus {fid}")
for p in files(os.path.join(MOD, "common", "national_focus"), (".txt",)):
    for ref in re.findall(r"focus = (P29_\w+)", open(p, encoding="utf-8").read()):
        if ref not in focus_ids:
            problems["focus_ref"].append(ref)
for p in files(MOD, (".txt",)):
    for ref in re.findall(r"(?:has_completed_focus|complete_national_focus) = (P29_\w+)", open(p, encoding="utf-8-sig").read()):
        if ref not in focus_ids:
            problems["focus_ref"].append(f"{ref} in {os.path.basename(p)}")

# ---------------- decisions ----------------
for p in files(os.path.join(MOD, "common", "decisions"), (".txt",)):
    items = pdx.read(p)
    is_cat = "categories" in p
    for cat, _, block in items:
        if not isinstance(block, list):
            continue
        need_loc(cat, "decision category" if is_cat else "decision category ref")
        if is_cat:
            ic = pdx.get(block, "icon")
            need_sprite(ic if ic.startswith("GFX_") else "GFX_decision_category_" + ic, cat)
            continue
        for name, _, d in block:
            if isinstance(d, list):
                need_loc(name, "decision")
                ic = pdx.get(d, "icon")
                if ic:
                    need_sprite(ic if ic.startswith("GFX_") else "GFX_decision_" + ic, name)

# ---------------- events ----------------
for p in files(os.path.join(MOD, "events"), (".txt",)):
    if not os.path.basename(p).startswith("p29"):
        continue
    for k, _, ev in pdx.read(p):
        if not isinstance(ev, list):
            continue
        if pdx.get(ev, "hidden") == "yes":
            continue
        need_loc(pdx.get(ev, "title"), "event title"); need_loc(pdx.get(ev, "desc"), "event desc")
        need_sprite(pdx.get(ev, "picture"), pdx.get(ev, "id"))
        for opt in pdx.get_all(ev, "option"):
            need_loc(pdx.get(opt, "name"), "event option")
event_ids = set()
for p in files(os.path.join(MOD, "events"), (".txt",)):
    if not os.path.basename(p).startswith("p29"):
        continue
    event_ids |= set(re.findall(r"\bid = (p29_\w+\.\d+)", open(p, encoding="utf-8").read()))
for p in files(MOD, (".txt",)):
    for ref in re.findall(r"(?:country_event|news_event) = \{ id = (p29_\w+\.\d+)", open(p, encoding="utf-8-sig").read()):
        if ref not in event_ids:
            problems["event_ref"].append(f"{ref} in {os.path.basename(p)}")

# ---------------- characters ----------------
chars = set()
for p in files(os.path.join(MOD, "common", "characters"), (".txt",)):
    for name, _, c in pdx.get(pdx.read(p), "characters", []):
        chars.add(name); need_loc(name, "character")
        for role in ("portraits",):
            for _, _, kind in pdx.get(c, "portraits", []):
                for _, _, spr in kind:
                    spr = pdx.unq(spr)
                    if spr.startswith("GFX_"):
                        need_sprite(spr, name)
                    elif not os.path.exists(os.path.join(MOD, spr)) and not os.path.exists(os.path.join(G, spr)):
                        problems["gfx"].append(f"missing file {spr}")
for p in files(os.path.join(MOD, "history", "countries"), (".txt",)):
    for ref in re.findall(r"recruit_character = (\w+)", open(p, encoding="utf-8").read()):
        if ref not in chars:
            problems["character_ref"].append(ref)

# ---------------- variants vs OOB ----------------
created = set()
for p in files(os.path.join(MOD, "common", "scripted_effects"), (".txt",)):
    created |= set(re.findall(r'name = "([^"]+)"', open(p, encoding="utf-8").read()))
for p in files(os.path.join(MOD, "history", "units"), (".txt",)):
    for v in set(re.findall(r'version_name = "([^"]+)"', open(p, encoding="utf-8").read())):
        if v not in created:
            problems["variant"].append(f"{v} in {os.path.basename(p)}")
for p in files(os.path.join(MOD, "common"), (".txt",)):
    for v in set(re.findall(r'(?:equipment_variant|variant_name) = "([^"]+)"', open(p, encoding="utf-8").read())):
        if v not in created:
            problems["variant"].append(f"{v} in {os.path.basename(p)}")

# ---------------- sub-units in templates ----------------
subunits = set()
for base in (os.path.join(G, "common", "units"), os.path.join(MOD, "common", "units")):
    for p in os.listdir(base):
        if p.endswith(".txt"):
            subunits |= {k for k, _, v in pdx.get(pdx.read(os.path.join(base, p)), "sub_units", []) if isinstance(v, list)}
for p in files(os.path.join(MOD, "history", "units"), (".txt",)):
    for k, _, t in pdx.read(p):
        if k == "division_template":
            for sect in ("regiments", "support"):
                for u, _, _ in pdx.get(t, sect, []):
                    if u not in subunits:
                        problems["subunit"].append(f"{u} in {os.path.basename(p)}")
            break

# ---------------- misc loc ----------------
for k in ("P29_BOOKMARK_REVOLUSI_NAME", "P29_BOOKMARK_PERANG_NAME", "technocratic_monarchy", "P29_NATO",
          "P29_PAKTA_NUSANTARA", "p29_drone_company", "p29_drone_equipment_1", "NKO", "NKO_communism"):
    need_loc(k, "misc")
for p in files(os.path.join(MOD, "common", "opinion_modifiers"), (".txt",)):
    for k, _, v in pdx.get(pdx.read(p), "opinion_modifiers", []):
        need_loc(k, "opinion")

total = 0
for cat, lst in problems.items():
    uniq = sorted(set(lst))
    total += len(uniq)
    print(f"== {cat}: {len(uniq)}")
    for x in uniq[:40]:
        print("   ", x)
print("TOTAL PROBLEMS:", total)
