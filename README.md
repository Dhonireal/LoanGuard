# LoanGuard: Fake Loan App Risk Detector

**Check the warning signs before you borrow.**  
![Python](https://img.shields.io/badge/Python-3.12-blue) ![Flask](https://img.shields.io/badge/Flask-3.1-green) ![License](https://img.shields.io/badge/License-MIT-lightgrey)

LoanGuard is an individual B.Tech IT cybersecurity project by Asmit Kumar (MIT Muzaffarpur). It evaluates manually supplied **public loan app details** using a deterministic, explainable 100-point rules engine. It does not provide loans or certify lenders.

## Why this exists
Misleading digital lending offers may impersonate lenders, request intrusive permissions, hide costs or pressure borrowers. LoanGuard brings five indicators together so students, first-time borrowers and small shopkeepers can identify red flags and independently verify the lender.

## Features
- Edge-to-edge responsive green/white glassmorphism UI.
- Nine specified public-app fields, three illustrative demos, score ring, verdict, five category bars, reasons and safety advice.
- Flask REST backend, strict input validation, bounded bodies and security headers.
- No database, personal-data fields, stored scans, ML, scraping, or external verification.
- Synthetic demo JSON, offline API replay, automated tests, Docker and CI configs.

## Quickstart

**Windows PowerShell** (Python installed):

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

**Linux/macOS:**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Open **http://127.0.0.1:5000/**. If port is busy, set PORT in your shell. /health returns {"status":"ok"}. No API key needed.

**Docker (optional):** `docker compose up --build`, then open http://127.0.0.1:8080/. Stop with `docker compose down`. Docker config is included, but see actual verification status below.

## Architecture

```mermaid
flowchart LR
 U[Browser form] -->|POST JSON| V[Flask validation]
 V --> S[Scorer]
 D[Fixed local rules] --> S
 S --> R[JSON result]
 R --> U
 U --> G[Safety guidance]
```

```mermaid
sequenceDiagram
 actor User
 participant Browser
 participant Flask
 participant Scorer
 User->>Browser: Select fictional sample and Analyze
 Browser->>Flask: POST /api/analyze
 Flask->>Flask: Validate input
 Flask->>Scorer: Normalized public details
 Scorer-->>Flask: Score, reasons, guide
 Flask-->>Browser: JSON
 Browser-->>User: Risk result
```

Browser → JSON validation → five pure rules → transient JSON response → result display. Local rules only; no stored analysis state.

| Layer | Technology |
|---|---|
| UI | HTML/CSS/vanilla JS |
| Server | Python/Flask |
| Reference data | Local Python constants and fictional JSON |
| Testing | unittest, Flask test client |
| Packaging | Gunicorn, Docker, Compose, GitHub Actions |
| Deployment target | IBM Cloud, after access confirmation |

## Rules (fixed)

| Category | Max |
|---|---:|
| Known bank/NBFC name match | 30 |
| Requested permissions | 25 |
| Promise/description keywords | 20 |
| Charge clarity | 15 |
| Recovery pressure | 10 |

Low 0–30, Medium 31–60, High 61–100. The complete logic is in [scoring.md](docs/scoring.md). Known-name containment is **not** lender verification.

## Demo and tests
Click High/Medium/Low risk sample, then Analyze Risk. The samples are illustrative, not accusations or endorsements.

```bash
python scripts/demo_simulator.py
python -m unittest discover -s tests -v
```

Use the active virtual environment's Python, or substitute its explicit executable path. For live HTTP replay while Flask is running:
`python scripts/demo_simulator.py --url http://127.0.0.1:5000`.
This sends local requests only and never changes a user's already-open UI or triggers scans on third-party apps. Browser demo buttons perform an independent analysis.

| Sample | Expected and API-tested |
|---|---|
| High | 97 / High Risk |
| Medium | 36 / Medium Risk |
| Low | 7 / Low Risk |

API: `GET /`, `GET /health`, `GET /api/demos`, `POST /api/analyze`. Full schema: [api.md](docs/api.md). /api/demos serves only bundled sample records.

Developer checks: `python -m pip install -r requirements-dev.txt`, then `python -m ruff check .` and `python -m pip_audit -r requirements.txt`. An audit queries vulnerability data and needs network access.

## Repository guide
- app.py: routes and request validation; config.py: operational limits and port.
- scorer.py: pure risk engine; data.py: local rule weights and safety copy.
- templates/: single HTML page; static/: visual design and browser interactions.
- samples/: fictional fixture dataset; scripts/: setup and local replay.
- tests/: API, rule, boundary and security regressions.
- docs/: requirements, diagrams, threat model, setup, demo script, evidence and guide.
- .github/workflows/: automated lint/test/audit/container build.
- Dockerfile and docker-compose.yml: non-root container setup.
- requirements*.txt: runtime and developer dependencies.
- .env.example and ignore files: environment guidance and safe exclusions.
- LICENSE, SECURITY.md, CONTRIBUTING.md, CHANGELOG.md: open-source project conventions.

## Visuals and demo
[Concept reference](docs/assets/ui-reference.png) is a mockup, not proof of runtime behaviour. See [demo guide](docs/DEMO.md) and [verification report](docs/VERIFICATION.md).

## Security, limitations and ethical use
Use only public, fictional or authorized app information. Do not paste personal data. No official RBI verification is performed, no app permissions are actually scanned, and the URL field is not fetched. A recognized name may be spoofed; unknown legitimate names can receive points. A risk score is not a probability or financial recommendation. No persistent user data; ordinary infrastructure metadata may be logged.

**LoanGuard sirf risk indicator hai. Ye RBI ki official verification nahi hai. Loan lene se pehle bank/NBFC ki official website par khud verify karein.**

See [Threat model](docs/THREAT_MODEL.md), [Security](SECURITY.md) and [setup](docs/SETUP.md).

## Roadmap
Future, only after approval: stronger reference data provenance, language variants and independently validated additional detection rules. No planned feature is claimed as implemented. IBM Bob evidence, GitHub publication and IBM Cloud deployment remain user-controlled milestones. See [publishing guide](docs/PUBLISHING.md).

License: MIT (proposed project license; review before publishing).
