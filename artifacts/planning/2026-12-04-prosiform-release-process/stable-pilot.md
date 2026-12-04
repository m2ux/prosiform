# First stable Prosiform wheel

GitHub published `python/v0.40.1` on 4 December 2026 at 15:37:39 UTC. The release is stable and marked Latest. Its notes link the source merge and matching contract, and compare changes against `python/v0.40.0`. [Release page](https://github.com/m2ux/prosiform/releases/tag/python/v0.40.1)

## Tagged revision and validation

Both annotated tags resolve to `46ca1baab5fcddfba3778699e4e8a3bfc21d1c76`, the merge of PR #944. Its tree matches the rehearsed candidate. The push to `main` passed Checks, including all 988 current corpus fixtures. `make releases` and the strict publication tag check passed on the tagged merge. [Release PR](https://github.com/m2ux/prosiform/pull/944) · [Contract tag](https://github.com/m2ux/prosiform/tree/contract/v0.40.1) · [Merge Checks](https://github.com/m2ux/prosiform/actions/runs/47366015882)

The tag-triggered Release Python run built the wheel, passed the Linux and macOS smoke jobs, and promoted the verified draft to a stable release. [Release Python run](https://github.com/m2ux/prosiform/actions/runs/47366674115) · [Read-only rehearsal and version decision](../2026-12-04-937-i21-e01-w01-record-the-first-stable/rehearsal.md)

## Public assets

Both files downloaded without GitHub credentials. Their bytes matched the corresponding files from the read-only rehearsal. The public wheel passed `shasum -a 256 -c SHA256SUMS.txt`. The two computed SHA-256 digests matched GitHub’s asset readback.

| Download | SHA-256 |
| --- | --- |
| [prosiform-0.40.1-py3-none-any.whl](https://github.com/m2ux/prosiform/releases/download/python/v0.40.1/prosiform-0.40.1-py3-none-any.whl) | `1b1f1656c3bb1de27fab6295072da65dbdd99ef96b7b898f704a4b670888793f` |
| [SHA256SUMS.txt](https://github.com/m2ux/prosiform/releases/download/python/v0.40.1/SHA256SUMS.txt) | `845bc8ca15c35d8ec654ebf1d6cda3af47bf771d6a2703659dd535521b5385dc` |

## Clean install

The smoke check installed the public wheel in a fresh Python 3.13 environment, resolved `pf` outside the checkout, and ran it from a separate working directory to produce the expected bundle from a fresh Markdown example. [Smoke procedure](https://github.com/m2ux/prosiform/blob/46ca1baab5fcddfba3778699e4e8a3bfc21d1c76/checks/smoke.py)

```text
ok   wheel        prosiform-0.40.1-py3-none-any.whl
ok   installed    /tmp/pf-smoke-6n3gg9m1/environment
ok   resolved     pf — /tmp/pf-smoke-6n3gg9m1/environment/bin/pf, outside the repository
ok   version      pf 0.40.1 (prosiform-markdown)
ok   bundled      guide.md from /tmp/pf-smoke-6n3gg9m1/sources, run from /tmp/pf-smoke-6n3gg9m1/elsewhere
ok   glossary     glossary.md, shipped
```
