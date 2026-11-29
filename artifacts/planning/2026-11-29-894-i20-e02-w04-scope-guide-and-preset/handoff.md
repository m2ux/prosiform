# Scope Guide And Inspection Handoff

W04 delivers AC6/AC7 through [task PR902](https://github.com/m2ux/prosiform/pull/902), merged into i20/e02/main at 74f1b7ce1ae4989ee89c5aa0139e467052055567. Reviewed task head: 54f9ef65f8a4a007faf552a4047ca165d30d92a8. Pre-merge base: 46f0ae0b2abe5a52fd2e52b38ba190c98114f60d. [Exact-head merge response](delivery/pf-w04-merge-response.json) and [matching readback](delivery/pf-w04-pr-merged.json) confirm delivery. The clean epic worktree is synchronized to the merge; the clean task worktree retains its reviewed head and has identical product bytes.

## Verified Evidence

- [Results](results.md) maps AC6 to four executable harness/profile pairings, the exact guide command, concrete field and deferral output, shared rule links and unreleased breaking grammar; AC7 to declared scope inspection with empty pairs, original listing roles, budgets, refusals and no publication.
- Complete make check passes: 2,192 build tests, 1,473 harness tests, 900 corpus cases and every repository guard. All 5,106 tracked input hashes remain stable; independent review verifies the immutable source, 85 observing input hashes and all 12 emitted bundle hashes.
- [Independent review](agent-review.json) covers the complete integration diff and each fix delta at the exact final head/base. F1/F2/F3 are fixed and rechecked. Work Planner body, Test Plan and review validators pass.
- Fresh exact-head [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/46310725205/job/141496265987) succeeds. [Check runs](delivery/pf-w04-head-checks.json), [target rules](delivery/pf-w04-target-rules.json), protection404 and [empty Development relation](delivery/pf-w04-links.json) retain pre-merge requirements and no issue auto-close relation.
- The [actual guide source](validation/actual-guide/source/entry.md), [root bundle](validation/actual-guide/source/entry-codex+production.bundles/entry-codex+production.bundle.md), [child bundle](validation/actual-guide/source/entry-codex+production.bundles/child.bundle.md) and profiles preserve the actual navigable layout. Original mismatched output, failed guard logs and all source/hash receipts remain retained.

## Applied And Held Changes

[Change list](change-list.md): two fixture owners were declared and published before edits; the uncreated duplicated run-profile-example manifest was retired in favor of four existing independent cases. No broader architecture or policy change was required. No arising issue or held plan change remains.

Root owns the W04 row, AC6/AC7 ticks, board synchronization and epic draft901 update. Epic901 remains the user's merge boundary. No W05, native inference, private classifier read, global installation or fixture-board effect occurs. Engineering publication ownership transfers explicitly back to root with this handoff.
