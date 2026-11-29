@echo off
title LNG-Research: run all models
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Please double-click setup_windows.bat first.
  pause
  exit /b 1
)
set PYTHONNOUSERSITE=1
set JUPYTER_PATH=%~dp0.venv\share\jupyter
set PY=%~dp0.venv\Scripts\python.exe
if not exist "%~dp0.venv\share\jupyter\kernels\python3\kernel.json" (
  echo Registering the project's Python with Jupyter...
  "%PY%" -m ipykernel install --sys-prefix --name python3 --display-name "Python 3 (LNG-Research)" >nul
)
"%PY%" -c "import statsmodels, pandas, scipy, matplotlib, openpyxl, nbconvert" 2>nul || (
  echo Some packages are missing. Double-click setup_windows.bat, then try again.
  pause
  exit /b 1
)
set LOG=%~dp0run_log.txt
echo Run started %date% %time% > "%LOG%"
echo Checking the data before running the models...
"%PY%" "%~dp0notebooks\validate_data.py" > "%~dp0data_check.txt" 2>&1
set CHECK=%ERRORLEVEL%
type "%~dp0data_check.txt"
type "%~dp0data_check.txt" >> "%LOG%"
if not "%CHECK%"=="0" (
  echo.
  echo The data check found a problem marked FAIL above. Fix it, or send Claude data_check.txt, then run again.
  pause
  exit /b 1
)

cd notebooks
set FAILED=0
for %%N in (01_model1_spot_vs_longterm 02_model2_oil_scenarios 03_model3_subsidy_gap 04_model4_us_trade_link 05_model5_drilling_payback 06_model6_demand_alternatives) do (
  echo Running %%N ...
  "%PY%" -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=python3 --ExecutePreprocessor.timeout=600 %%N.ipynb >> "%LOG%" 2>&1
  if errorlevel 1 (
    echo    FAILED - see run_log.txt
    echo FAILED: %%N >> "%LOG%"
    set FAILED=1
  ) else (
    echo    OK
    echo OK: %%N >> "%LOG%"
  )
)
cd ..
echo.
if "%FAILED%"=="1" (
  echo One or more models failed. Open run_log.txt and send Claude the lines near "FAILED".
) else (
  echo All six models ran. Charts are in outputs\figures. Open the notebooks with open_notebooks.bat to read them.
)
echo (A "RuntimeWarning: Proactor event loop" message in the log is harmless.)
pause
