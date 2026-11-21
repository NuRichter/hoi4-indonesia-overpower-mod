"""Named in-game test cases (grows into the Operation Garuda test matrix).
Usage: tools/.venv/Scripts/python.exe tools/p29/run_tests.py CASE [CASE ...]   |  --list"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.harness import Case, run_case  # noqa: E402

WAR_ON_INS = """
				USA = {{ declare_war_on = {{ target = INS type = topple_government }} }}
				log = "P29_TEST hook: USA declared war on INS"
"""

CASES = {
    "D_real_2026_60d": Case("D_real_2026_60d", bookmark="REVOLUSI", days=60),
    "D_real_2029_60d": Case("D_real_2029_60d", bookmark="PERANG", days=60),
    "D_real_2029_war_120d": Case("D_real_2029_war_120d", bookmark="PERANG", days=120, timeout=1800,
                                 hook=WAR_ON_INS.replace("{{", "{").replace("}}", "}")),
    "D_real_2029_1y": Case("D_real_2029_1y", bookmark="PERANG", days=365, timeout=3600),
    # Addendum 02 matrix (subset runnable now)
    "M02_coalition_war_1y": Case("M02_coalition_war_1y", bookmark="PERANG", days=365, timeout=4000,
                                 hook=WAR_ON_INS.replace("{{", "{").replace("}}", "}")),
    "G05_peace_2029_1y": Case("G05_peace_2029_1y", bookmark="PERANG", days=365, timeout=4000),
    "G01_single_attacker_180d": Case("G01_single_attacker_180d", bookmark="PERANG", days=180, timeout=2400,
                                     hook="""
				AST = { declare_war_on = { target = INS type = topple_government } }
				log = "P29_TEST hook: AST declared war on INS"
"""),
    "M02_coalition_war_180d": Case("M02_coalition_war_180d", bookmark="PERANG", days=180, timeout=2400,
                                   hook=WAR_ON_INS.replace("{{", "{").replace("}}", "}")),
}

if __name__ == "__main__":
    if "--list" in sys.argv:
        print("\n".join(CASES))
        sys.exit(0)
    for n in sys.argv[1:]:
        run_case(CASES[n])
