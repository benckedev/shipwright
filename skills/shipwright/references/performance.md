# Evidence-based performance

Use for `perf` or to support a claimed gain. For diagnosis only, deliver the observed bottleneck or verifiable hypotheses and the measurement plan. Respect read-only requests. In a diff review, distinguish estimated risk from measured regression.

## Choose the measure before editing

Define the operation, population, unit, desired direction, minimum useful improvement and acceptable limits for other costs. Use the project's requirements and budgets. Without an agreed limit, make the assumption explicit and report only what the data supports. Do not invent an SLA.

| Surface | Possible metric | Check alongside |
|---|---|---|
| API or service | p95 latency under fixed load with a sufficient sample | Errors, throughput, CPU, queues and equivalent response |
| Database | Time and queries per operation | Volume, plan, indexes, connections, locks and writes, using the [data guide](data.md) |
| Interface | Time to useful content or interaction response | Serial waits, bytes transferred, smoothness and accessibility on the same device and network |
| CLI, batch or worker | Total time or items per second | Startup, peak memory, errors, order and identical output |

## Reproducible comparison

1. Reproduce the load with representative synthetic data in a safe environment. Record versions, commands, infrastructure, data size and distribution, concurrency, duration, warm-up, repetitions and cache state. Use tools already available. Avoid loading real services.
2. Measure the baseline before editing. Locate the bottleneck with a profile, trace, count or plan. If the hypothesis does not explain the measurement, revise it before optimizing. Preserve local changes when comparing revisions.
3. Change one cause at a time. Check that outputs, errors and persisted effects are equivalent. Repeat the same load on the candidate, alternating baseline and candidate when feasible. Separate cold and warm runs. Record samples and dispersion beyond the main measure. Do not estimate tail percentiles from few observations.
4. Compare absolute values in the same unit. Report a percentage change only with a nonzero baseline, stating whether higher or lower is better. Distinguish the metric change from the benefit to the user.

## Decision

| Result | Action |
|---|---|
| Reproducible difference, target met, behavior preserved and costs within limits | Report the gain in the measured scenario and follow the remaining delivery criteria. |
| Result within noise, insufficient sample or incompatible environments | Mark the assessment inconclusive and the dependent acceptance as BLOCKED. Identify the smallest missing measurement. |
| Target demonstrably missed, functional regression or cost above the limit | Mark FAIL and reject the optimization. Lower latency with errors above the limit is a regression. |

Proceed to an optimization commit or PR only if you demonstrate the gain and respect every limit. Preserve the user's work. Summarize the hypothesis, revisions, load, baseline and candidate measures, change, costs, decision and reproducible reference. If memory allows writes for this task, record only the relevant summary following the [memory guide](memory.md).
