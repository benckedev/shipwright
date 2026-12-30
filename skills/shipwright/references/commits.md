# Commit messages

Use [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) by default. Check contribution rules, commitlint, hooks and release configuration. Respect repository requirements, including another mandatory format. Look at recent non-merge commits to identify language and scopes. Without any indication, write in English.

## Title

Use `type(scope): description`. Omit the parentheses when there is no useful scope. For a breaking change, put `!` immediately before `:`.

- Identify the main effect of the staged diff. A fix with a regression test is still `fix`. A feature PRD is `docs`. Split independent changes within the authorization received.
- Use a lowercase type and a stable domain or module scope, such as `orders` or `cli`. Avoid agent names, slice numbers and generic scopes.
- Start the description with an imperative verb, state the affected behavior and leave out the final period. Prefer up to 72 characters for the whole title. That limit and the language are Shipwright choices.

| Type | When to use | Example |
|---|---|---|
| `feat` | New capability | `feat(orders): export filtered orders as CSV` |
| `fix` | Defect correction | `fix(cart): count repeated items in the total` |
| `perf` | Measured optimization | `perf(search): reuse the index across queries` |
| `refactor` | Reorganization without behavior change | `refactor(billing): extract tax calculation` |
| `docs` | Documentation and planning | `docs(orders): define CSV export acceptance criteria` |
| `test` | Changes to tests only | `test(auth): cover expired sessions` |
| `style` | Code formatting | `style(cli): normalize indentation` |
| `build` | Build or dependencies | `build: update the compiler to version 5.8` |
| `ci` | Continuous integration | `ci: run integration tests on pull requests` |
| `chore` | Maintenance outside the categories above | `chore: remove obsolete editor settings` |
| `revert` | Reversal of an earlier change | `revert(orders): restore the previous CSV format` |

## Body and footers

A title is enough for simple changes. When useful, explain the cause, the choice made or a relevant consequence in the body. Separate title, body and footer block with blank lines. Use real references, such as `Refs: #42`, only when the link is confirmed. In a revert, identify the reverted commit.

For authorized incompatibilities, Shipwright prefers to combine `!` with an uppercase `BREAKING CHANGE:` footer explaining how to migrate. The specification accepts either marker. The marker does not authorize the break.

```text
feat(api)!: replace page numbers with cursors

Offset pagination could skip orders inserted between requests.

BREAKING CHANGE: replace the page parameter with the returned next_cursor.
```

## Check

Compare the message with the contents of the index. Run the project's message validator when available and respect hooks. If rejected, fix the cause and check the index before trying again. Do not disable checks or install tools in the project just to validate the format.

Check the result with `git log -1 --format=%B`. For an authorized squash, write a message for the combined effect of the delivery and keep the incompatibility notices. When the platform uses the PR title as the squash title, apply the same standard to the PR.
