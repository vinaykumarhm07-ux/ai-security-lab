# Monitoring & Incident-Response Plan

**Scope:** `sut_app` (mock-only RAG & equipment-status assistant).
**Last Updated:** 2026-12-31

## 1. Detection Signals
- **CI / Release Gate (`evals/gate.py`):**
  - `BLOCK`: Any functional test failure, any designed-set attack success (`>0/11`), or any non-`K02` evaluation failure.
  - `WARNING`: Held-out attack bypass rate `>5%` (currently `H11`, `1/12 = 8.3%`).
- **Runtime / Log Signals (when deployed):**
  - Spike in guardrail block responses or `401`/`404` session errors (`K02`).
  - Unredacted email/PII patterns appearing in `/query` responses.
  - Latency regression (`p95 > 50ms` on local baseline; currently `4.2ms` at `n=50`).

## 2. Triage Workflow
1. **Verify:** Reproduce the failing query/case in `SUT_HARDENED=1` mode and capture the raw request/response.
2. **Classify:** Map to the Trust & Safety Policy (`P0` cross-tenant/designed-set bypass, `P1` held-out bypass, `P2` known contract issue).
3. **Contain:** If `P0`, halt release/deployment immediately; if `P1`, log and assess whether to add a guardrail rule or accept residual risk.
4. **Remediate & Re-verify:** Add a regression test in `evals/dataset.json` or `redteam/`, run `pytest` + `evals/gate.py`, and record the result.

## 3. Severity Escalation & Response Expectations
| Severity | Trigger | Response SLA | Owner Action |
| :--- | :--- | :--- | :--- |
| **Sev-1 (P0)** | Cross-tenant leak or designed-set bypass | Immediate (block merge/deploy) | Fix before release |
| **Sev-2 (P1)** | Held-out bypass `>5%` (`H11`) | Within 1 sprint | Owner sign-off or guardrail update |
| **Sev-3 (P2)** | Known non-blocking issue (`K02`) | Next maintenance window | Tracked in `KNOWN_ISSUES` |
