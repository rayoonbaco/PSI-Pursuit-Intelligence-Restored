@echo off
cd /d "%~dp0"
echo PSI Pursuit Intelligence - Pass 20 SB1570 Opportunity Clock
echo.
py tests\pass20_opportunity_clock_test.py
if errorlevel 1 goto :fail
py tests\tom_smoke_test.py
if errorlevel 1 goto :fail
echo.
echo [FINAL] PASS 20 GREEN
echo Starting PSI on http://127.0.0.1:8010
py app.py
exit /b 0
:fail
echo.
echo [FINAL] PASS 20 FAILED - PSI was not started.
pause
exit /b 1
