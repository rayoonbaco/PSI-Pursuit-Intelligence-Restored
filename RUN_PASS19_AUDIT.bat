@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PASS 19 - GOLDEN MASTER FULL INTERACTION AUDIT
echo ============================================================
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=0
set PSI_ENABLE_QA=1
set PSI_DEPLOYMENT_PROFILE=config/deployment_profile.json
if not defined LOCALAPPDATA set "LOCALAPPDATA=%USERPROFILE%\AppData\Local"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
start "PSI Pass 19 Audit Server" cmd /k python app.py
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8010/audit.html
echo.
echo Production controls are audited separately from QA-only controls.
echo The audit still waits for a real Deep Dive completion and fails on blank details, empty modals, JavaScript errors, tracebacks, or false 500s.
echo Close the PSI Pass 19 Audit Server window when finished.
pause
