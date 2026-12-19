#!/usr/bin/env bash
# Runs the QA suite in two passes and keeps each pass's reports separate.
# Pass 1: parallel tests. Pass 2: serial tests (they reset global SUT state).
# Start the SUT first: SUT_TEST_MODE=1 uvicorn sut_app.main:app --port 8000

set -euo pipefail
PY=${PYTHON:-python3}
mkdir -p reports

$PY -m pytest -m "not serial" -n 3 -p no:cacheprovider \
  --junitxml=reports/junit-parallel.xml \
  --html=reports/report-parallel.html --self-contained-html \
  --json-report --json-report-file=reports/report-parallel.json

$PY -m pytest -m serial -p no:cacheprovider \
  --junitxml=reports/junit-serial.xml \
  --html=reports/report-serial.html --self-contained-html \
  --json-report --json-report-file=reports/report-serial.json

echo "QA suite PASSED"
