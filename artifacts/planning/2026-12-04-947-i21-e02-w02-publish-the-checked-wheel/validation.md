# Wheel and Debian publication validation

[W02 #953](https://github.com/m2ux/prosiform/pull/953) builds both formats from one checked release tree and distributes one workflow artifact to each smoke job and the publisher.

## Publication gate

All 29 focused publisher and builder tests passed. Missing, extra or mismatched package files block publication. A complete draft requires all three expected assets, and a retry preserves the verified manifest and resumes the missing upload.

Lint, formatting, type checks, layout, tables, vocabulary, prose and `git diff --check` passed. The online link check resolved the references across 487 documents.

## Hosted release rehearsal

The read-only run built both packages into the shared workflow artifact. Linux and macOS passed wheel smoke. Debian 13 and Ubuntu 26.04 passed apt installation, fresh bundling and removal. The publication job was skipped. An independent download verified both files against the shared manifest. [Release Python rehearsal](https://github.com/m2ux/prosiform/actions/runs/47376430642)

| Rehearsed package | SHA-256 |
| --- | --- |
| `prosiform-0.40.1-py3-none-any.whl` | `887cbf1281c69e16e94f79f70c48661dda1ca9bf2bfa5fba058cce15f369c231` |
| `prosiform_0.40.1-1_all.deb` | `62ad849c0fb0c97f32d6690ebf9bd0a27da2131f10ab876df5fa8f7ffabef217` |

## Install guide walkthrough

The Linux verification command passed with only the selected wheel or Debian package present. The Linux and macOS verification commands also verified the first release's wheel-only checksum manifest. The macOS command was exercised with `shasum` on Linux.

A clean Debian 13 container with system Python reproduced the merged wheel guide's `ensurepip` failure. Adding `python3-venv` let the guide create the environment and install the public 0.40.1 wheel. The exact release workflow shell steps also apt-installed the new Debian package on Debian 13 and Ubuntu 26.04, ran a fresh bundle and removed its launcher and private files.
