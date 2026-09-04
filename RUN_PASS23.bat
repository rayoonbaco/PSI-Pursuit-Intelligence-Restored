@echo off
setlocal
cd /d "%~dp0"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
set "PSI_ENABLE_QA=1"
echo ============================================================
echo PSI PASS 23 - AI TOM DECISION-TRUTH TORTURE TEST
echo ============================================================
echo.
echo The cheese may drain indefinitely. The test suite may not.
echo Evidence truth outranks a beautiful score.
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo [SETUP FAILED] Windows Python launcher ^(py^) was not found.
  echo Install Python, then run this file again.
  pause
  exit /b 2
)
echo [1/6] Checking Python files...
py -m compileall -q app.py engine collectors tests
if errorlevel 1 goto :fail
echo [2/6] Running the Pass 23 AI Tom truth test...
py tests\pass23_ai_tom_truth_test.py
if errorlevel 1 goto :fail
echo [3/6] Testing the Pass 20 Opportunity Clock...
py tests\pass20_opportunity_clock_test.py
if errorlevel 1 goto :fail
echo [4/6] Testing the Pass 21 Bill X-Ray pairing...
py tests\pass21_bill_xray_pairing_test.py
if errorlevel 1 goto :fail
echo [5/6] Running the complete PSI regression suite...
py tests\tom_smoke_test.py
if errorlevel 1 goto :fail
echo [6/6] Preparing and running the bounded Ricotta browser audit...
py -c "import playwright" >nul 2>nul
if errorlevel 1 py -m pip install -r requirements-audit.txt
if errorlevel 1 goto :setupfail
py -m playwright install chromium
if errorlevel 1 goto :setupfail
py -u tests\full_interaction_audit.py
set "RC=%ERRORLEVEL%"
if "%RC%"=="1" goto :fail
if "%RC%"=="2" goto :incomplete
if not "%RC%"=="0" goto :fail
echo.
echo [FINAL] PASS 23 GREEN - decision truth and all automated release gates passed.
echo Starting PSI on http://127.0.0.1:8010
py app.py
goto :eof
:incomplete
echo.
echo [FINAL] INCOMPLETE - a bounded audit check could not finish.
echo PSI was not started and this is not counted as PASS.
pause
exit /b 2
:setupfail
echo.
echo [FINAL] SETUP FAILED - the browser-audit dependency could not be prepared.
echo This does not mean PSI failed, but the release gate is not complete.
pause
exit /b 2
:fail
echo.
echo [FINAL] PASS 23 FAILED - a real test failed. PSI was not started.
pause
exit /b 1
