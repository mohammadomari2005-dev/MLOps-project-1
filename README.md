# Churn prediction service (AI381 MLOps, Project Part 1)

A FastAPI service that returns the probability that a customer will leave (churn), with MLflow tracking,
a promotion gate, CI to GHCR and GitOps deployment to minikube.

Built on the AI381 Lab 3 starter by Dr. Tariq Al-Omari.

## API

| Endpoint | What it does |
|---|---|
| `GET /health` | Which model is running: commit, data hash, metrics |
| `POST /predict` | Churn probability for one customer |
| `GET /metrics` | Prometheus metrics |

Example request (`sample_request.json`):

```json
{"tenure_months": 5, "monthly_charges": 89.9, "contract": "month-to-month", "internet_service": "fiber", "support_calls": 3}
```

Allowed values: `tenure_months` 0-120, `monthly_charges` above 0 up to 1000, `contract` `month-to-month` /
`one-year` / `two-year`, `internet_service` `dsl` / `fiber` / `none`, `support_calls` 0-50.
Missing, extra or invalid fields get HTTP 422.

## Run locally (Windows PowerShell, Python 3.12)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m src.train.train
uvicorn src.app.main:app --port 8000
```

In a second terminal:

```powershell
curl.exe localhost:8000/health
curl.exe -X POST localhost:8000/predict -H "Content-Type: application/json" --data-binary "@sample_request.json"
```

## Docker

```powershell
docker build -t churn-api:local .
docker run --rm -p 8000:8000 churn-api:local
```

Multi-stage build, base image pinned by digest, non-root user (UID 10001), `HEALTHCHECK` on `/health`.

## Tests

```powershell
ruff check .
pytest -q
```

## CI

| Workflow | When | What |
|---|---|---|
| `ci.yml` | every PR and `main` | lint, train, tests, image build, smoke test, Trivy scan; push to GHCR only outside PRs |
| `train.yml` | PRs that change training code, data or artifacts | train the candidates in MLflow and run the promotion gate |

## Deploy

Argo CD keeps minikube equal to `k8s/` on `main`. A new version is a PR that changes the image tag in
`k8s/deployment.yaml`. A rollback is a `git revert`.

## Documentation

- [Model selection](MODEL_SELECTION.md)
- [Architecture](docs/architecture.md)
- [Deployment demo script](docs/demo-script.md)
- [Runbook](docs/runbook.md)
- [Cost](COST.md)
