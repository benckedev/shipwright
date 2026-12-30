# Development profile and rules

## Proportional discovery

For `init`, make a technical inventory. For a small change, research only the target module, its contract and the affected consumers. In monorepos, distinguish root rules from package rules. Do not read secrets or dump environment files.

1. Find the instructions that apply to the module and to the agent in use, including `AGENTS.md` and equivalent instruction files, `CONTRIBUTING`, `docs/CONVENTIONS.md`, ADRs, and product and design documentation. Check scripts, CI, manifests, lockfiles, wrappers, linters, formatters, generators and import rules.
2. Follow a similar feature from the entry point to the test and persistence. Compare with a second recent precedent if they diverge. Identify who calls, who owns the data and who consumes the contract. Cite paths and symbols. Distinguish written rule, observed pattern, exception and proposal.
3. Produce a lean profile per module. Include stack and versions, organization, boundaries, extension points, vocabulary, data, design, dependencies and verification commands with their working directory. Note the evidence for each relevant rule. For `doctor`, show required, observed, impact and the smallest recommended fix. Do not run unknown scripts to find out what they do.
4. Choose the rules that affect the diff. In a conflict, follow the applicable instructions and mandatory tools. Use the nearest local precedent for gaps. Record divergences without starting a parallel cleanup. Escalate only decisions with a material effect on contract or scope.

## Consistency in the code

| Decision | What to identify before creating |
|---|---|
| Vocabulary | The concept's name in the product, types, API and storage. Preserve domain distinctions and the local language. |
| Names | Case, singular and plural, acronyms, file names, suffixes, action verbs, predicates and test names. Prefer precise terms to `manager`, `helper` or `data` without context. |
| Directories | Organization by domain, layers or framework convention. Find routes, tests, migrations, configuration and generated files. Create each file near its equivalent precedent. |
| Boundaries | Dependency direction, public interfaces, allowed imports, validation, errors, transactions, logs and telemetry. Reuse existing mechanisms. |
| Contracts | Format of IDs, dates, money, enums, pagination, optional fields, serialization and error behavior. Check old readers before changing writers. |

**Existing project.** Do not move folders, rename symbols or tables, reformat in bulk or introduce another architecture to standardize. When the module uses `Orders/Services` and a mirrored test tree, the new operation goes in those places. Fix the generator instead of editing generated output. For an explicitly requested structural refactor, bound the target, protect contracts and migrate in stages.

**New project.** Start from the framework's official conventions. Without them, group by business capability as responsibilities appear. Example for a small service: `src/orders/` with the order flow and `tests/orders/` with its tests if the tool uses separate tests. Open transport, domain or persistence subfolders when the separation reduces real dependencies. Avoid empty directories and layers without a consumer. Align names between domain, database and API with explicit mappings. If documentation is part of the request, record the decisions in the contribution guide the project already uses.

## Available specializations

Check the session's catalog of skills. Read only the available ones that change a concrete decision, such as a framework, database, security, testing or design skill, using the environment's paths and instructions. Mention the first use. Share the conclusion with whoever needs it. Do not install skills, enable integrations or start extra flows because of routing.

Avoid overlapping playbooks for the same problem. Specializations do not widen the request. When none fits, use the corresponding Shipwright guide and the project's tools. Do not require a stack the project does not use.
