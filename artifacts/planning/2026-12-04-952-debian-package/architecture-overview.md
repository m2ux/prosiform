# Architecture overview — Debian package distribution

> [Prosiform PR #952](https://github.com/m2ux/prosiform/pull/952) · 2026-12-04

## Summary

The stable release distributes a Python wheel and an apt-installable Debian package from the same build. GitHub Actions passes one artifact through installation checks and publishes the exact package set with its shared checksum manifest.

## Structure

- **Debian builder.** The [builder](https://github.com/m2ux/prosiform/blob/9da163cbbd0c1a39eb86c7b40a3ca18a5223b017/checks/debian_package.py#L145) verifies wheel identity and the supported Python floor, stages the locked pure Python libraries and license notices, then writes a complete archive. The installed launcher resolves Prosiform through a private directory using system Python.
- **Hosted checks.** The [Release Python workflow](https://github.com/m2ux/prosiform/blob/9da163cbbd0c1a39eb86c7b40a3ca18a5223b017/.github/workflows/release.yml#L28) builds the package pair and manifest. Its install jobs use the same artifact. Linux and macOS check the wheel. Debian 13 and Ubuntu 26.04 check apt installation, a fresh bundle and package removal.
- **Stable publisher.** The [publisher](https://github.com/m2ux/prosiform/blob/9da163cbbd0c1a39eb86c7b40a3ca18a5223b017/checks/release_publication.py#L315) requires the complete file set and both digests before opening or resuming a draft. It verifies GitHub's saved assets before promotion.
- **Install guide.** The [user procedure](https://github.com/m2ux/prosiform/blob/9da163cbbd0c1a39eb86c7b40a3ca18a5223b017/docs/getting-started.md#L5) verifies the selected download and uses pip or apt to install it. The Debian and Ubuntu wheel path names the virtual environment package.

## Measured publication path

The indexed `Main → Asset_digest` flow reaches the local asset check through `publish`. The asset check hashes each expected package and compares the manifest before the publisher can write a draft.

```mermaid
sequenceDiagram
    participant Publish as publish
    participant Assets as local_assets
    participant Digest as asset_digest
    Publish->>Assets: Validate package set and manifest
    loop Wheel and Debian package
        Assets->>Digest: Hash expected package
        Digest-->>Assets: SHA-256
    end
    Assets-->>Publish: Verified assets
```

GitNexus indexed `9da163cbbd0c1a39eb86c7b40a3ca18a5223b017` against comparison base `eebbfed9c02aeeab02b069776c490030435aef75`. It reported seven changed files, 64 symbols and five affected flows. The build context records calls to wheel validation, payload staging and package metadata together.

## Read the diff

1. Read the builder's input identity, runtime lock and output staging.
2. Follow the shared artifact from the build through the two smoke matrices into publication.
3. Read the manifest and remote asset refusal cases, then exercise the two installation paths against the rehearsal.
