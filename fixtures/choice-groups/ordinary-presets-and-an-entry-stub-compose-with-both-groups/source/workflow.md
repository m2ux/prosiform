---
prosiform:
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
  Small:
    subst: {pairs: [{notes.md: small.md}]}
  Offline:
    stub: Stand in for the environment.
    subst: {scope: run, pairs: [{environment.md: offline.md}]}
---
# Workflow

Use [the harness](harness.md).

Use [the profile](profile.md).

Read [the notes](notes.md).
