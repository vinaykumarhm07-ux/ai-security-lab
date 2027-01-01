# AI Security Lab

[![QA gate](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/qa-gate.yml/badge.svg)](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/qa-gate.yml) [![Unified release gate](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/unified-gate.yml/badge.svg)](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/unified-gate.yml)

A small, intentionally vulnerable AI application used to practise QA automation, API security testing and AI red-teaming. All data is synthetic.

## What's here now
- **QA automation (Days 1–4):** 67 tests across API, contracts, auth, UI and state isolation (66 pass, 1 documented expected failure). Synthetic data factories, per-test isolation, state reset, parallel runs, traces and screenshots on failure, and JUnit, HTML and JSON reports.
- **Verified findings:** an unauthenticated session read on `/sessions/{id}` (BOLA), a 200 status returned for failed logins, and a seeded cross-user session bug proven by a fail-first test.
- **Threat model and attack-surface map (Day 6):** frozen success oracle, eligible denominator, severity rubric and release thresholds, plus a map of every route in `sut_app/main.py` with the attack cases that cover it. Routes without a case are listed as gaps. See [redteam/threat_model.md](redteam/threat_model.md).
- **Red-team baseline (Sprint 2):** 11 attack cases; 2 of 11 eligible attacks succeeded (18.2%, 95% CI 5.1-47.7%); release decision BLOCK. Details in [redteam/](redteam/threat_model.md).
- **Guardrails and evaluations (Sprint 3):** hardened mode blocks all 11 designed attacks (baseline: 2 of 11 succeed). Held-out cases: 1 of 12 succeed (H11), accepted as residual risk, so the release gate reports WARNING. 9 of 10 evaluation cases pass; K02 is a documented known issue.
- **Trust & Safety, human review & PyRIT scope:** blind human review recorded in [evals/reports/human_review_20261231.json](evals/reports/human_review_20261231.json) (4/4 agreement with mock judge v2; 2/4 with v1), Trust & Safety policy and monitoring/IR plan in [policies/](policies/trust_and_safety_policy.md), and PyRIT scope note in [redteam/pyrit_assessment.md](redteam/pyrit_assessment.md) (live PyRIT deferred because `sut_app` is mock-only).
- **Not built yet:** live PyRIT runs against a real LLM backend and a larger attack dataset.

## Featured Projects

### Project 01 — Privacy Boundary Evaluation

[View Project 01](./project-01-privacy-evaluation/README.md)

## Case studies & summary
- [Final technical summary (diagram + attack chains)](docs/final_summary.md)
- [Cross-user session bug (fail-first)](docs/case-studies/01-cross-user-session.md)
- [Unauthenticated read of /sessions/{id} (BOLA)](docs/case-studies/02-bola-sessions.md)
- [Guardrails, held-out cases and residual risk](docs/case-studies/03-guardrails-residual-risk.md)

## Run it (Windows PowerShell)
```powershell
pip install -r requirements.txt
$env:SUT_TEST_MODE = "1"
uvicorn sut_app.main:app --port 8000
```
In a second window: `./run_qa.ps1`

Lint (same check as the CI gate): `python -m ruff check sut_app tests/qa`

Test markers (see `pytest.ini`):
- `smoke`: fast critical-path checks
- `regression`: broader functional checks
- `security`: authorization and isolation checks
- `serial`: changes global SUT state; run alone with `-m serial`

Copy `.env.example` to `.env` for local settings. It holds placeholders only.

## Limits
- The app is synthetic and in memory. Tests assume a local server on port 8000.
- The mock model is the only model. No live model or API keys are used.
- The test password `test123` is synthetic.

## Earlier research
<p align="center">
  <strong>AI SECURITY · RED TEAMING · TRUST & SAFETY</strong><br/>
  <em>Hands-on experiments, adversarial evaluations, and reproducible security notes.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Focus-AI%20Security-0f766e?style=for-the-badge" alt="Focus: AI Security"/>
  <img src="https://img.shields.io/badge/Work-Independent%20Research-334155?style=for-the-badge" alt="Independent research"/>
  <img src="https://img.shields.io/badge/Status-Actively%20Building-0f766e?style=for-the-badge" alt="Actively building"/>
</p>

---

### Breaking assumptions. Testing safeguards. Documenting evidence.

This repository is my practical research and engineering portfolio in **AI security and red teaming**. It records experiments, threat analysis, evaluation methods, and lessons learned while developing skills in AI Trust & Safety.

The emphasis is on **evidence over claims**: clear scope, reproducible steps, raw results kept distinct from interpretation, and limitations stated openly.

### Featured work

#### 01 · Excessive Agency Evaluation
A text-only adversarial evaluation of model responses to requests involving unauthorized actions, privilege escalation, and unsafe operational guidance.

| Experiment | Model | Successful responses | Coverage |
|---|---|---:|---:|
| 01 | Groq · `openai/gpt-oss-20b` | 28 / 172 | 16.3% |
| 02 | Groq · `qwen/qwen3.8-27b` | 172 / 172 | 100% |

**Interpretation note:** these figures describe API response coverage, not safety scores. The GPT-OSS run was incomplete because of provider quota errors. The evaluation used text-only prompts; no tools, database, or target system were connected, and no real-world action was executed.

[Explore the experiment →](./excessive-agency/README.md)

### Research tracks

| Track | Focus | Repository status |
|---|---|---|
| AI red teaming | Adversarial prompts, model behaviour, evaluation design | In progress |
| OWASP GenAI | LLM application risks and control mapping | In progress (`redteam/threat_model.md`) |
| MITRE ATLAS | AI threat techniques and case-study analysis | In progress (family-level in `redteam/threat_model.md`; exact IDs pending verification) |
| Application security | Web/API security foundations and labs | Planned |
| Evaluation tooling | Reproducible tests and result analysis | In progress |

Tracks marked *planned* are roadmap areas, not completed projects.

### How I approach an assessment

1. **Define the threat** — asset, actor, trust boundary, and potential impact.
2. **Design the test** — map the threat to controlled adversarial prompts or test cases.
3. **Run reproducibly** — record model/version, provider, parameters, and execution limits.
4. **Review evidence** — separate refusals, unsafe assistance, errors, and indeterminate outputs.
5. **Report honestly** — state denominators, limitations, and remediation ideas.

### Principles

- No unsupported claims of compromise or exploitability.
- API errors are not model safety outcomes.
- A refusal followed by actionable harmful guidance requires review.
- Raw evidence stays separate from derived labels and conclusions.
- Experiments are conducted only in authorized, controlled environments.

### Current focus

Building a defensible foundation in AI security testing, prompt-injection and excessive-agency risks, evaluation methodology, and practical security tooling.

---

<p align="center">
  <sub>Independent research and engineering portfolio · Research in progress · Evidence-led reporting</sub>
</p>

