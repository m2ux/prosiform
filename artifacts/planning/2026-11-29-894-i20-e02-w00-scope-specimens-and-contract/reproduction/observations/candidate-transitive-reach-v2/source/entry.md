---
prosiform:
  codex:
    choice: {group: harness, states: Uses Codex}
    subst:
      pairs:
        - harness.md: harness-codex.md
  claude:
    choice: {group: harness, states: Uses Claude}
    subst:
      pairs:
        - harness.md: harness-claude.md
  fixture:
    choice: {group: profile, states: Uses fixture configuration}
    subst:
      scope: run
      pairs:
        - profiles/current.md: fixture.md
  production:
    choice: {group: profile, states: Uses production configuration}
    subst:
      scope: run
      pairs:
        - profiles/current.md: production.md
---
# Shared Profile

Use [harness](harness.md). Read [board inline](child.md#read-board).

## Compose Board

[↳ Read board](child.md#read-board)

Dispatch [⇉ Read Board](child.md) and [⇉ Read Board Again](child.md).
