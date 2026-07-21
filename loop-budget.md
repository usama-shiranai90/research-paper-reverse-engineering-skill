# Loop budget

Default limits apply until a user provides a paper-specific budget.

| Resource | Per run | Per day | Action at limit |
|---|---:|---:|---|
| Agent attempts | 3 | 8 | Stop and summarize |
| Experiment wall time | 15 min | 60 min | Request approval |
| GPU time | 0 | 0 | Request approval before use |
| Large downloads | 0 | 0 | Request approval before use |
| Concurrent worktrees | 2 | 2 | Queue remaining work |

Every planned run must name its expected information gain and cheapest useful stopping point. Unused budget does not justify extra experiments.
