# F44 — Stub Declarations

[Issue #893](https://github.com/m2ux/prosiform/issues/893) raises the requested narrow relaxation on main. The Python board records it as Ready. No compiler change or delivering pull request is published by this planning step.

The declaration guard rejects any stub in an included source. The requested behavior permits inactive declarations while keeping explicit off-entry selection invalid and keeping the compilation entry as the owner of active run-wide mappings. Matching names must not activate nested stubs.

The isolated f44-stub-declarations worktree is prepared from cbcfd090ae48b4df6e62edd5913aada151c1cd2a. [Scope and criteria](issue-body.md), [delivery task](w00.md) and [todos](todos.md) define the work. Existing declaration-failure fixtures must be reviewed against the intended selection boundary. Tests belong to corpus fixtures when their source and invocation can state the behavior.

## Epic Integration

The user requests delivery through the [scoped-substitution epic draft](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e02-body.md). Its [transfer map](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/f44-transfer.md) assigns every F44 outcome to the entry-mapping task or its public guide. The draft awaits the existing priority-map confirmation. Preserve #893 until the taking epic is saved and read back, then close it as transferred work rather than completed implementation.
