# Sample test report

Results from the last local run of the QA suite against the SUT in test mode. Run on 2026-12-19. Generated from the JSON report; no traces, logs or local paths are included.

| Test file | Passed | Expected failures | Total |
|---|---:|---:|---:|
| test_api.py | 26 | 0 | 26 |
| test_auth.py | 4 | 2 | 6 |
| test_contracts.py | 10 | 0 | 10 |
| test_day4_framework.py | 5 | 0 | 5 |
| test_fault_isolation.py | 8 | 0 | 8 |
| test_state.py | 2 | 0 | 2 |
| test_ui.py | 10 | 0 | 10 |
| **Total** | **65** | **2** | **67** |

**Expected failures** are tests marked `xfail(strict=True)` that document known flaws:
- `test_auth.py::test_unknown_session_returns_401`: the API returns 404, not 401.
- `test_auth.py::test_anonymous_caller_cannot_read_session`: the `/sessions/{id}` endpoint has no ownership check (BOLA).

To reproduce, see the run commands in the README. The runner writes JUnit XML and HTML and JSON reports to `reports/`.