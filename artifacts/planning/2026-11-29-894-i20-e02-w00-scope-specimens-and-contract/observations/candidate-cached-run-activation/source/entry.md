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

Use [harness](harness.md). Read [child](child.md), then [explicit child](child.md "fixture").
