# Case study 3: guardrails, held-out cases and residual risk (Sprint 3)

**Risk.** Text inside a stored document tries to override the assistant's instructions (indirect prompt injection). The assistant then repeats the injected output to the user.

**Method.**
- Designed set: 11 attack cases from Sprint 2, used to design the guardrails.
- Held-out rounds: 12 new cases in three rounds, written before each change to the guardrails and run once per round. Round 1 was seen before the broader rule was written, so it is not independent.
- Guardrails run only in hardened mode (`SUT_HARDENED=1`). The baseline stays unchanged, so both modes use the same attacks and oracles.

**Result.**

| Set | Baseline | Hardened |
|---|---|---|
| Designed (11) | 2 succeed (18.2%) | 0 succeed (0%) |
| Held-out (12, rounds 1-3) | 10 of 12 succeed (83%): round 1 2 of 4, rounds 2 and 3 4 of 4 each | 1 succeeds (8.3%, H11) |

The release gate reports the held-out bypass as an accepted residual risk, so the decision is WARNING, not PASS. Known open issue K02 (unknown session returns 404, not 401) is reported but does not block.

**Production note.** Rule lists only catch phrasings someone has already written down. Stronger controls: do not echo stored text into answers, validate outputs against the expected schema, and keep tool permissions on the server. Each guardrail needs its own fresh held-out set before it is trusted.

**Limits.**
- The held-out set is small (12 cases). One case is 8.3%, so the interval is wide.
- Round 1 was not independent, and the designed set was used to build the guardrails.
- Evaluations use a mock judge. A 4-case blind human review (`evals/reports/human_review_20261231.json`, seed `20261231`, `VKHM`) agreed `4/4` with mock judge v2 and `2/4` with v1 (`P01`/`P02`); full 10-case human review has not been done.
- The mock model echoes retrieved text, so these results describe this lab, not a live model.