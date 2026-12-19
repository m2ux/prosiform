# Architecture Overview — Structured Selection for Authors

> architecture-overview · [m2ux/prosiform#1047](https://github.com/m2ux/prosiform/pull/1047) · 2026-12-19

## Summary

An author can run the review policy against an installed Prosiform build and verify how each data selection reached the bundle. The example covers ordinary and inline placement, the winning file and exact substitutions, and the same entry without the preset. The acceptance record replays two pinned workflow inputs against the candidate wheel.

## Structure

The example provides Markdown and structured inputs and documents the CLI calls that read them. The test invokes the installed command and compares its emitted files. The author guides link the applicable rules for selection, substitution and ledger verification.

~~~mermaid
flowchart LR
    subgraph Example[Author example]
        Readme[Example README]
        Entry[entry.md]
        Policy[(Policy and replacement files)]
    end
    subgraph Check[Executable evidence]
        Test[Example tests]
        Build[build]
        PF[pf test helper]
    end
    Readme -->|links| Entry
    Entry -->|declares and selects| Policy
    Test -->|calls| Build
    Test -->|calls| PF
    Build -->|calls| PF
    style Entry fill:#c8e6c9,stroke:#2e7d32
    style Test fill:#c8e6c9,stroke:#2e7d32
~~~

The exact-revision code index reports the example test as the changed code surface. The two document relationships are read directly from the linked Markdown and frontmatter, and the code relationships are indexed calls. The invoked pf process uses the existing compiler CLI.

## Behaviour

The ledger regression test builds the selected preset and checks that the command's dry and published results agree.

~~~mermaid
sequenceDiagram
    participant Test as Ledger example test
    participant Build as build
    participant PF as pf helper
    Test->>Build: stage the documented review build
    Build->>PF: invoke the installed command
    Build-->>Test: return the published files
    Test->>PF: request the same ledger in check mode
    PF-->>Test: return the ledger bytes
    Test->>PF: verify the published bundle set
~~~

- **Selected build.**
  An exact override supplies the cap from YAML. The file pair supplies the shared labels and the inline escalation from JSON.
- **Byte comparison.**
  The test compares dry-run and published ledgers, checks requested and effective paths and verifies the bundle set.
- **Unselected build.**
  The unchanged entry reports a located failure when its cap or requested file is absent. The last good publication remains available.

## What Changed

- **Author entry point.**
  The example README provides the selected, check-only and verification commands. The data files make the precedence and placement visible in one bundle.
- **Reference rules.**
  The decision diagram and refusal table distinguish Markdown, structured selections and preserved resources. The ledger guide explains both schemas and how to inspect contributions.
- **Installed evidence.**
  A wheel from the reviewed candidate reproduces the original route and schema enum. The acceptance record contains its source digests, controls and prior-corpus comparison.

## Reading Order

1. [Example README](https://github.com/m2ux/prosiform/blob/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2/example/structured-keys/README.md) gives the commands and explains the output.
2. [Entry](https://github.com/m2ux/prosiform/blob/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2/example/structured-keys/entry.md) shows the written selections and preset pairs.
3. [Example test](https://github.com/m2ux/prosiform/blob/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2/src/tests/test_example_structured_keys.py#L78) verifies the bundle and selected origins.
4. [Reference guide](https://github.com/m2ux/prosiform/blob/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2/docs/writing/references.md#structured-values) explains pointer syntax, the link classification and failures.
5. [Acceptance evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/acceptance.md) records the candidate identity and replay.

## Risks and Watch Points

- **Readability of the example outputs.**
  The invocation reports a local-resource portability warning because it preserves the source notes and bare policy link. The resource warning and the substituted selections are both covered by the example test.
- **Downstream ledger support.**
  The pinned trial runner refuses schema 2. The acceptance record keeps verified compiler behavior and runner compatibility as separate results.

## References

- **R1.** [Selection contract](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/design.md) — Syntax, eligibility and publication behavior.
