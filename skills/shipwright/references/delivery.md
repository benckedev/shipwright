# Review, validation and delivery

## Unit of work

Before creating a branch, follow the [branch and PR guide](branches-and-prs.md). For a local delivery with several slices, name the branch after the goal of the whole feature. When publishing per unit, name each branch after that unit's outcome.

- **Local** — use a task branch following the project convention, reusing the current one if it is right. Without Git, skip the branch and commit. For a new feature, review and validate the plan, record it in its own commit and continue with one commit per approved slice on the same branch. Do not create fictitious local PRs.
- **With authorized publishing** — use one branch and one PR per unit. The feature plan gets its own PR. Wait for the merge, update the base and start the next slice. If a human does the merge, state the dependency and respect the stage limit. Do not stack PRs on your own initiative.
- **Review only** — examine the requested target without changing the tree, index or history. Return the findings and stop. When authorized to fix, follow the appropriate implementation route.
- **Standalone release** — validate the already integrated revision and the project's prerequisites. Do not create an artificial code change to justify publishing.

Before editing, agree with the dev on the unit, the criterion to be demonstrated and how to detect a regression. Use focused tests in the short cycle and run the checks CI requires for the changed surface, including generation, types, lint and build when relevant. Check the complete diff and new files. Investigate failures, keeping the output needed to reproduce them.

For `perf` or a claimed gain, apply the [measurement protocol](performance.md) before editing and on the candidate version.

## Risk-based independent review

In an explicit review, respect the requested lenses. In a delivery, the first three lenses below are the main ones. Include functional correctness if behavior changed, UX for interfaces, and reliability for new test strategies or critical flows. For documentation, check consistency, contracts and dangerous examples.

- **Quick** — review the diff and the risk directly. If a higher risk appears, reclassify before clearing it.
- **Standard** — one reviewer independent of the author covers the three main lenses and any additional ones that apply. Ask for coverage and gaps per lens. Split the review when expertise or coverage is lacking.
- **Advanced and Critical** — use separate reviewers per lens, in parallel as available. Keep the author, relevant [security](security.md) specialists and validator independent. Reuse the specialist review for the controls it covered and check the rest, including concurrency.

Send the same revision, the complete diff including new files, criteria, scope and relevant lenses, without anyone else's verdicts. If you cannot delegate, run separate passes and state the lack of independence. Reassess coverage when the diff changes.

| Lens | Where to look for failures |
|---|---|
| Security and concurrency | Trust boundaries, per-resource authorization, data isolation, logs, atomicity, repetition, cancellation and event ordering. |
| Performance | Realistic volume, repeated queries, work on the critical path, blocking, memory, excessive concurrency, and network or rendering cost. Distinguish estimated risk from measured regression. |
| Architecture and standards | Public contracts, module boundaries, directories, naming, data consistency, migrations and unnecessary complexity. |
| Functional correctness | Unimplemented criteria, state transitions, errors, limits, rounding and compatibility. |
| UX and accessibility | Hierarchy, recovery, keyboard, screen reader, readability, responsiveness and visual consistency. |
| Tests and reliability | Ignored scenarios, fragile assertions, order dependence, isolation and false positives. |

Consolidate duplicates and confirm each condition in the diff. Prioritize by impact and likelihood. Classify severe immediate damage, such as data loss, as critical. High covers an important break in plausible use. Medium covers a reproducible defect with limited impact. Low covers a low-risk improvement without an acceptance failure. Aesthetic preference alone does not block a delivery.

| ID and severity | Lens and location | Condition and effect | Evidence | Fix or test | Status |
|---|---|---|---|---|---|

Assign a stable identifier such as REV-003. Use the table for real findings in order of severity. The dev may dispute with reproducible evidence. The coordinator checks the contract, reproduces when possible, and records the decision and proof before dismissing a false positive. An open finding does not disappear when the agent changes. Without findings, report coverage and gaps.

## Independent validation

The validator receives the criteria and version, without depending on the dev's opinion. Choose the surface closest to real use that the environment allows.

| Surface | Useful check |
|---|---|
| Library or CLI | Use a minimal consumer or invoke the built binary. Check output, errors, exit code and compatibility. |
| API, database or worker | Use a disposable service, synthetic data and the real contract. Check permissions, repetition and persisted effects when relevant. |
| Interface | Exercise the flow through the client, including failure, keyboard and relevant sizes. Distinguish code inspection from actual interaction. |
| Plugin, service or distributed system | Start the compatible runtime in isolation and use a test client or bot when available. Check logs, events and shutdown. |
| Content or plan | Check examples, internal links, contract consistency and criteria coverage. Render when the format and project allow. |

For each criterion, record the version, environment, action, expected, observed and status (passed, failed, blocked, or not applicable with a reason). Keep useful evidence without secrets. Simulation does not prove execution on a server. Clean up your own resources, including after a failure.

## Corrections and stopping

1. Send confirmed critical, high and medium findings and acceptance failures to the dev in one batch per round. Document remaining low ones. If a low finding violates acceptance, treat it as an acceptance failure.
2. After a correction, repeat the affected tests and build, the review of the new version and the validation of the criteria. Broaden the check if the correction crosses modules. Each new correction invalidates evidence that depended on the previous version.
3. Limit to three correction rounds per unit, counting review and validation together. If a blocker remains, stop delivery of that unit and report the attempts and the decision needed. Do not reset the counter when changing agents.
4. Before a destructive migration or an unauthorized public contract break, present the impact, a compatible alternative and the rollback. Wait for a decision on the risky action. If access, a credential or a tool is missing for a mandatory check, try permitted equivalents and complete independent checks. Report the blocker and ask only for what is missing, through a suitable channel.

## Commit and publishing

Confirm the [Definition of Done](quality.md) for the local stage. Stage only files or hunks whose authorship is authorized. Check the index and the exact diff against the validated version. If changes are mixed and cannot be safely separated, stop before the commit. Apply the [message guide](commits.md) to the staged diff. Check the recorded message, hash and final state. If a hook changes the content, revalidate what changed.

Without publishing authorization, stop here. With authorization, follow the [PR opening procedure](branches-and-prs.md#opening-the-pr) and follow the CI for the current revision. Update the same PR when fixing failures. Stop if the same cause fails twice or also affects the base. Do not bypass protections. Squash merge only if authorized and allowed, with required checks and approvals satisfied and the revision still matching.

After the merge, check whether the changed paths trigger a release in the project. Respect existing automation, without duplicating publication. For a manual release, confirm authorization, version and destination. If it fails, report the stage, artifacts already published and the observed state before trying again. Do not republish blindly.
