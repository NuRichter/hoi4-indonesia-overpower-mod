@echo off
rem Perang2029 - mode penonton AI (Perang Total 2029). AI mengendalikan semua negara, termasuk Indonesia.
rem Dokumentasi: README.md dan docs\development\BUILD_GUIDE.md
cd /d "%~dp0tools"
if not exist ".venv\Scripts\python.exe" (
  echo Lingkungan Python proyek belum ada. Jalankan sekali:
  echo   python -m venv tools\.venv
  echo   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
  pause
  exit /b 1
)
".venv\Scripts\python.exe" p29\spectate.py total2029
