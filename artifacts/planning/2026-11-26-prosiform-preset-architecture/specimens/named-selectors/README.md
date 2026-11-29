# Named Selector Candidates

Status: candidate files for E03 W00 scrutiny. Proposed metadata and ?group syntax are not supported by the frozen 0.36.0 baseline or claimed as delivered. Every file in expected/ is hand-written, not actual build output. No build or agent was run for this plan addition.

## Files

- [Entry](proposed/entry.md) asks for two independent groups on a deferred link
- [Workflow](proposed/workflow.md) declares harness and profile alternatives whose substitutions route its own links
- [Harness alias](proposed/harness.md), [Codex](proposed/harness-codex.md) and [Claude](proposed/harness-claude.md) supply public synthetic text
- [Profile alias](proposed/profile.md), [fixture](proposed/profiles/fixture.md) and [production](proposed/profiles/production.md) supply public synthetic text
- [Expected bindings](expected/bindings.json) lists the four independent combinations
- [Expected invocations and refusals](expected/picks.txt) covers two open groups, a fixed/open mixture and invalid requests

These sources contain no private application settings or model/runtime/session policy. They show group selection and explicit file routing. W00 must record the scrutiny ruling and its comparison with frozen controls before stating these forms in the contract.
