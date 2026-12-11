@'

\# Architecture



```mermaid

flowchart TD

&#x20;   dev\[Developer: branch and pull request] --> gh\[GitHub repository]



&#x20;   subgraph actions\[GitHub Actions]

&#x20;       ci\[ci.yml: lint, train, tests, build, smoke test, Trivy scan]

&#x20;       gate\[train.yml: train candidates, promotion gate]

&#x20;       mlf\[(MLflow in Docker Compose)]

&#x20;       gate --> mlf

&#x20;   end



&#x20;   gh -->|pull request and push| ci

&#x20;   gh -->|training code, data or artifacts change| gate

&#x20;   art\[artifacts/: champion model and champion.json in Git] --> ci

&#x20;   art --> gate

&#x20;   ci -->|only outside pull requests, tag = short SHA| ghcr\[(GHCR image)]



&#x20;   gh -->|k8s/ on main| argo\[Argo CD]



&#x20;   subgraph minikube\[minikube cluster]

&#x20;       argo --> dep\[Deployment churn-api, 2 replicas]

&#x20;       svc\[Service churn-api, port 80 to 8000] --> dep

&#x20;   end



&#x20;   ghcr -->|image pull| dep

&#x20;   user\[Client] -->|/health, /predict, /metrics| svc

