\# Runbook



\## First checks



```powershell

kubectl get pods -l app=churn-api

kubectl -n argocd get app churn-api

kubectl logs deploy/churn-api --tail=50

kubectl port-forward svc/churn-api 8081:80

```



Then check the health endpoint:



```powershell

curl.exe localhost:8081/health

```



\## Troubleshooting



| Symptom | Check | Fix |

|---|---|---|

| ImagePullBackOff | Check the pod description and GHCR image tag. | Use an existing image tag through a pull request. |

| CrashLoopBackOff | Check `kubectl logs <pod> --previous`. | If the image is broken, revert the deployment commit. |

| Pod not ready | Check `kubectl describe pod <pod>`. | Review logs and readiness probe failures. |

| OOMKilled | Check pod description and memory limits. | Increase the memory limit through a PR. |

| New version not deployed | Check Argo CD application status. | Wait for synchronization or refresh the application. |

| Manual changes disappear | Argo CD self-healing is enabled. | Make changes in Git instead. |

| Bad predictions | Check `/health` for model version and MLflow run ID. | Revert the deployment commit. |

| `/predict` returns 422 | Read the response `detail` field. | Correct the request using the README schema. |

| kubectl cannot connect | Check Docker Desktop and `minikube status`. | Run `minikube start --driver=docker`. |

| Port already in use | Check `netstat -ano`. | Use another local port, such as 8081. |

| GHCR publishing denied | Check package permissions. | Give the repository Actions write access. |

| Trivy scan fails | Review the reported CVE. | Update the affected base image or dependency. |

| Training gate is blocked | Review candidate and champion F1 values. | Do not promote a model that fails the gate. |



\## Recovery



Delete a stuck pod:



```powershell

kubectl delete pod <pod>

```



The Deployment should create a replacement pod.



To roll back a bad deployment, revert the deployment commit in Git, open a PR, and merge it.

