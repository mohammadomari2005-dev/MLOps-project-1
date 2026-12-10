# Model selection

## The question
Which customers are likely to leave? A missed churner is lost without any retention offer, and a false alarm
wastes an offer on a customer who would have stayed.

## Candidates
| Candidate | Why I tried it | AUC | F1 | F1 per slice (lowest) | p95 latency (ms) | Size (KB) | MLflow run ID |
|---|---|---|---|---|---|---|---|
| logreg | simple, fast, explainable baseline | 0.798 | 0.495 | 0.250 (one-year) | 9.7 | 4 | fc06b2a9 |
| random_forest | bagged trees: non-linear effects and interactions | 0.759 | 0.454 | 0.222 (one-year) | 40.0 | 3160 | 81710fc9 |
| gradient_boosting | boosted trees: usually strong on tabular data | 0.748 | 0.417 | 0.222 (two-year) | 7.1 | 142 | 727a5a6b |

## The champion
Logistic regression. It has the best F1 and AUC of the three, it is inside the latency budget, and it is by far
the smallest. I give up the ability of tree models to learn interactions, which did not help on this data.

## My promotion rules
- Latency budget (p95): 25 ms, because it leaves room for network and API overhead in an interactive request.
- Minimum gain to replace the champion (F1 points): 0.005, because smaller differences are treated as noise.

## What I would check next
The weakest contract slice in the table: the overall F1 can hide a group where the model performs much worse.
Also whether the ranking changes when new data arrives.
