# § Instructions

Run `pf`, then follow the guidance it prints. Follow [Harness And Profile](#harness-and-profile) next.

# Harness And Profile

## Fixed Pairs

- [Codex Fixture](#codex-fixture "codex, fixture")
- [Codex Production](#codex-production "codex, production")
- [Claude Fixture](#claude-fixture "claude, fixture")
- [Claude Production](#claude-production "claude, production")

### Codex Fixture

[⇉ Codex Fixture](harness-profiles_workflow-codex%2Bfixture.bundle.md)

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

### Codex Production

[⇉ Codex Production](harness-profiles_workflow-codex%2Bproduction.bundle.md)

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

### Claude Fixture

[⇉ Claude Fixture](harness-profiles_workflow-claude%2Bfixture.bundle.md)

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

### Claude Production

[⇉ Claude Production](harness-profiles_workflow-claude%2Bproduction.bundle.md)

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

## Choose Profile

[Codex Profile](#codex-profile "codex, ?profile")

### Codex Profile

[⇉ Codex Profile](harness-profiles_workflow-codex%2Bfixture.bundle.md) — The requested inputs are fixtures.
[⇉ Codex Profile](harness-profiles_workflow-codex%2Bproduction.bundle.md) — The requested inputs are production inputs.

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

## Choose Harness

[Fixture Harness](#fixture-harness "fixture, ?harness")

### Fixture Harness

[⇉ Fixture Harness](harness-profiles_workflow-codex%2Bfixture.bundle.md) — The requested harness is Codex.
[⇉ Fixture Harness](harness-profiles_workflow-claude%2Bfixture.bundle.md) — The requested harness is Claude Code.

#### Given

- A requested run

#### Leaves

- No files

#### Answers

- Literal complete followed by the selected harness and profile names

## Later Entry

[Select Run Context](../harness-profiles/workflow.md "?harness, ?profile")
