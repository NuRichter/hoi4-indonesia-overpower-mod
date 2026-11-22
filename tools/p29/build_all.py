"""Authoritative runtime build pipeline (replaces the manual order in the old README).

Usage: tools/.venv/Scripts/python.exe tools/p29/build_all.py [--data]
  --data  also rebuild the world database from raw sources first (extract_all, build_world_db, geo_engine)

Steps run with the interpreter of this venv; legacy scripts run from tools/ as before. Stops on first failure.
"""
import os
import subprocess
import sys
import time

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable

DATA_STEPS = [("p29/extract_all.py", "extract raw sources"), ("p29/build_world_db.py", "world database (layer A)")]
STEPS = [
    ("analyze_equipment.py", "engine reference: equipment/tech index"),
    ("extract_docs.py", "engine reference: script docs"),
    ("p29/engine_map.py", "engine compatibility layer (targets 2026/2029)"),
    ("build_world.py", "states: population, factories, resources (real units), infrastructure"),
    ("p29/gen_countries.py", "country histories + OOB 1:1 (all except INS)"),
    ("build_world.py", "states: airbases required by generated air OOBs"),
    ("p29/gen_leaders.py", "world leaders (Wikidata current office holders, verified free portraits)"),
    ("build_indonesia.py", "Indonesia scenario"),
    ("build_world.py", "states: Indonesian bases"),
    ("p29/gen_indonesia_2029.py", "Indonesia 2029 canon layer (reconciled stockpiles, air, navy, factories, stocks)"),
    ("p29/gen_commanders.py", "approved historical commanders (empty until user approval)"),
    ("p29/gen_mobilisation.py", "national mobilisation engine + logistics"),
    ("p29/gen_endings.py", "alternate ending engine (36 archetypes)"),
    ("p29/gen_strategic_ai.py", "strategic AI: personalities, retaliation, expansion, world balance"),
    ("p29/gen_theatres.py", "multi-front theatre statistics"),
    ("p29/gen_stats_gui.py", "strategic statistics panel (scripted GUI)"),
    ("build_focus.py", "focus trees"),
    ("build_story.py", "events/story"),
    ("neutralize_vanilla_events.py", "vanilla event guards"),
    ("build_media.py", "event pictures"),
    ("build_music.py", "music station"),
    ("p29/catalogue/generate.py", "Garuda equipment catalogue Layer A (Addendum 04)"),
    ("p29/catalogue/validate.py", "catalogue validation N01-T01 + integrity"),
    ("p29/gen_campaign.py", "Rencana Kampanye: staged theatres, mothership landings, phase AI strategies"),
    ("p29/gen_tension.py", "Operasi Ketegasan: tension ladder, AI war decision, world reaction"),
    ("p29/gen_pact.py", "Pakta Pertahanan Nusantara: offers, integration ladder"),
    ("p29/gen_neo_nusantara.py", "Penyatuan Neo Nusantara (MAL, BRN, PHI, TML, PNG)"),
    ("p29/gen_ui_modern.py", "modern loading screens / bookmark pictures (public-domain photos)"),
    ("p29/gen_world_commanders.py", "modern commanders with licensed photos (ADR-009)"),
    ("p29/gen_parties.py", "modern party names (Wikidata ruling parties, PTRI)"),
    ("p29/gen_map_modern.py", "modern map: new tags, flags, building positions, modern state/city names"),
    ("p29/gen_modern_tech.py", "modern technology layer (years +80, modern names)"),
    ("p29/gen_engine_rules.py", "real-scale engine rules (units, prices, resources, buildings, defines)"),
    ("p29/border_audit.py", "border audit vs modern geography (reviewed exceptions)"),
    ("p29/check_refs.py", "reference check: faction templates defined"),
    ("validate_mod.py", "legacy static validator"),
    ("p29/audit.py", "static audit"),
]


def run(steps):
    for script, what in steps:
        t = time.time()
        r = subprocess.run([PY, script], cwd=TOOLS, capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or [""])[-1][:140]
        print(f"[{'OK' if r.returncode == 0 else 'FAIL'}] {script:32s} {time.time() - t:5.1f}s  {what} | {tail}")
        if r.returncode != 0:
            print(r.stdout[-3000:], r.stderr[-3000:])
            sys.exit(1)


if __name__ == "__main__":
    if "--data" in sys.argv:
        run(DATA_STEPS)
    run(STEPS)
