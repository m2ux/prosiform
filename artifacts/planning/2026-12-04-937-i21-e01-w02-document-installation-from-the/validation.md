# Released-wheel installation checks

The README links the release list and the Getting Started install section. The guide owns the download, checksum and install commands. [Documentation change](https://github.com/m2ux/prosiform/pull/945)

## Public wheel walkthrough

Followed the install commands in Getting Started with the public 0.40.1 wheel and checksum in an empty download folder outside the checkout. `shasum -a 256 -c SHA256SUMS.txt` reported the wheel OK. The guide's virtual environment and `python -m pip` commands installed it on Python 3.14.4. The installed command reported `pf 0.40.1 (prosiform-markdown)`.

Created the three example files from the guide and ran `pf SKILL.md` with the installed command. The result matched the guide’s expected 458-byte bundle byte for byte. This verifies AC3 on the first published wheel. [Stable pilot evidence](../2026-12-04-prosiform-release-process/stable-pilot.md)

## Repository documentation checks

`make layout tables links vocabulary prose invocation reachability` and `git diff --check` passed. The online link check resolved all references across 487 documents, including both release links and the local install anchor. The checks used the locked dependencies and the 0.40.1 merge build for invocation.
