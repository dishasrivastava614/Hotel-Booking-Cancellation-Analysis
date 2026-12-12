@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title HCL Project 20 - One-click setup
set "PYTHON_EXE="
set "PYTHON_ARGS="
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
 set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
 goto run
)
py -3.12 -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
 set "PYTHON_EXE=py"
 set "PYTHON_ARGS=-3.12"
 goto run
)
python -c "import sys; assert (3,10) <= sys.version_info[:2] < (3,15)" >nul 2>&1
if not errorlevel 1 (
 set "PYTHON_EXE=python"
 goto run
)
py -3 -c "import sys; assert (3,10) <= sys.version_info[:2] < (3,15)" >nul 2>&1
if not errorlevel 1 (
 set "PYTHON_EXE=py"
 set "PYTHON_ARGS=-3"
 goto run
)
echo Python 3.10-3.14 was not detected.
echo This setup can install Python 3.12 from the Windows package manager.
choice /C YN /M "Install Python now"
if errorlevel 2 goto manual
where winget >nul 2>&1
if errorlevel 1 goto manual
winget install --id Python.Python.3.12 --exact --scope user --accept-package-agreements --accept-source-agreements
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
 set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
 goto run
)
echo If installation succeeded, close this window and rerun this file.
goto manual
:run
if not exist "data\hotels.csv" if exist "..\data\hotels.csv" copy /Y "..\data\hotels.csv" "data\hotels.csv" >nul
echo Creating isolated Python environment...
"%PYTHON_EXE%" %PYTHON_ARGS% -m venv .venv
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" python\analyze.py
if errorlevel 1 goto datafail
".venv\Scripts\python.exe" report\make_report.py
if errorlevel 1 goto fail
start "" "output\dashboard.html"
start "" "output\Project_Report.pdf"
echo Real dataset results are in the output folder.
echo Power BI PBIX, Oracle execution, repository publishing and final demo are separate tasks; see README.md.
pause
exit /b 0
:datafail
echo Dataset download or analysis failed. If the dataset is missing, download hotels.csv from:
echo https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv
echo Save the file as data\hotels.csv and rerun this script.
goto fail
:manual
echo Install Python 3.12 from https://www.python.org/downloads/release/python-31210/ then rerun.
start "" "https://www.python.org/downloads/release/python-31210/"
:fail
echo Setup did not complete. Share the error shown above for troubleshooting.
pause
exit /b 1
