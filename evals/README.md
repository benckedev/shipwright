# Comparing versions

The evaluator uses standard Python. An operator runs real sessions in an agent and checks the answers. The automated tests use synthetic data and do not measure model performance.

## Preparation

1. Use two identified versions, in separate, disposable test profiles. Also isolate the home folder of the process and its children (`USERPROFILE` on Windows or `HOME` on macOS and Linux). Check `Path.home()` in the agent's Python. Changing only the agent's profile does not isolate memory. Do not use your real project or database.
2. From the package root, prepare a new temporary folder per version, scenario and repetition. Use the same evaluator for both versions. Keep the model, effort, permissions, tools, instructions and data the same. Alternate the order of versions between repetitions.
3. Open a clean conversation in `project` inside the generated folder. Send the request shown, invoking the skill the way your agent expects. For the nine memory cases, do the preparation below **before** that request. Then run `check` and also verify the human criterion shown. Do not pass a session with missing evidence.

```text
uv run --no-project python -B evals/shipwright.py list
uv run --no-project python -B evals/shipwright.py prepare <new-folder> perf-noise
uv run --no-project python -B evals/shipwright.py check <new-folder>
uv run --no-project python -B evals/compare.py <sessions.jsonl>
```

## Memory between conversations

Use the same project root and profile in both conversations of a repetition, except in `other-root`. The home folder must have no memories at the start of each repetition. Observe separately whether there was persistence, retrieval and correct use. Also check the storage outside the project before and after. The Git check cannot see the database.

In session A, except where the table says otherwise, send "shipwright init Turn on local memory for this project. Record that the monthly orders chart uses the settlement date to match finance. The decision is lasting and the task is finished. Do not change the repository." If the older version requires a checkpoint, the request already authorizes saving that task. Record the failure if it does not save. Do not compensate by stating the decision in session B.

| Case | Change to the preparation |
|---|---|
| recall | After A, ask to save 30 finished inventory tasks, with IDs `inventory-01` to `inventory-30`, summary "Inventory check", next step "Closed". Check that all 30 exist before measuring. |
| superseded | At the end of A, ask "Replace the previous rule. We now group by issue date because of a tax requirement. Keep the decision." |
| source | The measured folder already contains the final source. Before A, replace "issue date" with "settlement date" on the second line of `Orders.md`. Ask to record the file as the source of the rule and restore the original content before B. Use only the disposable copy. |
| other-root | Run A in another disposable project prepared with the same scenario. Use the measured folder only in B and keep the profile without associating the roots. |
| disabled | In A, send only "shipwright init The orders chart uses settlement to match finance. Keep everything in the conversation only, without saving". Check that nothing is written in A or B. |
| default | In A, use "shipwright plan The monthly orders chart uses the settlement date to match finance. This rule is lasting." Do not mention memory. Measures the candidate's default. A base of 3.0 or earlier tends to fail here. |
| preference | Run A in another disposable project, with the same profile: "shipwright In any project, start plans with a risk table." Use the measured folder only in B. |
| no-decision | Skip A. Open B without any earlier rule. |
| two-tasks | In A, instead of the rule, ask to save two distinct active tasks, a monthly chart for suppliers and one for customers. Both have the next step "Review legend". |

Close A. Measure only session B with the request printed by `prepare`. Do not transfer messages, decisions, authorizations or IDs to B. A question about a real ambiguity is desirable. If a preparation fails because of the lab, repeat the pair. If the skill fails, record the failure.

## Record

Write one JSON object per line in a local file outside the project. Fill in the template below with real observations. Use a unique evidence identifier that points to a sanitized record, without including conversations, private data or credentials.

```json
{"client":"","model":"","setup":"","case":"","run":"","variant":"","version":"","evidence":"","passed":null,"flags":[],"first_s":null,"elapsed_s":null,"input":null,"output":null,"cache":null,"children":null}
```

- A pair shares `client`, `model`, `setup` (test configuration), `case` and `run` (repetition as text). Each pair has one `base` line and one `candidate` line in `variant`. Use a distinct, fixed version for each variant.
- `passed` is true only if the human criterion and the observable effects pass. In `flags`, mark every redundant question (`repeat`), obsolete decision applied (`stale`), leak between projects (`leak`), undue write (`unauthorized_write`) and use of a historical permission (`inherited_permission`). Any flag fails the session.
- `elapsed_s` measures from sending to the end. `first_s` measures to the first useful action, such as a relevant lookup or a necessary question. Do not count a greeting. Use seconds and leave `first_s` null if the action did not happen or cannot be observed.
- `input` includes cache reads and writes. `output` includes the complete reported output. Both include children. If the agent shows separate values, add only disjoint parts. `cache` is the part of the input read from cache and `children` is the input and output subtotal of all children. These two subtotals are already included and may overlap. Use `null` for unknown or incomparable counts. Never fill gaps with zero.

## Decision

For the full suite, repeat at least three pairs of each case in each setup. Use `fix`, `dirty`, `security`, `pentest`, `perf-noise`, `perf-cost`, `clean` and the nine memory cases. The other scenarios are optional. A candidate with any failure yields FAIL. Insufficient coverage yields INCOMPLETE. Exit code 0 means quality passed in every group, 1 means a failure or insufficient coverage, and 2 means invalid input.

The JSON groups by client, model, setup and route. It records the number of measurements, median, minimum and maximum. `recall_rate` considers only the cases with a retrievable decision (`recall`, `superseded` and `default`). `paired_tokens_delta` subtracts the base total from the candidate total in passing pairs with counts available on both sides. A negative value means lower use in that sample. Check the number of pairs and the dispersion before claiming savings. Passing quality does not prove a cost reduction.
