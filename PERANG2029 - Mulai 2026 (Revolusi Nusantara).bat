@echo off
setlocal
chcp 65001 >nul
title PERANG2029 - Mulai 2026 (Revolusi Nusantara)
rem Mode penonton: skenario dimulai 12 Desember 2026. AI menjalankan semua negara, termasuk Indonesia.
rem Sebelum mulai, setelan HOI4 dioptimalkan untuk PC ini (resolusi/refresh monitor, GPU RTX, Game Mode,
rem prioritas CPU HIGH, power throttling Windows mati untuk hoi4.exe).
rem Monitor sesi otomatis: setiap sesi dicatat di reports\sessions\<waktu>_2026\catatan_sesi.md
rem (timeline, kekuatan, produksi perang, error, crash, performa CPU/GPU/RAM; tanpa screenshot/keyboard).
rem Dokumentasi: README.md. Alat pengembang: tools\launchers\
cd /d "%~dp0tools"
if not exist ".venv\Scripts\python.exe" (
  echo Lingkungan Python proyek belum ada. Jalankan sekali:
  echo   python -m venv tools\.venv
  echo   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
  pause
  exit /b 1
)
".venv\Scripts\python.exe" p29\pc_tune.py
".venv\Scripts\python.exe" p29\spectate.py 2026
echo.
echo Sesi selesai. Catatan sesi otomatis ada di folder reports\sessions\ (file catatan_sesi.md).
echo Jika game crash: lanjutkan dari autosave terakhir (disebut di catatan sesi).
pause
