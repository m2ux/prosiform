# F44 — Stub Declarations

[Issue #893](https://github.com/m2ux/prosiform/issues/893) raises the requested narrow relaxation on main. The Python board records it as Ready. No compiler change or delivering pull request is published by this planning step.

The declaration guard rejects any stub in an included source. The requested behavior permits inactive declarations while keeping explicit off-entry selection invalid and keeping the compilation entry as the owner of active run-wide mappings. Matching names must not activate nested stubs.

The isolated f44-stub-declarations worktree is prepared from cbcfd090ae48b4df6e62edd5913aada151c1cd2a. [Scope and criteria](issue-body.md), [delivery task](w00.md) and [todos](todos.md) define the work. Existing declaration-failure fixtures must be reviewed against the intended selection boundary. Tests belong to corpus fixtures when their source and invocation can state the behavior.
