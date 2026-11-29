---
prosiform:
  default:
    brief: "#given"
  Codex:
    choice: {group: Harness, states: Run Codex.}
    subst: [{harness.md: codex.md}]
  Fixture:
    choice: {group: Profile, states: Use fixtures.}
    subst: [{profile.md: fixture.md}]
  Claude:
    choice: {group: ' harness ', states: Run Claude.}
    subst: [{harness.md: claude.md}]
  Production:
    choice: {group: profile, states: Use production.}
    subst: [{profile.md: production.md}]
---
# Workflow

## Given

Read [the profile](profile.md).

## Steps

Use [the profile](profile.md).
