@echo off
cd /d "%~dp0"
echo ============================================================
echo PSI PASS 18.1.2 - TRUTHFUL BROWSER INTERACTION AUDIT
echo ============================================================
set PSI_HOST=127.0.0.1
set PSI_PORT=8010
set PSI_OPEN_BROWSER=0
if not defined LOCALAPPDATA set "LOCALAPPDATA=%USERPROFILE%\AppData\Local"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
start "PSI Audit Server" cmd /k python app.py
timeout /t 2 /nobreak >nul
start "" http://127.0.0.1:8010/audit.html
echo.
echo This audit now WAITS for Deep Dive to finish before moving on.
echo A real Deep Dive error is BROKEN; a normal browser disconnect is not a server failure.
echo Close the PSI Audit Server window when finished.
pause
