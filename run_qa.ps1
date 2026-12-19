# Runs the QA suite in two passes and keeps each pass's reports separate.
# Pass 1: parallel tests (state-safe). Pass 2: serial tests (reset global state).
# Start the SUT first with SUT_TEST_MODE=1 (see README).

$ErrorActionPreference = "Stop"
$py = ".\.venv\Scripts\python.exe"

New-Item -ItemType Directory -Force reports | Out-Null

& $py -m pytest -m "not serial" -n 3 -p no:cacheprovider `
    --junitxml=reports/junit-parallel.xml `
    --html=reports/report-parallel.html --self-contained-html `
    --json-report --json-report-file=reports/report-parallel.json
$parallel = $LASTEXITCODE

& $py -m pytest -m serial -p no:cacheprovider `
    --junitxml=reports/junit-serial.xml `
    --html=reports/report-serial.html --self-contained-html `
    --json-report --json-report-file=reports/report-serial.json
$serial = $LASTEXITCODE

if ($parallel -ne 0 -or $serial -ne 0) { Write-Output "QA suite FAILED"; exit 1 }
Write-Output "QA suite PASSED"
