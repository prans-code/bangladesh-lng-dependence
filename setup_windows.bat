@echo off
title LNG-Research setup
cd /d "%~dp0"
echo Checking for Python...
set PY=
where py >nul 2>nul && set PY=py -3
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo.
  echo Python was not found.
  echo Install Python 3.12 from https://www.python.org/downloads/
  echo During install, tick "Add python.exe to PATH". Then double-click this file again.
  pause
  exit /b 1
)
%PY% --version
if not exist ".venv\Scripts\python.exe" (
  echo Creating a private Python environment in .venv ...
  %PY% -m venv .venv || (echo Could not create the environment. & pause & exit /b 1)
)
set PYTHONNOUSERSITE=1
echo Installing packages (first time takes a few minutes)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Package install failed - check your internet connection. & pause & exit /b 1)
set PYTHONNOUSERSITE=1
".venv\Scripts\python.exe" -m ipykernel install --sys-prefix --name python3 --display-name "Python 3 (LNG-Research)"
".venv\Scripts\python.exe" -c "import statsmodels, pandas, scipy, matplotlib, openpyxl, nbconvert; print('All packages found.')" || (echo A package is missing - send Claude this window's text. & pause & exit /b 1)
echo.
echo Setup finished. Next: double-click run_all_models.bat
pause
