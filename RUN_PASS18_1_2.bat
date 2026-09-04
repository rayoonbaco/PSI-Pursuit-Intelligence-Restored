@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PASS 18.1.2 - CONNECTION RESILIENCE + AUDIT TRUTHFULNESS
echo ============================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 18.1.2 FAILED. Do not launch until the failed check is repaired.
  pause
  exit /b 1
)
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=1
if not defined LOCALAPPDATA set "LOCALAPPDATA=%USERPROFILE%\AppData\Local"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
python app.py
