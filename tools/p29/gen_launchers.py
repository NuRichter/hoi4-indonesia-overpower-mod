"""Writes the double-click launchers in the workspace root (keeps the two original BAT names, adds Total War and
timelapse recording). All launchers call tools/p29/spectate.py with the isolated venv."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from p29.paths import ROOT  # noqa: E402

TEMPLATE = r"""@echo off
rem Perang2029 - mode penonton AI ({title}). AI mengendalikan semua negara, termasuk Indonesia.
rem Dokumentasi: README.md dan docs\development\BUILD_GUIDE.md
cd /d "%~dp0tools"
if not exist ".venv\Scripts\python.exe" (
  echo Lingkungan Python proyek belum ada. Jalankan sekali:
  echo   python -m venv tools\.venv
  echo   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
  pause
  exit /b 1
)
".venv\Scripts\python.exe" p29\spectate.py {args}
"""
LAUNCHERS = {
    "Tonton AI - Perang 2029.bat": ("Perang 2029", "2029"),
    "Tonton AI - Revolusi 2026.bat": ("Revolusi 2026", "2026"),
    "Tonton AI - Perang Total 2029.bat": ("Perang Total 2029", "total2029"),
    "Rekam Timelapse - Perang 2029.bat": ("Perang 2029 + rekam timelapse", "2029 --record"),
}


def main():
    for fn, (title, args) in LAUNCHERS.items():
        with open(os.path.join(ROOT, fn), "w", encoding="ascii", newline="\r\n") as f:
            f.write(TEMPLATE.format(title=title, args=args))
    print("launchers:", list(LAUNCHERS))


if __name__ == "__main__":
    main()
