@echo off
setlocal
cd /d "%~dp0"
echo PSI PURSUIT INTELLIGENCE - PASS 15
echo ==================================
echo Opportunity Memory + Change Detection
echo.
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 15 TESTS FAILED. Nothing will launch.
  pause
  exit /b 1
)
echo.
echo Starting PSI at http://127.0.0.1:8010
python app.py
pause
