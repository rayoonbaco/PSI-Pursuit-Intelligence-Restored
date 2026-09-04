@echo off
setlocal
cd /d "%~dp0"
echo PSI PURSUIT INTELLIGENCE - PASS 16.1
echo ==================================
echo Hunt Experience Polish
echo.
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 16.1 TESTS FAILED. Nothing will launch.
  pause
  exit /b 1
)
echo.
echo Starting PSI at http://127.0.0.1:8010
python app.py
pause
