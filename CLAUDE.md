# CLAUDE.md — AI381 MLOps, Project Part 1

This file gives Claude Code the full context of the project. Read it fully before doing anything.

## 0. How to work with me

- I am **Mohammad Alomari** (student ID 169354), a student in AI381 MLOps at JUST (instructor: Dr. Tariq Al-Omari).
- **Reply in Arabic (Jordanian dialect)** and keep technical terms in English. Keep answers short, step by step and beginner friendly. Do only the required work, with no extra sections or features.
- Before each change, say in one line what you will do and why. After it, tell me the exact command to run or verify.
- **Commits must be under my own git identity** (my name and email from `git config`). Never commit as someone else. Graders check `git shortlog -sn`, and my video must show my own commits.
- Never commit secrets (tokens, `.env`, passwords). Use GitHub Secrets / `GITHUB_TOKEN`.
- Never push directly to `main`. Every change goes through a branch, a PR, green CI and a squash merge.
- **Before editing any file, read it in the repo.** The details in this file about the starter come from an earlier analysis; the repo is the source of truth. If something here contradicts the repo, tell me.
- Things you cannot verify from here (GitHub Actions runs, GHCR, minikube, Argo CD) must be checked for real by me; tell me what to look at.

## 1. The assignment (official requirements)

Project Part 1: worth 15% of the course. Groups of 3–5 (we are **4**).

**Deadline: Saturday 12 December 2026, 11:59 PM (Asia/Amman). Nothing is accepted after it.**

### Must have
1. A **FastAPI** service with **at least 10 tests**
2. A **Dockerfile** following the **Lab 2 practices**
3. **CI** with tests, a **security scan** and **image push**
4. **MLflow tracking** with a **promotion gate**
5. **Deployment to minikube** with manifests in Git (**GitOps**)
6. **README**, **runbook**, **architecture diagram** and **COST.md**

### Milestones
| When | What |
|---|---|
| End of Topic 4 | Join a group on e-learning |
| Topic 6 | **Green CI on `main`** |
| Sat 12 Dec (due) | Repo link submitted on e-learning (once per group); deployed on minikube; each member's video on Microsoft Teams |

### Group grade (60%) — graded from `main` at the deadline
| Criterion | Points |
|---|---|
| Engineering quality (code, tests, structure) | 30 |
| Automation: CI, promotion gate, GitOps | 25 |
| Deployment and reliability | 25 |
| Documentation and cost | 20 |

### Individual grade (40%) — my own video
- 6–8 minutes, alone, face + voice, screen showing code.
- Starts on my **e-learning profile page** (name + student ID visible); I say my name and ID.
- File name: `169354_Mohammad_Alomari_Project1.mp4`, turned in on the Teams assignment.
- Parts: (1) the part I built, **my commits**, explained — 40; (2) **another member's component** explained — 30; (3) reflection: decisions, trade-offs, what I learned — 30.
- Must also fill in the **Project Part 1 self-check** form (required; a video without it is incomplete).

### Submission
- One member submits the repo link on e-learning; anyone can update it until the deadline.
- **Share the repo with `talomari@just.edu.jo`.**

## 2. Decision: we build on top of the Lab 3 starter

The instructor allowed us to continue on his **Lab 3 starter code**. So:
- We do **not** write the service from scratch. We create a **new team repo** and import the starter as the first commit, then improve it to meet the must-haves.
- My personal Lab 3 submission (`github.com/mohammadomari2005-dev/ai381-lab3`) stays as is. **The project uses a new repo.**
- Keep the starter's structure, names and behavior unless a requirement needs a change. Don't refactor for taste.

### What the starter contains (verify in the repo)
- **Service:** `src/app/main.py` (FastAPI). It loads the model **at import time** from `MODEL_DIR` (in the image: `/app/models`). Endpoints: `/health` (returns `model_version` = commit and `mlflow_run_id`), `/predict`, `/metrics` (Prometheus). **Do not convert it to lifespan.**
- **Contract:** `src/app/schema.py`, Pydantic `Customer` model; it is the input contract between the model and the API.
- **Training:** `src/train/train_mlflow.py`, run with `python -m src.train.train_mlflow`. Logs to MLflow and registers the model `churn-model`.
- **MLflow:** Docker Compose, MLflow 3.17.0 on port 5000, volume `mlflow-data`.
- **Gate:** `scripts/promote.py`. With no champion it promotes the best F1 within the latency budget. With a champion it promotes only if F1 ≥ champion F1 + `MIN_GAIN`, otherwise prints `BLOCKED` and exits 1. Defaults `LATENCY_BUDGET_MS=25`, `MIN_GAIN=0.005`. Compares F1 only. Champion alias: `champion`.
- **Artifacts:** `artifacts/champion.json`, `artifacts/metadata.json`, `artifacts/model.joblib`, committed through `.gitignore` exceptions (`artifacts/*` + 3 exceptions).
- **Tests:** 9 existing tests (all pass).
- **CI:** `.github/workflows/ci.yml` (test job + build job), `.github/workflows/train.yml`, `deploy-azure.yml.example` (**delete it**, we don't use Azure).
- **Docker:** `Dockerfile`, `.dockerignore` (excludes tests, scripts, `*.md`, models).
- **Tooling:** `pyproject.toml` (ruff, line-length **125**, rules E, F, I). `requirements.txt` (fastapi 0.143.0, uvicorn 0.54.0, pandas 3.0.6, scikit-learn 1.9.1, joblib, numpy, scipy, pydantic 2.14.0, prometheus-client). `requirements-dev.txt` (pytest 9.1.1, httpx2 2.13.1, ruff 0.17.0, mlflow==3.17.0). `sample_request.json`.
- Lineage: image tag → commit SHA → MLflow run.

### Known starter problems (found earlier) and fixes
1. **Tree models fail at `log_model`** with skops `UntrustedTypesFoundException`. Fix: pass `serialization_format="cloudpickle"` to `log_model`. Split the line so it stays ≤125 chars (ruff).
2. **`train.yml` goes red on any PR/push that doesn't improve the model** (identical retrain → `BLOCKED`). Fix: remove the `push` trigger, add a `paths:` filter (training code / data only), and **do not** make it a required check (a path-filtered required check stays "Pending" forever).
3. In `train.yml`, `BATCH` must be the same in the train step and the gate step. It compares with `champion.json` from the base branch.
4. In `ci.yml`, the build job is skipped on PRs. Change it so the image is **built and scanned on PRs** but **pushed only on non-PR** (push to `main`). Add `artifacts/**` to the push `paths`.

## 3. Lab 2 practices the Dockerfile and CI must follow
- Multi-stage build; base image **pinned by digest**.
- Non-root numeric user (**UID 10001**); `HEALTHCHECK` on `/health`.
- `apt-get upgrade` before `USER`; remove `pip` from the runtime stage if Trivy flags its vendored libs.
- Actions **pinned by commit SHA**; least-privilege `permissions:`.
- Trivy: `--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1`.
- Push to **GHCR**, tag = **short SHA** (`${GITHUB_SHA::7}`).
- GHCR "denied" fix: package settings → Manage Actions access → repo with **Write**; workflow `permissions: packages: write`.
- GHCR package must be **Public** so minikube can pull it.
- Branch protection on `main`: PR required, required checks `test` and `build, scan and publish` (use the exact job names), squash merge.

## 4. Team split

| Who | Role | Difficulty |
|---|---|---|
| **Me (Mohammad)** | **C + D**: repo, Docker, CI, GHCR, minikube, GitOps | Hardest |
| Teammate 1 | **A**: model, MLflow, promotion gate | Medium |
| Teammate 2 | **B**: API hardening + tests + README | Easy |
| Teammate 3 | **Docs**: gate tests, architecture diagram, COST.md, runbook | Easy |

Each teammate needs real commits of their own (their video is graded on them). **Do not do their tasks in my commits.**

### Contracts between roles
- A → B: `src/app/schema.py` is the contract.
- B → me: port **8000**, `/health`, `MODEL_DIR=/app/models` (built into the image).
- Me → deployment: image `ghcr.io/<owner>/<repo>:<short-sha>`, Public, UID 10001.

### Video explain ring (part 2)
Me → explains Teammate 1's gate. T1 → T2's API/tests. T2 → T3's docs/gate tests. T3 → my CI/deployment.

## 5. My tasks (in order)

### Step 1 — Repo + first green CI (blocks everyone; do first)
1. Create the team repo on GitHub (public or private + share with `talomari@just.edu.jo` and teammates as collaborators).
2. Import the starter as the first commit. Delete `deploy-azure.yml.example`.
3. Run locally: `pip install -r requirements-dev.txt`, `ruff check .`, `pytest` (expect 9 passing).
4. Push, confirm CI is green on `main`.
5. Enable branch protection (after the checks have run once so their names appear).
6. Tell teammates to clone and start on branches.

### Step 2 — Docker + CI + GHCR
1. `Dockerfile`: pin base by digest, confirm non-root UID 10001, HEALTHCHECK, apt upgrade, remove pip if needed.
2. `ci.yml`: build + Trivy on every PR; push to GHCR only on `main`; tag short SHA; SHA-pinned actions; least-privilege permissions; add `artifacts/**` to paths.
3. `train.yml`: remove `push` trigger, path filter, keep `BATCH` consistent, not required.
4. Make the GHCR package Public; give the repo Write access.
5. Verify: `docker build`, `docker run -p 8000:8000`, `curl /health`, `curl -X POST /predict -d @sample_request.json`.

### Step 3 — minikube + GitOps
1. `k8s/deployment.yaml`: image `ghcr.io/<owner>/<repo>:<short-sha>`, replicas **2**, readiness + liveness probes on `/health` port 8000, resources requests/limits, `securityContext` (`runAsNonRoot: true`, `runAsUser: 10001`). No env needed.
2. `k8s/service.yaml`: port 80 → targetPort 8000.
3. Manual test: `kubectl apply -f k8s/`, `kubectl port-forward`, `curl /health`.
4. GitOps with **Argo CD** (the project text doesn't name a tool; Argo CD is our assumption — confirm with the instructor / Lab 5 if possible): install in minikube, `argocd/application.yaml` pointing at `k8s/` on `main`, `syncPolicy.automated` with `prune: true`, `selfHeal: true`.
5. Deploying a new version = change the image tag in `k8s/deployment.yaml` through a PR.
6. Reliability demo: delete a pod (it comes back), rolling update to a new tag, rollback with `git revert`. Record the commands and outputs for Teammate 3's runbook and for `docs/demo-script.md`.

## 6. Teammates' tasks (for reference; I only review their PRs)

**Teammate 1 (A):** run MLflow (docker compose) + training; apply the `cloudpickle` fix; choose 3 real candidates; `MODEL_SELECTION.md`; set `LATENCY_BUDGET_MS`/`MIN_GAIN`; run `python scripts/promote.py`; commit `artifacts/` in the same PR; a "worse model" branch (not merged) showing `BLOCKED`.

**Teammate 2 (B):** `model_config = ConfigDict(extra="forbid")` on `Customer`; ≥6 new API tests (wrong type, out-of-range, extra field, missing field, unknown `internet_service`, boundary values, probability in [0,1], determinism, metrics increment, startup fails with empty `MODEL_DIR` via subprocess `python -c "import src.app.main"`); keep `/health` `model_version`; replace `README.md` (what it is, how to run locally, Docker, tests, CI, deploy, links to docs).

**Teammate 3 (Docs):** `tests/test_gate.py` (load `scripts/promote.py` with importlib; monkeypatch `sys.argv`, `best_candidate`, `current_champion`, `promote`; assert `main()` returns 0 when promoting and 1 when blocked); `docs/architecture.md` (Mermaid: dev → GitHub → CI (test, Trivy, GHCR) → Git manifests → Argo CD → minikube; MLflow + gate); `COST.md` (dated official prices: GitHub Actions minutes, GHCR storage, local minikube = 0, what it would cost on a cloud); `docs/runbook.md` (symptom → check → fix table, filled from my deployment notes).

Test target: **≥10 API tests** total (9 existing + B's new ones), plus gate tests.

## 7. Final checklist (before 12 Dec 11:59 PM)
- [ ] CI green on `main` (tests + ruff + Trivy + GHCR push)
- [ ] ≥10 API tests pass; gate tests pass
- [ ] Image on GHCR (Public), tagged with short SHA
- [ ] MLflow run + `champion` alias; `artifacts/` committed; BLOCKED demo branch
- [ ] `k8s/` manifests + Argo CD app; service running on minikube
- [ ] Reliability demo done (pod delete, rolling update, rollback)
- [ ] `README.md`, `docs/runbook.md`, `docs/architecture.md`, `COST.md`
- [ ] Every member has their own merged commits
- [ ] Repo link on e-learning; repo shared with `talomari@just.edu.jo`
- [ ] Each member: video on Teams + self-check form

## 8. Open questions (ask the instructor if possible)
- Which GitOps tool is expected (Argo CD assumed)?
- Does "at least 10 tests" mean API tests only? (We plan ≥10 API tests to be safe.)
