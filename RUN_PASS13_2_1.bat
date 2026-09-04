@echo off
setlocal
cd /d "%~dp0"
title PSI Pursuit Intelligence - Pass 13.2

echo ================================================================
echo   PSI PURSUIT INTELLIGENCE - PASS 13.2.1
echo   ORPHAN PROTECTION + REJECTION RECEIPTS
echo ================================================================
echo.
echo Running full release gate...
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 13.2.1 TESTS FAILED. PSI will not launch.
  pause
  exit /b 1
)
echo.
echo All internal tests are green.
echo Starting PSI on http://127.0.0.1:8010/index.html
echo Use COLD START TRIAL to test autonomous skepticism.
echo A same-owner page can no longer strengthen a story unless it is causally connected.
echo Press Ctrl+C to stop the local server.
start "" http://127.0.0.1:8010/index.html
python app.py
pause
