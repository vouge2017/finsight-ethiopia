@echo off
setlocal
cd /d "%~dp0.."
vibe/dec-001-workflow-341f72

rem Detect Python: prefer the py launcher, fall back to python on PATH
set "FS_PYLauncher="
where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
  if not errorlevel 1 set "FS_PYLauncher=py -3"
)
if not defined FS_PYLauncher (
  where python >nul 2>nul
  if not errorlevel 1 (
    python -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
    if not errorlevel 1 set "FS_PYLauncher=python"
  )
)
if not defined FS_PYLauncher (
  echo Python 3.10+ was not found. Install Python 3 from python.org and ensure ^(or py launcher^) is on PATH.

set "FS_PY_LAUNCHER=py"
set "FS_PY_ARGS=-3"
where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer for your Windows user.
    echo This launcher accepts either the py launcher or the python command.
    pause
    exit /b 2
  )
  set "FS_PY_LAUNCHER=python"
  set "FS_PY_ARGS="
)
%FS_PY_LAUNCHER% %FS_PY_ARGS% -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
  echo Python 3.10 or newer is required. See data_factory\README.md.
 main
  pause
  exit /b 2
)

if not exist "data_factory\.venv\Scripts\python.exe" (
  echo Creating a private Python environment under data_factory\.venv. No administrator rights are required.
 vibe/dec-001-workflow-341f72
  %FS_PYLauncher% -m venv "data_factory\.venv"

  %FS_PY_LAUNCHER% %FS_PY_ARGS% -m venv "data_factory\.venv"
 main
  if errorlevel 1 goto :error
)
set "FS_PY=data_factory\.venv\Scripts\python.exe"
"%FS_PY%" -c "import pypdf,sys;sys.exit(0 if 5 <= int(pypdf.__version__.split('.')[0]) < 7 else 1)" >nul 2>nul
if errorlevel 1 (
  echo pypdf 5.x or 6.x is required for native PDF text extraction.
  echo Installing it contacts your configured Python package index. PDFs are not uploaded or transmitted.
  set /p "FS_INSTALL=Install the listed dependency now? [Y/N]: "
  if /I not "%FS_INSTALL%"=="Y" (
    echo Installation declined. No source documents were read.
    pause
    exit /b 2
  )
  "%FS_PY%" -m pip install -r "data_factory\requirements.txt"
  if errorlevel 1 goto :error
)
"%FS_PY%" "data_factory\extract_text.py" %*
if errorlevel 1 goto :error
echo Extraction finished. Review extraction_summary.json and extraction_errors.csv.
pause
exit /b 0
:error
echo Extraction did not complete. Read the error above; your source PDFs were not changed.
pause
exit /b 1
