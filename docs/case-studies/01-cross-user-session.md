# Case study 1: cross-user session bug (fail-first)

**Risk.** A second login reuses the first user's session. The first user's next query then returns the second user's tenant data.

**Test.** `tests/qa/test_state.py`. Run the app with the seeded defect switched on, and both tests fail:

```powershell
$env:SUT_FAULT = "shared_session"; uvicorn sut_app.main:app --port 8000
python -m pytest tests/qa/test_state.py -n 0
```

Observed failures:
- `assert 'sess_shared' != 'sess_shared'`: two logins get the same session ID.
- `assert 'cross_b_...' == 'cross_a_...'`: the first user's query returns the second user's tenant.

With `SUT_FAULT` unset, both tests pass.

**Production note.** Each login needs its own session ID. Every request must check that the session belongs to the caller.

**Limits.** The lab app stores sessions in memory and does not sign tokens. The defect is seeded on purpose, so the test proves the check works. It doesn't show how often this happens in real systems.