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

CASES["E_total_war_3y"] = Case("E_total_war_3y", bookmark="PERANG", days=1100, timeout=4 * 3600,
                               hook=WAR_ON_INS.replace("{{", "{").replace("}}", "}"))
for _doc, _nm in ((0, "seimbang"), (1, "laut"), (5, "mobilisasi_total")):   # legacy doctrine ids (p29_war_economy.txt)
    CASES[f"P_production_{_nm}_1y"] = Case(f"P_production_{_nm}_1y", bookmark="PERANG", days=365, timeout=4000,
                                           hook=WAR_ON_INS.replace("{{", "{").replace("}}", "}")
                                           + f"\n\t\t\t\tINS = {{ set_variable = {{ p29_prod_doctrine = {_doc} }} set_country_flag = p29_doctrine_locked }}\n")


def _issue007_overlay():
    """Experiment: INS generals with skills capped at 4 and no starting traits (overlay copy of the characters file)."""
    import re as _re
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                     "Perang2029", "common", "characters", "p29_INS_characters.txt")
    s = open(p, encoding="utf-8").read()
    s = _re.sub(r"(skill\s*=\s*)([5-9])", r"\g<1>4", s)
    s = _re.sub(r"\n\s*traits\s*=\s*\{[^}]*\}", "", s)
    return {"common/characters/p29_INS_characters.txt": s}


CASES["X_issue007_baseline_5d"] = Case("X_issue007_baseline_5d", bookmark="PERANG", days=5, timeout=400,
                                       out_dir=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "reports", "debug"))
CASES["X_issue007_capped_5d"] = Case("X_issue007_capped_5d", bookmark="PERANG", days=5, timeout=400,
                                     out_dir=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "reports", "debug"),
                                     extra_files=_issue007_overlay())


# ---- Breakthrough matrix (ADR-012; user 2026-11-22 "uji engine dengan berbagai skenario breakthrough") ----------
# Same coalition war (USA declares war, allies follow), 1 year; only the engine limits differ.
#   BT0 vanilla limits (the 25 breakthrough defines reset to vanilla, mothership landings off) = control
#   BT1 breakthrough package as built
#   BT2 extreme limits (stress test: is the engine still stable/fast with far larger AI armies and invasions?)
def _bt_overlay(mode):
    import re as _re
    from p29 import gen_engine_rules as _g
    from p29.paths import GAME as _GAME
    src = open(os.path.join(_GAME, "common", "defines", "00_defines.lua"), encoding="utf-8-sig", errors="replace").read()
    starts = [(m.start(), m.group(1)) for m in _re.finditer(r"^(N[A-Za-z]+) = \{", src, _re.M)]
    bounds = {n: (s, starts[i + 1][0] if i + 1 < len(starts) else len(src)) for i, (s, n) in enumerate(starts)}
    extreme = {"WANTED_UNITS_MAX_WANTED_CAP": "5000", "WANTED_UNITS_MIN_DEFENCE_FACTOR": "0.1", "NAVAL_INVASION_PLAN_CAP": "50",
               "BASE_NAVAL_INVASION_DIVISION_CAP": "200", "NAVAL_INVASION_PREPARE_DAYS": "10", "MAX_UNITS_FACTOR_INVASION_ORDER": "6.0",
               "DESIRED_UNITS_FACTOR_INVASION_ORDER": "6.0", "INVASION_COASTAL_PROVS_PER_ORDER": "4", "MAX_DISTANCE_NAVAL_INVASION": "2000.0",
               "AREA_DEFENSE_IMPORTANCE_FACTOR": "0.3", "MAX_UNITS_FACTOR_FRONT_ORDER": "4.0", "AIFC_MAX_NR_FRONTS": "60",
               "CORPS_COMMANDER_DIVISIONS_CAP": "96", "FIELD_MARSHAL_DIVISIONS_CAP": "96", "FIELD_MARSHAL_ARMIES_CAP": "20"}
    L = [f"-- P29 breakthrough matrix overlay: {mode}"]
    for ns, key, val, _why in _g.BREAKTHROUGH:
        a, b = bounds[ns]
        van = _re.search(r"^\s*%s\s*=\s*([^,\n]+)," % key, src[a:b], _re.M).group(1).strip()
        v = van if mode == "vanilla" else extreme.get(key, val)
        L.append(f"NDefines.{ns}.{key} = {v}")
    files = {"common/defines/zzz_p29_bt_matrix.lua": "\n".join(L) + "\n"}
    if mode == "vanilla":   # control: no scripted mothership landings either
        files["common/scripted_effects/p29_campaign_effects.txt"] = "p29_campaign_monthly = { set_variable = { p29_cmp_phase = 0 } }\n"
    return files


_WAR = WAR_ON_INS.replace("{{", "{").replace("}}", "}")
CASES["BT0_vanilla_limits_1y"] = Case("BT0_vanilla_limits_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR,
                                      extra_files=_bt_overlay("vanilla"))
CASES["BT1_breakthrough_1y"] = Case("BT1_breakthrough_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR)
def _bt3_overlay():
    from p29 import gen_engine_rules as _g
    return {"common/defines/zzz_p29_bt_matrix.lua":
            "-- P29 breakthrough matrix overlay: computing back-end tuning (ADR-015)\n"
            + "\n".join(f"NDefines.{ns}.{key} = {val}" for ns, key, val, _w in _g.BACKEND) + "\n"}


# BT3 = BT1 + computing back-end tuning (AI/system update frequencies, HIGH process priority, GPU preference, vsync off)
CASES["BT3_backend_1y"] = Case("BT3_backend_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR,
                               extra_files=_bt3_overlay(), backend=True)
# V1 = full build after the matrix (breakthrough + back-end defines in the mod, raids fix, Neo Nusantara, commanders)
CASES["V1_full_coalition_1y"] = Case("V1_full_coalition_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR, backend=True)
# V2 = V1 with Haiti as the hands-off host (does hosting Indonesia switch off part of its AI planning?)
CASES["V2_host_haiti_1y"] = Case("V2_host_haiti_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR, backend=True,
                                 extra_files={"common/defines/zzz_p29_host.lua": 'NDefines.NGame.HANDS_OFF_START_TAG = "HAI"\n'})
# V3 = Addendum 03 baseline: native expeditionary warfare (staging, buffers, Garuda doctrine), host HAI, commanders
CASES["V3_native_full_1y"] = Case("V3_native_full_1y", bookmark="PERANG", days=365, timeout=4000, hook=_WAR, backend=True)
# W04 = several simultaneous overseas campaigns against a FIXED Indo-Pacific coalition (comparable between runs:
# V3 showed that the AI-chosen coalition varies by run). Two repeats measure the run-to-run spread.
FIXED_COALITION = "".join(
    f"\n\t\t\t\t{t} = {{ declare_war_on = {{ target = INS type = topple_government }} }}" for t in ("USA", "AST", "JAP", "KOR", "PHI", "NZL", "FOR")
) + '\n\t\t\t\tlog = "P29_TEST hook: fixed Indo-Pacific coalition declared war on INS"\n'
for _r in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j"):   # i/j = full mothership (ADR-019)   # a/b = before the invasion-gate defines, c/d = after, e/f = + home-defence weights, no buffers, more marines
    CASES[f"W04_fixed_coalition_1y_{_r}"] = Case(f"W04_fixed_coalition_1y_{_r}", bookmark="PERANG", days=365, timeout=4000,
                                                 hook=FIXED_COALITION, backend=True)
# T01 = no forced war: does the AI build tension, open crises and launch Operasi Ketegasan by itself? (ADR-020)
CASES["T01_tension_peace_2y"] = Case("T01_tension_peace_2y", bookmark="PERANG", days=730, timeout=6000, backend=True)
CASES["T02_pact_vs_everyone_2y"] = Case("T02_pact_vs_everyone_2y", bookmark="PERANG", days=730, timeout=6000, backend=True)
CASES["BT2_extreme_1y"] = Case("BT2_extreme_1y", bookmark="PERANG", days=365, timeout=5000, hook=_WAR,
                               extra_files=_bt_overlay("extreme"))


if __name__ == "__main__":
    if "--list" in sys.argv:
        print("\n".join(CASES))
        sys.exit(0)
    for n in sys.argv[1:]:
        run_case(CASES[n])

