@echo off
setlocal
chcp 65001 >nul
title Apply President Photo
rem Turns the newest photo in this folder into the in-game president portrait.
rem Add --reset to go back to the neutral silhouette.
cd /d "%~dp0..\tools"
if not exist ".venv\Scripts\python.exe" (
  echo The project's Python environment is missing. Run these two lines once from the project folder:
  echo   python -m venv tools\.venv
  echo   tools\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
  pause
  exit /b 1
)
".venv\Scripts\python.exe" p29\president.py %*
echo.
echo Done. Start the game to see the new portrait.
pause
