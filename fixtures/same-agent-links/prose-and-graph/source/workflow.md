---
prosiform:
  codex:
    choice: {group: harness, states: Use Codex.}
    subst:
      scope: run
      pairs:
        - stages/harness.md: codex.md
  fixture:
    choice: {group: profile, states: Use fixture settings.}
    subst:
      scope: run
      pairs:
        - profiles/current.md: fixture.md
---

Read [→ Prepare the board](stages/harness.md#prepare).

## Workflow graph

```mermaid
flowchart TD
    Start --> Prepare["→ Prepare the board"]
    click Prepare href "stages/harness.md#prepare"
```

Then dispatch [⇉ Verify the board](verify.md).
