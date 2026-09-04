@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PASS 19 - GOLDEN MASTER + PRODUCTION SURFACE CLEANUP
echo ============================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 19 FAILED. Do not launch until the failed check is repaired.
  pause
  exit /b 1
)
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=1
set PSI_ENABLE_QA=0
set PSI_DEPLOYMENT_PROFILE=config/deployment_profile.json
if not defined LOCALAPPDATA set "LOCALAPPDATA=%USERPROFILE%\AppData\Local"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
python app.py
