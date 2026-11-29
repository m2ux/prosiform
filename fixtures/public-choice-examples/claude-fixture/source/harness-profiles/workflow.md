---
prosiform:
  default:
    brief: "#contract"
  codex:
    choice: {group: harness, states: The requested harness is Codex.}
    subst: [{harness.md: harness-codex.md}]
  claude:
    choice: {group: harness, states: The requested harness is Claude Code.}
    subst: [{harness.md: harness-claude.md}]
  fixture:
    choice: {group: profile, states: The requested inputs are fixtures.}
    subst: [{profile.md: profiles/fixture.md}]
  production:
    choice: {group: profile, states: The requested inputs are production inputs.}
    subst: [{profile.md: profiles/production.md}]
---
# Select Run Context

## Contract

### Given

- A requested run

### Leaves

- No files

### Answers

- Literal complete followed by the selected harness and profile names

## Procedure

Read the [harness](harness.md) and [profile](profile.md). Answer as the contract defines.
