# Model selection

## The question
The goal is to flag customers who are about to churn. Missing a real churner means losing them with no
chance to respond, while a false alarm only costs a retention offer sent to someone who would have stayed anyway.

## Candidates
| Candidate | Why I tried it | AUC | F1 | F1 per slice (lowest) | p95 latency (ms) | Size (KB) | MLflow run ID |
|---|---|---|---|---|---|---|---|
| logreg | simple, fast, explainable baseline | 0.798 | 0.495 | 0.250 (one-year) | 9.7 | 4 | fc06b2a9 |
| random_forest | bagged trees: non-linear effects and interactions | 0.759 | 0.454 | 0.222 (one-year) | 40.0 | 3160 | 81710fc9 |
| gradient_boosting | boosted trees: usually strong on tabular data | 0.748 | 0.417 | 0.222 (two-year) | 7.1 | 142 | 727a5a6b |

## The champion
I chose logistic regression. It scored the highest F1 (0.495) and AUC (0.798) of the three candidates, answers
in about 10 ms at p95, and takes up only a few KB. Random forest was too slow for the budget (about 40 ms), and
gradient boosting scored lower on F1 and AUC. The trade-off is that logistic regression cannot capture feature
interactions, but the tree models did not show any benefit from that on this dataset.

## My promotion rules
- Latency budget (p95): 25 ms. A prediction is served inside a live request, so the model needs headroom for
  network and API overhead. Anything slower is rejected no matter how accurate it is.
- Minimum gain (F1): 0.005. A new model has to beat the current champion by at least this much, so that small
  random differences between runs never trigger a replacement.

## What I would check next
First, the weakest contract-type slice in the table, because a good overall F1 can hide a group where the
model does much worse. Second, whether the ranking of the models stays the same once new data comes in.
