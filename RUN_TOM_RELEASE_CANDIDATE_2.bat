@echo off
setlocal
cd /d "%~dp0"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
set "PSI_ENABLE_QA=1"
echo ============================================================
echo PSI - TOM RELEASE CANDIDATE 2 FINAL GATE
echo ============================================================
echo.
echo Live-signal truth, full regression, and bounded post-hunt audit.
echo The cheese may drain indefinitely. The test suite may not.
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo [SETUP FAILED] Windows Python launcher ^(py^) was not found.
  pause
  exit /b 2
)
echo [1/9] Checking Python files...
py -m compileall -q app.py engine collectors tests
if errorlevel 1 goto :fail
echo [2/9] Testing the RC2 live-signal semantic truth gate...
py tests\rc2_live_signal_truth_test.py
if errorlevel 1 goto :fail
echo [3/9] Checking the exact GitHub/Render release package...
py tests\tom_release_candidate_gate.py
if errorlevel 1 goto :fail
echo [4/9] Running the Pass 23.1 first-use consistency gate...
py tests\pass23_1_first_use_consistency_test.py
if errorlevel 1 goto :fail
echo [5/9] Re-running the Pass 23 decision-truth torture test...
py tests\pass23_ai_tom_truth_test.py
if errorlevel 1 goto :fail
echo [6/9] Testing the Opportunity Clock...
py tests\pass20_opportunity_clock_test.py
if errorlevel 1 goto :fail
echo [7/9] Testing the Bill X-Ray pairing...
py tests\pass21_bill_xray_pairing_test.py
if errorlevel 1 goto :fail
echo [8/9] Running the complete PSI regression suite...
py tests\tom_smoke_test.py
if errorlevel 1 goto :fail
echo [9/9] Preparing and running the bounded Ricotta browser + live-hunt audit...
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
echo [FINAL] TOM RELEASE CANDIDATE 2 GREEN - eligible for GitHub and Render.
echo Starting PSI on http://127.0.0.1:8010
py app.py
goto :eof
:incomplete
echo.
echo [FINAL] INCOMPLETE - the browser or live-hunt audit did not finish.
echo This build is not eligible for deployment.
pause
exit /b 2
:setupfail
echo.
echo [FINAL] SETUP FAILED - the browser-audit dependency could not be prepared.
echo This build is not eligible for deployment.
pause
exit /b 2
:fail
echo.
echo [FINAL] TOM RELEASE CANDIDATE 2 FAILED - do not deploy this build.
pause
exit /b 1
