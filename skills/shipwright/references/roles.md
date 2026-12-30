# Delegation by risk

Delegate the relevant roles when allowed. If the environment supports subagents, pass the role file's instructions to one, limiting its tools as the file states. If the user opts out of agents or delegation is unavailable, run separate passes and report the lack of independence. Preserve tool, read-only and scope limits in every mode.

| Role | Responsibility |
|---|---|
| [researcher](../roles/researcher.md) | Trace precedents, history and public references. |
| [architect](../roles/architect.md) | Plan features, contracts, data and structural decisions. |
| [designer](../roles/designer.md) | Compare visual references and propose interaction consistent with the product. |
| [qa](../roles/qa.md) | Derive scenarios and gaps before implementation, especially for Advanced and Critical work. |
| [dev](../roles/dev.md) | Implement, simplify, test, build and commit once cleared. |
| [reviewer](../roles/reviewer.md) | Cover the relevant lenses of the diff, in a consolidated or specialized review depending on risk. |
| [appsec](../roles/appsec.md) | Check security requirements, authorization, privacy and isolation. |
| [supply-chain](../roles/supply-chain.md) | Review dependencies, build integrity and CI privileges. |
| [pentest](../roles/pentest.md) | Plan the defensive assessment and analyze lab evidence. |
| [validator](../roles/validator.md) | Exercise the delivered version and record what was observed per criterion. |
| [release](../roles/release.md) | Prepare the version proposal, notes and recovery, read-only. |

Provide the goal, module, revision, criteria, permissions, lens and resolvable paths to the necessary guides. Children do not delegate further. One writer at a time. Free up slots when done. Parallelize only independent analyses within the available limit. Make sure reviewers and the validator see the same diff, including new files not yet committed.

For Quick work, do the focused check directly. From Standard up, follow the [risk-based review](delivery.md). Pass only the module summary, verified decisions and useful references. Each reviewer receives the criteria and the target without their peers' verdicts. Avoid repeating the inventory, the memory lookup or identical commands. Ask for evidence, impact and open items in return, without full logs. The coordinator is the only writer to memory.
