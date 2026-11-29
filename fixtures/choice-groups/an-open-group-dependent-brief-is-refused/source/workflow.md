---
prosiform:
  default:
    brief: "#given"
  Codex:
    choice: {group: Harness, states: Run Codex.}
    subst: {pairs: [{harness.md: codex.md}]}
  Fixture:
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

## Given

Read [the profile](profile.md).

## Steps

Use [the profile](profile.md).
