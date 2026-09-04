@echo off
setlocal
cd /d "%~dp0"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
set "PSI_ENABLE_QA=1"
echo ============================================================
echo PSI PASS 19.1.1 - THE RICOTTA BUILD - ONE-CLICK AUDIT
echo ============================================================
echo.
echo The cheese may drain indefinitely. The test suite may not.
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo [SETUP FAILED] Windows Python launcher ^(py^) was not found.
  echo Install Python, then run this file again.
  pause
  exit /b 2
)
echo [SETUP] Using the same Python launcher for setup and audit...
py -c "import playwright" >nul 2>nul
if errorlevel 1 (
  echo [SETUP] Playwright is missing. Installing audit-only dependency...
  py -m pip install -r requirements-audit.txt
  if errorlevel 1 goto :setupfail
)
echo [SETUP] Checking Chromium for Playwright...
py -m playwright install chromium
if errorlevel 1 goto :setupfail
echo [SETUP] Ready.
echo.
py -u tests\full_interaction_audit.py
set "RC=%ERRORLEVEL%"
echo.
if "%RC%"=="0" echo [FINAL] PASS - Golden Master interaction audit completed cleanly.
if "%RC%"=="1" echo [FINAL] FAIL - A real audit check failed. Send Ray's AI the bottom of this window.
if "%RC%"=="2" echo [FINAL] INCOMPLETE - The audit could not finish one or more bounded checks. This is not silently counted as PASS.
echo.
pause
exit /b %RC%
:setupfail
echo.
echo [SETUP FAILED] Audit dependency setup could not complete.
echo This does NOT mean PSI failed.
echo Send Ray's AI the bottom of this window.
pause
exit /b 2
