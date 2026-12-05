"""Register the mod with Hearts of Iron IV so it shows up in the Paradox launcher.

Writes Documents/Paradox Interactive/Hearts of Iron IV/mod/perang2029.mod, pointing at the Perang2029 folder of
this checkout. Safe to run again at any time; the spectator launchers call it on every start.

Usage: tools/.venv/Scripts/python.exe tools/p29/install.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import MOD, USER  # noqa: E402

DESCRIPTOR = os.path.join(USER, "mod", "perang2029.mod")


def register_mod():
    """Return True when the descriptor had to be written or updated."""
    with open(os.path.join(MOD, "descriptor.mod"), encoding="utf-8") as f:
        body = f.read().rstrip() + "\n"
    wanted = body + f'path="{MOD.replace(os.sep, "/")}"\n'
    current = None
    if os.path.exists(DESCRIPTOR):
        with open(DESCRIPTOR, encoding="utf-8", errors="replace") as f:
            current = f.read()
    if current == wanted:
        return False
    os.makedirs(os.path.dirname(DESCRIPTOR), exist_ok=True)
    with open(DESCRIPTOR, "w", encoding="utf-8", newline="\n") as f:
        f.write(wanted)
    return True


if __name__ == "__main__":
    changed = register_mod()
    print(("registered" if changed else "already registered") + f": {DESCRIPTOR}")
    print("Enable 'Perang 2029: Bangkitnya Nusantara' in the Paradox launcher playset, or use the spectator .bat files.")
