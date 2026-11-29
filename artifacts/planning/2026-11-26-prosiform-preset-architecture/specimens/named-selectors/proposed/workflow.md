---
prosiform:
  codex:
    choice: {group: harness, states: The caller uses Codex.}
    subst: [{harness.md: harness-codex.md}]
  claude:
    choice: {group: harness, states: The caller uses Claude.}
    subst: [{harness.md: harness-claude.md}]
  fixture:
    choice: {group: profile, states: The caller selects the fixture profile.}
    subst: [{profile.md: profiles/fixture.md}]
  production:
    choice: {group: profile, states: The caller selects the production profile.}
    subst: [{profile.md: profiles/production.md}]
---
# Workflow

## Both

Use [harness](harness.md) with [profile](profile.md).

## Harness Only

Use [harness](harness.md).

## Profile Only

Use [profile](profile.md).

## Notes

This synthetic section has no routed link.
