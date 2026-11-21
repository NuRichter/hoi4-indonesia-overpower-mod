"""Milestone A baseline runs: vanilla (no mods) vs current mod, both bookmarks.
Usage: tools/.venv/Scripts/python.exe tools/p29/run_baseline.py [case ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.harness import Case, run_case  # noqa: E402
from p29.paths import REPORTS  # noqa: E402

OUT = os.path.join(REPORTS, "baseline")
CASES = {
    "vanilla_1936": Case("vanilla_1936", bookmark=None, mods=(), start_tag="GER", days=60, out_dir=OUT, monthly_probe=False),
    "mod_revolusi_2026": Case("mod_revolusi_2026", bookmark="REVOLUSI", days=60, out_dir=OUT),
    "mod_perang_2029": Case("mod_perang_2029", bookmark="PERANG", days=60, out_dir=OUT),
}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(CASES):
        run_case(CASES[n])
