@echo off
setlocal
chcp 65001 >nul
title PERANG2029 - Indonesia Overpower
rem Peluncur utama Perang2029 (menu). Dokumentasi: README.md dan docs\development\build-guide.md
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
  echo Lingkungan Python proyek belum ada. Jalankan sekali:
  echo   python -m venv tools\.venv
  echo   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
  pause
  exit /b 1
)
set PY=".venv\Scripts\python.exe"

:menu
cls
echo ==============================================================
echo   PERANG2029 - PROJECT INDONESIA OVERPOWER
echo ==============================================================
echo   [1] Tonton AI - Perang 2029          (AI menjalankan semua negara)
echo   [2] Tonton AI - Revolusi 2026
echo   [3] Tonton AI - Perang Total 2029    (AS menyerang Indonesia di awal)
echo   [4] Rekam timelapse Perang 2029      (ffmpeg, jendela game)
echo.
echo   [5] Optimasi PC untuk HOI4           (resolusi/refresh monitor, GPU RTX, Game Mode)
echo   [6] Kembalikan setelan PC asli
echo.
echo   [7] Build ulang mod                  (semua generator + validasi + QA)
echo   [8] QA end-to-end                    (build + uji in-game +-45 menit)
echo   [9] Laporan QA terakhir
echo   [0] Keluar
echo ==============================================================
set /p pilih="Pilih: "
if "%pilih%"=="1" %PY% p29\spectate.py 2029 & goto menu
if "%pilih%"=="2" %PY% p29\spectate.py 2026 & goto menu
if "%pilih%"=="3" %PY% p29\spectate.py total2029 & goto menu
if "%pilih%"=="4" goto rekam
if "%pilih%"=="5" %PY% p29\pc_tune.py & pause & goto menu
if "%pilih%"=="6" %PY% p29\pc_tune.py --revert & pause & goto menu
if "%pilih%"=="7" %PY% p29\build_all.py & pause & goto menu
if "%pilih%"=="8" goto qa
if "%pilih%"=="9" goto laporan
if "%pilih%"=="0" exit /b 0
goto menu

:rekam
set /p menit="Durasi rekaman (menit, mis. 30): "
%PY% p29\spectate.py 2029 --record --minutes %menit%
pause
goto menu

:qa
echo Build ulang dan QA statis...
%PY% p29\build_all.py
if errorlevel 1 (
  echo Build/QA statis GAGAL - lihat reports\validation\qa_deep.md
  pause
  goto menu
)
echo Uji end-to-end di game (jangan memakai PC untuk hal berat selama uji berjalan)...
%PY% p29\run_tests.py D_real_2026_60d G05_peace_2029_1y W04_fixed_coalition_1y_k T02_pact_vs_everyone_2y E_total_war_3y
%PY% p29\e2e_report.py
pause
goto menu

:laporan
if exist "..\reports\qa\E2E_REPORT.md" (start "" "..\reports\qa\E2E_REPORT.md") else echo Belum ada laporan E2E.
if exist "..\reports\validation\qa_deep.md" (start "" "..\reports\validation\qa_deep.md")
pause
goto menu
