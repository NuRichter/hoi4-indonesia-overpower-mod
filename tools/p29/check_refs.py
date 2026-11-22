"""Reference check: every faction template used by create_faction_from_template must be defined (mod or vanilla).
Added after a 2026-11-22 regression in which a generator overwrote the file holding the NATO template
(error.log: "Not a valid value: faction_template_p29_nato"). Exit code 1 on missing definitions."""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import GAME, MOD  # noqa: E402


def defined(root):
    out = set()
    for f in glob.glob(os.path.join(root, "common", "factions", "templates", "*.txt")):
        out |= set(re.findall(r"^([A-Za-z0-9_]+)\s*=\s*\{", open(f, encoding="utf-8-sig", errors="replace").read(), re.M))
    return out


def main():
    have = defined(GAME) | defined(MOD)
    used = {}
    for f in glob.glob(os.path.join(MOD, "**", "*.txt"), recursive=True):
        s = open(f, encoding="utf-8-sig", errors="replace").read()
        for m in re.finditer(r"create_faction_from_template\s*=\s*(?:\{\s*template\s*=\s*)?([A-Za-z0-9_]+)", s):
            used.setdefault(m.group(1), os.path.relpath(f, MOD))
    missing = {k: v for k, v in used.items() if k not in have}
    print(f"faction templates used {len(used)}, missing {len(missing)}")
    for k, v in missing.items():
        print("  MISSING", k, "used in", v)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
