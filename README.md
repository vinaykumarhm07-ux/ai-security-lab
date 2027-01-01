# AI Security Lab

A portfolio repository containing two independent workstreams: QA automation and AI security evaluation. Each project has its own GitHub Actions workflow and downloadable report; the project workflows do not call one another.

## Repository structure

### 1. QA Automation

| Automation | Scope | Workflow |
|---|---|---|
| API automation | API behaviour, authentication, response contracts, state isolation and fault isolation | [Run QA API](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/qa-api.yml) |
| UI automation | Browser workflows, UI behaviour, accessibility checks and UI framework checks | [Run QA UI](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/qa-ui.yml) |

The QA system-under-test is in `sut_app/`; automated tests and page objects are in `tests/qa/`. API and UI workflows install and run independently.

### 2. AI Security Lab

| Project | Scope | Workflow |
|---|---|---|
| [Excessive Agency Evaluation](./excessive-agency/README.md) | 172-prompt text-only adversarial evaluation; CI validates the published sanitized evidence and uploads it as an artifact | [Run Excessive Agency validation](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/excessive-agency.yml) |
| [Project 01 — Privacy Boundary Evaluation](./project-01-privacy-evaluation/README.md) | Synthetic salary-data privacy boundary, social engineering and deterministic evaluator tests | [Run Project 01](https://github.com/vinaykumarhm07-ux/ai-security-lab/actions/workflows/project-01.yml) |

**Evidence limitation:** the excessive-agency workflow validates the existing public metadata artifact; it does not re-query either model or claim to reproduce the original experiment. The published analysis records incomplete GPT-OSS API coverage and a limited manual review subset.

## Workflow behaviour

- Each of the four project workflows can be started manually from GitHub Actions.
- Push-triggered runs are path-filtered to the relevant project files.
- Each workflow uploads a project-specific artifact.
- The older combined QA and unified release workflows are retained as manual-only legacy workflows; they no longer run automatically on every push or pull request.

## Existing application-security work

The repository also retains the synthetic vulnerable application, threat model, red-team cases, guardrail evaluations and case studies:

- [Threat model and attack-surface map](redteam/threat_model.md)
- [Final technical summary](docs/final_summary.md)
- [Cross-user session bug](docs/case-studies/01-cross-user-session.md)
- [Unauthenticated session read (BOLA)](docs/case-studies/02-bola-sessions.md)
- [Guardrails and residual risk](docs/case-studies/03-guardrails-residual-risk.md)

## Run QA locally (Windows PowerShell)

```powershell
pip install -r requirements.txt
$env:SUT_TEST_MODE = "1"
uvicorn sut_app.main:app --port 8000
```

In a second terminal, run the complete local QA suite with `./run_qa.ps1`.

## Scope and safety

- All application data and Project 01 employee records are synthetic.
- The application uses a mock model; no live model API or paid API key is required for the QA and Project 01 workflows.
- The excessive-agency public artifact contains metadata only; raw model response text and original raw logs are not published.
- API errors and empty responses are not treated as safe model behaviour.
