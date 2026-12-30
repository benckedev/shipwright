# Branches and pull requests

Check the repository's contribution rules, naming restrictions, CI automations and recent examples. Respect its own conventions, including mandatory prefixes, ticket keys, language, integration branch and the PR or merge request template. The defaults below cover the decisions the project leaves open.

## Branch name

Use a subset of [Conventional Branch 1.1.0](https://conventionalbranch.org/). Prefer `type/short-description` in English. With a confirmed ticket, use `type/id-short-description`. For example, for `ORD-142`, use `feat/ord-142-export-filtered-orders`. Keep the original key in the PR so it integrates with the tracker.

| Intent | Branch | PR title |
|---|---|---|
| Feature plan | `chore/plan-order-export` | `docs(orders): define CSV export acceptance criteria` |
| Feature | `feat/export-filtered-orders` | `feat(orders): export filtered orders as CSV` |
| Fix | `fix/prevent-duplicate-orders` | `fix(orders): prevent duplicate submissions` |
| Urgent production fix | `hotfix/restore-checkout` | `fix(checkout): restore card payments` |
| Performance | `chore/reuse-search-index` | `perf(search): reuse the index across queries` |
| Refactoring | `chore/extract-tax-calculation` | `refactor(billing): extract tax calculation` |
| Version preparation | `release/v1.2.0` | `chore(release): prepare version 1.2.0` |

- Choose by the goal of the delivery. Use `chore/` for maintenance, tests, documentation, build and CI. Reserve `hotfix/` and `release/` for the project's corresponding flows. Check whether these names trigger automatic publishing before pushing the branch.
- Use lowercase ASCII letters, numbers and hyphens between words. Reserve dots for versions. Do not repeat separators or leave them at the ends, and use a single slash. Avoid personal names, confidential information and vague labels such as `adjustments`.
- Confirm the base of the task and check existing branches. Reuse the current one when it belongs to the work and has the right base. Keep the names of existing branches. If a name collides with another delivery, choose a more specific one. Never overwrite a reference.
- Before creating, check the convention and run `git check-ref-format --branch <name>` on the proposed name. Git checks the reference syntax. The naming convention needs a separate check.

## Opening the PR

1. Confirm authorization to push the branch and open a PR. A request to draft or simulate a PR ends with the text in the conversation. Local mode creates no PR, not even a remote draft.
2. Check the repository and the source and target branches, including in forks. Compare the commits unique to the delivery and the diff since the common ancestor, for example with `git log <base>..HEAD` and `git diff <base>...HEAD` using the correct, current reference. Check that the validated revision matches what will be pushed. Resolve discrepancies before publishing. Avoid empty PRs, unrelated changes and secrets.
3. Look for an open PR with the same source and base. If it is the same delivery, update it and preserve human contributions. If the target or goal differs, clarify the difference before creating another. After a network error or uncertain response, check the remote state before repeating the operation.
4. Prepare the title and description following the section below. Push only the authorized branch. Open the PR ready for review when it meets the delivery criteria. Use a draft when requested or expected by the project, and state what is missing. A draft does not waive the agreed publishing requirements.
5. Confirm the URL, base, source, SHA and review state on the platform. Follow the CI for that SHA. If there are new commits, update the description, evidence and check status. Authorization to open a PR does not include merging.

## Title and description

Before classifying the PR, compare the effect of the diff with the requirement. If the diff suggests a regression and the intent is unclear, flag the blocker, describe the previous and new behavior with an example, and mark the title as provisional in the conversation. Do not present a defect as a confirmed feature. Do not publish a blocked delivery.

Write the title from the observable change as a whole, using the [commit guide](commits.md). Keep the `!` marker on incompatible changes and explain the migration in the body and the squash. Prefer a small PR with a single goal, following [GitHub's review practices](https://docs.github.com/en/pull-requests/concepts/helping-others-review-your-changes).

Look for the applicable template on the platform and in the repository, including `.github/PULL_REQUEST_TEMPLATE/`, `.github/pull_request_template.md`, `docs/`, the root or `.gitlab/merge_request_templates/`. Fill in the relevant fields and tick only checks that were run. Keep mandatory sections. Without a template, use the example below as a content reference and adapt it to the team's language.

```markdown
## Problem
Retrying after a timeout could record the same order twice.

## Change
The API reuses the order when it receives the same key for the same account.

## How to validate
Send two requests with the same key and account. Both should return
the same ID. Repeat with another account and confirm the ID is different.

## Evidence
The regression test failed before the fix and passed after it.
The account isolation test passed on the local database.

## Risk
Clients that do not send the key can still create duplicates.

Refs: #142
```

Use only real results and links. Separate suggested steps from tests that were run, and report gaps. Include a before/after comparison for perf, visual evidence for UI when available, and rollback for risky changes. Remove empty optional sections. Use a neutral reference for partial deliveries. Reserve `Closes #142` for the PR that fully resolves the issue, when automatic closing is wanted and compatible with the base.
