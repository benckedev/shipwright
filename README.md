<div align="center">

# Shipwright

**From diagnosis to delivery, with independent review and evidence at every step.**

A development workflow skill for AI coding agents, with 20 commands and 11 specialized roles.

[![Tests](https://github.com/benckedev/shipwright/actions/workflows/tests.yml/badge.svg)](https://github.com/benckedev/shipwright/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/benckedev/shipwright)](https://github.com/benckedev/shipwright/releases)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Install](#install) · [Getting started](#getting-started) · [Commands](#commands) · [Roles](#roles) · [Memory](#local-memory) · [Security](#security-and-privacy)

</div>

## Why

Coding agents tend to jump straight into code, ignore the project's conventions and say they are done without proof. Shipwright gives them a process:

- **Understands before editing.** Looks for precedents in your code and follows the names, folders and contracts already there.
- **Matches rigor to risk.** A local tweak gets a focused test. Payments, authentication and sensitive data get separate reviewers and a recovery plan.
- **Separates author from reviewer.** Distinct roles implement, review and validate.
- **Shows evidence.** Tells apart what was proposed, tested locally and verified in CI.
- **Stops where you agreed.** By default it ends with a local commit. Push, PR, merge and deploy need your authorization.
- **Remembers decisions.** Picks up work in another conversation without asking the same questions again.

The instructions are in English. The agent is told to answer in your language.

## Install

```sh
npx skills add benckedev/shipwright --skill "*" -g
```

Pick your agents and **start a new session**. This installs the main skill and its 20 shortcuts for all your projects. Drop `-g` to install only in the current project. You need [Node.js](https://nodejs.org).

It works with agents that support the [Agent Skills](https://agentskills.io) format.

```sh
npx skills update -g   # update your global skills
npx skills remove -g   # choose which ones to remove
```

Local memory and PDF reports also use [uv](https://docs.astral.sh/uv/getting-started/installation/) or Python 3.10+. Everything else works without them.

<details>
<summary><strong>Manual install</strong></summary>

Download the [latest release](https://github.com/benckedev/shipwright/releases/latest) and copy every folder inside `skills/` to your agent's skills directory. Keep the folders side by side: the shortcuts point to the main skill.

</details>

## Getting started

Open your agent in the project folder and get to know the terrain, without changing files:

```text
/shipwright-init Map the structure, conventions and tests.
```

Then say what you want. Shipwright picks the route:

```text
/shipwright Fix the duplicate orders created when a customer retries a payment.
```

Or go step by step:

```text
/shipwright-plan I want to export filtered orders as CSV.
/shipwright-feature Implement the first delivery of the plan, local commit only.
/shipwright-pr Draft the title and description. Do not publish.
```

> [!TIP]
> Some agents use a prefix other than `/`. You can also just ask: "Use shipwright to plan an order export."

## Commands

| | Command | What it does |
|---|---|---|
| **Understand** | `init` | Maps structure, technologies and conventions |
| | `doctor` | Diagnoses the environment and tools, without installing |
| | `status` | Shows progress and open items |
| | `resume` | Checks the current state and resumes a task |
| **Build** | `plan` | Researches and defines requirements and deliveries, no code |
| | `feature` | Develops a feature in small parts |
| | `quick` | Makes a small, targeted change |
| | `fix` | Finds the cause, fixes it and tests the regression |
| **Improve** | `perf` | Measures before and after optimizing |
| | `refactor` | Reorganizes while preserving behavior |
| | `simplify` | Points out unnecessary complexity |
| **Verify** | `review` | Reviews the diff by priority, without editing |
| | `test` | Plans and runs tests |
| | `validate` | Checks the version against acceptance criteria |
| | `security` | Reviews controls and dependencies, read-only |
| | `pentest` | Plans a defensive assessment in an isolated lab |
| **Deliver** | `commit` | Checks the diff and records a local commit |
| | `pr` | Prepares the PR and publishes it when authorized |
| | `release` | Proposes version, notes and rollback |
| | `report` | Generates a PDF report |

Use the shortcut, as in `/shipwright-fix`, or the main skill with the command, as in `/shipwright fix`.

### Reports for people who don't read code

`report` turns a delivery into a PDF for management or operations, with a step-by-step guide when it makes sense.

![Two pages of an example report, with simulated data](docs/report-example.png)

## Roles

| Role | Responsibility |
|---|---|
| `researcher` | Precedents in the code, history and references |
| `architect` | Requirements, contracts and how to split deliveries |
| `designer` | Interaction, states and accessibility |
| `dev` | Implementation, tests and build |
| `qa` | Test strategy and coverage gaps |
| `reviewer` | Diff review |
| `validator` | Validation of acceptance criteria |
| `appsec` | Application threats and controls |
| `supply-chain` | Dependencies, build and CI |
| `pentest` | Defensive scope and evidence analysis |
| `release` | Version, notes and recovery |

If your agent supports subagents, Shipwright delegates these roles according to risk. Otherwise, it runs separate passes and tells you the review was not independent. Read-only limits are instructions: your agent's permissions are what enforce them.

## Local memory

Shipwright keeps short summaries of decisions, conventions and progress so it can continue in another conversation. **It is on by default** and stays on your computer, in `~/.shipwright/`, with no external synchronization.

| To | Ask in the chat |
|---|---|
| Skip saving in this conversation | "Don't save" |
| Turn it off for the project | "Turn off memory in this project" |
| Delete one item | "Forget decision X" |
| Delete everything for the project | "Delete all memory for this project" |

The database is SQLite without its own encryption. A filter rejects common formats of credentials, email addresses and some personal identifiers, but it is partial, so keep confidential data out. See the [memory guide](skills/shipwright/references/memory.md).

## Security and privacy

- The memory script uses only the Python standard library and makes no network calls.
- The PDF generator downloads ReportLab through uv on its first run.
- `pentest` is defensive: it does not exploit real systems or collect credentials.
- Skills guide an agent that can run commands. Read the content before installing and keep your agent's permissions appropriate for your project.

Found a vulnerability? See [SECURITY.md](SECURITY.md).

## Structure

```text
skills/shipwright/
├── SKILL.md            Routes and main rules
├── references/         Guides loaded as the task requires
├── roles/              Instructions for the 11 roles
├── scripts/            Local memory and PDF generator
└── assets/             Command list and example report
skills/shipwright-*/    Shortcuts, such as shipwright-fix
evals/                  Tests and evaluation scenarios
```

## Contributing

Suggestions and fixes are welcome. Start with the [contribution guide](CONTRIBUTING.md) and see the [changelog](CHANGELOG.md).

## License

[MIT](LICENSE). Use it, adapt it and share it.
