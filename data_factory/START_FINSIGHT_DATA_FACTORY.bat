@echo off
setlocal
cd /d "%~dp0.."
title FinSight Data Factory
cls

rem ============================================================
rem FinSight Data Factory - Unified Launcher
rem Double-click to open the menu. No programming required.
rem ============================================================

echo.
echo ============================================================
echo   FinSight Data Factory
echo   Document Inventory ^& Text Extraction Tools
echo ============================================================
echo.

rem ------------------------------------------------------------
rem Step 1: Detect Python (py launcher or python command)
rem ------------------------------------------------------------
set "FS_PY_LAUNCHER="
set "FS_PY_ARGS="

where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
  if not errorlevel 1 (
    set "FS_PY_LAUNCHER=py"
    set "FS_PY_ARGS=-3"
  )
)

if not defined FS_PY_LAUNCHER (
  where python >nul 2>nul
  if not errorlevel 1 (
    python -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
    if not errorlevel 1 (
      set "FS_PY_LAUNCHER=python"
      set "FS_PY_ARGS="
    )
  )
)

if not defined FS_PY_LAUNCHER (
  echo [ERROR] Python 3.10 or newer was not found.
  echo.
  echo Please install Python from https://www.python.org/downloads/windows/
  echo During installation, enable "Add Python to PATH".
  echo.
  pause
  exit /b 2
)

echo [OK] Python found: %FS_PY_LAUNCHER% %FS_PY_ARGS%
echo.

rem ------------------------------------------------------------
rem Step 2: Set up private virtual environment
rem ------------------------------------------------------------
if not exist "data_factory\.venv\Scripts\python.exe" (
  echo [SETUP] Creating private Python environment...
  %FS_PY_LAUNCHER% %FS_PY_ARGS% -m venv "data_factory\.venv"
  if errorlevel 1 (
    echo [ERROR] Could not create the virtual environment.
    pause
    exit /b 1
  )
  echo [OK] Environment created.
  echo.
)

set "FS_PY=data_factory\.venv\Scripts\python.exe"

rem ------------------------------------------------------------
rem Step 3: Check pypdf dependency
rem ------------------------------------------------------------
"%FS_PY%" -c "import pypdf,sys;sys.exit(0 if 5 <= int(pypdf.__version__.split('.')[0]) < 7 else 1)" >nul 2>nul
if errorlevel 1 (
  echo [SETUP] The required PDF library (pypdf) is missing or outside the supported version.
  echo Installing contacts your configured Python package index. No documents are uploaded.
  choice /c YN /m "Install the declared dependency now?"
  if errorlevel 2 (
    echo [CANCELLED] No dependency installed and no documents scanned.
    pause
    exit /b 2
  )
  "%FS_PY%" -m pip install -r "data_factory\requirements.txt"
  if errorlevel 1 (
    echo [ERROR] Could not install pypdf. Check your internet connection.
    pause
    exit /b 1
  )
  echo [OK] PDF library installed.
  echo.
)

rem ------------------------------------------------------------
rem Main menu loop
rem ------------------------------------------------------------
:menu
cls
echo ============================================================
echo   FinSight Data Factory - Main Menu
echo ============================================================
echo.
echo   1. Document Inventory (scan PDF folder)
echo   2. Native Text Extraction (extract page text from PDFs)
echo   3. Reconcile Preliminary Registry (compare CSV with inventory)
echo   4. Open Output Folder
echo   5. Run Tests (verify installation)
echo   6. Advisor Reports (sanitized summaries for your AI advisor)
echo   0. Exit
echo.
set /p "FS_CHOICE=Enter your choice [0-6]: "

if "%FS_CHOICE%"=="1" goto inventory
if "%FS_CHOICE%"=="2" goto extract
if "%FS_CHOICE%"=="3" goto reconcile
if "%FS_CHOICE%"=="4" goto openfolder
if "%FS_CHOICE%"=="5" goto runtests
if "%FS_CHOICE%"=="6" goto advisor
if "%FS_CHOICE%"=="0" goto exit
echo [Invalid choice. Please enter 0-6.]
pause
goto menu

:inventory
echo.
echo ============================================================
echo   Document Inventory
echo ============================================================
echo.
echo This will scan a folder for PDF files and create an inventory.
echo.
echo You will be asked to select:
echo   - The folder containing your PDF documents (input)
echo   - A separate folder for results (output)
echo.
pause
"%FS_PY%" "data_factory\inventory.py"
if errorlevel 1 (
  echo.
  echo [ERROR] Inventory failed. Your source PDFs were not changed.
  pause
  goto menu
)
echo.
echo [OK] Inventory complete. Check the output folder for results.
pause
goto menu

:extract
echo.
echo ============================================================
echo   Native Text Extraction
echo ============================================================
echo.
echo This will extract text from PDF pages (no OCR, no financial data).
echo.
echo You will be asked to select:
echo   - The folder containing your PDF documents (input)
echo   - A separate folder for extracted text (output)
echo.
pause
"%FS_PY%" "data_factory\extract_text.py"
if errorlevel 1 (
  echo.
  echo [ERROR] Extraction failed. Your source PDFs were not changed.
  pause
  goto menu
)
echo.
echo [OK] Extraction complete. Check extraction_summary.json and extraction_errors.csv.
pause
goto menu

:reconcile
echo.
echo ============================================================
echo   Reconcile Preliminary Registry
echo ============================================================
echo.
echo This compares your preliminary document list CSV against the
echo official DF-01 inventory results.
echo.
echo You will be asked to select:
echo   - Your preliminary registry CSV file
echo   - The folder containing your PDF documents
echo   - The official inventory output folder (from step 1)
echo   - A folder for the reconciliation report
echo.
pause
"%FS_PY%" "data_factory\reconcile_registry.py" --pick
if errorlevel 1 (
  echo.
  echo [ERROR] Reconciliation failed.
  pause
  goto menu
)
echo.
echo [OK] Reconciliation complete. Check the reconciliation report.
pause
goto menu

:openfolder
echo.
echo Enter the folder path to open (or press Enter to cancel):
set /p "FS_FOLDER="
if "%FS_FOLDER%"=="" goto menu
start "" "%FS_FOLDER%"
goto menu

:runtests
echo.
echo ============================================================
echo   Running Data Factory Tests
echo ============================================================
echo.
"%FS_PY%" -m unittest discover -s "data_factory\tests" -v
if errorlevel 1 (
  echo.
  echo [ERROR] Some tests failed. Check the output above.
  pause
  goto menu
)
echo.
echo [OK] All tests passed.
pause
goto menu


:advisor
cls
echo ============================================================
echo   Advisor and Developer Reports (DF-REPORT-001)
echo ============================================================
echo.
echo Creates sanitized summaries of your Data Factory results that you
echo can paste or attach to your AI advisor (which accepts text and PNG
echo images, but not CSV/JSON/TXT files).
echo.
echo Nothing leaves your computer. Summaries contain no paths, no user
echo names, no file names, no hashes and no URLs. Counts of documents,
echo pages, errors and coverage only - never financial figures.
echo.
echo   1. Copy sanitized summary to clipboard
echo   2. Show sanitized summary in this window
echo   3. Generate PNG summary report
echo   4. Generate paginated PNG coverage reports
echo   5. Generate paginated PNG processing-error summaries
echo   6. Generate local HTML report
echo   7. Generate everything, copy to clipboard, open the folder
echo   8. Open the advisor reports output folder
echo   0. Back to main menu
echo.
echo You will be asked which outputs to include (inventory,
echo extraction, reconciliation, preliminary registry). Skip any you
echo have not produced yet - they are reported as NOT_AVAILABLE.
echo.
set /p "FS_A=Enter your choice [0-8]: "
if "%FS_A%"=="" goto advisor
if "%FS_A%"=="0" goto menu
if "%FS_A%"=="8" (
  "%FS_PY%" "data_factory\advisor_reports.py" --open-folder
  pause
  goto advisor
)
"%FS_PY%" "data_factory\advisor_reports.py" --menu-action %FS_A% --pick
if errorlevel 1 (
  echo.
  echo [NOTE] The report finished with warnings - read the messages above.
)
echo.
echo Reports are saved to D:\FinSight\18_Advisor_Reports by default
pause
goto advisor

:exit
echo.
echo Goodbye! Your source documents were never modified.
echo.
pause
exit /b 0
