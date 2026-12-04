# First stable Prosiform release with both packages

GitHub published `python/v0.40.2` on 4 December 2026 at 16:57:02 UTC and marked it Latest. The release page names the exact source merge and contract, links passing Checks, and compares with the preceding stable tag `python/v0.40.1`. [Release page](https://github.com/m2ux/prosiform/releases/tag/python/v0.40.2)

## Tagged revision and README diagram

Both annotated `v0.40.2` tags resolve to `492bbe24b2c6481eaeb23406546f2bb8a61f5ecf`, the merge of PR #954. The merge tree matches the rehearsed candidate. Both local tag checks and the exact merge's hosted Checks passed. [Release PR](https://github.com/m2ux/prosiform/pull/954) · [Contract tag](https://github.com/m2ux/prosiform/tree/contract/v0.40.2) · [Merge Checks](https://github.com/m2ux/prosiform/actions/runs/47380599693)

The README in the tagged source archive points to `docs/images/run.svg`. The SVG extracted from the public source archive has the same Git blob identity as the SVG currently served by `main`, `6a1b248d6c48f0faf9774a87fe7f18f91bbbb318`. [Main README](https://github.com/m2ux/prosiform/blob/main/README.md#how-it-works) · [Release README](https://github.com/m2ux/prosiform/blob/python/v0.40.2/README.md#how-it-works)

## Public downloads

The tag-triggered workflow passed wheel smoke on Linux and macOS and Debian package smoke on Debian 13 and Ubuntu 26.04 before stable promotion. Both public packages and the manifest downloaded without credentials, matched the tested tag-run artifact byte for byte, and matched GitHub's saved asset digests. Both package entries passed `shasum -a 256 -c SHA256SUMS.txt`. [Tag-triggered Release Python run](https://github.com/m2ux/prosiform/actions/runs/47381394922) · [Pre-publication rehearsal](../2026-12-04-951-i21-e03-w01-verify-the-first-release/rehearsal.md)

| Public asset | SHA-256 |
| --- | --- |
| [prosiform-0.40.2-py3-none-any.whl](https://github.com/m2ux/prosiform/releases/download/python/v0.40.2/prosiform-0.40.2-py3-none-any.whl) | `3248331c7014fdb9446abab271245e3e6e5b15a8ec09872c8882349df08caf21` |
| [prosiform_0.40.2-1_all.deb](https://github.com/m2ux/prosiform/releases/download/python/v0.40.2/prosiform_0.40.2-1_all.deb) | `897eef145de6836ecac686d986125ff41182f9460bbe88eafa462dcc9e222d1c` |
| [SHA256SUMS.txt](https://github.com/m2ux/prosiform/releases/download/python/v0.40.2/SHA256SUMS.txt) | `461d473972a618fcad2891b5c62e540c35cba469012f61382ce8ea0d73700891` |

## Clean installs from public downloads

| Public package | Environment | Result |
| --- | --- | --- |
| Wheel | Fresh Python 3.13 environment outside the checkout | Installed `pf 0.40.2 (prosiform-markdown)`, produced the expected smoke bundle and resolved the shipped glossary. |
| Debian package | Debian 13 with Python 3.13.5 | Apt installed `pf 0.40.2 (prosiform-markdown)`. The Getting Started bundle matched the expected bytes. Apt removed the launcher and private libraries. |
| Debian package | Ubuntu 26.04 with Python 3.14.4 | Apt installed `pf 0.40.2 (prosiform-markdown)`. The Getting Started bundle matched the expected bytes. Apt removed the launcher and private libraries. |
