---
prosiform:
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

Use [the harness](harness.md).

Use [the profile](profile.md).

[⇉ Alpha Small](components/direct.md "alpha, small").

[⇉ Alpha Large](components/direct.md "alpha, large").

[⇉ Beta Small](components/direct.md "beta, small").

[⇉ Beta Large](components/direct.md "beta, large").
