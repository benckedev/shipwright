---
name: shipwright-report
description: "Shipwright shortcut. Generate a PDF report, with a usage guide when needed."
disable-model-invocation: true
---

Read the [main skill](../shipwright/SKILL.md) from this shortcut's folder. If it is not
installed, tell the user and suggest `npx skills add benckedev/shipwright`.
Run only the `report` route with the user's request. Resolve references from the main
skill's folder. Preserve the limits and authorizations of the conversation.
