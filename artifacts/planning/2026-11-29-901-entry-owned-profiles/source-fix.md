# Same-Source Composition

The independent integration review reproduced an untagged composition of another section in the entry source failing with E_ALTERNATIVE_UNRESOLVED, asking for a profile that the original entry already selected. Selecting it again on that composed reference is an invalid off-entry activation.

The root reproduction used the reviewed compiler at 74f1b7ce1ae4989ee89c5aa0139e467052055567 and exited 2 without publication. The caller was Compose Child from the Root section of the same file, under a fixture run-profile selection.

At 916ed6a55300d1cf7c2f1cde6e18a8508b0b5f85, cli.routed treats run alternatives as entry-relevant only for the grouped entry scope. An isolated composed copy consumes the captured map while its inactive run-profile declarations remain inert. The explicit off-entry guard is unchanged.

## Verification

- The new positive CLI fixture publishes fixture board 810001, with W_COMPOSE_SELF and the expected local links.
- The new negative CLI fixture explicitly selects production on the composed copy and refuses with E_INVALID_USAGE and both selection and declaration locations, publishing no output.
- Independent review also confirms a composed trial activation refuses E_STUB_OFF_ENTRY, a same-source brief preserves the captured value in both bundles, and document-scope and fresh-deferral controls hold.
- All final compiler, harness, corpus and deterministic evaluation checks pass. The source review covers the full original integration and this focused correction.

## Retained Setup Failures

The first local compiler environment setup could not find all locked wheels offline. A network-enabled locked install prepared the worktree-local environment.

The first isolated test run passed 2179 compiler tests but encountered 13 installed-wheel setup errors when the installer attempted network access. The original log is retained. Repeating with UV_OFFLINE=1 used the cached dependencies; all 2192 compiler tests passed, followed by the complete remaining checks.

The final source-bound results are 2192 compiler tests, 1475 harness tests, 902 passing corpus fixtures, 904 deterministic evaluation tests and 463 link-checked documents. These are deterministic checks; native consumption evidence is separately recorded by W05.
