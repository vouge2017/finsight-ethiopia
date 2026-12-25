@echo off
setlocal
cd /d "%~dp0.."
title FinSight Data Factory
cls

echo.
echo ============================================================
echo   FinSight Data Factory
echo   Document, Review, Research and Decision Tools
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
echo   1. Document Inventory
echo   2. Native Text Extraction
echo   3. Table Candidate Extraction (optional pdfplumber)
echo   4. Normalize Table Candidates
echo   5. Verify Candidates (batch or interactive)
echo   6. Ingest Approved Data (dry-run / explicit apply)
echo   7. Cross-Bank Benchmarking
echo   8. DEC-001 Campaign Simulation (CSV/HTML/PNG)
echo   9. Build Executive Brief
echo   A. Reconcile Preliminary Registry
echo   B. Advisor Reports
echo   C. Run Tests
echo   D. Open Output Folder
echo   0. Exit
echo.
choice /c 123456789ABCD0 /n /m "Choose an option [1-9, A-D, 0 to exit]: "
if errorlevel 14 goto :exit
if errorlevel 13 goto :open_folder
if errorlevel 12 goto :run_tests
if errorlevel 11 goto :advisor
if errorlevel 10 goto :reconcile
if errorlevel 9 goto :executive_brief
if errorlevel 8 goto :campaign
if errorlevel 7 goto :benchmark
if errorlevel 6 goto :ingest
if errorlevel 5 goto :verify_candidates
if errorlevel 4 goto :normalize_tables
if errorlevel 3 goto :table_extract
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

:table_extract
set "FS_TABLE_INPUT="
set /p "FS_TABLE_INPUT=PDF folder or one PDF: "
set "FS_QUALITY="
set /p "FS_QUALITY=Quality JSON or CSV report: "
set "FS_TABLE_OUTPUT="
set /p "FS_TABLE_OUTPUT=Candidate output folder: "
if not defined FS_TABLE_INPUT goto :menu
if not defined FS_QUALITY goto :menu
if not defined FS_TABLE_OUTPUT goto :menu
"%FS_PY%" -c "import pdfplumber" >nul 2>nul
if not errorlevel 1 goto :table_ready
echo [SETUP] Optional pdfplumber is missing. This installs the reviewed optional table dependency.
choice /c YN /m "Install requirements-table.txt now?"
if errorlevel 2 goto :menu
"%FS_PY%" -m pip install -r "data_factory\requirements-table.txt"
if errorlevel 1 goto :table_error
:table_ready
"%FS_PY%" "data_factory\table_extract.py" --input "%FS_TABLE_INPUT%" --quality-report "%FS_QUALITY%" --output "%FS_TABLE_OUTPUT%" --resume
if errorlevel 1 goto :table_error
echo [OK] Table candidate batch completed. Candidates remain unverified.
pause
goto :menu

:normalize_tables
set "FS_TABLE_INPUT="
set /p "FS_TABLE_INPUT=Raw table candidate JSON folder: "
set "FS_PDF_ROOT="
set /p "FS_PDF_ROOT=Source PDF root for hash backfill (optional, Enter to skip): "
set "FS_TABLE_OUTPUT="
set /p "FS_TABLE_OUTPUT=07_Financial_Candidates output folder: "
if not defined FS_TABLE_INPUT goto :menu
if not defined FS_TABLE_OUTPUT goto :menu
if not defined FS_PDF_ROOT goto :normalize_without_hash
"%FS_PY%" "data_factory\normalize_tables.py" --input "%FS_TABLE_INPUT%" --pdf-root "%FS_PDF_ROOT%" --output "%FS_TABLE_OUTPUT%"
if errorlevel 1 goto :normalize_error
goto :normalize_done
:normalize_without_hash
"%FS_PY%" "data_factory\normalize_tables.py" --input "%FS_TABLE_INPUT%" --output "%FS_TABLE_OUTPUT%"
if errorlevel 1 goto :normalize_error
:normalize_done
echo [OK] Normalized review candidates created. No values were approved.
pause
goto :menu

:verify_candidates
set "FS_CANDIDATES="
set /p "FS_CANDIDATES=financial_review_candidates.csv path: "
set "FS_PDF_ROOT="
set /p "FS_PDF_ROOT=Source PDF root for SHA-256 validation: "
set "FS_REVIEW_OUTPUT="
set /p "FS_REVIEW_OUTPUT=08_Reviewed_Data output folder: "
if not defined FS_CANDIDATES goto :menu
if not defined FS_PDF_ROOT goto :menu
if not defined FS_REVIEW_OUTPUT goto :menu
echo   1. Batch validation only (no approvals)
echo   2. Interactive reviewer approval
echo.
choice /c 12 /m "Select verification mode: "
if errorlevel 2 goto :verify_interactive
"%FS_PY%" "data_factory\verify_candidates.py" --input "%FS_CANDIDATES%" --pdf-root "%FS_PDF_ROOT%" --output "%FS_REVIEW_OUTPUT%" --mode batch
if errorlevel 1 goto :verify_error
goto :verify_done
:verify_interactive
set "FS_AUDITOR="
set /p "FS_AUDITOR=Auditor identity: "
if not defined FS_AUDITOR goto :menu
"%FS_PY%" "data_factory\verify_candidates.py" --input "%FS_CANDIDATES%" --pdf-root "%FS_PDF_ROOT%" --output "%FS_REVIEW_OUTPUT%" --mode interactive --auditor "%FS_AUDITOR%"
if errorlevel 1 goto :verify_error
:verify_done
echo [OK] Verification completed. Batch mode never approves records.
pause
goto :menu

:ingest
set "FS_APPROVED="
set /p "FS_APPROVED=approved_observations.json path: "
set "FS_DATASET="
set /p "FS_DATASET=verified_dataset.json path: "
if not defined FS_APPROVED goto :menu
if not defined FS_DATASET set "FS_DATASET=data\verified_dataset.json"
echo Dry-run and dataset regression check will run first.
"%FS_PY%" "data_factory\ingest_verified_data.py" --approved "%FS_APPROVED%" --dataset "%FS_DATASET%"
if errorlevel 1 goto :ingest_error
choice /c YN /m "Apply additive approved records after reviewing dry-run output?"
if errorlevel 2 goto :menu
"%FS_PY%" "data_factory\ingest_verified_data.py" --approved "%FS_APPROVED%" --dataset "%FS_DATASET%" --apply
if errorlevel 1 goto :ingest_error
echo [OK] Additive ingestion completed; historical values were not overwritten.
pause
goto :menu

:benchmark
set "FS_BENCH_OUTPUT="
set /p "FS_BENCH_OUTPUT=Benchmark JSON output path (for example D:\FinSight\18_Advisor_Reports\bank_benchmarking.json): "
if not defined FS_BENCH_OUTPUT goto :menu
"%FS_PY%" "research\benchmarking_engine.py" --input "data\verified_dataset.json" --output "%FS_BENCH_OUTPUT%"
if errorlevel 1 goto :research_error
echo [OK] Benchmarks generated. Missing CASA and NIM inputs remain unavailable.
pause
goto :menu

:campaign
set "FS_CAMPAIGN_OUTPUT="
set /p "FS_CAMPAIGN_OUTPUT=18_Advisor_Reports campaign output folder: "
if not defined FS_CAMPAIGN_OUTPUT goto :menu
"%FS_PY%" -c "import PIL" >nul 2>nul
if not errorlevel 1 goto :campaign_ready
echo [SETUP] Pillow is needed for PNG output; CSV and HTML need no optional graphics package.
choice /c YN /m "Install declared Data Factory dependencies now?"
if errorlevel 2 goto :campaign_without_png
"%FS_PY%" -m pip install -r "data_factory\requirements.txt"
if errorlevel 1 goto :campaign_error
:campaign_ready
"%FS_PY%" "scripts\run_deposit_campaign_simulation.py" --csv --html --png --output-dir "%FS_CAMPAIGN_OUTPUT%"
if errorlevel 1 goto :campaign_error
goto :campaign_done
:campaign_without_png
"%FS_PY%" "scripts\run_deposit_campaign_simulation.py" --csv --html --output-dir "%FS_CAMPAIGN_OUTPUT%"
if errorlevel 1 goto :campaign_error
:campaign_done
if errorlevel 1 goto :campaign_error
echo [OK] Synthetic DEC-001 scenarios exported. Not an approved recommendation.
pause
goto :menu

:executive_brief
set "FS_BRIEF_OUTPUT="
set /p "FS_BRIEF_OUTPUT=18_Advisor_Reports executive brief output folder: "
if not defined FS_BRIEF_OUTPUT goto :menu
"%FS_PY%" "research\build_executive_brief.py" --input "data\verified_dataset.json" --output-dir "%FS_BRIEF_OUTPUT%"
if errorlevel 1 goto :research_error
echo [OK] Executive brief created with source coverage and data availability caveats.
pause
goto :menu

:table_error
echo [ERROR] Table extraction did not complete; candidates remain unverified.
pause
goto :menu
:normalize_error
echo [ERROR] Candidate normalization did not complete.
pause
goto :menu
:verify_error
echo [ERROR] Verification failed. No auto-approval was performed.
pause
goto :menu
:ingest_error
echo [ERROR] Ingestion stopped. Regression gates or validation rejected the update.
pause
goto :menu
:research_error
echo [ERROR] Research benchmark/brief did not complete.
pause
goto :menu
:campaign_error
echo [ERROR] Campaign export failed. Check whether Pillow is installed for PNG.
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
