@echo off
setlocal
cd /d "%~dp0"
set "PSI_RUNTIME_DIR=%LOCALAPPDATA%\PSI_Pursuit_Intelligence\runtime"
set "PSI_ENABLE_QA=0"
set "PSI_OPEN_BROWSER=1"
echo ================================================================
echo   PSI PURSUIT INTELLIGENCE - PASS 19.1
echo   EVIDENCE-TO-DECISION INTEGRITY
echo ================================================================
python tests\tom_smoke_test.py
if errorlevel 1 (
  echo.
  echo PASS 19.1 FAILED - do not launch.
  pause
  exit /b 1
)
echo.
echo Starting PSI on http://127.0.0.1:8010/index.html
python app.py
endlocal
