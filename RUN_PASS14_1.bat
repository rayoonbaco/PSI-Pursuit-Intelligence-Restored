@echo off
setlocal
cd /d "%~dp0"
echo PSI PURSUIT INTELLIGENCE - PASS 14.1.1
echo =======================================
echo Evidence Verdict Authority Repair
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 14.1.1 TESTS FAILED. Server not started.
  pause
  exit /b 1
)
echo.
echo Starting PSI at http://127.0.0.1:8010
start "" http://127.0.0.1:8010
python app.py
pause
