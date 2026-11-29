---
prosiform:
  default:
    subst: {pairs: []}
  codex:
    choice: {group: harness, states: Uses the selected harness.}
    subst: {pairs: [{harness.md: codex.md}]}
  fixture:
    choice: {group: profile, states: Uses fixture settings.}
    subst: {scope: run, pairs: [{profiles/current.md: fixture.md}]}
  empty-run:
    subst: {scope: run, pairs: []}
  explicit-document:
    subst: {scope: document, pairs: []}
  absent: {}
  recorded:
    stub: Reads recorded data.
    subst: {scope: run, pairs: []}
---
# Inspection Only

[Missing dependency](missing.md). <invalid body>
