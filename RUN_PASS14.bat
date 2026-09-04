@echo off
setlocal
cd /d "%~dp0"
title PSI Pursuit Intelligence - Pass 14

echo ================================================================
echo   PSI PURSUIT INTELLIGENCE - PASS 14
echo   ILLINOIS SIGNAL NETWORK EXPANSION
echo ================================================================
echo.
echo Running full release gate...
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 14 TESTS FAILED. PSI will not launch.
  pause
  exit /b 1
)
echo.
echo All internal tests are green.
echo Starting PSI on http://127.0.0.1:8010/index.html
echo Use COLD START TRIAL to scan the expanded Illinois Signal Network.
echo Expect more sources, but the same causal-integrity and rejection rules still apply.
echo Press Ctrl+C to stop the local server.
start "" http://127.0.0.1:8010/index.html
python app.py
pause
