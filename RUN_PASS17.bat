@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PURSUIT INTELLIGENCE - PASS 17
ECHO ADAPTIVE SIGNAL PRIORITIZATION
ECHO ============================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 17 TESTS FAILED. The app will not launch.
  pause
  exit /b 1
)
echo.
echo PASS 17 ADAPTIVE SIGNAL PRIORITIZATION: GREEN
echo Starting PSI on http://127.0.0.1:8010
python app.py
pause
