---
name: shipwright-refactor
description: "Shipwright shortcut. Refactor while preserving behavior."
disable-model-invocation: true
---

Read the [main skill](../shipwright/SKILL.md) from this shortcut's folder. If it is not
installed, tell the user and suggest `npx skills add benckedev/shipwright`.
Run only the `refactor` route with the user's request. Resolve references from the main
skill's folder. Preserve the limits and authorizations of the conversation.
