# Contributing

1. Open an issue describing the problem or idea. For behavior changes, include the request you sent, the result and what you expected.
2. Create a branch, such as `fix/missing-shortcut`, and make one change per PR.
3. Edit the source in `skills/shipwright/`. The shortcuts in `skills/shipwright-*` are generated, so do not edit them by hand.
4. Run the tests:

```sh
uv run --no-project python -B evals/test_package.py
uv run --no-project python -B evals/test_memory.py
uv run --no-project python -B evals/test_compare.py
uv run --no-project --script evals/test_report.py
```

To add a command, update `skills/shipwright/assets/commands.json` and the route table in `SKILL.md`, then run `python tools/shortcuts.py`. To assess behavior in real sessions, see [evals](evals/README.md).

Write in English, keep instructions short and independent of any specific agent, and use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

**Do not submit real data.** Remove names, email addresses, personal paths, credentials and customer data from examples, logs and screenshots.
