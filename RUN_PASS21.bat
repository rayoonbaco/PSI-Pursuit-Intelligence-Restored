@echo off
setlocal
cd /d "%~dp0"
echo [PASS 21] Testing Bill X-Ray to PSI pairing...
py tests\pass21_bill_xray_pairing_test.py
if errorlevel 1 goto :fail
echo [PASS 21] Running Opportunity Clock regression...
py tests\pass20_opportunity_clock_test.py
if errorlevel 1 goto :fail
echo [PASS 21] Running full PSI smoke suite...
py tests\tom_smoke_test.py
if errorlevel 1 goto :fail
echo [FINAL] PASS 21 GREEN
py app.py
goto :eof
:fail
echo [FINAL] PASS 21 FAILED - PSI was not started.
pause
exit /b 1
