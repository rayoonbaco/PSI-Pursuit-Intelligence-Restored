@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PURSUIT INTELLIGENCE - PASS 18.1.1
echo FULL INTERACTION AUDIT + DETAIL/EVIDENCE REPAIR
echo ============================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 18.1.1 RELEASE GATE FAILED. The app will not launch.
  pause
  exit /b 1
)
echo.
echo PASS 18.1.1 STATIC + LOGIC GATES: GREEN
echo Starting PSI on http://127.0.0.1:8010
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=1
if not defined LOCALAPPDATA set "LOCALAPPDATA=%USERPROFILE%\AppData\Local"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
python app.py
pause
