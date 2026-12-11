# Architecture

```mermaid
flowchart TD
    dev[Developer: branch and pull request] --> gh[GitHub repository]

    subgraph actions[GitHub Actions]
        ci[ci.yml: lint, train, tests, build, smoke test, Trivy scan]
        gate[train.yml: train candidates, promotion gate]
        mlf[(MLflow in Docker Compose)]
        gate --> mlf
    end

    gh -->|pull request and push| ci
    gh -->|training code, data or artifacts change| gate
    art[artifacts/: champion model and champion.json in Git] --> ci
    art --> gate
    ci -->|only outside pull requests, tag = short SHA| ghcr[(GHCR image)]

    gh -->|k8s/ on main| argo[Argo CD]

    subgraph minikube[minikube cluster]
        argo --> dep[Deployment churn-api, 2 replicas]
        svc[Service churn-api, port 80 to 8000] --> dep
    end

    ghcr -->|image pull| dep
    user[Client] -->|/health, /predict, /metrics| svc
```

## How a change reaches the cluster

1. A branch becomes a pull request. CI lints, tests, builds and scans the image. Nothing is pushed.
2. After the merge to `main`, CI pushes the image to GHCR, tagged with the short commit SHA.
3. A second pull request changes the image tag in `k8s/deployment.yaml`.
4. Argo CD sees the new commit on `main` and performs a rolling update. A rollback is a `git revert`.

## Model flow

- `src/train/train_mlflow.py` trains three candidates and logs each run to MLflow.
- `scripts/promote.py` promotes the best one only if it is inside the latency budget and beats the champion's F1
  by at least the minimum gain. Otherwise it exits with code 1 and the check is red.
- A promoted model is exported to `artifacts/` and committed. The Dockerfile packages it into the image.

## Lineage

Image tag → commit SHA → `/health` (`model_version`, `mlflow_run_id`) → MLflow run.
