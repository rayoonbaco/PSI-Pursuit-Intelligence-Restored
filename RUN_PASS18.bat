@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PURSUIT INTELLIGENCE - PASS 18
echo PRODUCTION + DEPLOYMENT HARDENING
echo ============================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 18 TESTS FAILED. The app will not launch.
  pause
  exit /b 1
)
echo.
echo PASS 18 PRODUCTION + DEPLOYMENT HARDENING: GREEN
echo Starting PSI on http://127.0.0.1:8010
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=1
python app.py
pause
