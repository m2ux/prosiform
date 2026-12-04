# Architecture overview — Stable release workflow

> [Prosiform PR #941](https://github.com/m2ux/prosiform/pull/941) · 2026-12-04

## Summary

A stable Python tag starts the workflow that distributes Prosiform’s wheel. The release names its exact merge, contract tag, passing Checks run and verified downloads. A rehearsal exercises the build and installation jobs without publishing.

## Structure

The GitHub workflow coordinates three jobs. Python checks own tag identity, installation verification and the GitHub Release transaction.

```mermaid
flowchart LR
    Maintainer([Maintainer])
    subgraph Actions [Release Python workflow]
        Build[[Build wheel]]
        Asset[(Wheel and checksums)]
        Smoke[[Linux and macOS smoke]]
        Publish[[Publish stable release]]
    end
    subgraph Checks [Release checks]
        Tags[releases.py]
        Installer[smoke.py]
        Publication[release_publication.py]
    end
    GitHub[(GitHub Releases)]
    Maintainer -->|pushes Python tag| Build
    Build -->|checks annotated tags| Tags
    Build -->|checks exact merge CI| Publication
    Build -->|stores one artifact| Asset
    Asset -->|supplies identical downloads| Smoke
    Smoke -->|verifies installed command| Installer
    Smoke -->|passes on both hosts| Publish
    Asset -->|supplies verified files| Publish
    Publish -->|opens or resumes draft| Publication
    Publication -->|verifies assets and promotes| GitHub
    classDef added fill:#c8e6c9,stroke:#2e7d32
    classDef context fill:#f5f5f5,stroke:#9e9e9e
    class Build,Asset,Smoke,Publish,Tags,Installer,Publication added
    class Maintainer,GitHub context
```

- **Build and qualify.**
  The [workflow](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/.github/workflows/release.yml#L24) checks the selected tag against the merge and builds one wheel. The Linux and macOS jobs download it, check its digest and call the installer check.
- **Tag and installation checks.**
  [Publication tag validation](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/releases.py#L65) requires the annotated pair. The [smoke runner](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/smoke.py#L327) installs the supplied file into a clean environment and exercises the installed CLI.
- **Publish and read back.**
  The [publication helper](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/release_publication.py#L303) records a comparison baseline, verifies GitHub’s saved assets, and checks the latest exact-merge CI before promoting a draft.

## Behaviour

### Verify a release tag against GitHub

The process trace links the publisher entry point to the API request that reads the annotated tag.

```mermaid
sequenceDiagram
    participant Main as main
    participant Publish as publish
    participant Refs as verify_refs
    participant API as api
    participant GH as gh
    Main->>Publish: pass tag, commit and tested files
    Publish->>Refs: validate remote tag identities
    Refs->>API: read each remote refs/tags object
    API->>GH: run gh api
    GH-->>API: return object identity
    API-->>Refs: return annotated object
    Refs-->>Publish: identities match checkout
```

- **Validate at the publication boundary.**
  The [remote reference check](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/release_publication.py#L249) compares both GitHub tag objects to the checked-out objects and their peeled commit. The draft is checked again before promotion.

### Install the tested wheel

For the supplied-wheel path, the graph connects `smoke` to `install`, which calls `uv`.

```mermaid
sequenceDiagram
    participant Smoke as smoke
    participant Install as install
    participant UV as uv
    Smoke->>Install: pass the selected wheel
    Install->>UV: create the Python environment
    Install->>UV: install the wheel
    UV-->>Install: environment contains pf
    Install-->>Smoke: return environment for CLI checks
```

- **Verify the published input.**
  The [installer](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/smoke.py#L115) takes the supplied wheel path. The [version check](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/smoke.py#L175) checks the installed command’s release version and profile.

## What changed

- **Verification.**
  A stable tag push must match the release PR merge, its associated contract tag, and a successful result from the latest Checks run for that main push.
- **Distribution.**
  The asset manifest follows the wheel through both smoke jobs and into a draft. A retry uses a verified notes snapshot and reuses matching assets. The repository-wide publication queue serializes promotion across tags.
- **Release notes.**
  [Markdown section extraction](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/release_publication.py#L139) preserves literal examples from the release PR. The release links and install instructions precede the authored section. When a lower GitHub Release is unavailable, the changelog uses the greatest lower stable Git tag.
- **Operator procedure.**
  The versioning guide owns the stable release cut, exact-revision rehearsal, tag approval, verification and recovery.

## Reading order

1. [Release workflow](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/.github/workflows/release.yml#L1) shows which events can publish and which jobs have to pass.
2. [Tag check](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/releases.py#L65) and [wheel smoke](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/smoke.py#L327) define the two validation interfaces.
3. [Publication helper](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/release_publication.py#L303) implements the GitHub transaction and repeat-run checks.
4. [Publication tests](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/checks/tests/test_release_publication.py#L20) exercise the gate wiring, draft recovery and asset verification.
5. [Versioning guide](https://github.com/m2ux/prosiform/blob/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd/docs/maintaining/versioning.md#L34) describes the maintainer’s release procedure.

## Review evidence

- **Workflow topology.** Job edges come from the workflow definition pinned to this review head.
- **Python call order.** The detached review worktree was indexed at the review head. The tag sequence uses the indexed process steps. The installation sequence follows the indexed `smoke`, `install` and `uv` call edges.
- **Rehearsal.** The Linux and macOS jobs passed on one downloaded artifact. Publication and interrupted-upload behavior were exercised using the controlled GitHub endpoint in the tests. [W02 evidence](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-04-936-i21-e00-w02-build-and-publish-verified/validation.md)
