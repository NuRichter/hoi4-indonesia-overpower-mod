"""Extract valid effect/trigger/modifier names from the game's bundled v1.20 documentation."""
import re, json, os, sys

D = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\documentation"
REF = os.path.join(os.path.dirname(__file__), "..", "data", "engine")
out = {}
for kind, f in [("modifiers", "modifiers_documentation.md"), ("effects", "effects_documentation.md"),
                ("triggers", "triggers_documentation.md")]:
    text = open(os.path.join(D, f), encoding="utf-8").read()
    names = set(re.findall(r"^## ([A-Za-z0-9_@\-]+)\s*$", text, re.M))
    names.discard("Table")
    out[kind] = sorted(names)
    print(kind, len(names))
json.dump(out, open(os.path.join(REF, "script_docs.json"), "w"))

if len(sys.argv) > 1:
    m = set(out["modifiers"])
    for c in open(sys.argv[1]).read().split():
        if c not in m:
            print("MISSING modifier:", c)
