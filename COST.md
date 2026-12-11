\# Cost Estimate



Prices checked on \*\*11 December 2026\*\*, in USD.



\## Current project cost: $0 per month



| Component | How we use it | Monthly cost |

|---|---|---:|

| GitHub Actions | Standard runners in a public repository | $0 |

| GitHub Container Registry (GHCR) | Public container image | $0 |

| minikube | Runs locally on our laptop | $0 |

| Argo CD | Open-source deployment tool running locally | $0 |

| MLflow | Runs locally using Docker Compose | $0 |

| \*\*Total\*\* | | \*\*$0\*\* |



This estimate excludes electricity and the cost of the laptop.



\## Example: Moving to managed cloud Kubernetes



If we deploy the application to DigitalOcean Kubernetes:



| Component | Monthly cost |

|---|---:|

| Kubernetes control plane | $0 |

| Two Basic worker nodes ($12 each) | $24 |

| One Load Balancer | $12 |

| \*\*Estimated total\*\* | \*\*$36/month\*\* |



This is approximately $432 per year. An optional highly available control plane costs an additional $40 per month. Actual costs may vary with resource usage and configuration.



\## How we keep costs low



\- Run minikube locally during development.

\- Use only two application replicas.

\- Publish container images only after changes are merged to the main branch.

\- Run model training only when relevant code, data, or artifacts change.

\- Use public GitHub repositories and packages.



\## Sources



1\. GitHub Actions billing: https://docs.github.com/en/billing/concepts/product-billing/github-actions

2\. GitHub Packages billing: https://docs.github.com/en/billing/concepts/product-billing/github-packages

3\. GitHub runner pricing: https://docs.github.com/en/billing/reference/actions-runner-pricing

4\. DigitalOcean Kubernetes pricing: https://www.digitalocean.com/pricing/kubernetes

5\. DigitalOcean Load Balancer pricing: https://www.digitalocean.com/pricing/load-balancers

