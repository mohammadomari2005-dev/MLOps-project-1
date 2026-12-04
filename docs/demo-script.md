# Deployment demo script (minikube + Argo CD)

Commands to set up the deployment and show its reliability, with the **real outputs** recorded on 4 Dec 2026.
All commands are for PowerShell on Windows (use `curl.exe`, not `curl`). Docker Desktop must be running.

Versions used: minikube v1.39.0 (Kubernetes v1.37.0), Argo CD v3.6.4.

## 0. Setup (once)

```powershell
minikube start --driver=docker
kubectl get nodes                       # minikube   Ready

# Argo CD, pinned to a release
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/v3.6.4/manifests/install.yaml
kubectl -n argocd get pods              # all 7 pods Running

# Hand k8s/ on main to Argo CD (the only manual apply; Git does the rest)
kubectl apply -n argocd -f argocd/application.yaml
kubectl -n argocd get app churn-api     # SYNC STATUS Synced, HEALTH STATUS Healthy
```

Argo CD UI (optional): `kubectl -n argocd port-forward svc/argocd-server 8082:443`, open https://localhost:8082, user `admin`, password:

```powershell
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | %{ [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($_)) }
```

## 1. Check the service

```powershell
kubectl port-forward svc/churn-api 8081:80      # leave running, use a second terminal
curl.exe localhost:8081/health
curl.exe -X POST localhost:8081/predict -H "Content-Type: application/json" --data-binary "@sample_request.json"
kubectl exec deploy/churn-api -- id
```

```
{"status":"ok","model_version":"adb2c8b","data_file":"data/churn_v1.csv","data_sha256":"76a6447e764b","auc":0.798,"f1":0.495,...}
{"churn_probability":0.827,"model_version":"adb2c8b"}
uid=10001(app) gid=10001(app) groups=10001(app)
```

`model_version` is the commit that built the image, which is also the image tag on GHCR.

## 2. Self-heal: a manual change is reverted by Argo CD

```powershell
kubectl scale deploy/churn-api --replicas=1
kubectl get deploy churn-api -w
```

```
t=3s replicas=1
t=6s replicas=2      <- Argo CD put back what Git says (selfHeal: true)
```

## 3. Delete a pod: Kubernetes replaces it

```powershell
kubectl get pods -l app=churn-api
kubectl delete pod <one-pod-name>
kubectl get pods -l app=churn-api -w
```

```
NAME                         READY   STATUS    RESTARTS   AGE
churn-api-7d74fc5848-46mqg   1/1     Running   0          3m38s
churn-api-7d74fc5848-x5ng6   1/1     Running   0          15m

pod "churn-api-7d74fc5848-46mqg" deleted from default namespace

(2s later)
churn-api-7d74fc5848-6wtpb   0/1     Running   0          2s      <- new pod, not ready yet
churn-api-7d74fc5848-x5ng6   1/1     Running   0          15m     <- still serving

(after ready)
churn-api-7d74fc5848-6wtpb   1/1     Running   0          11s
churn-api-7d74fc5848-x5ng6   1/1     Running   0          15m
```

## 4. Rolling update: a new version through a PR

1. CI pushes an image tagged with the short SHA (here `2ac004e`, from Actions → ci → Run workflow on `main`).
2. A PR changes one line in `k8s/deployment.yaml`: `image: ...:adb2c8b` → `image: ...:2ac004e` (PR #5).
3. Merge it. Argo CD sees the new commit on `main` (it polls about every 3 minutes;
   `kubectl -n argocd annotate app churn-api argocd.argoproj.io/refresh=normal --overwrite` makes it look now).

```powershell
kubectl get pods -l app=churn-api -w
```

Recorded (pod, ready, image, phase):

```
19:30:25  argo: Synced Progressing
churn-api-7d74fc5848-6wtpb   true    adb2c8b   Running
churn-api-7d74fc5848-x5ng6   true    adb2c8b   Running
churn-api-8b9488d4f-gcm5x    false   2ac004e   Pending     <- one new pod first (maxSurge: 1)

19:30:49
churn-api-7d74fc5848-6wtpb   true    adb2c8b   Running
churn-api-7d74fc5848-x5ng6   true    adb2c8b   Running
churn-api-8b9488d4f-5kp95    false   2ac004e   Running
churn-api-8b9488d4f-gcm5x    true    2ac004e   Running     <- ready, so one old pod can go

19:31:01  argo: Synced Healthy
churn-api-8b9488d4f-5kp95    true    2ac004e   Running
churn-api-8b9488d4f-gcm5x    true    2ac004e   Running
```

36 seconds, and never fewer than 2 ready pods (`maxUnavailable: 0`), so no downtime.
`curl.exe localhost:8081/health` now shows `"model_version":"2ac004e"`.

## 5. Rollback: `git revert` the deploy PR

```powershell
git switch -c rollback/adb2c8b
git revert -m 1 <merge-commit-of-the-deploy-PR>     # with a squash merge: git revert <commit>
git push -u origin rollback/adb2c8b                 # open a PR, merge it
```

PR #6 merged at 19:34:45. Argo CD picked it up by itself at 19:38:14 (normal polling):

```
19:38:14  argo: Synced Progressing
churn-api-7d74fc5848-6n26p   false   adb2c8b   Running
churn-api-8b9488d4f-5kp95    true    2ac004e   Running
churn-api-8b9488d4f-gcm5x    true    2ac004e   Running

19:38:27
churn-api-7d74fc5848-6m48l   false   adb2c8b   Running
churn-api-7d74fc5848-6n26p   true    adb2c8b   Running
churn-api-8b9488d4f-5kp95    true    2ac004e   Running

19:38:37  argo: Synced Healthy
churn-api-7d74fc5848-6m48l   true    adb2c8b   Running
churn-api-7d74fc5848-6n26p   true    adb2c8b   Running
```

23 seconds, no downtime. The pods are back in ReplicaSet `7d74fc5848`, the same one as before the update:
the rollback is the old version again, not a new build. Git history shows every deploy and every rollback.
