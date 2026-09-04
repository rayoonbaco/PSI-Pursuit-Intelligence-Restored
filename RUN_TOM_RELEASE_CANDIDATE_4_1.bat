@echo off
setlocal
cd /d "%~dp0"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
set "PSI_ENABLE_QA=1"
echo ============================================================
echo PSI - TOM RELEASE CANDIDATE 4.1 EXECUTIVE FIRST-READ FINAL GATE
echo ============================================================
echo.
echo Safe on the first run and every later run after Hunt Illinois.
echo The cheese may drain indefinitely. The test suite may not.
echo.
where py >nul 2>nul
if errorlevel 1 goto :setupfail
echo [1/12] Checking Python files...
py -m compileall -q app.py engine collectors tests
if errorlevel 1 goto :fail
echo [2/12] Testing rerun safety...
py tests\rc3_1_rerun_safety_test.py
if errorlevel 1 goto :fail
echo [3/12] Testing the RC3 Tom Operating Loop...
py tests\rc3_tom_operating_loop_test.py
if errorlevel 1 goto :fail
echo [4/12] Re-testing RC2 live-signal truth...
py tests\rc2_live_signal_truth_test.py
if errorlevel 1 goto :fail
echo [5/12] Testing displayed-story coherence...
py tests\rc4_displayed_story_coherence_test.py
if errorlevel 1 goto :fail
echo [6/12] Checking the GitHub/Render release package...
py tests\tom_release_candidate_gate.py
if errorlevel 1 goto :fail
echo [7/12] Running first-use consistency...
py tests\pass23_1_first_use_consistency_test.py
if errorlevel 1 goto :fail
echo [8/12] Running AI Tom torture test...
py tests\pass23_ai_tom_truth_test.py
if errorlevel 1 goto :fail
echo [9/12] Testing Opportunity Clock...
py tests\pass20_opportunity_clock_test.py
if errorlevel 1 goto :fail
echo [10/12] Testing Bill X-Ray pairing...
py tests\pass21_bill_xray_pairing_test.py
if errorlevel 1 goto :fail
echo [11/12] Running complete PSI regression suite...
py tests\tom_smoke_test.py
if errorlevel 1 goto :fail
echo [12/12] Running bounded Ricotta browser + live-hunt audit...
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
echo [FINAL] TOM RELEASE CANDIDATE 4.1 GREEN - eligible for GitHub and Render.
echo Starting PSI on http://127.0.0.1:8010
py app.py
goto :eof
:incomplete
echo [FINAL] INCOMPLETE - do not deploy this build.
pause
exit /b 2
:setupfail
echo [FINAL] SETUP FAILED - do not deploy this build.
pause
exit /b 2
:fail
echo [FINAL] TOM RELEASE CANDIDATE 4.1 FAILED - do not deploy this build.
pause
exit /b 1
