@echo off
title LNG-Research notebooks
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
echo Opening Jupyter in your browser. Keep this window open while you work; close it when done.
"%PY%" -m notebook notebooks
