# DockCast

DockCast is a Boston bike-share forecasting project that will combine historical Bluebikes trip demand with live station status to project near-term bike/dock pressure.

> **Status:** Day 1 bootstrap. The forecasting product is not implemented yet.

## Product goal

A station can be usable now and become empty or full by the time a rider arrives. DockCast is being built to answer a future-facing question: **will this station likely still work for me in about 30 minutes?**

## Planned v0.1 flow

```text
Historical trips -> preprocessing/features -> trained model
                                      |
Live GBFS -> normalized snapshots -> forecast service -> FastAPI -> React/TypeScript UI
                         |
                     PostgreSQL
```

The backend will remain a modular monolith for v0.1. Kafka, Redis, cloud deployment, weather, and advanced models are stretch work only after the core path works end to end.

## Current repository structure

```text
dockcast/
├── docs/                 # architecture, model, demo, and local decision notes
├── data/                 # local raw/processed data; datasets are gitignored
├── src/dockcast/         # Python package, organized by responsibility
├── models/               # local trained model artifacts
├── frontend/             # React + TypeScript app later in the week
├── tests/                # unit and integration tests
├── scripts/              # reproducible project commands/workflows
└── .github/workflows/    # CI configuration when added
```

## Local setup

Python 3.11+ is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
ruff check .
```

Expected bootstrap result: the smoke tests pass and Ruff reports no lint errors.

## Model and data plan

For v0.1, DockCast will predict **station net flow** over one fixed horizon:

```text
net_flow = arrivals - departures
```

The predicted flow will later be combined with the current live bike/dock count to project future availability. Historical evaluation will use a chronological holdout and compare the ML model against zero-change and seasonal historical-average baselines.

No model metrics are reported yet because no model has been trained.

## Testing and CI

Current: bootstrap unit smoke tests.

Planned: transformation tests, chronological-split leakage checks, GBFS normalization tests, forecast projection tests, API/database integration tests, and GitHub Actions.

## Known limitations / non-goals

The initial version will not build authentication, payments, a mobile app, an LLM/chatbot, Kubernetes, Spark, microservice sprawl, route optimization, or full rebalancing optimization.

## Project docs

- `docs/ARCHITECTURE.md`: architecture decisions as the system becomes real.
- `docs/MODEL_CARD.md`: model task, data, evaluation, and limitations once trained.
- `docs/DEMO_NOTES.md`: demo flow and measured facts for the final release.
- `docs/DECISIONS.md`: **local-only** interview notes. It is intentionally gitignored.
