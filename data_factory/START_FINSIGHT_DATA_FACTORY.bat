@echo off
setlocal
cd /d "%~dp0.."
title FinSight Data Factory
cls

echo.
echo ============================================================
echo   FinSight Data Factory
echo   Document Inventory ^& Text Extraction Tools
echo ============================================================
echo.

rem Detect supported Python without multi-line IF blocks. Using labels
rem avoids cmd.exe parse errors with quoted Python versions/paths.
set "FS_PY_LAUNCHER="
set "FS_PY_ARGS="
where py >nul 2>nul
if errorlevel 1 goto :check_python_command
py -3 -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 goto :check_python_command
set "FS_PY_LAUNCHER=py"
set "FS_PY_ARGS=-3"
goto :python_ready

:check_python_command
where python >nul 2>nul
if errorlevel 1 goto :python_missing
python -c "import sys;sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 goto :python_missing
set "FS_PY_LAUNCHER=python"
set "FS_PY_ARGS="

:python_ready
echo [OK] Python found: %FS_PY_LAUNCHER% %FS_PY_ARGS%
echo.

rem Create the project-local environment if it does not already exist.
if exist "data_factory\.venv\Scripts\python.exe" goto :venv_ready
echo [SETUP] Creating private Python environment...
%FS_PY_LAUNCHER% %FS_PY_ARGS% -m venv "data_factory\.venv"
if errorlevel 1 goto :venv_error
echo [OK] Environment created.
echo.

:venv_ready
set "FS_PY=data_factory\.venv\Scripts\python.exe"
"%FS_PY%" -c "import pypdf,sys;sys.exit(0 if 5 <= int(pypdf.__version__.split('.')[0]) < 7 else 1)" >nul 2>nul
if not errorlevel 1 goto :menu
echo [SETUP] The required PDF library pypdf is missing or outside the supported version.
echo Installing contacts your configured Python package index. No documents are uploaded.
choice /c YN /m "Install the declared dependency now?"
if errorlevel 2 goto :install_declined
"%FS_PY%" -m pip install -r "data_factory\requirements.txt"
if errorlevel 1 goto :dependency_error
echo [OK] PDF library installed.
echo.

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
choice /c 1234560 /n /m "Choose an option [1-6, 0 to exit]: "
if errorlevel 7 goto :exit
if errorlevel 6 goto :advisor
if errorlevel 5 goto :run_tests
if errorlevel 4 goto :open_folder
if errorlevel 3 goto :reconcile
if errorlevel 2 goto :extract
if errorlevel 1 goto :inventory
goto :menu

:inventory
echo.
echo Document Inventory
echo Select the source folder and a separate output folder in the pickers.
echo.
pause
"%FS_PY%" "data_factory\inventory.py"
if errorlevel 1 goto :inventory_error
echo.
echo [OK] Inventory complete. Review the summary and output folder.
pause
goto :menu

:extract
echo.
echo Native Text Extraction (no OCR or financial-value extraction)
echo Select the source folder and a separate output folder in the pickers.
echo.
pause
"%FS_PY%" "data_factory\extract_text.py"
if errorlevel 1 goto :extract_error
echo.
echo [OK] Extraction complete. Review extraction_summary.json and extraction_errors.csv.
pause
goto :menu

:reconcile
echo.
echo Reconcile a preliminary document list against files and optional DF-01 results.
echo Use the pickers to select the CSV, document root, optional inventory and output folder.
echo.
pause
"%FS_PY%" "data_factory\reconcile_registry.py" --pick
if errorlevel 1 goto :reconcile_error
echo.
echo [OK] Reconciliation complete. Review the private reconciliation report.
pause
goto :menu

:open_folder
set "FS_FOLDER="
set /p "FS_FOLDER=Enter the folder path to open, or press Enter to cancel: "
if not defined FS_FOLDER goto :menu
start "" "%FS_FOLDER%"
goto :menu

:run_tests
"%FS_PY%" -m unittest discover -s "data_factory\tests" -v
if errorlevel 1 goto :tests_error
echo.
echo [OK] All Data Factory tests passed.
pause
goto :menu

:advisor
cls
echo ============================================================
echo   Advisor and Developer Reports (DF-REPORT-001)
echo ============================================================
echo.
echo Creates local sanitized summaries. No source PDFs or full text are uploaded.
echo   1. Copy sanitized summary to clipboard
echo   2. Show sanitized summary in this window
echo   3. Generate PNG summary report
echo   4. Generate paginated PNG coverage reports
echo   5. Generate paginated PNG processing-error summaries
echo   6. Generate local HTML report
echo   7. Generate everything and open the output folder
echo   8. Open advisor reports folder
echo   0. Back to main menu
echo.
choice /c 123456780 /n /m "Choose an option [0-8]: "
if errorlevel 9 goto :menu
if errorlevel 8 goto :advisor_open_folder
if errorlevel 7 goto :advisor_action7
if errorlevel 6 goto :advisor_action6
if errorlevel 5 goto :advisor_action5
if errorlevel 4 goto :advisor_action4
if errorlevel 3 goto :advisor_action3
if errorlevel 2 goto :advisor_action2
if errorlevel 1 goto :advisor_action1
goto :advisor

:advisor_action7
set "FS_ADVISOR_ACTION=7"
goto :advisor_run
:advisor_action6
set "FS_ADVISOR_ACTION=6"
goto :advisor_run
:advisor_action5
set "FS_ADVISOR_ACTION=5"
goto :advisor_run
:advisor_action4
set "FS_ADVISOR_ACTION=4"
goto :advisor_run
:advisor_action3
set "FS_ADVISOR_ACTION=3"
goto :advisor_run
:advisor_action2
set "FS_ADVISOR_ACTION=2"
goto :advisor_run
:advisor_action1
set "FS_ADVISOR_ACTION=1"
goto :advisor_run

:advisor_open_folder
"%FS_PY%" "data_factory\advisor_reports.py" --open-folder
pause
goto :advisor

:advisor_run
"%FS_PY%" "data_factory\advisor_reports.py" --menu-action %FS_ADVISOR_ACTION% --pick
if errorlevel 1 echo [NOTE] Report finished with warnings. Read the messages above.
echo Reports use a configurable output folder; check the path printed above.
pause
goto :advisor

:inventory_error
echo.
echo [ERROR] Inventory failed. Source PDFs were not changed; read the error above.
pause
goto :menu

:extract_error
echo.
echo [ERROR] Extraction failed. Source PDFs were not changed; read the error above.
pause
goto :menu

:reconcile_error
echo.
echo [ERROR] Reconciliation did not complete. Read the error above.
pause
goto :menu

:tests_error
echo.
echo [ERROR] Some tests failed. Read the output above.
pause
goto :menu

:python_missing
echo [ERROR] Python 3.10 or newer was not found as py -3 or python.
echo Install Python for your Windows user and ensure python is on PATH.
pause
exit /b 2

:venv_error
echo [ERROR] Could not create the project-local virtual environment.
pause
exit /b 1

:dependency_error
echo [ERROR] Could not install pypdf. Check internet access/package-index settings.
pause
exit /b 1

:install_declined
echo [CANCELLED] No dependency installed and no documents scanned.
pause
exit /b 2

:exit
echo Goodbye! Your source documents were never modified.
pause
exit /b 0
