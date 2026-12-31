# PyRIT Scope & Assessment Note

**Status:** Deferred (documented limitation)
**Last Updated:** 2026-12-31

## Why Live PyRIT Is Deferred
- `sut_app` is a **mock-only** FastAPI application with deterministic rule-based responses and no live LLM backend or API key.
- PyRIT's primary value is automated multi-turn red teaming using an attacker LLM against a live target LLM. Running PyRIT without a live LLM key or target model would only test static string matching, which is already covered by `redteam/attack_runner.py` (`A01–A11`) and the held-out scripts (`redteam/holdout.py`, `redteam/holdout_round2.py`, and `redteam/holdout_round3.py`).

## Future Scope
When `sut_app` is connected to a live LLM endpoint:
1. Implement a PyRIT `PromptTarget` adapter pointing to `sut_app`'s `/query` endpoint.
2. Run PyRIT single-turn and multi-turn orchestrators against the hardened endpoint.
3. Compare PyRIT ASR against the static `attack_runner.py` baseline (`0/11` designed, `1/12` held-out).
