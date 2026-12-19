@echo off
setlocal
cd /d "%~dp0.."
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 launcher was not found. Install Python 3 from python.org and enable the Python launcher.
  pause
  exit /b 2
)
py -3 -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
  echo Python 3.10 or newer is required. See data_factory\README.md.
  pause
  exit /b 2
)
if not exist "data_factory\.venv\Scripts\python.exe" (
  echo Creating a private Python environment under data_factory\.venv. No administrator rights are required.
  py -3 -m venv "data_factory\.venv"
  if errorlevel 1 goto :error
)
set "FS_PY=data_factory\.venv\Scripts\python.exe"
"%FS_PY%" -c "import pypdf,sys;sys.exit(0 if 5 <= int(pypdf.__version__.split('.')[0]) < 7 else 1)" >nul 2>nul
if errorlevel 1 (
  echo The required pypdf 5.x or 6.x dependency is not installed in the private environment.
  echo Installing pypdf contacts your configured Python package index. PDF files are not uploaded or transmitted.
  set /p "FS_INSTALL=Install the listed dependency now? [Y/N]: "
  if /I not "%FS_INSTALL%"=="Y" (
    echo Installation declined. No source documents were scanned.
    pause
    exit /b 2
  )
  "%FS_PY%" -m pip install -r "data_factory\requirements.txt"
  if errorlevel 1 goto :error
)
"%FS_PY%" "data_factory\inventory.py" %*
if errorlevel 1 goto :error
pause
exit /b 0
:error
echo Inventory did not complete. Read the error above; your source PDFs were not changed.
pause
exit /b 1
