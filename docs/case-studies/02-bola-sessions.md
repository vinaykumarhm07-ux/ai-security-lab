# Case study 2: unauthenticated read of `/sessions/{id}` (BOLA)

**Risk.** Anyone who knows a session ID can read that session's record. No login is needed. This is an OWASP API "broken object-level authorization" (BOLA) issue.

**Test.** `tests/qa/test_auth.py::test_anonymous_caller_cannot_read_session`. It is marked as an expected failure. Today the endpoint returns 200, and the test documents that it should return 401 or 403. The test stays marked until the fix lands; a strict expected failure turns into a failure as soon as the endpoint is fixed, to prompt removing the marker.

**Related finding.** An unknown session returns 404 rather than 401. Covered by `test_unknown_session_returns_401`, also an expected failure.

**Production note.** Check that the caller owns the record. Return 404 to anyone who doesn't, so the caller can't tell whether the record exists.

**Limits.** The seeded session `session_001` has a predictable ID. New logins use random IDs, so guessing is much harder for those.