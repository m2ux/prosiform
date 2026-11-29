---
prosiform:
  Codex:
    group: {first: 2}
    choice: {group: Harness, states: Run Codex.}
    subst: {pairs: [{harness.md: codex.md}]}
  Fixture:
    group: {second: 2}
    choice: {group: Profile, states: Use fixtures.}
    subst: {pairs: [{profile.md: fixture.md}]}
  Claude:
    choice: {group: ' harness ', states: Run Claude.}
    subst: {pairs: [{harness.md: claude.md}]}
  Production:
    choice: {group: profile, states: Use production.}
    subst: {pairs: [{profile.md: production.md}]}
---
# Workflow

Use [the harness](harness.md).

Use [the profile](profile.md).
