"""Mode penonton: AI mengendalikan Indonesia dan seluruh dunia, pengguna hanya menonton.
Usage: python tonton_ai.py [2029|2026]"""
import sys, time, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
import test_scenarios as T

which = "REVOLUSI" if (len(sys.argv) > 1 and sys.argv[1] == "2026") else "PERANG"
T.kill()
T.set_default_bookmark(which)
try:
    subprocess.Popen([os.path.join(T.GAME, "hoi4.exe"), "-gdpr-compliant", "-start_tag=INS", "-hands_off", "-nofilewatcher"], cwd=T.GAME)
    print("Game dibuka dalam mode penonton (AI memainkan Indonesia). Bookmark:", which)
    time.sleep(150)   # bookmark dibaca saat game memuat, lalu file dipulihkan
finally:
    T.set_default_bookmark(None)
    print("File bookmark dipulihkan. Selamat menonton.")
