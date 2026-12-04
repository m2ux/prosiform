# Architecture overview — First stable release installation

> [Prosiform PR #946](https://github.com/m2ux/prosiform/pull/946) · 2026-12-04

## Summary

The repository README makes the stable wheel discoverable. Getting Started shows callers how to confirm the published checksum, install the wheel into an isolated Python environment and exercise the installed CLI.

## Structure

- **README installation entry.** The repository’s [Installation section](https://github.com/m2ux/prosiform/blob/b10c44dc2df1dc40b5836256a1d0d909b075f686/README.md#L35) links the release list and the install instructions.
- **Getting Started installation.** The [Install section](https://github.com/m2ux/prosiform/blob/b10c44dc2df1dc40b5836256a1d0d909b075f686/docs/getting-started.md#L5) leads to the latest stable release, then uses the two downloaded assets to verify and install the wheel.
- **Caller verification.** The first bundle example exercises the installed command on three Markdown files. The clean walkthrough reproduced its expected output byte for byte. [Example](https://github.com/m2ux/prosiform/blob/b10c44dc2df1dc40b5836256a1d0d909b075f686/docs/getting-started.md#L24) · [Walkthrough](../2026-12-04-937-i21-e01-w02-document-installation-from-the/validation.md#public-wheel-walkthrough)

## Measured change

GitNexus indexed integration head `b10c44dc2df1dc40b5836256a1d0d909b075f686` against comparison base `46ca1baab5fcddfba3778699e4e8a3bfc21d1c76`. It reported two changed files, four Markdown section symbols and zero affected executable flows. The section context reported no call relationships. The published [release evidence](../2026-12-04-prosiform-release-process/stable-pilot.md) validates the live distribution workflow.

## Read the diff

1. Open the README’s Installation section and follow its links to releases and Getting Started.
2. Read Getting Started’s download, checksum, install and CLI version steps.
3. Compare the documented steps with the public-wheel walkthrough and its bundle result.
